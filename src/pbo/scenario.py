"""Scenario engine shared by the experiments, the dashboard API and the AI assistant.

Everything numeric the dashboard or the assistant reports comes from here, so the
two can never disagree. The engine keeps one *current scenario* (shared state) that
the dashboard displays and the assistant can change.
"""
from __future__ import annotations

import hashlib
import json
import threading
import time
from functools import lru_cache

import geopandas as gpd
import numpy as np
import pandas as pd

from . import accessibility as acc
from . import candidates as candmod
from . import config, destinations as destmod, master_plan, network
from .optimize import BUDGET_UNITS, Problem, UnionFind

STRATEGIES = {
    "path_greedy": "Optimizer (path-based greedy)",
    "milp": "Optimizer (exact integer program)",
    "master_plan": "2017 Bicycle Mobility Plan corridors",
    "shortest_gap": "Shortest gaps first",
    "random": "Random gap corridors (median of 100 trials)",
    "myopic_greedy": "Single-corridor greedy (ablation)",
}
DEFAULTS = {"budget": 2.0, "budget_unit": "km", "objective": "all_destinations", "strategy": "path_greedy",
            "lts_threshold": 2, "access_radius_m": 150.0, "dest_weights": None}
UNIT_LABEL = {"km": "km upgraded", "usd_low": "USD (low cost scenario)", "usd_medium": "USD (medium cost scenario)",
              "usd_high": "USD (high cost scenario)"}
DISCLAIMER = ("Exploratory planning scenario based on public data and a simplified Level of Traffic Stress model. "
              "Not an engineering study, cost estimate, or safety certification.")


class ScenarioEngine:
    def __init__(self):
        self.edges, self.nodes = network.load()
        self.dest, self.origins = destmod.load()
        self._cands = {}
        self._models = {}
        self._problems = {}
        self._plan = None
        self.lock = threading.RLock()
        self.current = None
        self.version = 0
        self.history = []

    # ----------------------------------------------------------------- caches
    def model(self, threshold=2, radius=150.0) -> acc.AccessModel:
        key = (int(threshold), float(radius))
        if key not in self._models:
            self._models[key] = acc.AccessModel(self.edges, self.dest, self.origins, lts_threshold=int(threshold),
                                                nodes=self.nodes, access_radius_m=float(radius))
        return self._models[key]

    def candidates(self, threshold=2, radius=150.0):
        key = (int(threshold), float(radius))
        if key not in self._cands:
            if key == (2, 150.0) and (config.PROCESSED_DIR / "corridors.csv").exists():
                self._cands[key] = candmod.load()
            else:
                m = self.model(threshold, radius)
                self._cands[key] = candmod.build_corridors(self.edges, set(m.node_ids[m.dest_idx]), int(threshold),
                                                           nodes=self.nodes)
        return self._cands[key]

    def plan_matched(self):
        if self._plan is None:
            c, ce = self.candidates()
            self._plan = master_plan.match_corridors(c, ce, self.edges)
        return self._plan

    @staticmethod
    def objective(objective="all_destinations", dest_weights=None) -> acc.Objective:
        if dest_weights:
            base = acc.PRESET_OBJECTIVES.get(objective, acc.PRESET_OBJECTIVES["all_destinations"])
            w = {k: float(v) for k, v in dest_weights.items() if k in destmod.CATEGORIES and float(v) > 0}
            if not w:
                raise ValueError("dest_weights must give a positive weight to at least one category")
            return acc.Objective(base.kind, w, f"{base.label} (custom weights)")
        if objective not in acc.PRESET_OBJECTIVES:
            raise ValueError(f"unknown objective {objective!r}; choose from {list(acc.PRESET_OBJECTIVES)}")
        return acc.PRESET_OBJECTIVES[objective]

    def problem(self, objective="all_destinations", budget_unit="km", threshold=2, radius=150.0,
                dest_weights=None) -> Problem:
        key = (objective, budget_unit, int(threshold), float(radius), json.dumps(dest_weights, sort_keys=True))
        if key not in self._problems:
            c, ce = self.candidates(threshold, radius)
            self._problems[key] = Problem(self.model(threshold, radius), c, ce,
                                          self.objective(objective, dest_weights), budget_unit, int(threshold))
        return self._problems[key]

    # ----------------------------------------------------------------- validation
    @staticmethod
    def validate(p: dict) -> dict:
        p = {**DEFAULTS, **{k: v for k, v in p.items() if v is not None}}
        if p["budget_unit"] not in BUDGET_UNITS:
            raise ValueError(f"budget_unit must be one of {list(BUDGET_UNITS)}")
        p["budget"] = float(p["budget"])
        if not np.isfinite(p["budget"]) or p["budget"] < 0:
            raise ValueError("budget must be a non-negative number")
        if p["budget_unit"] == "km" and p["budget"] > 100:
            raise ValueError("budget in km must be <= 100 (Princeton has ~75 km of candidate corridors)")
        if p["strategy"] not in STRATEGIES:
            raise ValueError(f"strategy must be one of {list(STRATEGIES)}")
        p["lts_threshold"] = int(p["lts_threshold"])
        if p["lts_threshold"] not in (1, 2, 3):
            raise ValueError("lts_threshold must be 1, 2 or 3")
        p["access_radius_m"] = float(p["access_radius_m"])
        if not 0 <= p["access_radius_m"] <= 400:
            raise ValueError("access_radius_m must be between 0 and 400")
        if p["objective"] not in acc.PRESET_OBJECTIVES:
            raise ValueError(f"objective must be one of {list(acc.PRESET_OBJECTIVES)}")
        return p

    # ----------------------------------------------------------------- core run
    def _select(self, pr: Problem, strategy: str, budget: float, p: dict):
        if strategy == "master_plan":
            cost_col = BUDGET_UNITS[p["budget_unit"]]
            mp = self.plan_matched().copy()
            mp["length_km"] = mp.length_m / 1000
            ids = [pr.cid_pos[c] for c in master_plan.ordered_ids(mp, cost_col) if c in pr.cid_pos]
            return pr.ordered(ids, budget, "master_plan")
        if strategy == "milp":
            g = pr.path_greedy(budget)
            return pr.milp(budget, time_limit=p.get("time_limit", 60), warm_start=[pr.cid_pos[c] for c in g.selected])
        if strategy == "random":
            return pr.random(budget, trials=100)
        return pr.run(strategy, budget)

    def run(self, params: dict, set_current: bool = True, detail: bool = True, source: str = "api") -> dict:
        p = self.validate(params)
        with self.lock:
            t0 = time.time()
            thr, rad = p["lts_threshold"], p["access_radius_m"]
            pr = self.problem(p["objective"], p["budget_unit"], thr, rad, p["dest_weights"])
            res = self._select(pr, p["strategy"], p["budget"], p)
            m = self.model(thr, rad)
            c, ce = self.candidates(thr, rad)
            eids = ce[ce.corridor_id.isin(res.selected)].eid.tolist()
            before = m.summary(threshold=thr)
            after = m.summary(eids, threshold=thr)
            island_merge, corridor_island = self._island_keys(m, thr, eids, ce, res.selected)
            sid = hashlib.sha1(json.dumps(p, sort_keys=True, default=str).encode()).hexdigest()[:10]
            out = {
                "scenario_id": sid,
                "params": p,
                "objective_label": pr.obj.label,
                "strategy_label": STRATEGIES[p["strategy"]],
                "budget_unit_label": UNIT_LABEL[p["budget_unit"]],
                "objective_metric": {"before": res.baseline, "after": res.value, "gain_pp": 100 * res.gain},
                "metrics_before": before,
                "metrics_after": after,
                "spent": res.spent,
                "length_km": res.length_km,
                "cost_usd": {s: float(c.set_index("corridor_id").loc[res.selected, f"cost_{s}"].sum())
                             for s in ("low", "medium", "high")} if res.selected else {"low": 0, "medium": 0, "high": 0},
                "n_selected": len(res.selected),
                "selected": res.selected,
                "island_merge": island_merge,
                "corridor_island": corridor_island,
                "solver_info": res.info if p["strategy"] != "random" else
                {k: v for k, v in res.info.items() if k != "values"},
                "runtime_s": time.time() - t0,
                "disclaimer": DISCLAIMER,
                "warnings": self._warnings(p, res),
            }
            if detail:
                out["recommendations"] = self.explain(pr, res.selected)
                out["projects"] = self.projects(pr, res.selected)
            if set_current:
                self.version += 1
                out["version"] = self.version
                out["source"] = source
                self.current = out
                self.history.append({"version": self.version, "scenario_id": sid, "params": p, "source": source,
                                     "value": res.value})
            return out

    @staticmethod
    def _island_keys(m, thr, eids, ce, selected):
        """For the map's 'after upgrades' view: key of the merged island for every
        baseline island that merges with another, and for every selected corridor.
        Keys: 'a<label>' = merged island, 'b<comp>' = unchanged baseline island."""
        mask0 = m.low_stress_mask(threshold=thr)
        b = m.components(mask0)
        a = m.components(m.low_stress_mask(eids, threshold=thr))
        cb, ca = b[m.eu[mask0]], a[m.eu[mask0]]
        groups = {}
        for x, y in zip(cb.tolist(), ca.tolist()):
            groups.setdefault(y, set()).add(x)
        merge = {}
        for y, xs in groups.items():
            if len(xs) > 1:
                for x in xs:
                    merge[str(x)] = f"a{y}"
        corr = {}
        first = ce[ce.corridor_id.isin(selected)].drop_duplicates("corridor_id")
        for cid, eid in zip(first.corridor_id, first.eid):
            y = int(a[m.eu[m.eid_pos[eid]]])
            xs = groups.get(y, set())
            corr[cid] = f"a{y}" if len(xs) > 1 or not xs else f"b{next(iter(xs))}"
        return merge, corr

    def _warnings(self, p, res):
        w = []
        if p["budget_unit"].startswith("usd"):
            w.append("Dollar budgets use illustrative national/NJ planning-level unit costs (2025 USD), "
                     "not Princeton bids; design, right-of-way and utilities are excluded.")
        if p["strategy"] == "milp" and "Optimal" not in str(res.info.get("status", "")):
            w.append(f"Exact solver stopped early ({res.info.get('status')}); result is the best found, "
                     f"relative gap {res.info.get('mip_gap')}.")
        if p["access_radius_m"] > 0:
            w.append(f"Destinations/homes may connect to a low-stress street within {p['access_radius_m']:.0f} m "
                     "(last-block allowance).")
        w.append("Intersection crossing stress is not modelled; connectivity may be overstated where low-stress "
                 "streets meet busy roads.")
        return w

    # ----------------------------------------------------------------- explanations
    def _comp_contents(self, pr: Problem, comps):
        m = pr.model
        dcomp = pr.labels[m.dest_idx]
        names = m.dest.name.values[np.isin(dcomp, list(comps))].tolist()
        ocomp = pr.labels[m.orig_idx]
        residents = float(m.pop[np.isin(ocomp, list(comps))].sum())
        return names, residents

    def explain(self, pr: Problem, selected_cids) -> list:
        sel = [pr.cid_pos[c] for c in selected_cids if c in pr.cid_pos]
        full = pr.value(sel)
        rows = []
        cdf = pr.corridors.set_index("corridor_id")
        for i, k in enumerate(sel):
            standalone = pr.value([k]) - pr.baseline
            loo = full - pr.value([x for x in sel if x != k])
            comps = pr.inc[k]
            sizable = [c for c in comps if pr.comp_len[c] >= 300 or pr.Wd[c] > 0 or pr.Wo[c] > 0]
            names, residents = self._comp_contents(pr, comps)
            if loo <= 1e-12:
                role = "no measurable gain in this portfolio (kept by the strategy's ordering)"
            elif standalone >= 0.5 * loo:
                role = "valuable on its own"
            elif standalone <= 1e-12:
                role = "complementary: only adds value together with other selected corridors"
            else:
                role = "partly complementary: worth more combined with other selected corridors"
            r = cdf.loc[pr.cid[k]]
            rows.append({
                "corridor_id": pr.cid[k], "rank": i + 1, "label": r.label, "street": r.street,
                "from_street": r.from_street, "to_street": r.to_street,
                "length_m": float(r.length_m), "existing_lts": int(r.existing_lts_max),
                "intervention": candmod.INTERVENTION_LABEL.get(r.intervention, r.intervention),
                "intervention_mix": r.intervention_mix, "post_lts": int(r.post_lts),
                "cost_low": float(r.cost_low), "cost_medium": float(r.cost_medium), "cost_high": float(r.cost_high),
                "budget_cost": float(pr.cost[k]),
                "standalone_gain_pp": 100 * standalone, "leave_one_out_gain_pp": 100 * loo, "role": role,
                "n_components_joined": len(set(comps)), "n_sizable_components_joined": len(sizable),
                "destinations_in_joined_islands": names[:12], "n_destinations_in_joined_islands": len(names),
                "residents_in_joined_islands": residents, "lts_sources": r.lts_sources,
                "data_confidence": "high (DVRPC LTS)" if r.lts_sources == "dvrpc" else
                "medium (LTS partly inferred from OSM tags)",
            })
        return rows

    def projects(self, pr: Problem, selected_cids) -> list:
        """Merge selected corridors on the same street that touch each other into projects."""
        c, ce = self.candidates(pr.model.threshold)
        sel = ce[ce.corridor_id.isin(selected_cids)].merge(self.edges[["eid", "u", "v"]], on="eid")
        if sel.empty:
            return []
        cdf = c.set_index("corridor_id")
        ids = list(dict.fromkeys(selected_cids))
        idx = {cid: i for i, cid in enumerate(ids)}
        uf = UnionFind(len(ids))
        node_owner = {}
        for r in sel.itertuples():
            for n in (r.u, r.v):
                for other in node_owner.get(n, []):
                    if cdf.at[other, "street"] == cdf.at[r.corridor_id, "street"]:
                        uf.union(idx[other], idx[r.corridor_id])
                node_owner.setdefault(n, set()).add(r.corridor_id)
        groups = {}
        for cid in ids:
            groups.setdefault(uf.find(idx[cid]), []).append(cid)
        sel_idx = [pr.cid_pos[x] for x in ids if x in pr.cid_pos]
        full = pr.value(sel_idx)
        out = []
        for g in groups.values():
            sub = cdf.loc[g]
            gi = [pr.cid_pos[x] for x in g if x in pr.cid_pos]
            loo = full - pr.value([x for x in sel_idx if x not in gi])
            ends = [s for s in list(sub.from_street) + list(sub.to_street) if isinstance(s, str)]
            ends = [e for e in dict.fromkeys(ends) if e != sub.street.iloc[0]]
            out.append({
                "street": sub.street.iloc[0],
                "extent": f"{ends[0]} to {ends[-1]}" if len(ends) >= 2 else (ends[0] if ends else ""),
                "corridor_ids": g, "length_m": float(sub.length_m.sum()),
                "cost_medium": float(sub.cost_medium.sum()), "cost_low": float(sub.cost_low.sum()),
                "cost_high": float(sub.cost_high.sum()),
                "interventions": sorted(set(candmod.INTERVENTION_LABEL[i] for i in sub.intervention)),
                "leave_one_out_gain_pp": 100 * loo,
            })
        return sorted(out, key=lambda r: -r["leave_one_out_gain_pp"])

    # ----------------------------------------------------------------- comparisons / curves
    def compare(self, params: dict, strategies=("path_greedy", "master_plan", "shortest_gap", "random",
                                                 "myopic_greedy")) -> list:
        p = self.validate(params)
        out = []
        for s in strategies:
            r = self.run({**p, "strategy": s}, set_current=False, detail=False)
            out.append({"strategy": s, "label": STRATEGIES[s], "before": r["objective_metric"]["before"],
                        "after": r["objective_metric"]["after"], "gain_pp": r["objective_metric"]["gain_pp"],
                        "spent": r["spent"], "length_km": r["length_km"], "n_selected": r["n_selected"],
                        "runtime_s": r["runtime_s"], "solver_info": r.get("solver_info")})
        return out

    def curve(self, params: dict, budgets=None, strategies=("path_greedy", "master_plan", "shortest_gap")) -> dict:
        p = self.validate(params)
        pr = self.problem(p["objective"], p["budget_unit"], p["lts_threshold"], p["access_radius_m"],
                          p["dest_weights"])
        if budgets is None:
            hi = 6.0 if p["budget_unit"] == "km" else {"usd_low": 1.0e6, "usd_medium": 2.0e6,
                                                         "usd_high": 5.0e6}[p["budget_unit"]]
            budgets = [float(x) for x in np.round(np.linspace(0, hi, 16), 3)]
        res = {"budgets": budgets, "budget_unit": p["budget_unit"], "baseline": pr.baseline, "series": {}}
        for s in strategies:
            vals = []
            for b in budgets:
                vals.append(self._select(pr, s, b, p).value if b > 0 else pr.baseline)
            res["series"][s] = vals
        res["max_possible"] = pr.value(list(range(len(pr.cid))))
        return res

    def min_budget_for_target(self, params: dict, target: float, strategy="path_greedy") -> dict:
        """Smallest budget (bisection over the strategy's budget-value curve) reaching ``target``
        (fraction 0-1 of the objective metric)."""
        p = self.validate(params)
        pr = self.problem(p["objective"], p["budget_unit"], p["lts_threshold"], p["access_radius_m"],
                          p["dest_weights"])
        if target <= pr.baseline:
            return {"target": target, "budget": 0.0, "achieved": pr.baseline, "note": "already met at baseline"}
        hi = float(pr.cost.sum())
        top = self._select(pr, strategy, hi, p).value
        if top < target - 1e-9:
            return {"target": target, "budget": None, "achieved": top,
                    "note": "target not reachable with the eligible candidate corridors"}
        lo = 0.0
        for _ in range(30):
            mid = (lo + hi) / 2
            if self._select(pr, strategy, mid, p).value >= target - 1e-9:
                hi = mid
            else:
                lo = mid
        return {"target": target, "budget": hi, "budget_unit": p["budget_unit"], "strategy": strategy,
                "achieved": self._select(pr, strategy, hi, p).value,
                "note": "greedy budget-value curves are not guaranteed monotone; bisection result is approximate"}

    # ----------------------------------------------------------------- lookups
    def segment(self, eid: int) -> dict:
        if self.current is None:
            self.run({}, source="default")
        e = self.edges[self.edges.eid == int(eid)]
        if e.empty:
            raise ValueError(f"no segment with id {eid}")
        r = e.iloc[0]
        c, ce = self.candidates()
        cid = ce[ce.eid == int(eid)].corridor_id.tolist()
        out = {"segment_id": int(r.eid), "street": r["name"] if isinstance(r["name"], str) else None,
               "osm_highway": r.hw, "length_m": float(r.length_m), "lts": int(r.lts), "lts_source": r.lts_source,
               "speed_mph": None if pd.isna(r.speed_mph) else float(r.speed_mph),
               "lanes_per_direction": None if pd.isna(r.lanes_dir) else float(r.lanes_dir),
               "bike_facility": r.facility, "off_street_path": bool(r.is_path), "in_princeton": bool(r.in_princeton),
               "candidate_corridor": cid[0] if cid else None}
        if cid:
            row = c.set_index("corridor_id").loc[cid[0]]
            out["corridor"] = {"label": row.label, "intervention": candmod.INTERVENTION_LABEL[row.intervention],
                               "post_lts": int(row.post_lts), "length_m": float(row.length_m),
                               "cost_medium": float(row.cost_medium)}
        if self.current and cid and cid[0] in self.current["selected"]:
            out["recommended_in_current_scenario"] = True
            out["explanation"] = next((x for x in self.current.get("recommendations", [])
                                       if x["corridor_id"] == cid[0]), None)
        return out

    def find_corridors(self, street: str) -> list:
        c, _ = self.candidates()
        m = c[c.street.fillna("").str.contains(street, case=False, regex=False)]
        sel = set(self.current["selected"]) if self.current else set()
        return [{"corridor_id": r.corridor_id, "label": r.label, "length_m": float(r.length_m),
                 "existing_lts": int(r.existing_lts_max),
                 "intervention": candmod.INTERVENTION_LABEL[r.intervention], "cost_medium": float(r.cost_medium),
                 "in_current_recommendation": r.corridor_id in sel} for r in m.itertuples()]

    def find_streets(self, street: str) -> dict:
        e = self.edges[self.edges.name.fillna("").str.contains(street, case=False, regex=False)]
        if e.empty:
            return {"street": street, "found": False}
        lens = e.groupby("lts").length_m.sum()
        return {"street": street, "found": True, "matched_names": sorted(set(e.name))[:10],
                "length_km_by_lts": {int(k): round(float(v) / 1000, 3) for k, v in lens.items()},
                "lts_sources": e.lts_source.value_counts().to_dict(),
                "candidate_corridors": self.find_corridors(street)[:30]}

    def destination_accessibility(self, query: str | None = None, category: str | None = None,
                                  threshold=2, radius=150.0, upgraded=None) -> list:
        m = self.model(threshold, radius)
        c, ce = self.candidates(threshold, radius)
        eids = ce[ce.corridor_id.isin(upgraded or [])].eid.tolist()
        labels = m.components(m.low_stress_mask(eids))
        t = m.destination_table(labels)
        if query:
            t = t[t.name.str.contains(query, case=False, regex=False)]
        if category:
            t = t[t.category == category]
        return t.sort_values("residents_share").to_dict("records")

    def network_summary(self, threshold=2, radius=150.0) -> dict:
        m = self.model(threshold, radius)
        s = m.summary()
        c, _ = self.candidates(threshold, radius)
        s["n_candidate_corridors"] = int(len(c))
        s["candidate_km"] = float(c.length_m.sum() / 1000)
        s["candidate_cost_usd"] = {k: float(c[f"cost_{k}"].sum()) for k in ("low", "medium", "high")}
        s["lts_km"] = {int(k): float(v / 1000) for k, v in self.edges.groupby("lts").length_m.sum().items()}
        s["lts_km_princeton"] = {int(k): float(v / 1000) for k, v in
                                 self.edges[self.edges.in_princeton].groupby("lts").length_m.sum().items()}
        s["n_residents"] = float(m.pop.sum())
        return s

    # ----------------------------------------------------------------- geometry for the map
    @lru_cache(maxsize=4)
    def layers(self, threshold=2, radius=150.0) -> dict:
        m = self.model(threshold, radius)
        c, ce = self.candidates(threshold, radius)
        labels = m.components(m.low_stress_mask())
        e = self.edges.copy()
        e["comp"] = labels[m.eu]
        low = e.lts <= threshold
        comp_len = e[low].groupby("comp").length_m.sum()
        e["comp_km"] = e.comp.map(comp_len).fillna(0) / 1000
        cmap = dict(zip(ce.eid, ce.corridor_id))
        e["corridor_id"] = e.eid.map(cmap)
        e = e.to_crs(config.WGS84)
        e["geometry"] = e.geometry.simplify(0.00001)
        props = ["eid", "name", "hw", "lts", "lts_source", "facility", "length_m", "comp", "comp_km",
                 "corridor_id", "is_path", "in_princeton"]
        net = json.loads(e[props + ["geometry"]].to_json(drop_id=True))
        for f in net["features"]:
            f["geometry"]["coordinates"] = _round(f["geometry"]["coordinates"])
            f["properties"]["length_m"] = round(f["properties"]["length_m"], 1)
            f["properties"]["comp_km"] = round(f["properties"]["comp_km"], 2)
        d = self.dest.to_crs(config.WGS84).copy()
        lab = m.destination_table(labels)
        d = d.merge(lab[["dest_id", "residents_share", "destinations_reachable", "component"]], on="dest_id")
        d["category_label"] = d.category.map(destmod.CATEGORIES)
        dest = json.loads(d[["dest_id", "name", "category", "category_label", "residents_share",
                             "destinations_reachable", "component", "geometry"]].to_json(drop_id=True))
        b = gpd.read_file(config.RAW_DIR / "princeton_boundary.geojson") if (config.RAW_DIR /
                                                                            "princeton_boundary.geojson").exists() \
            else gpd.read_file(config.PROCESSED_DIR / "princeton_boundary.geojson")
        boundary = json.loads(b[["geometry"]].to_json(drop_id=True))
        plan = self.plan_matched()
        return {"network": net, "destinations": dest, "boundary": boundary,
                "plan_corridors": plan[plan.in_plan].corridor_id.tolist(),
                "categories": destmod.CATEGORIES}


def _round(c):
    if isinstance(c, (list, tuple)) and c and isinstance(c[0], (int, float)):
        return [round(c[0], 6), round(c[1], 6)]
    return [_round(x) for x in c]


_ENGINE = None


def engine() -> ScenarioEngine:
    global _ENGINE
    if _ENGINE is None:
        _ENGINE = ScenarioEngine()
    return _ENGINE
