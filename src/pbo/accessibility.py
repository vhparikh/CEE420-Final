"""Low-stress connectivity and accessibility metrics.

Definitions (see docs/METHODOLOGY.md):

* The **low-stress network** is every bike-legal edge with LTS <= threshold (default 2),
  plus any hypothetically upgraded edges. The graph is undirected.
* Each destination / origin is snapped to one network node. Two places are
  **low-stress connected** if their nodes lie in the same connected component of the
  low-stress network (isolated nodes are their own component).
* **Destination-pair connectivity (DD)**, the primary metric from our proposal:
      C = sum_{i<j} w_i w_j [comp(i)=comp(j)] / sum_{i<j} w_i w_j
  With unit weights this is  sum_c n_c(n_c-1)/2  /  N(N-1)/2.
* **Origin-destination accessibility (OD)**, the population-weighted secondary metric:
      A = sum_{o,d} pop_o w_d [comp(o)=comp(d)] / sum_{o,d} pop_o w_d
* **Detour-constrained** variants additionally require the low-stress route to be no
  longer than max(detour_factor * shortest bike-legal route, shortest + slack_m).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra

from . import destinations as destmod


@dataclass
class Objective:
    """What the optimizer and metrics count.

    kind: "dd" (destination pairs) or "od" (residents -> destinations)
    dest_weights: weight per destination category (missing categories -> 0)
    """
    kind: str = "dd"
    dest_weights: dict = field(default_factory=lambda: {c: 1.0 for c in destmod.CATEGORIES})
    label: str = "All destination pairs"
    # OD only: residents whose *baseline* low-stress island contains no essential
    # destination get this weight multiplier (equity-oriented objective).
    underserved_factor: float = 1.0

    def to_dict(self):
        return {"kind": self.kind, "dest_weights": self.dest_weights, "label": self.label,
                "underserved_factor": self.underserved_factor}


PRESET_OBJECTIVES = {
    "all_destinations": Objective("dd", {c: 1.0 for c in destmod.CATEGORIES}, "All destination pairs (equal weight)"),
    "schools": Objective("od", {"school": 1.0}, "Residents -> schools"),
    "essential_services": Objective("od", {c: 1.0 for c in destmod.ESSENTIAL}, "Residents -> essential services"),
    "residential_access": Objective("od", {c: 1.0 for c in destmod.CATEGORIES}, "Residents -> all destinations"),
    "underserved_essential": Objective("od", {c: 1.0 for c in destmod.ESSENTIAL},
                                       "Residents -> essential services, currently underserved residents weighted 3x",
                                       underserved_factor=3.0),
    "essential_pairs": Objective("dd", {**{c: 0.5 for c in destmod.CATEGORIES}, **{c: 2.0 for c in destmod.ESSENTIAL}},
                                 "Destination pairs, essential services weighted 4x"),
}


class AccessModel:
    """Holds the network as integer arrays for fast repeated component computations."""

    def __init__(self, edges: pd.DataFrame, dest: pd.DataFrame, origins: pd.DataFrame, lts_threshold: int = 2,
                 nodes: pd.DataFrame | None = None, access_radius_m: float = 150.0):
        self.edges = edges.reset_index(drop=True)
        node_ids = pd.unique(np.r_[self.edges.u.values, self.edges.v.values])
        self.node_ids = node_ids
        self.node_index = {n: i for i, n in enumerate(node_ids)}
        self.n = len(node_ids)
        self.eu = self.edges.u.map(self.node_index).values
        self.ev = self.edges.v.map(self.node_index).values
        self.elen = self.edges.length_m.values.astype(float)
        self.lts = self.edges.lts.values.astype(int)
        self.eid = self.edges.eid.values
        self.eid_pos = {e: i for i, e in enumerate(self.eid)}
        self.threshold = lts_threshold
        self.dest = dest.reset_index(drop=True).copy()
        self.dest = self.dest[self.dest.node.isin(self.node_index)].reset_index(drop=True)
        self.dest_idx = self.dest.node.map(self.node_index).values
        self.origins = origins.reset_index(drop=True).copy()
        self.origins = self.origins[self.origins.node.isin(self.node_index)].reset_index(drop=True)
        self.orig_idx = self.origins.node.map(self.node_index).values
        self.pop = self.origins.population.values.astype(float)
        self.access_radius_m = access_radius_m
        if nodes is not None and access_radius_m > 0:
            self._apply_access_radius(nodes, access_radius_m)

    def _apply_access_radius(self, nodes: pd.DataFrame, radius: float, min_component_m: float = 300.0):
        """Last-block allowance.

        A place whose snapped node touches no low-stress edge is re-attached to a node
        within ``radius`` metres (straight line) that does. Preference goes to the
        nearest node whose *baseline* low-stress component has at least
        ``min_component_m`` of street, so places are not trapped on 10 m driveway
        stubs or parking-lot loops; otherwise the nearest low-stress node is used.
        The attachment is fixed from the baseline network for all scenarios.
        """
        from scipy.spatial import cKDTree

        geo = nodes.set_index("node").loc[self.node_ids].geometry
        pts = np.c_[geo.x.values, geo.y.values]
        mask = self.lts <= self.threshold
        labels = self.components(mask)
        comp_len = np.bincount(labels[self.eu[mask]], weights=self.elen[mask], minlength=labels.max() + 1)
        touches = np.zeros(self.n, bool)
        touches[self.eu[mask]] = True
        touches[self.ev[mask]] = True
        good = touches & (comp_len[labels] >= min_component_m)
        trees = {}
        for key, sel in [("good", good), ("any", touches)]:
            idx = np.where(sel)[0]
            trees[key] = (cKDTree(pts[idx]), idx)

        def move(arr):
            out = arr.copy()
            for k, i in enumerate(arr):
                if good[i]:
                    continue
                for key in ("good", "any"):
                    if key == "any" and touches[i]:
                        break
                    tree, idx = trees[key]
                    d, j = tree.query(pts[i])
                    if d <= radius:
                        out[k] = idx[j]
                        break
            return out

        self.dest_idx_original = self.dest_idx.copy()
        self.dest_idx = move(self.dest_idx)
        self.orig_idx = move(self.orig_idx)
        self.n_dest_moved = int((self.dest_idx != self.dest_idx_original).sum())

    # ------------------------------------------------------------------ graph
    def low_stress_mask(self, upgraded_eids=(), threshold: int | None = None) -> np.ndarray:
        t = self.threshold if threshold is None else threshold
        m = self.lts <= t
        if len(upgraded_eids):
            pos = [self.eid_pos[e] for e in upgraded_eids if e in self.eid_pos]
            m = m.copy()
            m[pos] = True
        return m

    def components(self, mask: np.ndarray) -> np.ndarray:
        a = coo_matrix((np.ones(mask.sum()), (self.eu[mask], self.ev[mask])), shape=(self.n, self.n))
        _, labels = connected_components(a, directed=False)
        return labels

    # ------------------------------------------------------------------ weights
    def dest_weights(self, obj: Objective) -> np.ndarray:
        return self.dest.category.map(lambda c: obj.dest_weights.get(c, 0.0)).values.astype(float)

    def node_weights(self, obj: Objective) -> tuple[np.ndarray, np.ndarray, float, float]:
        """Return (origin weight per node, destination weight per node, total pair weight, self-pair term)."""
        w = self.dest_weights(obj)
        wd = np.bincount(self.dest_idx, weights=w, minlength=self.n)
        if obj.kind == "dd":
            total = (w.sum() ** 2 - (w ** 2).sum()) / 2
            return wd, wd, total, float((w ** 2).sum())
        pop = self.origin_weights(obj)
        wo = np.bincount(self.orig_idx, weights=pop, minlength=self.n)
        return wo, wd, float(pop.sum() * w.sum()), 0.0

    def underserved_mask(self) -> np.ndarray:
        """Origins whose baseline low-stress island contains no essential destination."""
        if getattr(self, "_underserved", None) is None:
            labels = self.components(self.low_stress_mask())
            ess = np.isin(self.dest.category.values, destmod.ESSENTIAL)
            comps = set(labels[self.dest_idx[ess]])
            self._underserved = ~np.isin(labels[self.orig_idx], list(comps))
        return self._underserved

    def origin_weights(self, obj: Objective) -> np.ndarray:
        if obj.underserved_factor == 1.0:
            return self.pop
        return self.pop * np.where(self.underserved_mask(), obj.underserved_factor, 1.0)

    def metric_from_labels(self, labels: np.ndarray, obj: Objective) -> float:
        wo, wd, total, self_term = self.node_weights(obj)
        if total <= 0:
            return float("nan")
        k = labels.max() + 1
        co = np.bincount(labels, weights=wo, minlength=k)
        cd = np.bincount(labels, weights=wd, minlength=k)
        if obj.kind == "dd":
            return float(((cd ** 2).sum() - self_term) / 2 / total)
        return float((co * cd).sum() / total)

    def connectivity(self, upgraded_eids=(), obj: Objective | None = None, threshold=None) -> float:
        obj = obj or PRESET_OBJECTIVES["all_destinations"]
        return self.metric_from_labels(self.components(self.low_stress_mask(upgraded_eids, threshold)), obj)

    # ------------------------------------------------------------------ detail metrics
    def summary(self, upgraded_eids=(), threshold=None) -> dict:
        mask = self.low_stress_mask(upgraded_eids, threshold)
        labels = self.components(mask)
        # components that contain at least one low-stress edge (ignore isolated nodes)
        edge_comp = labels[self.eu[mask]]
        comp_len = pd.Series(self.elen[mask]).groupby(edge_comp).sum()
        dest_comp = labels[self.dest_idx]
        n_dest_components = len(set(dest_comp))
        out = {
            "lts_threshold": self.threshold if threshold is None else threshold,
            "network_km": float(self.elen.sum() / 1000),
            "low_stress_km": float(self.elen[mask].sum() / 1000),
            "low_stress_share": float(self.elen[mask].sum() / self.elen.sum()),
            "n_low_stress_components": int(len(comp_len)),
            "n_components_ge_1km": int((comp_len >= 1000).sum()),
            "largest_component_km": float(comp_len.max() / 1000) if len(comp_len) else 0.0,
            "largest_component_share": float(comp_len.max() / self.elen[mask].sum()) if len(comp_len) else 0.0,
            "n_destinations": int(len(self.dest)),
            "n_destination_components": int(n_dest_components),
        }
        for key, obj in PRESET_OBJECTIVES.items():
            out[f"conn_{key}"] = self.metric_from_labels(labels, obj)
        out["category_coverage"] = self.category_coverage(labels)
        return out

    def category_coverage(self, labels: np.ndarray) -> dict:
        """Share of residents whose low-stress component contains >= 1 destination of each category."""
        res = {}
        ocomp = labels[self.orig_idx]
        for cat in destmod.CATEGORIES:
            comps = set(labels[self.dest_idx[self.dest.category.values == cat]])
            if not comps:
                continue
            res[cat] = float(self.pop[np.isin(ocomp, list(comps))].sum() / self.pop.sum())
        return res

    def destination_table(self, labels: np.ndarray) -> pd.DataFrame:
        """Per destination: residents and other destinations reachable on low-stress routes."""
        ocomp = labels[self.orig_idx]
        pop_by_comp = pd.Series(self.pop).groupby(ocomp).sum()
        dcomp = labels[self.dest_idx]
        cnt = pd.Series(dcomp).value_counts()
        t = self.dest[["dest_id", "name", "category"]].copy()
        t["component"] = dcomp
        t["residents_low_stress"] = [float(pop_by_comp.get(c, 0.0)) for c in dcomp]
        t["residents_share"] = t.residents_low_stress / self.pop.sum()
        t["destinations_reachable"] = [int(cnt[c] - 1) for c in dcomp]
        return t

    # ------------------------------------------------------------------ detour-constrained
    def _csr(self, mask):
        u, v, w = self.eu[mask], self.ev[mask], self.elen[mask]
        df = pd.DataFrame({"a": np.r_[u, v], "b": np.r_[v, u], "w": np.r_[w, w]})
        df = df.groupby(["a", "b"], as_index=False).w.min()
        return coo_matrix((df.w.values, (df.a.values, df.b.values)), shape=(self.n, self.n)).tocsr()

    def detour_connectivity(self, upgraded_eids=(), obj: Objective | None = None, detour_factor=1.5,
                            slack_m=400.0, threshold=None) -> float:
        """Like ``connectivity`` but a pair only counts if the low-stress route is not much
        longer than the shortest bike-legal route."""
        obj = obj or PRESET_OBJECTIVES["all_destinations"]
        mask = self.low_stress_mask(upgraded_eids, threshold)
        full = self._csr(np.ones_like(mask))
        ls = self._csr(mask)
        w = self.dest_weights(obj)
        sel = w > 0
        src = self.dest_idx[sel]
        usrc, inv = np.unique(src, return_inverse=True)
        d_full = dijkstra(full, indices=usrc, directed=False)
        d_ls = dijkstra(ls, indices=usrc, directed=False)
        ok = d_ls <= np.maximum(detour_factor * d_full, d_full + slack_m)
        ok &= np.isfinite(d_ls)
        if obj.kind == "dd":
            ws = w[sel]
            okp = ok[:, src][inv]  # dest x dest
            np.fill_diagonal(okp, False)
            num = (np.outer(ws, ws) * okp).sum() / 2
            den = (ws.sum() ** 2 - (ws ** 2).sum()) / 2
            return float(num / den)
        okd = ok[inv][:, self.orig_idx]  # dest x origins
        num = (w[sel][:, None] * self.pop[None, :] * okd).sum()
        return float(num / (w[sel].sum() * self.pop.sum()))
