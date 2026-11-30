"""Build the Princeton bicycle network graph.

Architecture (chosen after the data audit, see docs/DATA_AUDIT.md):

* **Topology, geometry and street names** come from OpenStreetMap (OSMnx), because
  the DVRPC network has no street names and omits most off-street paths.
* **Level of Traffic Stress** for road edges is transferred from DVRPC's published
  LTS network by geometric conflation (buffer overlap + bearing check). When the two
  directions of a DVRPC road differ we take the *maximum* (more stressful) value,
  because our graph is undirected.
* Road edges with no DVRPC match (e.g. outside Mercer County in the routing buffer)
  get LTS from the same DVRPC rule table applied to OSM attributes, with imputed
  speed/lanes where tags are missing. Off-street paths are LTS 1 (DVRPC "trail" rule).

Every edge records where its LTS came from (``lts_source``) so uncertainty can be
reported and tested.
"""
from __future__ import annotations

import json
import math
import re
import warnings

import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd
from shapely.geometry import LineString

from . import config, lts as ltsmod

warnings.filterwarnings("ignore", category=UserWarning)

P = config.PROJECTED_CRS

ROAD_TYPES = {"motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link", "secondary",
              "secondary_link", "tertiary", "tertiary_link", "unclassified", "residential", "living_street",
              "service", "road", "busway"}
PATH_TYPES = {"cycleway", "path", "footway", "pedestrian", "track", "bridleway", "steps", "corridor"}
RESIDENTIAL_TYPES = {"residential", "living_street", "unclassified", "service", "road"}
EXCLUDED_SERVICE = {"driveway", "parking_aisle", "drive-through", "emergency_access", "parking"}

# Default speeds (mph) used when OSM maxspeed is missing. NJ statutory default is 25 mph
# in business/residential districts (N.J.S.A. 39:4-98); higher classes use typical posted values.
DEFAULT_SPEED = {"motorway": 55, "trunk": 45, "primary": 40, "secondary": 35, "tertiary": 30,
                 "unclassified": 25, "residential": 25, "living_street": 15, "service": 15, "road": 25,
                 "busway": 25}
DEFAULT_LANES_PER_DIR = {"motorway": 2, "trunk": 2, "primary": 1, "secondary": 1, "tertiary": 1}


def _first(v):
    if isinstance(v, list):
        return v[0] if v else None
    if isinstance(v, str) and v.startswith("["):
        try:
            return json.loads(v.replace("'", '"'))[0]
        except Exception:
            return v
    return v


def _as_list(v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return []
    if isinstance(v, list):
        return v
    if isinstance(v, str) and v.startswith("["):
        try:
            return json.loads(v.replace("'", '"'))
        except Exception:
            return [v]
    return [v]


def _parse_speed(v):
    vals = []
    for s in _as_list(v):
        m = re.search(r"(\d+)", str(s))
        if m:
            n = float(m.group(1))
            if "km" in str(s):
                n = n / 1.609
            vals.append(n)
    return max(vals) if vals else None


def _parse_lanes(v):
    vals = []
    for s in _as_list(v):
        try:
            vals.append(float(str(s).split(";")[0]))
        except ValueError:
            pass
    return max(vals) if vals else None


def _osm_facility(row) -> str:
    tags = " ".join(str(row.get(c, "")) for c in ["cycleway", "cycleway:left", "cycleway:right", "cycleway:both"])
    if "track" in tags or "separate" in tags:
        return "protected"
    if "buffered" in tags:
        return "buffered"
    if "lane" in tags and "shared_lane" not in tags and "opposite_lane" not in tags:
        return "bike_lane"
    if "shared_lane" in tags or "share_busway" in tags:
        return "sharrows"
    return "none"


def _bike_legal(row) -> bool:
    hw = row["hw"]
    bicycle = " ".join(map(str, _as_list(row.get("bicycle"))))
    access = " ".join(map(str, _as_list(row.get("access"))))
    service = " ".join(map(str, _as_list(row.get("service"))))
    if "no" in bicycle.split() or "dismount" in bicycle:
        return False
    if hw in {"motorway", "motorway_link", "steps", "corridor", "elevator", "escalator", "platform",
              "construction", "proposed", "bus_guideway", "raceway"}:
        return False
    if access in {"private", "no"} and bicycle not in {"yes", "designated", "permissive"}:
        return False
    if hw == "service" and any(s in EXCLUDED_SERVICE for s in service.split()):
        return False
    if hw in {"footway", "pedestrian"}:
        # US OSM convention: footways do not imply bicycle access.
        return any(b in {"yes", "designated", "permissive"} for b in bicycle.split())
    if hw == "bridleway":
        return any(b in {"yes", "designated", "permissive"} for b in bicycle.split())
    return True


def load_osm_edges() -> gpd.GeoDataFrame:
    import osmnx as ox

    G = ox.load_graphml(config.RAW_DIR / "osm_network.graphml")
    Gu = ox.convert.to_undirected(G)
    nodes, edges = ox.graph_to_gdfs(Gu)
    edges = edges.reset_index()
    edges["hw"] = edges["highway"].map(_first).astype(str)
    return nodes.to_crs(P), edges.to_crs(P)


def _bearing_vec(geom: LineString):
    (x0, y0), (x1, y1) = geom.coords[0], geom.coords[-1]
    d = math.hypot(x1 - x0, y1 - y0)
    return (0.0, 0.0) if d == 0 else ((x1 - x0) / d, (y1 - y0) / d)


def conflate_dvrpc(edges: gpd.GeoDataFrame, dvrpc: gpd.GeoDataFrame, buffer_m: float = 12.0,
                   min_share: float = 0.5) -> pd.DataFrame:
    """Match OSM road edges to DVRPC directional links.

    A DVRPC link matches an OSM edge if the part of the DVRPC link lying inside a
    ``buffer_m`` buffer of the OSM edge covers at least ``min_share`` of the OSM edge
    length (or of the DVRPC link, for long OSM edges), and the two are roughly parallel
    (|cos angle| >= 0.7). Returns one row per matched OSM edge.
    """
    # Service roads (parking aisles, frontage drives) often run parallel to arterials and
    # would wrongly inherit the arterial's LTS; they keep the OSM-based inference instead.
    roads = edges[edges.hw.isin(ROAD_TYPES - {"service"})][["eid", "geometry"]].copy()
    roads["edge_len"] = roads.length
    buf = roads.copy()
    buf["geometry"] = roads.buffer(buffer_m, cap_style="flat")
    # Off-road trail links are separate facilities; they must not be conflated onto the
    # roads they run beside (that would mark a busy road as having a trail).
    dvrpc = dvrpc[dvrpc.bike_facility != "Multi-use Trail / Off-Road"]
    dv = dvrpc[["no", "lts", "vehiclespeed", "numlanes", "typeno", "bike_facility", "final_speed_source",
                "geometry"]].copy()
    dv["dv_len"] = dv.length
    pairs = gpd.sjoin(dv, buf, predicate="intersects", how="inner")
    import shapely

    pairs["inside"] = shapely.length(shapely.intersection(pairs.geometry.values,
                                                          buf.geometry.loc[pairs.index_right].values))
    pairs["share"] = pairs.inside / np.minimum(pairs.edge_len, pairs.dv_len).clip(lower=1)
    # Parallelism check
    osm_vec = roads.geometry.map(_bearing_vec)
    pairs["cos"] = [abs(np.dot(_bearing_vec(g), osm_vec.loc[i])) for g, i in zip(pairs.geometry, pairs.index_right)]
    # The bearing check guards against cross streets; it is only needed for short overlaps,
    # because a perpendicular street can overlap a 12 m buffer for at most ~2*buffer metres.
    parallel_ok = (pairs.cos >= 0.7) | (pairs.inside >= 3 * buffer_m)
    good = pairs[(pairs.share >= min_share) & parallel_ok & (pairs.inside >= 5)].copy()
    good["eid"] = roads.loc[good.index_right, "eid"].values
    agg = good.groupby("eid").agg(
        dvrpc_lts=("lts", "max"),
        dvrpc_lts_min=("lts", "min"),
        dvrpc_speed=("vehiclespeed", "max"),
        dvrpc_lanes=("numlanes", "max"),
        dvrpc_residential=("typeno", lambda s: bool(set(map(str, s)) & {"72", "79"})),
        dvrpc_facility=("bike_facility", lambda s: "|".join(sorted(set(s)))),
        dvrpc_speed_source=("final_speed_source", lambda s: "|".join(sorted(set(s)))),
        dvrpc_nos=("no", lambda s: ",".join(str(int(x)) for x in sorted(set(s)))),
        dvrpc_coverage=("share", "max"),
    )
    return agg.reset_index()


def infer_lts_from_osm(row) -> tuple[int, float, float, str, bool]:
    hw = row["hw"].replace("_link", "")
    fac = _osm_facility(row)
    speed = _parse_speed(row.get("maxspeed"))
    lanes = _parse_lanes(row.get("lanes"))
    oneway = str(row.get("oneway")).lower() in {"true", "yes", "1"}
    speed = speed if speed is not None else DEFAULT_SPEED.get(hw, 25)
    if lanes is not None:
        lanes_dir = lanes if oneway else math.ceil(lanes / 2)
    else:
        lanes_dir = DEFAULT_LANES_PER_DIR.get(hw, 1)
    residential = hw in RESIDENTIAL_TYPES
    return ltsmod.lts(lanes_dir, speed, fac, residential), speed, lanes_dir, fac, residential


def build(save: bool = True) -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame, dict]:
    sa = config.study_area()
    nodes, edges = load_osm_edges()
    stats = {"osm_edges_raw_undirected": int(len(edges))}
    edges["legal"] = edges.apply(_bike_legal, axis=1)
    stats["osm_edges_not_bike_legal"] = int((~edges.legal).sum())
    edges = edges[edges.legal].copy()
    edges["eid"] = np.arange(len(edges))
    edges["length_m"] = edges.length
    edges["name"] = edges["name"].map(lambda v: " / ".join(map(str, _as_list(v))) if _as_list(v) else None)
    edges["is_path"] = edges.hw.isin(PATH_TYPES)

    dv = gpd.read_file(config.RAW_DIR / "dvrpc_lts_network.geojson").to_crs(P)
    match = conflate_dvrpc(edges, dv)
    edges = edges.merge(match, on="eid", how="left")

    inferred = edges.apply(infer_lts_from_osm, axis=1, result_type="expand")
    inferred.columns = ["osm_lts", "osm_speed", "osm_lanes_dir", "osm_facility", "osm_residential"]
    edges = pd.concat([edges, inferred], axis=1)

    def choose(r):
        if r.is_path:
            return 1, "osm_path_trail_rule"
        if not pd.isna(r.dvrpc_lts):
            return int(r.dvrpc_lts), "dvrpc"
        return int(r.osm_lts), "osm_inferred"

    ch = edges.apply(choose, axis=1, result_type="expand")
    edges["lts"], edges["lts_source"] = ch[0].astype(int), ch[1]
    edges["speed_mph"] = np.where(edges.lts_source == "dvrpc", edges.dvrpc_speed, edges.osm_speed)
    edges["lanes_dir"] = np.where(edges.lts_source == "dvrpc", edges.dvrpc_lanes, edges.osm_lanes_dir)
    edges["residential"] = np.where(edges.lts_source == "dvrpc", edges.dvrpc_residential.fillna(False),
                                    edges.osm_residential).astype(bool)
    edges["facility"] = np.where(edges.is_path, "trail",
                                 np.where(edges.lts_source == "dvrpc",
                                          edges.dvrpc_facility.fillna("No Facility").map(
                                              lambda s: min((ltsmod.DVRPC_FACILITY_NAMES.get(x, "none") for x in s.split("|")),
                                                            key=ltsmod.FACILITIES.index)),
                                          edges.osm_facility))

    boundary = gpd.read_file(config.RAW_DIR / "princeton_boundary.geojson").to_crs(P).geometry.iloc[0]
    edges["in_princeton"] = edges.intersects(boundary.buffer(sa["investment_buffer_m"]))
    edges["share_in_princeton"] = edges.geometry.intersection(boundary).length / edges.length_m.clip(lower=0.1)

    keep = ["eid", "u", "v", "key", "osmid", "name", "hw", "ref", "length_m", "lts", "lts_source", "speed_mph",
            "lanes_dir", "residential", "facility", "is_path", "in_princeton", "share_in_princeton",
            "dvrpc_lts", "dvrpc_lts_min", "dvrpc_nos", "dvrpc_facility", "dvrpc_speed_source", "dvrpc_coverage",
            "osm_lts", "osm_speed", "osm_lanes_dir", "osm_facility", "maxspeed", "lanes", "oneway",
            "bicycle", "cycleway", "bridge", "tunnel", "geometry"]
    keep = [c for c in keep if c in edges.columns]
    edges = edges[keep].copy()
    for c in ["osmid", "ref", "maxspeed", "lanes", "oneway", "bicycle", "cycleway", "bridge", "tunnel"]:
        if c in edges:
            edges[c] = edges[c].map(lambda v: None if v is None or (isinstance(v, float) and math.isnan(v))
                                    else (",".join(map(str, v)) if isinstance(v, list) else str(v)))
    used = set(edges.u) | set(edges.v)
    nodes = nodes[nodes.index.isin(used)].reset_index()[["osmid", "x", "y", "street_count", "geometry"]]
    nodes = nodes.rename(columns={"osmid": "node"})
    nodes["in_princeton"] = nodes.intersects(boundary.buffer(sa["investment_buffer_m"]))

    stats.update({
        "edges": int(len(edges)), "nodes": int(len(nodes)),
        "lts_source_counts": edges.lts_source.value_counts().to_dict(),
        "lts_counts": {int(k): int(v) for k, v in edges.lts.value_counts().sort_index().items()},
    })
    if save:
        out = config.PROCESSED_DIR
        edges.to_file(out / "network_edges.gpkg", driver="GPKG")
        nodes.to_file(out / "network_nodes.gpkg", driver="GPKG")
        (out / "network_build_stats.json").write_text(json.dumps(stats, indent=2, default=str))
    return edges, nodes, stats


BOOL_COLS = ["residential", "is_path", "in_princeton"]


def _to_bool(s: pd.Series) -> pd.Series:
    if s.dtype == bool:
        return s
    return s.map(lambda v: str(v).strip().lower() in {"true", "1", "yes"})


def load() -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    out = config.PROCESSED_DIR
    edges = gpd.read_file(out / "network_edges.gpkg")
    nodes = gpd.read_file(out / "network_nodes.gpkg")
    for c in BOOL_COLS:
        if c in edges:
            edges[c] = _to_bool(edges[c])
    nodes["in_princeton"] = _to_bool(nodes["in_princeton"])
    return edges, nodes


def to_graph(edges: pd.DataFrame) -> nx.MultiGraph:
    G = nx.MultiGraph()
    for r in edges[["u", "v", "eid", "length_m", "lts"]].itertuples(index=False):
        G.add_edge(r.u, r.v, key=r.eid, eid=r.eid, length=r.length_m, lts=r.lts)
    return G
