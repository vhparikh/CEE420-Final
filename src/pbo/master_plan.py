"""Map Princeton's 2017 Bicycle Mobility Plan onto our candidate corridors.

Inputs (data/reference/):
* master_plan_2017_lines.gpkg - facility lines vectorised from the plan's Map 7 (layer
  p89) and Map 8 (layer p91), georeferenced to the OSM boundary (median error ~7-12 m).
* master_plan_2017_proposals.csv - the 132 extracted proposals, incl. the plan's list of
  11 priority corridors (PDF p.98 / printed p.90).

A candidate corridor counts as "in the plan" if at least ``min_share`` of its length
lies within ``buffer_m`` of a plan facility line. Plan corridors are ordered for the
budget-constrained baseline as follows (the plan itself gives no ranked order):
1. corridors on the plan's 11 "initial core network" priority streets,
2. all other plan corridors;
within each tier, cheapest first.
"""
from __future__ import annotations

import re

import geopandas as gpd
import pandas as pd

from . import config

PRIORITY_STREETS = ["Hodge Road", "Hamilton Avenue", "Prospect Avenue", "Walnut Lane", "Chestnut Street",
                    "Olden Street", "Terhune Road", "Harrison Street", "Franklin Avenue", "Leavitt Lane",
                    "Guyot Avenue", "Nassau Street", "Elm Road", "Lovers Lane"]


def plan_lines() -> gpd.GeoDataFrame:
    path = config.REFERENCE_DIR / "master_plan_2017_lines.gpkg"
    parts = [gpd.read_file(path, layer=l) for l in ("p89", "p91")]
    return gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=parts[0].crs).to_crs(config.PROJECTED_CRS)


def match_corridors(corridors: pd.DataFrame, corridor_edges: pd.DataFrame, edges: gpd.GeoDataFrame,
                    buffer_m: float = 25.0, min_share: float = 0.5) -> pd.DataFrame:
    lines = plan_lines()
    buf = lines.copy()
    buf["geometry"] = lines.buffer(buffer_m, cap_style="flat")
    ce = corridor_edges.merge(edges[["eid", "geometry"]], on="eid")
    ce = gpd.GeoDataFrame(ce, geometry="geometry", crs=edges.crs)
    union = buf.union_all()
    ce["in_plan_m"] = ce.geometry.intersection(union).length
    joined = gpd.sjoin(ce[["eid", "corridor_id", "geometry"]], buf[["cat", "geometry"]], predicate="intersects")
    cats = joined.groupby("corridor_id").cat.agg(lambda s: s.value_counts().index[0])
    agg = ce.groupby("corridor_id").agg(in_plan_m=("in_plan_m", "sum"), length_m=("length_m", "sum"))
    agg["plan_share"] = agg.in_plan_m / agg.length_m
    out = corridors.merge(agg[["plan_share"]], left_on="corridor_id", right_index=True, how="left")
    out["plan_share"] = out.plan_share.fillna(0.0)
    out["in_plan"] = out.plan_share >= min_share
    out["plan_category"] = out.corridor_id.map(cats).where(out.in_plan)
    pat = re.compile("|".join(re.escape(s) for s in PRIORITY_STREETS), re.I)
    out["plan_priority"] = out.in_plan & out.street.fillna("").str.contains(pat)
    return out


def ordered_ids(matched: pd.DataFrame, cost_col: str) -> list:
    m = matched[matched.in_plan].copy()
    m["tier"] = (~m.plan_priority).astype(int)
    m = m.sort_values(["tier", cost_col, "corridor_id"])
    return m.corridor_id.tolist()


def build(save: bool = True):
    from . import candidates, network

    edges, _ = network.load()
    corridors, cedges = candidates.load()
    m = match_corridors(corridors, cedges, edges)
    if save:
        m[["corridor_id", "plan_share", "in_plan", "plan_category", "plan_priority"]].to_csv(
            config.PROCESSED_DIR / "corridors_master_plan.csv", index=False)
    return m
