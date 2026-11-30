"""Key community destinations and residential origins.

Destinations come from OpenStreetMap only (no hand-entered coordinates), classified
by documented tag rules, de-duplicated, restricted to the Municipality of Princeton
and snapped to the bicycle network. Residential origins are 2020 census blocks.
"""
from __future__ import annotations

import re

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from . import config

P = config.PROJECTED_CRS

CATEGORIES = {
    "school": "Schools (K-12)",
    "grocery": "Food & grocery",
    "health": "Pharmacy & health",
    "library": "Public library",
    "civic": "Civic & community",
    "park": "Parks & open space",
    "transit": "Rail station",
    "commercial": "Commercial centres",
    "university": "University & institutes",
}
ESSENTIAL = ["school", "grocery", "health", "library", "civic", "transit"]

# Names that are tagged as schools/libraries in OSM but are not K-12 schools / public libraries
NOT_K12 = re.compile(r"admin building|graduate college|westminster choir|learning cooperative|seminary|nursery|"
                     r"harmony school", re.I)
SCHOOL_NAME = re.compile(r"\b(school|academy)\b", re.I)
GENERIC_BUILDING = re.compile(r"^(middle|upper|lower|elementary|high) school$", re.I)
MAX_PARK_HA = 500  # D&R Canal State Park polygon spans many towns; its access point would be arbitrary
SNAP_MAX_M = 250
MAX_CAMPUS_HA = 100


def _classify(r) -> str | None:
    a, s, l, hc, lu = (r.get(k) for k in ["amenity", "shop", "leisure", "healthcare", "landuse"])
    name = r.get("name") or ""
    op = (r.get("operator") or "")
    building_only_school = (r.get("building") == "school" and a is None and bool(SCHOOL_NAME.search(name))
                            and not GENERIC_BUILDING.search(name))
    if a == "school" or building_only_school:
        if "graduate college" in name.lower() or "westminster" in name.lower():
            return "university"
        if NOT_K12.search(name) or not name:
            return None
        return "school"
    if a == "library":
        if "princeton public library" in name.lower():
            return "library"
        return "university"  # Firestone, Lewis, Mudd, Seminary library etc.
    if a in {"university", "college"}:
        return "university"
    if s in {"supermarket", "grocery", "greengrocer", "health_food", "convenience"}:
        return "grocery"
    if s == "chemist" or a in {"pharmacy", "doctors", "clinic", "hospital"} or hc in {"doctor", "clinic", "hospital",
                                                                                         "pharmacy", "centre"}:
        return "health"
    if a in {"townhall", "community_centre"} or (a == "post_office" and "united states postal" in op.lower()):
        return "civic"
    if l in {"park", "nature_reserve"} and name and name != "Public Open Space":
        return "park"
    if r.get("railway") == "station" or r.get("building") == "train_station":
        return "transit"
    if lu == "retail" and name:
        return "commercial"
    return None


def load_destinations() -> gpd.GeoDataFrame:
    pois = gpd.read_file(config.RAW_DIR / "osm_pois.geojson")
    for c in ["amenity", "shop", "leisure", "healthcare", "landuse", "railway", "building", "name", "operator"]:
        if c not in pois:
            pois[c] = None
        pois[c] = pois[c].astype(object).where(pois[c].notna(), None)
    pois["category"] = pois.apply(_classify, axis=1)
    d = pois[pois.category.notna()].copy().to_crs(P)
    d["area_ha"] = d.geometry.area / 1e4
    d = d[~((d.category == "park") & (d.area_ha > MAX_PARK_HA))]
    # A campus-wide polygon (e.g. "Princeton University", ~250 ha) has no meaningful single
    # access point; the campus is represented by its specific libraries and colleges instead.
    d = d[~((d.category == "university") & (d.area_ha > MAX_CAMPUS_HA) & (d.name == "Princeton University"))]
    boundary = gpd.read_file(config.RAW_DIR / "princeton_boundary.geojson").to_crs(P).geometry.iloc[0]
    d = d[d.intersects(boundary)].copy()
    d["is_polygon"] = d.geom_type.isin(["Polygon", "MultiPolygon"])
    d["point"] = d.geometry.representative_point()
    d = _dedupe(d)
    d = d.reset_index(drop=True)
    d["dest_id"] = [f"D{i:03d}" for i in range(len(d))]
    d["name"] = d["name"].fillna(d.category.map(CATEGORIES) + " (unnamed)")
    return d


def _norm(n):
    n = (n or "").lower()
    n = re.sub(r"\bes\b", "elementary school", n)
    return re.sub(r"[^a-z0-9 ]", "", n).strip()


def _dedupe(d: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Merge duplicates: same category and (same normalised name within 600 m, or any
    feature within 60 m). Polygons are preferred over points as the kept feature."""
    d = d.assign(_primary=d["amenity"].notna()).sort_values(["_primary", "is_polygon"], ascending=False).copy()
    keep, dropped = [], set()
    pts = np.c_[d.point.x, d.point.y]
    rows = list(d.itertuples())
    names = [_norm(r.name) for r in rows]
    for i, r in enumerate(rows):
        if i in dropped:
            continue
        keep.append(i)
        for j in range(i + 1, len(rows)):
            if j in dropped or rows[j].category != r.category:
                continue
            dist = float(np.hypot(*(pts[i] - pts[j])))
            same_name = names[i] and (names[i] == names[j] or names[i] in names[j] or names[j] in names[i])
            inside = r.is_polygon and r.geometry.buffer(30).contains(rows[j].point)
            if (same_name and dist < 600) or dist < 60 or (inside and not names[j]):
                dropped.add(j)
    out = d.iloc[keep].copy()
    out.attrs["n_duplicates_removed"] = len(dropped)
    return out


def snap(points: gpd.GeoSeries, nodes: gpd.GeoDataFrame, node_mask=None, max_m: float = SNAP_MAX_M):
    """Nearest network node for each point. Returns (node_ids, distances_m)."""
    nd = nodes if node_mask is None else nodes[node_mask]
    tree = cKDTree(np.c_[nd.geometry.x, nd.geometry.y])
    dist, idx = tree.query(np.c_[points.x, points.y])
    node_ids = nd["node"].values[idx]
    node_ids = np.where(dist <= max_m, node_ids, -1)
    return node_ids, dist


def snap_destinations(dest: gpd.GeoDataFrame, nodes: gpd.GeoDataFrame, edges: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Snap destinations to network nodes.

    Points snap to the nearest node. Polygons (parks, campuses, shopping centres) snap
    to the node inside the polygon (+30 m) closest to its representative point, or
    else the node closest to the polygon edge. Nodes touched only by off-street paths
    are allowed, since many destinations are reached by paths.
    """
    dest = dest.copy()
    tree = cKDTree(np.c_[nodes.geometry.x, nodes.geometry.y])
    node_arr = nodes["node"].values
    out_node, out_dist = [], []
    for r in dest.itertuples():
        if r.is_polygon:
            poly = r.geometry.buffer(30)
            minx, miny, maxx, maxy = poly.bounds
            cand = tree.query_ball_point([(minx + maxx) / 2, (miny + maxy) / 2],
                                         r=np.hypot(maxx - minx, maxy - miny) / 2 + 1)
            cand = [c for c in cand if poly.contains(nodes.geometry.iloc[c])]
            if cand:
                dd = [nodes.geometry.iloc[c].distance(r.point) for c in cand]
                k = cand[int(np.argmin(dd))]
                out_node.append(node_arr[k])
                out_dist.append(0.0)
                continue
            dist, k = tree.query([r.point.x, r.point.y], k=25)
            dd = [r.geometry.distance(nodes.geometry.iloc[c]) for c in k]
            j = int(np.argmin(dd))
            out_node.append(node_arr[k[j]] if dd[j] <= SNAP_MAX_M else -1)
            out_dist.append(float(dd[j]))
        else:
            dist, k = tree.query([r.point.x, r.point.y])
            out_node.append(node_arr[k] if dist <= SNAP_MAX_M else -1)
            out_dist.append(float(dist))
    dest["node"] = out_node
    dest["snap_m"] = out_dist
    return dest


def load_origins(nodes: gpd.GeoDataFrame, edges: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """2020 census blocks inside Princeton with population > 0, snapped to the nearest
    node on a *road* (not a path), since homes are accessed from streets."""
    blocks = gpd.read_file(config.RAW_DIR / "census_blocks_2020.geojson").to_crs(P)
    boundary = gpd.read_file(config.RAW_DIR / "princeton_boundary.geojson").to_crs(P).geometry.iloc[0]
    pt = blocks.geometry.representative_point()
    blocks = blocks[pt.within(boundary) & (blocks.population > 0)].copy()
    blocks["point"] = blocks.geometry.representative_point()
    road_nodes = set(edges.loc[~edges.is_path, "u"]) | set(edges.loc[~edges.is_path, "v"])
    mask = nodes["node"].isin(road_nodes)
    blocks["node"], blocks["snap_m"] = snap(blocks.point, nodes, mask, max_m=600)
    return blocks


def build(save: bool = True):
    from . import network

    edges, nodes = network.load()
    dest = snap_destinations(load_destinations(), nodes, edges)
    origins = load_origins(nodes, edges)
    if save:
        d = dest.drop(columns=["point"]).copy()
        d["geometry"] = dest.point
        keep = ["dest_id", "name", "category", "element", "id", "amenity", "shop", "leisure", "healthcare",
                "landuse", "railway", "operator", "area_ha", "is_polygon", "node", "snap_m", "geometry"]
        d = gpd.GeoDataFrame(d[[c for c in keep if c in d.columns]], geometry="geometry", crs=P)
        for c in ["element", "id", "amenity", "shop", "leisure", "healthcare", "landuse", "railway", "operator"]:
            if c in d:
                d[c] = d[c].astype("string")
        d.to_file(config.PROCESSED_DIR / "destinations.gpkg", driver="GPKG")
        o = origins.drop(columns=["point"])
        o.to_file(config.PROCESSED_DIR / "origins.gpkg", driver="GPKG")
    return dest, origins


def load():
    d = gpd.read_file(config.PROCESSED_DIR / "destinations.gpkg")
    o = gpd.read_file(config.PROCESSED_DIR / "origins.gpkg")
    return d, o
