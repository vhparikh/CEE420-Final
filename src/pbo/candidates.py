"""Candidate infrastructure interventions.

A *candidate corridor* is a maximal chain of contiguous high-stress street edges
(LTS > threshold) with the same street name, broken wherever the chain touches the
low-stress network, branches, changes name, or passes a destination/residential
access node. Each corridor is a practical project unit, such as "Hamilton Avenue
from Harrison Street to Snowden Lane", rather than an arbitrary single edge.

For each edge, the hypothetical intervention is the *least intensive* facility that
brings it to LTS <= target under DVRPC's own rule table (src/pbo/lts.py). Costs are
illustrative planning-level unit costs from config/costs.yaml.
"""
from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np
import pandas as pd

from . import config, lts as ltsmod

INTERVENTION_COST_KEY = {
    "bike_lane": "painted_bike_lane",
    "buffered_bike_lane": "buffered_bike_lane",
    "protected_bike_lane": "separated_bike_lane_flexpost",
    "shared_use_path": "shared_use_path",
}
INTERVENTION_LABEL = {
    "bike_lane": "Painted bike lane",
    "buffered_bike_lane": "Buffered bike lane",
    "protected_bike_lane": "Protected (separated) bike lane",
    "shared_use_path": "Shared-use path / sidepath",
    "crossing": "Crossing improvement / short connector",
}
SHORT_CONNECTOR_M = 40.0


def unit_costs(protected_variant: str = "flexpost") -> dict:
    c = config.load("costs")["interventions"]
    out = {}
    for itv, key in INTERVENTION_COST_KEY.items():
        if itv == "protected_bike_lane" and protected_variant == "curb":
            key = "separated_bike_lane_curb"
        out[itv] = {s: float(c[key][s]) for s in ("low", "medium", "high")}
    return out


def eligible_edges(edges: pd.DataFrame, threshold: int = 2, min_share_in_princeton: float = 0.5) -> pd.DataFrame:
    e = edges[(edges.lts > threshold) & (~edges.is_path.astype(bool))
              & (edges.share_in_princeton >= min_share_in_princeton)].copy()
    return e


def build_corridors(edges: pd.DataFrame, access_nodes: set, threshold: int = 2,
                    protected_variant: str = "flexpost", nodes: pd.DataFrame | None = None
                    ) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (corridors, corridor_edges).

    Corridors shorter than SHORT_CONNECTOR_M are short hops across or along a busy road
    between two low-stress streets; they are treated as crossing improvements and, in
    dollar budgets, carry the crossing-treatment unit cost on top of their length cost.
    """
    crossing_cost = config.load("costs")["interventions"]["crossing_treatment"]
    node_in = (dict(zip(nodes["node"], nodes["in_princeton"])) if nodes is not None else {})
    degree = Counter(list(edges.u) + list(edges.v))
    elig = eligible_edges(edges, threshold)
    low = edges[edges.lts <= threshold]
    low_nodes = set(low.u) | set(low.v)
    costs = unit_costs(protected_variant)

    # per-edge intervention
    itv, post = [], []
    for r in elig.itertuples():
        fac = r.facility if r.facility in ltsmod.FACILITIES else "none"
        lanes = 1.0 if pd.isna(r.lanes_dir) else float(r.lanes_dir)
        speed = 25.0 if pd.isna(r.speed_mph) else float(r.speed_mph)
        name, p = ltsmod.minimal_intervention(lanes, speed,
                                              bool(r.residential), target_lts=threshold, existing_facility=fac)
        itv.append(name)
        post.append(p)
    elig["intervention"] = itv
    elig["post_lts"] = post
    for s in ("low", "medium", "high"):
        elig[f"cost_{s}"] = elig.length_m / 1000 * elig.intervention.map(lambda i: costs[i][s])

    # adjacency among eligible edges
    inc = defaultdict(list)
    for r in elig.itertuples():
        inc[r.u].append(r.eid)
        inc[r.v].append(r.eid)
    e_by_id = elig.set_index("eid")
    def _nm(eid):
        v = e_by_id.at[eid, "name"]
        return v if isinstance(v, str) and v else f"Unnamed {e_by_id.at[eid, 'hw']}"

    name_of = {eid: _nm(eid) for eid in e_by_id.index}

    def is_break(node, eid_a=None, eid_b=None):
        if node in low_nodes or node in access_nodes or len(inc[node]) != 2:
            return True
        a, b = inc[node]
        return name_of[a] != name_of[b]

    seen, chains = set(), []
    for eid in e_by_id.index:
        if eid in seen:
            continue
        chain = [eid]
        seen.add(eid)
        # extend in both directions
        for end in ("u", "v"):
            cur_e, node = eid, e_by_id.at[eid, end]
            while not is_break(node):
                nxt = [x for x in inc[node] if x != cur_e][0]
                if nxt in seen:
                    break
                seen.add(nxt)
                chain.append(nxt) if end == "v" else chain.insert(0, nxt)
                r = e_by_id.loc[nxt]
                node = r.v if r.u == node else r.u
                cur_e = nxt
        chains.append(chain)

    # names of all streets at each node (for "from X to Y")
    node_names = defaultdict(Counter)
    for r in edges.itertuples():
        if isinstance(r.name, str) and r.name and not r.is_path:
            node_names[r.u][r.name] += 1
            node_names[r.v][r.name] += 1

    rows, ce = [], []
    for k, chain in enumerate(chains):
        sub = e_by_id.loc[chain]
        cid = f"C{k:04d}"
        nodes_count = Counter(list(sub.u) + list(sub.v))
        ends = [n for n, c in nodes_count.items() if c == 1] or list(nodes_count)[:2]
        street = Counter(name_of[x] for x in chain).most_common(1)[0][0]
        cross = []
        for n in ends[:2]:
            others = [nm for nm, _ in node_names[n].most_common() if nm != street]
            if others:
                cross.append(others[0])
            elif degree[n] <= 1:
                cross.append("dead end")
            elif node_in and not node_in.get(n, True):
                cross.append("town line")
            else:
                cross.append("mid-block")
        mix = sub.groupby("intervention").length_m.sum().sort_values(ascending=False)
        is_crossing = sub.length_m.sum() < SHORT_CONNECTOR_M
        main_itv = "crossing" if is_crossing else mix.index[0]
        extra = {s: (float(crossing_cost[s]) if is_crossing else 0.0) for s in ("low", "medium", "high")}
        rows.append({
            "corridor_id": cid,
            "street": street,
            "from_street": cross[0] if cross else "",
            "to_street": cross[1] if len(cross) > 1 else "",
            "n_edges": len(chain),
            "length_m": float(sub.length_m.sum()),
            "existing_lts_max": int(sub.lts.max()),
            "existing_lts_mean": float(np.average(sub.lts, weights=sub.length_m)),
            "intervention": main_itv,
            "intervention_mix": ("Crossing treatment + " if is_crossing else "") +
                                "; ".join(f"{INTERVENTION_LABEL[i]} {v/1000:.2f} km" for i, v in mix.items()),
            "post_lts": int(sub.post_lts.max()),
            "cost_low": float(sub.cost_low.sum()) + extra["low"],
            "cost_medium": float(sub.cost_medium.sum()) + extra["medium"],
            "cost_high": float(sub.cost_high.sum()) + extra["high"],
            "speed_mph_max": float(sub.speed_mph.max()),
            "lanes_dir_max": float(sub.lanes_dir.max()),
            "lts_sources": ",".join(sorted(set(sub.lts_source))),
            "end_nodes": ",".join(str(int(n)) for n in ends[:2]),
        })
        for eid in chain:
            ce.append({"corridor_id": cid, "eid": int(eid)})
    corridors = pd.DataFrame(rows)
    def _label(r):
        if r.intervention == "crossing":
            other = r.from_street if r.from_street not in ("dead end", "town line", "mid-block") else r.to_street
            return f"{r.street} crossing/connector near {other}"
        return f"{r.street} ({r.from_street} to {r.to_street})"

    corridors["label"] = corridors.apply(_label, axis=1)
    corridor_edges = pd.DataFrame(ce).merge(
        elig[["eid", "intervention", "post_lts", "length_m", "cost_low", "cost_medium", "cost_high"]], on="eid")
    return corridors, corridor_edges


def build(save: bool = True, threshold: int = 2, access_radius_m: float = 150.0):
    from . import accessibility, destinations, network

    edges, nodes = network.load()
    dest, origins = destinations.load()
    model = accessibility.AccessModel(edges, dest, origins, lts_threshold=threshold, nodes=nodes,
                                      access_radius_m=access_radius_m)
    access_nodes = set(model.node_ids[model.dest_idx])
    corridors, cedges = build_corridors(edges, access_nodes, threshold, nodes=nodes)
    if save:
        corridors.to_csv(config.PROCESSED_DIR / "corridors.csv", index=False)
        cedges.to_csv(config.PROCESSED_DIR / "corridor_edges.csv", index=False)
    return corridors, cedges


def load():
    return (pd.read_csv(config.PROCESSED_DIR / "corridors.csv"),
            pd.read_csv(config.PROCESSED_DIR / "corridor_edges.csv"))
