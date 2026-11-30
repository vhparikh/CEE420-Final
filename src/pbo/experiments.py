"""Research experiments: baselines, strategy comparison, optimality, sensitivity, fairness.

All numbers in the report/poster come from ``results/experiments.json`` and the CSV
tables written here. Run with ``python scripts/run_experiments.py``.
"""
from __future__ import annotations

import itertools
import json
import time

import numpy as np
import pandas as pd

from . import accessibility as acc
from . import candidates as candmod
from . import config, destinations as destmod, master_plan, synthetic
from .optimize import BUDGET_UNITS, Problem
from .scenario import ScenarioEngine

TABLES = config.RESULTS_DIR / "tables"
TABLES.mkdir(parents=True, exist_ok=True)

BUDGETS = {"km": [0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0],
           "usd_medium": [50_000, 100_000, 200_000, 300_000, 500_000, 750_000, 1_000_000, 1_500_000, 2_000_000]}
HEADLINE = {"km": 2.0, "usd_medium": 500_000}
STRATS = ["path_greedy", "milp", "master_plan", "shortest_gap", "random", "myopic_greedy"]


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


# ---------------------------------------------------------------------------- helpers
def select(E: ScenarioEngine, pr: Problem, strategy: str, budget: float, unit: str, milp_time=60):
    p = {"budget_unit": unit, "time_limit": milp_time}
    return E._select(pr, strategy, budget, p)


def eval_selection(E, model, cedges, selected, threshold=2):
    """Cross-evaluate a selection on every metric (incl. detour-constrained)."""
    eids = cedges[cedges.corridor_id.isin(selected)].eid.tolist()
    labels = model.components(model.low_stress_mask(eids, threshold))
    out = {f"conn_{k}": model.metric_from_labels(labels, o) for k, o in acc.PRESET_OBJECTIVES.items()}
    out["detour_all_destinations"] = model.detour_connectivity(eids, acc.PRESET_OBJECTIVES["all_destinations"],
                                                               threshold=threshold)
    out["detour_residential_access"] = model.detour_connectivity(eids, acc.PRESET_OBJECTIVES["residential_access"],
                                                                 threshold=threshold)
    mask = model.low_stress_mask(eids, threshold)
    comp_len = pd.Series(model.elen[mask]).groupby(labels[model.eu[mask]]).sum()
    out["n_low_stress_components"] = int(len(comp_len))
    out["category_coverage"] = model.category_coverage(labels)
    return out


# ---------------------------------------------------------------------------- E1 baseline
def baseline(E: ScenarioEngine) -> dict:
    log("E1 baseline")
    out = {}
    for r in (0.0, 100.0, 150.0, 250.0):
        m = E.model(2, r)
        s = m.summary()
        s["detour_all_destinations"] = m.detour_connectivity()
        s["detour_residential_access"] = m.detour_connectivity(obj=acc.PRESET_OBJECTIVES["residential_access"])
        out[f"radius_{int(r)}"] = s
    for t in (1, 3):
        out[f"threshold_{t}"] = E.model(t, 150.0).summary(threshold=t)
    m = E.model()
    labels = m.components(m.low_stress_mask())
    dt = m.destination_table(labels)
    dt.to_csv(TABLES / "baseline_destination_access.csv", index=False)
    mask = m.low_stress_mask()
    comp = pd.DataFrame({"comp": labels[m.eu[mask]], "len": m.elen[mask]}).groupby("comp").len.sum()
    dcount = pd.Series(labels[m.dest_idx]).value_counts()
    pcount = pd.Series(m.pop).groupby(labels[m.orig_idx]).sum()
    ctab = pd.DataFrame({"low_stress_km": comp / 1000}).join(dcount.rename("destinations")).join(
        pcount.rename("residents")).fillna(0).sort_values("low_stress_km", ascending=False)
    ctab.head(60).to_csv(TABLES / "baseline_components_top60.csv")
    out["component_size_distribution_km"] = {
        "<0.1": int((comp < 100).sum()), "0.1-1": int(((comp >= 100) & (comp < 1000)).sum()),
        "1-10": int(((comp >= 1000) & (comp < 10000)).sum()), ">=10": int((comp >= 10000).sum())}
    out["n_underserved_residents"] = float(m.pop[m.underserved_mask()].sum())
    out["n_residents_modelled"] = float(m.pop.sum())
    e = E.edges
    pr = e[e.in_princeton]
    out["princeton_km_by_lts"] = {int(k): float(v / 1000) for k, v in pr.groupby("lts").length_m.sum().items()}
    out["princeton_km_by_lts_source"] = {k: float(v / 1000) for k, v in pr.groupby("lts_source").length_m.sum().items()}
    out["destinations_by_category"] = E.dest.category.value_counts().to_dict()
    return out


# ---------------------------------------------------------------------------- E2 strategies
def strategies(E: ScenarioEngine, objectives=("all_destinations", "residential_access", "schools",
                                               "essential_services"), milp_time=60) -> list:
    rows = []
    c, ce = E.candidates()
    model = E.model()
    for unit, budgets in BUDGETS.items():
        for obj in objectives:
            pr = E.problem(obj, unit)
            for b in budgets:
                for s in STRATS:
                    if s == "milp" and obj not in ("all_destinations", "residential_access"):
                        continue
                    t0 = time.time()
                    r = select(E, pr, s, b, unit, milp_time)
                    row = {"budget_unit": unit, "budget": b, "objective": obj, "strategy": s,
                           "baseline": r.baseline, "value": r.value, "gain_pp": 100 * r.gain, "spent": r.spent,
                           "km": r.length_km, "n_selected": len(r.selected), "runtime_s": time.time() - t0,
                           "selected": r.selected}
                    if s == "random":
                        row.update({"random_mean": r.info["mean"], "random_p5": r.info["p5"],
                                    "random_p95": r.info["p95"]})
                    if s == "milp":
                        row.update({"milp_status": str(r.info.get("status")), "milp_gap": r.info.get("mip_gap"),
                                    "milp_upper_bound": r.info.get("upper_bound")})
                    if obj == "all_destinations" and s != "random":
                        ev = eval_selection(E, model, ce, r.selected)
                        row.update({k: v for k, v in ev.items() if k != "category_coverage"})
                        row["category_coverage"] = ev["category_coverage"]
                    rows.append(row)
                log(f"E2 {unit} {obj} budget={b}: " + ", ".join(
                    f"{x['strategy']}={x['value']:.3f}" for x in rows[-len(STRATS):] if x["budget"] == b))
    df = pd.DataFrame(rows)
    df.drop(columns=["selected", "category_coverage"], errors="ignore").to_csv(TABLES / "strategy_comparison.csv",
                                                                              index=False)
    return rows


# ---------------------------------------------------------------------------- E3 optimality
def optimality_synthetic(n_seeds=400, time_budget_s=900) -> dict:
    log("E3 synthetic optimality study")
    res, t = [], time.time()
    for seed in range(n_seeds):
        for (n, p) in [(5, 0.6), (6, 0.55)]:
            e, d, o = synthetic.random_instance(seed, n=n, p_high=p, n_dest=8, n_orig=6)
            m = acc.AccessModel(e, d, o, access_radius_m=0)
            c, ce = candmod.build_corridors(e, set(m.node_ids[m.dest_idx]))
            for key in ("all_destinations", "residential_access"):
                pr = Problem(m, c, ce, acc.PRESET_OBJECTIVES[key], "km")
                lk, _, _ = pr.reduced_instance()
                if not 4 <= len(lk) <= 15:
                    continue
                for f in (0.1, 0.2, 0.35):
                    B = f * pr.cost[lk].sum()
                    best = pr.baseline
                    for rsz in range(1, len(lk) + 1):
                        for comb in itertools.combinations(lk, rsz):
                            if pr.cost[list(comb)].sum() <= B + 1e-9:
                                best = max(best, pr.value(list(comb)))
                    row = {"seed": seed, "grid": n, "objective": key, "budget_frac": f, "n_candidates": len(lk),
                           "optimum_gain": best - pr.baseline}
                    for s in ("path_greedy", "milp", "myopic_greedy", "shortest_gap"):
                        r = pr.milp(B, time_limit=30) if s == "milp" else pr.run(s, B)
                        row[s] = r.gain
                    res.append(row)
        if time.time() - t > time_budget_s:
            break
    df = pd.DataFrame(res)
    df = df[df.optimum_gain > 1e-9]
    df.to_csv(TABLES / "optimality_synthetic.csv", index=False)
    summ = {"n_instances": int(len(df)), "n_seeds_used": int(df.seed.nunique())}
    for s in ("path_greedy", "milp", "myopic_greedy", "shortest_gap"):
        ratio = df[s] / df.optimum_gain
        summ[s] = {"pct_optimal": float(100 * (np.abs(df[s] - df.optimum_gain) < 1e-9).mean()),
                   "mean_ratio": float(ratio.mean()), "p5_ratio": float(ratio.quantile(0.05)),
                   "min_ratio": float(ratio.min())}
    log(f"E3 done: {summ}")
    return summ


# ---------------------------------------------------------------------------- E4 sensitivity
def _variant_engine(E: ScenarioEngine, edges=None, dest=None):
    V = ScenarioEngine.__new__(ScenarioEngine)
    V.edges = E.edges if edges is None else edges
    V.nodes = E.nodes
    V.dest = E.dest if dest is None else dest
    V.origins = E.origins
    V._cands, V._models, V._problems, V._plan = {}, {}, {}, None
    V.current, V.version, V.history = None, 0, []
    import threading

    V.lock = threading.RLock()
    return V


def sensitivity(E: ScenarioEngine) -> dict:
    log("E4 sensitivity")
    e = E.edges
    pess = e.copy()
    inferred_road = (pess.lts_source == "osm_inferred") & (~pess.is_path)
    pess.loc[inferred_road, "lts"] = np.minimum(pess.loc[inferred_road, "lts"] + 1, 4)
    no_service = e[~((e.hw == "service") & (e.lts_source == "osm_inferred"))].copy()
    no_parks = E.dest[E.dest.category != "park"].copy()
    variants = {
        "base": dict(),
        "access_radius_0": dict(radius=0.0),
        "access_radius_100": dict(radius=100.0),
        "access_radius_250": dict(radius=250.0),
        "lts_threshold_1": dict(threshold=1),
        "lts_threshold_3": dict(threshold=3),
        "inferred_lts_plus1": dict(edges=pess),
        "no_inferred_service_roads": dict(edges=no_service),
        "no_parks": dict(dest=no_parks),
        "cost_low": dict(unit="usd_low"),
        "cost_high": dict(unit="usd_high"),
        "protected_curb": dict(protected="curb"),
    }
    out, sel_streets = {}, {}
    for name, v in variants.items():
        V = _variant_engine(E, v.get("edges"), v.get("dest"))
        thr, rad = v.get("threshold", 2), v.get("radius", 150.0)
        for unit in ("km", "usd_medium"):
            u = v.get("unit", unit) if unit == "usd_medium" else unit
            if v.get("unit") and unit == "km":
                continue
            budget = HEADLINE["km"] if unit == "km" else 500_000
            if v.get("protected") == "curb":
                if unit == "km":
                    continue
                m = V.model(thr, rad)
                c, ce = candmod.build_corridors(V.edges, set(m.node_ids[m.dest_idx]), thr, protected_variant="curb",
                                                nodes=V.nodes)
                V._cands[(thr, float(rad))] = (c, ce)
            pr = V.problem("all_destinations", u, thr, rad)
            r = pr.path_greedy(budget)
            c, ce = V.candidates(thr, rad)
            eids = ce[ce.corridor_id.isin(r.selected)].eid
            streets = sorted(set(V.edges.set_index("eid").loc[eids, "name"].dropna()))
            key = f"{name}|{unit}"
            out[key] = {"variant": name, "budget_unit": u, "budget": budget, "baseline": r.baseline, "value": r.value,
                        "gain_pp": 100 * r.gain, "km": r.length_km, "n_selected": len(r.selected),
                        "n_candidates": int(len(pr.cid)), "streets": streets, "eids": [int(x) for x in eids]}
            sel_streets[key] = set(streets)
            log(f"E4 {key}: {r.baseline:.3f} -> {r.value:.3f} ({len(r.selected)} corridors)")
    # robustness: share of variants (per unit) in which each street is selected
    rob = {}
    for unit in ("km", "usd_medium"):
        keys = [k for k in sel_streets if k.endswith("|" + unit)]
        cnt = pd.Series([s for k in keys for s in sel_streets[k]]).value_counts()
        rob[unit] = {"n_variants": len(keys), "street_frequency": (cnt / len(keys)).round(3).to_dict()}
    base_eids = {u: set(out[f"base|{u}"]["eids"]) for u in ("km", "usd_medium")}
    for k, v in out.items():
        u = "km" if k.endswith("|km") else "usd_medium"
        b = base_eids[u]
        s = set(v["eids"])
        v["jaccard_vs_base_edges"] = len(b & s) / len(b | s) if b | s else 1.0
    pd.DataFrame([{k2: v2 for k2, v2 in v.items() if k2 not in ("eids",)} | {"key": k} for k, v in out.items()]) \
        .assign(streets=lambda d: d.streets.map(lambda s: "; ".join(s))).to_csv(TABLES / "sensitivity.csv", index=False)
    return {"variants": {k: {kk: vv for kk, vv in v.items() if kk != "eids"} for k, v in out.items()},
            "robustness": rob}


# ---------------------------------------------------------------------------- E5 fairness
def fairness(E: ScenarioEngine, budget=500_000, unit="usd_medium") -> dict:
    log("E5 fairness / objective comparison")
    model = E.model()
    c, ce = E.candidates()
    objs = ["all_destinations", "essential_pairs", "schools", "essential_services", "residential_access",
            "underserved_essential"]
    blocks = E.origins.copy()
    blocks["tract"] = blocks.GEOID20.str[:11]
    o_idx = model.orig_idx
    # map origins in model order to tracts
    orig_tract = blocks.loc[blocks.node.isin(model.node_index), "tract"].values
    underserved = model.underserved_mask()
    ess = np.isin(model.dest.category.values, destmod.ESSENTIAL)
    base_labels = model.components(model.low_stress_mask())

    def ess_access(labels):
        comps = set(labels[model.dest_idx[ess]])
        return np.isin(labels[o_idx], list(comps))

    base_acc = ess_access(base_labels)
    rows, sel = [], {}
    boundary_center = E.edges[E.edges.name.fillna("").str.contains("Nassau Street")].geometry.union_all().centroid
    for ob in objs:
        pr = E.problem(ob, unit)
        r = pr.path_greedy(budget)
        sel[ob] = r.selected
        eids = ce[ce.corridor_id.isin(r.selected)].eid.tolist()
        labels = model.components(model.low_stress_mask(eids))
        acc_after = ess_access(labels)
        newly = acc_after & ~base_acc
        geo = E.edges.set_index("eid").loc[eids].geometry if eids else None
        dist_dt = float(np.average(geo.centroid.distance(boundary_center), weights=geo.length)) if eids else None
        row = {"objective": ob, "label": acc.PRESET_OBJECTIVES[ob].label, "n_selected": len(r.selected),
               "km": r.length_km, "spent": r.spent,
               "residents_newly_with_essential_access": float(model.pop[newly].sum()),
               "underserved_residents_newly_connected": float(model.pop[newly & underserved].sum()),
               "share_residents_essential_access_after": float(model.pop[acc_after].sum() / model.pop.sum()),
               "mean_distance_of_upgrades_from_nassau_st_m": dist_dt}
        for k, o in acc.PRESET_OBJECTIVES.items():
            row[f"eval_{k}"] = model.metric_from_labels(labels, o)
        tr = pd.DataFrame({"tract": orig_tract, "pop": model.pop, "new": newly})
        row["tracts_with_new_access"] = int(tr[tr.new].tract.nunique())
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(TABLES / "fairness_objectives.csv", index=False)
    # overlap between objective portfolios (Jaccard on corridor sets)
    jac = {a: {b: (len(set(sel[a]) & set(sel[b])) / max(1, len(set(sel[a]) | set(sel[b])))) for b in objs}
           for a in objs}
    pd.DataFrame(jac).to_csv(TABLES / "fairness_portfolio_overlap.csv")
    # tract-level baseline essential access
    tr = pd.DataFrame({"tract": orig_tract, "pop": model.pop, "acc": base_acc})
    tract_tab = tr.groupby("tract").apply(lambda g: pd.Series({"residents": g["pop"].sum(),
                                                               "essential_access_share": (g["pop"] * g.acc).sum() /
                                                               g["pop"].sum()}), include_groups=False)
    tract_tab.to_csv(TABLES / "tract_baseline_essential_access.csv")
    return {"rows": rows, "portfolio_jaccard": jac, "selections": sel,
            "baseline_essential_access_share": float(model.pop[base_acc].sum() / model.pop.sum())}


# ---------------------------------------------------------------------------- E6 crashes (supplementary)
def crashes(E: ScenarioEngine, selected) -> dict:
    import geopandas as gpd

    log("E6 crash overlay (supplementary)")
    path = config.RAW_DIR / "dvrpc_crashes.geojson"
    if not path.exists():
        return {"available": False}
    cr = gpd.read_file(path).to_crs(config.PROJECTED_CRS)
    boundary = gpd.read_file(config.PROCESSED_DIR / "princeton_boundary.geojson").to_crs(config.PROJECTED_CRS)
    cr = cr[cr.within(boundary.geometry.iloc[0])]
    ct = cr.crash_type.astype(str)
    bike = cr[ct.str.contains("cycl", case=False) | ct.isin(["13"])]
    ped = cr[(cr.pedestrians_injured.fillna(0) + cr.pedestrians_killed.fillna(0)) > 0]
    e = E.edges
    c, ce = E.candidates()
    cand_geo = e[e.eid.isin(ce.eid)].buffer(20).union_all()
    sel_geo = e[e.eid.isin(ce[ce.corridor_id.isin(selected)].eid)].buffer(20).union_all() if selected else None
    hs = e[(e.lts >= 3) & e.in_princeton].buffer(20).union_all()
    out = {"available": True, "years": sorted(cr.year.dropna().astype(int).unique().tolist()),
           "n_crashes_princeton": int(len(cr)), "n_bicycle_crashes": int(len(bike)),
           "crash_type_values_sample": ct.value_counts().head(12).to_dict(),
           "bike_crashes_within_20m_of_high_stress_roads": int(bike.within(hs).sum()),
           "bike_crashes_within_20m_of_candidates": int(bike.within(cand_geo).sum()),
           "bike_crashes_within_20m_of_selected": int(bike.within(sel_geo).sum()) if sel_geo is not None else 0,
           "candidate_km": float(e[e.eid.isin(ce.eid)].length_m.sum() / 1000),
           "selected_km": float(e[e.eid.isin(ce[ce.corridor_id.isin(selected)].eid)].length_m.sum() / 1000),
           "n_pedestrian_injury_crashes": int(len(ped)),
           "note": "Crash counts reflect exposure and reporting; not a risk measure."}
    return out


# ---------------------------------------------------------------------------- headline tables
def recommendation_table(E: ScenarioEngine, unit="usd_medium", budget=500_000) -> pd.DataFrame:
    r = E.run({"budget": budget, "budget_unit": unit}, set_current=False)
    proj = pd.DataFrame(r["projects"])
    plan = E.plan_matched().set_index("corridor_id")
    proj["on_2017_plan_alignment"] = proj.corridor_ids.map(lambda ids: bool(plan.loc[ids, "in_plan"].any()))
    proj["corridor_ids"] = proj.corridor_ids.map(lambda x: ",".join(x))
    proj["interventions"] = proj.interventions.map(lambda x: "; ".join(x))
    proj.to_csv(TABLES / f"recommended_projects_{unit}_{int(budget)}.csv", index=False)
    pd.DataFrame(r["recommendations"]).drop(columns=["destinations_in_joined_islands"]).to_csv(
        TABLES / f"recommended_corridors_{unit}_{int(budget)}.csv", index=False)
    return r


def digest(results: dict) -> dict:
    """Compact, model-friendly summary for the AI assistant's get_experiment_findings tool."""
    st = pd.DataFrame(results["strategies"])
    d = {}
    prim = st[st.objective == "all_destinations"]
    tab = {}
    for unit in ("km", "usd_medium"):
        t = prim[prim.budget_unit == unit].pivot_table(index="budget", columns="strategy", values="value")
        tab[unit] = (100 * t).round(1).reset_index().to_dict("records")
    d["strategies"] = {"metric": "share of destination pairs connected, percent", "table": tab,
                       "random_note": "random = median of 100 trials"}
    ms = st[st.strategy == "milp"]
    d["optimality"] = {"synthetic": results["optimality_synthetic"],
                       "princeton_milp_vs_greedy": [
                           {"objective": r.objective, "unit": r.budget_unit, "budget": r.budget,
                            "milp_pct": round(100 * r.value, 2),
                            "greedy_pct": round(100 * float(st[(st.objective == r.objective) &
                                                               (st.budget_unit == r.budget_unit) &
                                                               (st.budget == r.budget) &
                                                               (st.strategy == "path_greedy")].value.iloc[0]), 2),
                            "milp_status": r.milp_status, "milp_gap": r.milp_gap} for r in ms.itertuples()]}
    sens = results["sensitivity"]
    d["sensitivity"] = [{"variant": v["variant"], "unit": v["budget_unit"], "baseline_pct": round(100 * v["baseline"], 1),
                         "after_pct": round(100 * v["value"], 1), "edge_overlap_with_base": round(v["jaccard_vs_base_edges"], 2)}
                        for v in sens["variants"].values()]
    d["robust_corridors"] = {u: {s: f for s, f in r["street_frequency"].items() if f >= 0.6}
                             for u, r in sens["robustness"].items()}
    d["fairness"] = [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}
                     for r in results["fairness"]["rows"]]
    b = results["baseline"]["radius_150"]
    d["detour"] = {"baseline_component_metric_pct": round(100 * b["conn_all_destinations"], 1),
                   "baseline_detour_constrained_pct": round(100 * b["detour_all_destinations"], 1),
                   "by_strategy_at_headline": [
                       {"strategy": r["strategy"], "unit": r["budget_unit"], "budget": r["budget"],
                        "component_pct": round(100 * r["value"], 1),
                        "detour_pct": round(100 * r["detour_all_destinations"], 1)}
                       for r in results["strategies"] if r["objective"] == "all_destinations" and
                       r["budget"] == HEADLINE[r["budget_unit"]] and "detour_all_destinations" in r]}
    b0 = results["baseline"]["radius_0"]
    d["summary"] = {
        "baseline_destination_pairs_connected_pct": round(100 * b["conn_all_destinations"], 1),
        "baseline_without_last_block_allowance_pct": round(100 * b0["conn_all_destinations"], 1),
        "baseline_resident_access_pct": round(100 * b["conn_residential_access"], 1),
        "low_stress_islands": b["n_low_stress_components"], "islands_over_1km": b["n_components_ge_1km"],
        "headline_500k": {r["strategy"]: round(100 * r["value"], 1) for r in results["strategies"]
                          if r["objective"] == "all_destinations" and r["budget_unit"] == "usd_medium" and
                          r["budget"] == 500_000},
        "headline_2km": {r["strategy"]: round(100 * r["value"], 1) for r in results["strategies"]
                         if r["objective"] == "all_destinations" and r["budget_unit"] == "km" and r["budget"] == 2.0},
    }
    return d


def run_all(quick: bool = False) -> dict:
    t = time.time()
    E = ScenarioEngine()
    res = {"generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    res["baseline"] = baseline(E)
    res["optimality_synthetic"] = optimality_synthetic(n_seeds=60 if quick else 400,
                                                       time_budget_s=120 if quick else 900)
    res["strategies"] = strategies(E, milp_time=20 if quick else 60)
    res["sensitivity"] = sensitivity(E)
    res["fairness"] = fairness(E)
    head = recommendation_table(E)
    recommendation_table(E, "km", 2.0)
    res["headline_scenario"] = {k: head[k] for k in ("params", "objective_metric", "spent", "length_km", "cost_usd",
                                                     "n_selected", "selected", "projects", "warnings")}
    res["crashes"] = crashes(E, head["selected"])
    res["assistant_digest"] = digest(res)
    res["runtime_s"] = time.time() - t
    (config.RESULTS_DIR / "experiments.json").write_text(json.dumps(res, indent=1, default=_json_default))
    log(f"all experiments done in {res['runtime_s']:.0f}s")
    return res


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (set, tuple)):
        return list(o)
    return str(o)
