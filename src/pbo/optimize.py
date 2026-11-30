"""Budget-constrained selection of candidate corridors.

Problem structure
-----------------
Upgrading a corridor makes all its edges low-stress, which merges every baseline
low-stress component it touches. So the optimisation lives on a small *hypergraph*:
nodes are baseline components (with origin/destination weights) and each candidate
corridor is a hyperedge with a cost. The objective (src/pbo/accessibility.py) only
depends on which components end up merged together.

Strategies (all share the same candidates, costs and metric):

* ``milp``          exact mixed-integer program (multi-commodity flow), solved by HiGHS
                    with a time limit; reports the optimality gap.
* ``path_greedy``   our heuristic: repeatedly add the cheapest *path* of corridors that
                    joins two weighted components, choosing the best gain per cost.
                    Captures complementary corridors that are useless alone.
* ``myopic_greedy`` single-corridor greedy by marginal gain per cost (ablation; shows
                    why complementarity matters).
* ``shortest_gap``  shortest "gap" corridors first (a simple planning rule).
* ``random``        random gap corridors (distribution over trials).
* ``ordered``       a given priority list, e.g. the 2017 Bicycle Mobility Plan.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

from .accessibility import AccessModel, Objective

BUDGET_UNITS = {"km": "length_km", "usd_low": "cost_low", "usd_medium": "cost_medium", "usd_high": "cost_high"}


@dataclass
class Result:
    strategy: str
    selected: list
    budget: float
    budget_unit: str
    spent: float
    length_km: float
    baseline: float
    value: float
    runtime_s: float
    trace: list = field(default_factory=list)
    info: dict = field(default_factory=dict)

    @property
    def gain(self):
        return self.value - self.baseline

    def to_dict(self):
        return {"strategy": self.strategy, "selected": list(self.selected), "budget": self.budget,
                "budget_unit": self.budget_unit, "spent": self.spent, "length_km": self.length_km,
                "baseline": self.baseline, "value": self.value, "gain": self.gain,
                "runtime_s": self.runtime_s, "trace": self.trace, "info": self.info}


class UnionFind:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, a):
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


class Problem:
    """Hypergraph form of the corridor-selection problem for one objective."""

    def __init__(self, model: AccessModel, corridors: pd.DataFrame, corridor_edges: pd.DataFrame,
                 obj: Objective, budget_unit: str = "km", threshold: int | None = None,
                 min_gap_component_m: float = 300.0):
        self.model, self.obj = model, obj
        self.budget_unit = budget_unit
        t = model.threshold if threshold is None else threshold
        corridors = corridors[corridors.post_lts <= t].reset_index(drop=True).copy()
        corridors["length_km"] = corridors.length_m / 1000
        self.corridors = corridors
        self.cost = corridors[BUDGET_UNITS[budget_unit]].values.astype(float)
        self.cid = corridors.corridor_id.values
        self.cid_pos = {c: i for i, c in enumerate(self.cid)}
        mask = model.low_stress_mask(threshold=t)
        labels = model.components(mask)
        self.labels = labels
        wo, wd, total, self_term = model.node_weights(obj)
        k = labels.max() + 1
        self.Wo = np.bincount(labels, weights=wo, minlength=k)
        self.Wd = np.bincount(labels, weights=wd, minlength=k)
        self.total, self.self_term = total, self_term
        self.ncomp = k
        comp_len = np.bincount(labels[model.eu[mask]], weights=model.elen[mask], minlength=k)
        self.comp_len = comp_len
        # incidence: corridor -> set of components
        ce = corridor_edges[corridor_edges.corridor_id.isin(self.cid_pos)]
        pos = ce.eid.map(model.eid_pos)
        u, v = model.eu[pos.values], model.ev[pos.values]
        inc = pd.DataFrame({"k": ce.corridor_id.map(self.cid_pos).values, "a": labels[u], "b": labels[v]})
        self.inc = [sorted(set(g.a) | set(g.b)) for _, g in inc.groupby("k")]
        # corridors without edges (should not happen) -> empty incidence
        if len(self.inc) != len(self.cid):
            full = [[] for _ in self.cid]
            for kk, g in inc.groupby("k"):
                full[kk] = sorted(set(g.a) | set(g.b))
            self.inc = full
        # "gap" corridors: join >= 2 distinct components that each have meaningful low-stress
        # length or contain destinations/residents
        meaningful = (comp_len >= min_gap_component_m) | (self.Wd > 0) | (self.Wo > 0)
        self.is_gap = np.array([sum(meaningful[c] for c in s) >= 2 for s in self.inc])
        self.baseline = self.value([])

    # ---------------------------------------------------------------- objective
    def _g(self, wo, wd):
        return wd * wd if self.obj.kind == "dd" else wo * wd

    def value(self, selected_idx) -> float:
        if self.total <= 0:
            return float("nan")
        uf = UnionFind(self.ncomp)
        for k in selected_idx:
            s = self.inc[k]
            for c in s[1:]:
                uf.union(s[0], c)
        roots = np.array([uf.find(c) for c in range(self.ncomp)])
        Wo = np.bincount(roots, weights=self.Wo, minlength=self.ncomp)
        Wd = np.bincount(roots, weights=self.Wd, minlength=self.ncomp)
        s = self._g(Wo, Wd).sum()
        if self.obj.kind == "dd":
            return float((s - self.self_term) / 2 / self.total)
        return float(s / self.total)

    def selected_eids(self, selected_cids, corridor_edges):
        return corridor_edges[corridor_edges.corridor_id.isin(selected_cids)].eid.tolist()

    def _result(self, name, sel_idx, budget, t0, trace=None, info=None):
        sel_idx = list(dict.fromkeys(sel_idx))
        return Result(name, [self.cid[i] for i in sel_idx], budget, self.budget_unit,
                      float(self.cost[sel_idx].sum()) if sel_idx else 0.0,
                      float(self.corridors.length_km.values[sel_idx].sum()) if sel_idx else 0.0,
                      self.baseline, self.value(sel_idx), time.time() - t0, trace or [], info or {})

    # ---------------------------------------------------------------- strategies
    def ordered(self, order_idx, budget, name="ordered"):
        """Take candidates in the given order, skipping any that no longer fit."""
        t0 = time.time()
        sel, spent, trace = [], 0.0, []
        for k in order_idx:
            if spent + self.cost[k] <= budget + 1e-9:
                prev = self.value(sel)
                sel.append(k)
                spent += self.cost[k]
                trace.append({"corridor_id": self.cid[k], "cost": float(self.cost[k]),
                              "marginal_gain": self.value(sel) - prev})
        return self._result(name, sel, budget, t0, trace)

    def shortest_gap(self, budget):
        idx = np.where(self.is_gap)[0]
        order = idx[np.argsort(self.cost[idx], kind="stable")]
        return self.ordered(order, budget, "shortest_gap")

    def random(self, budget, trials=100, seed=0):
        rng = np.random.default_rng(seed)
        idx = np.where(self.is_gap)[0]
        res = [self.ordered(rng.permutation(idx), budget, "random") for _ in range(trials)]
        vals = np.array([r.value for r in res])
        best = res[int(np.argsort(vals)[len(vals) // 2])]  # median-valued trial as representative
        best.info = {"trials": trials, "values": vals.tolist(), "mean": float(vals.mean()),
                     "p5": float(np.percentile(vals, 5)), "p95": float(np.percentile(vals, 95))}
        return best

    def myopic_greedy(self, budget):
        t0 = time.time()
        sel, spent, trace = [], 0.0, []
        cur = self.baseline
        remaining = set(range(len(self.cid)))
        while True:
            best, best_ratio, best_val = None, 0.0, cur
            for k in remaining:
                if spent + self.cost[k] > budget + 1e-9 or self.cost[k] <= 0:
                    continue
                v = self.value(sel + [k])
                r = (v - cur) / self.cost[k]
                if r > best_ratio + 1e-15:
                    best, best_ratio, best_val = k, r, v
            if best is None:
                break
            sel.append(best)
            remaining.discard(best)
            spent += self.cost[best]
            trace.append({"corridor_id": self.cid[best], "cost": float(self.cost[best]),
                          "marginal_gain": best_val - cur})
            cur = best_val
        return self._result("myopic_greedy", sel, budget, t0, trace)

    def path_greedy(self, budget, max_sources: int | None = None):
        """Path-based greedy with a knapsack safeguard.

        Run (a) the ratio greedy from scratch and (b) the same greedy seeded with the
        single affordable path of largest *absolute* gain, and return the better. (a)
        alone can spend a tight budget on a cheap, high-ratio path and then be unable to
        afford a more valuable one (classic budgeted-coverage failure)."""
        t0 = time.time()
        a, best_abs = self._path_greedy_run(budget, [], max_sources)
        out = a
        if best_abs is not None and set(best_abs[1]) - set(self.cid_pos[c] for c in a.selected):
            b, _ = self._path_greedy_run(budget, best_abs[1], max_sources)
            if b.value > a.value + 1e-12:
                out = b
                out.info["seeded_with_best_single_path"] = True
        out.runtime_s = time.time() - t0
        return out

    def _path_greedy_run(self, budget, seed_path, max_sources):
        t0 = time.time()
        sel, spent, trace = list(seed_path), float(self.cost[list(seed_path)].sum()) if seed_path else 0.0, []
        if seed_path:
            trace.append({"corridor_ids": [self.cid[k] for k in seed_path], "cost": spent,
                          "marginal_gain": self.value(sel) - self.baseline, "seed": True})
        best_abs = None
        K = len(self.cid)
        while True:
            uf = UnionFind(self.ncomp)
            for k in sel:
                s = self.inc[k]
                for c in s[1:]:
                    uf.union(s[0], c)
            groups = np.array([uf.find(c) for c in range(self.ncomp)])
            g_ids, g_of = np.unique(groups, return_inverse=True)
            G = len(g_ids)
            Wo = np.bincount(g_of, weights=self.Wo, minlength=G)
            Wd = np.bincount(g_of, weights=self.Wd, minlength=G)
            weighted = Wd > 0 if self.obj.kind == "dd" else (Wd > 0) | (Wo > 0)
            remaining_budget = budget - spent
            unsel = [k for k in range(K) if k not in set(sel) and self.cost[k] <= remaining_budget + 1e-9]
            if not unsel:
                break
            # bipartite graph: groups [0,G) and corridor nodes [G, G+len(unsel))
            rows, cols, w = [], [], []
            for j, k in enumerate(unsel):
                gs = set(g_of[c] for c in self.inc[k])
                if len(gs) < 2:
                    continue
                for g in gs:
                    rows += [g, G + j]
                    cols += [G + j, g]
                    half = max(self.cost[k], 1e-9) / 2
                    w += [half, half]
            if not rows:
                break
            N = G + len(unsel)
            A = coo_matrix((w, (rows, cols)), shape=(N, N)).tocsr()
            srcs = np.where(weighted)[0]
            if max_sources and len(srcs) > max_sources:
                srcs = srcs[np.argsort(-(Wo + Wd)[srcs])[:max_sources]]
            dist, pred = dijkstra(A, directed=True, indices=srcs, return_predecessors=True,
                                  limit=remaining_budget + 1e-6)
            best = None
            cur_val = self.value(sel)
            for si, s in enumerate(srcs):
                targets = np.where(np.isfinite(dist[si, :G]) & weighted)[0]
                for t in targets:
                    if t == s:
                        continue
                    path_k, node = [], t
                    while node != s and node >= 0:
                        if node >= G:
                            path_k.append(unsel[node - G])
                        node = pred[si, node]
                    if not path_k:
                        continue
                    cost = self.cost[path_k].sum()
                    if cost > remaining_budget + 1e-9:
                        continue
                    # analytic gain: merge all groups touched by the path's corridors
                    touched = set()
                    for k in path_k:
                        touched |= set(g_of[c] for c in self.inc[k])
                    touched = list(touched)
                    gain = self._g(Wo[touched].sum(), Wd[touched].sum()) - self._g(Wo[touched], Wd[touched]).sum()
                    if gain <= 0:
                        continue
                    ratio = gain / max(cost, 1e-9)
                    if best is None or ratio > best[0]:
                        best = (ratio, path_k, cost)
                    if not trace and not seed_path and (best_abs is None or gain > best_abs[0]):
                        best_abs = (gain, list(path_k), cost)
            if best is None:
                break
            _, path_k, cost = best
            prev = cur_val
            sel += path_k
            spent += cost
            trace.append({"corridor_ids": [self.cid[k] for k in path_k], "cost": float(cost),
                          "marginal_gain": self.value(sel) - prev})
        return self._result("path_greedy", sel, budget, t0, trace), best_abs

    # ---------------------------------------------------------------- exact
    def reduced_instance(self):
        """Prune components/corridors that cannot affect terminal connectivity.

        Repeatedly: drop corridors touching < 2 live components; drop non-terminal
        components touched by <= 1 live corridor. Exact (does not change the optimum)."""
        weighted = (self.Wd > 0) if self.obj.kind == "dd" else ((self.Wd > 0) | (self.Wo > 0))
        live_k = set(range(len(self.cid)))
        comp_deg = {}
        live_c = set(c for k in live_k for c in self.inc[k])
        changed = True
        while changed:
            changed = False
            for k in list(live_k):
                if len([c for c in self.inc[k] if c in live_c]) < 2:
                    live_k.discard(k)
                    changed = True
            comp_deg = {c: 0 for c in live_c}
            for k in live_k:
                for c in self.inc[k]:
                    if c in live_c:
                        comp_deg[c] += 1
            for c in list(live_c):
                if not weighted[c] and comp_deg[c] <= 1:
                    live_c.discard(c)
                    changed = True
        return sorted(live_k), sorted(live_c), weighted

    def milp(self, budget, time_limit=120.0, mip_rel_gap=1e-4, warm_start=None, verbose=False):
        """Exact model: maximise sum_{a<b} v_ab y_ab subject to y_ab only if a and b are
        connected through selected corridors (single-commodity flow per source terminal)."""
        from scipy.optimize import Bounds, LinearConstraint, milp
        from scipy.sparse import csr_matrix

        t0 = time.time()
        live_k, live_c, weighted = self.reduced_instance()
        live_k = [k for k in live_k if self.cost[k] <= budget + 1e-9]
        if not live_k:
            return self._result("milp", [], budget, t0, info={"status": "no affordable useful candidates"})
        terms = [c for c in live_c if weighted[c]]
        T = len(terms)
        cidx = {c: i for i, c in enumerate(live_c)}
        K = len(live_k)
        kidx = {k: i for i, k in enumerate(live_k)}
        # incidences (corridor j, component i)
        incid = [(kidx[k], cidx[c]) for k in live_k for c in self.inc[k] if c in cidx]
        I = len(incid)
        # node numbering for flow: components [0,C), corridors [C, C+K)
        C = len(live_c)
        # pairs among terminals
        Wo, Wd = self.Wo, self.Wd
        pairs, vals = [], []
        for i in range(T):
            for j in range(i + 1, T):
                a, b = terms[i], terms[j]
                v = (Wd[a] * Wd[b] * 2) if self.obj.kind == "dd" else (Wo[a] * Wd[b] + Wo[b] * Wd[a])
                if v > 0:
                    pairs.append((i, j))
                    vals.append(v)
        P = len(pairs)
        if P == 0:
            return self._result("milp", [], budget, t0, info={"status": "no terminal pairs"})
        # sources: terminals that start at least one pair
        src_pairs = {}
        for p, (i, j) in enumerate(pairs):
            src_pairs.setdefault(i, []).append(p)
        sources = sorted(src_pairs)
        S = len(sources)
        # variable layout
        nx_, ny = K, P
        nf = S * 2 * I
        n = nx_ + ny + nf
        fbase = nx_ + ny

        def fvar(si, inc_i, direction):  # direction 0: comp->corr, 1: corr->comp
            return fbase + (si * I + inc_i) * 2 + direction

        c_obj = np.zeros(n)
        c_obj[nx_:nx_ + ny] = -np.array(vals) / (2 * self.total if self.obj.kind == "dd" else self.total)
        rows, cols, data, lo, hi = [], [], [], [], []
        r = 0
        # budget
        for k in live_k:
            rows.append(r); cols.append(kidx[k]); data.append(self.cost[k])
        lo.append(-np.inf); hi.append(budget); r += 1
        # conservation per source per node
        for si, s_term in enumerate(sources):
            a_node = cidx[terms[s_term]]
            for inc_i, (j, i) in enumerate(incid):
                # comp i -> corr j : out of i, into j
                rows += [r + i, r + C + j]; cols += [fvar(si, inc_i, 0)] * 2; data += [1.0, -1.0]
                # corr j -> comp i : out of j, into i
                rows += [r + C + j, r + i]; cols += [fvar(si, inc_i, 1)] * 2; data += [1.0, -1.0]
            for p in src_pairs[s_term]:
                i_t, j_t = pairs[p]
                rows += [r + a_node, r + cidx[terms[j_t]]]
                cols += [nx_ + p, nx_ + p]
                data += [-1.0, 1.0]
            lo += [0.0] * (C + K); hi += [0.0] * (C + K)
            r += C + K
            # capacity: flow into corridor j <= M x_j
            M = len(src_pairs[s_term])
            for inc_i, (j, i) in enumerate(incid):
                rows += [r, r]; cols += [fvar(si, inc_i, 0), j]; data += [1.0, -float(M)]
                lo.append(-np.inf); hi.append(0.0); r += 1
        # strengthening: y_ab <= sum of x over corridors touching a (and b)
        touching = {}
        for j, i in incid:
            touching.setdefault(i, set()).add(j)
        for p, (i_t, j_t) in enumerate(pairs):
            for t_ in (i_t, j_t):
                rows.append(r); cols.append(nx_ + p); data.append(1.0)
                for j in touching.get(cidx[terms[t_]], ()):
                    rows.append(r); cols.append(j); data.append(-1.0)
                lo.append(-np.inf); hi.append(0.0); r += 1
        A = csr_matrix((data, (rows, cols)), shape=(r, n))
        integrality = np.zeros(n)
        integrality[:nx_] = 1
        ub = np.full(n, np.inf)
        ub[:nx_ + ny] = 1.0
        opts = {"time_limit": time_limit, "mip_rel_gap": mip_rel_gap, "disp": verbose}
        res = milp(c_obj, constraints=LinearConstraint(A, lo, hi), integrality=integrality,
                   bounds=Bounds(np.zeros(n), ub), options=opts)
        info = {"status": res.message, "n_vars": int(n), "n_cons": int(r), "n_candidates": K,
                "n_terminals": T, "n_pairs": P, "mip_gap": getattr(res, "mip_gap", None),
                "dual_bound": None}
        if res.x is None:
            info["status"] = f"no solution: {res.message}"
            sel = warm_start or []
            return self._result("milp", sel, budget, t0, info=info)
        sel = [live_k[j] for j in range(K) if res.x[j] > 0.5]
        out = self._result("milp", sel, budget, t0, info=info)
        if getattr(res, "mip_dual_bound", None) is not None:
            const = self.baseline
            info["upper_bound"] = float(const - res.mip_dual_bound) if np.isfinite(res.mip_dual_bound) else None
        # keep the better of MILP incumbent and warm start (time-limited runs)
        if warm_start is not None:
            ws_val = self.value(warm_start)
            if ws_val > out.value + 1e-12:
                out = self._result("milp", warm_start, budget, t0, info={**info, "note": "warm start better"})
        return out

    def brute_force(self, budget, max_k=20):
        """Exhaustive search (tests only)."""
        import itertools

        t0 = time.time()
        K = len(self.cid)
        assert K <= max_k
        best, best_sel = self.baseline, []
        for rsz in range(1, K + 1):
            for comb in itertools.combinations(range(K), rsz):
                if self.cost[list(comb)].sum() <= budget + 1e-9:
                    v = self.value(list(comb))
                    if v > best + 1e-12:
                        best, best_sel = v, list(comb)
        return self._result("brute_force", best_sel, budget, t0)

    def run(self, strategy, budget, **kw) -> Result:
        if strategy == "milp":
            return self.milp(budget, **kw)
        if strategy == "path_greedy":
            return self.path_greedy(budget, **kw)
        if strategy == "myopic_greedy":
            return self.myopic_greedy(budget)
        if strategy == "shortest_gap":
            return self.shortest_gap(budget)
        if strategy == "random":
            return self.random(budget, **kw)
        raise ValueError(strategy)
