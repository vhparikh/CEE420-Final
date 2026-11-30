"""Download every raw dataset used by the project into data/raw/.

Idempotent: files that already exist are skipped unless --force is given.
Every download is logged to data/raw/download_log.json (URL, time, record count)
so the data audit can cite exactly what was retrieved.

Usage:  python scripts/download_data.py [--force] [--only NAME ...]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pbo import config  # noqa: E402

RAW = config.RAW_DIR
SA = config.study_area()
UA = "cee420-princeton-bike-optimizer (academic project)"
LOG_PATH = RAW / "download_log.json"


def _log(name: str, **info) -> None:
    log = json.loads(LOG_PATH.read_text()) if LOG_PATH.exists() else {}
    log.pop(f"FAILED_{name}", None)
    log[name] = {"retrieved_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), **info}
    LOG_PATH.write_text(json.dumps(log, indent=2))


def _get(url, params=None, stream=False, tries=4, timeout=180):
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers={"User-Agent": UA}, timeout=timeout, stream=stream)
            r.raise_for_status()
            return r
        except Exception as exc:  # network hiccups through the proxy
            if i == tries - 1:
                raise
            wait = 5 * 2**i
            print(f"   retry {i+1} after error: {exc} (sleep {wait}s)")
            time.sleep(wait)


# --------------------------------------------------------------------------- boundary
def boundary(force=False):
    out = RAW / "princeton_boundary.geojson"
    if out.exists() and not force:
        return gpd.read_file(out)
    import osmnx as ox

    _osmnx_settings()
    g = ox.geocode_to_gdf(SA["place_query"])
    g = g[["geometry", "display_name", "osm_type", "osm_id"]]
    g.to_file(out, driver="GeoJSON")
    _log("princeton_boundary", source="OSM Nominatim", query=SA["place_query"], records=len(g),
         osm_id=int(g.osm_id.iloc[0]))
    return g


def routing_extent(force=False):
    b = boundary(force=False).to_crs(config.PROJECTED_CRS)
    return b.buffer(SA["routing_buffer_m"]).to_crs(config.WGS84).union_all()


def _osmnx_settings():
    import osmnx as ox

    ox.settings.overpass_url = SA["overpass_url"]
    ox.settings.requests_timeout = 300
    ox.settings.http_user_agent = UA
    ox.settings.use_cache = True
    ox.settings.cache_folder = str(config.DATA_DIR / "cache" / "osmnx")
    ox.settings.useful_tags_way = list(dict.fromkeys(ox.settings.useful_tags_way + [
        "highway", "name", "oneway", "oneway:bicycle", "maxspeed", "lanes", "bicycle", "foot",
        "cycleway", "cycleway:left", "cycleway:right", "cycleway:both", "surface", "segregated",
        "access", "service", "bridge", "tunnel", "parking:lane:both", "parking:both", "ref",
        "motor_vehicle", "width", "lit"]))


# --------------------------------------------------------------------------- DVRPC REST
def dvrpc_layer(name: str, layer: str, force=False, where="1=1"):
    """Fetch every feature of a DVRPC FeatureServer layer intersecting the routing extent.

    Pages by object id (the server silently caps plain offset paging below its
    maxRecordCount for some layers, which truncated an earlier download).
    """
    out = RAW / f"dvrpc_{name}.geojson"
    if out.exists() and not force:
        print(f" - {out.name} exists, skipping")
        return
    minx, miny, maxx, maxy = routing_extent().bounds
    url = f"{SA['dvrpc_rest']}/{layer}/FeatureServer/0/query"
    spatial = dict(where=where, geometry=f"{minx},{miny},{maxx},{maxy}", geometryType="esriGeometryEnvelope",
                   inSR=4326, spatialRel="esriSpatialRelIntersects")
    ids = _get(url, params={**spatial, "returnIdsOnly": "true", "f": "json"}).json()
    oid_field, oids = ids["objectIdFieldName"], sorted(ids["objectIds"] or [])
    feats = []
    for i in range(0, len(oids), 250):
        chunk = oids[i:i + 250]
        r = requests.post(url, data={"objectIds": ",".join(map(str, chunk)), "outFields": "*", "outSR": 4326,
                                     "f": "geojson"}, headers={"User-Agent": UA}, timeout=180)
        r.raise_for_status()
        feats += r.json().get("features", [])
    print(f"   {name}: {len(feats)} features ({len(oids)} ids)")
    if len(feats) != len(oids):
        raise RuntimeError(f"{name}: expected {len(oids)} features, got {len(feats)}")
    out.write_text(json.dumps({"type": "FeatureCollection", "features": feats}))
    _log(f"dvrpc_{name}", source="DVRPC ArcGIS REST", url=url, bbox=[minx, miny, maxx, maxy],
         records=len(feats), object_id_field=oid_field)


# --------------------------------------------------------------------------- OSM
def osm_network(force=False):
    out = RAW / "osm_network.graphml"
    if out.exists() and not force:
        print(f" - {out.name} exists, skipping")
        return
    import osmnx as ox

    _osmnx_settings()
    # 'all' keeps footways/paths too; bicycle legality is decided later in preprocessing.
    G = ox.graph_from_polygon(routing_extent(), network_type="all", simplify=True, retain_all=True)
    ox.save_graphml(G, out)
    _log("osm_network", source="OpenStreetMap via Overpass/OSMnx", overpass=SA["overpass_url"],
         nodes=G.number_of_nodes(), edges=G.number_of_edges(), network_type="all")


POI_TAGS = {
    "amenity": ["school", "library", "community_centre", "university", "college", "townhall",
                "hospital", "clinic", "pharmacy", "doctors", "post_office", "kindergarten", "marketplace",
                "bicycle_parking", "place_of_worship", "theatre", "cinema", "arts_centre"],
    "shop": ["supermarket", "grocery", "convenience", "greengrocer", "chemist", "department_store", "mall",
             "health_food", "bakery", "deli", "hardware", "books"],
    "healthcare": ["doctor", "clinic", "hospital", "pharmacy", "centre"],
    "landuse": ["retail"],
    "leisure": ["park", "playground", "sports_centre", "nature_reserve", "swimming_pool"],
    "railway": ["station", "halt"],
    "public_transport": ["station"],
    "highway": ["bus_stop"],
    "building": ["school", "university", "train_station"],
}


def osm_pois(force=False):
    out = RAW / "osm_pois.geojson"
    if out.exists() and not force:
        print(f" - {out.name} exists, skipping")
        return
    import osmnx as ox

    _osmnx_settings()
    poly = routing_extent().simplify(0.002)
    parts = []
    for key, values in POI_TAGS.items():
        print(f"   pois: {key}")
        try:
            parts.append(ox.features_from_polygon(poly, {key: values}).reset_index())
        except ox._errors.InsufficientResponseError:
            pass
    gdf = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=config.WGS84)
    gdf = gdf.drop_duplicates(subset=["element", "id"])
    keep = [c for c in ["element", "id", "name", "geometry", "amenity", "shop", "leisure", "railway",
                        "public_transport", "highway", "building", "operator", "addr:street", "entrance",
                        "access", "school", "isced:level", "grades", "healthcare", "landuse", "addr:housenumber"] if c in gdf.columns]
    gdf = gdf[keep]
    for c in gdf.columns:
        if c != "geometry":
            gdf[c] = gdf[c].astype("string")
    gdf.to_file(out, driver="GeoJSON")
    _log("osm_pois", source="OpenStreetMap via Overpass/OSMnx", tags=POI_TAGS, records=len(gdf))


def osm_entrances(force=False):
    """Entrance nodes, used to snap large campuses/parks to realistic access points."""
    out = RAW / "osm_entrances.geojson"
    if out.exists() and not force:
        return
    import osmnx as ox

    _osmnx_settings()
    gdf = ox.features_from_polygon(routing_extent().simplify(0.002), {"entrance": True}).reset_index()
    gdf = gdf[[c for c in ["element", "id", "entrance", "name", "geometry"] if c in gdf.columns]]
    for c in gdf.columns:
        if c != "geometry":
            gdf[c] = gdf[c].astype("string")
    gdf.to_file(out, driver="GeoJSON")
    _log("osm_entrances", source="OpenStreetMap via Overpass/OSMnx", records=len(gdf))


# --------------------------------------------------------------------------- NJDOT counts
def njdot_counts(force=False):
    out = RAW / "njdot_traffic_counts.csv"
    if out.exists() and not force:
        print(f" - {out.name} exists, skipping")
        return
    url = "https://data.nj.gov/resource/c74r-6c8d.csv"
    minx, miny, maxx, maxy = routing_extent().bounds
    where = f"si_lat between {miny} and {maxy} and si_lon between {minx} and {maxx}"
    r = _get(url, params={"$where": where, "$limit": 50000})
    out.write_bytes(r.content)
    n = len(pd.read_csv(out))
    _log("njdot_traffic_counts", source="NJ Open Data (Socrata)", url=url, where=where, records=n)


# --------------------------------------------------------------------------- census
def census_blocks(force=False):
    """2020 census blocks with population (TIGER/Line 2020 TABBLOCK20 carries POP20 from the PL 94-171 file).

    The api.census.gov endpoint returned empty responses from our host, so we use the
    TIGER file, which contains the same 2020 redistricting population counts.
    """
    out = RAW / "census_blocks_2020.geojson"
    if out.exists() and not force:
        print(f" - {out.name} exists, skipping")
        return
    url = "https://www2.census.gov/geo/tiger/TIGER2020/TABBLOCK20/tl_2020_34_tabblock20.zip"
    tmp = config.DATA_DIR / "cache" / "tl_2020_34_tabblock20.zip"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    if not tmp.exists():
        tmp.write_bytes(_get(url, timeout=600).content)
    blocks = gpd.read_file(f"zip://{tmp}", where="COUNTYFP20 = '021'").to_crs(config.WGS84)
    blocks = blocks[blocks.intersects(routing_extent())].copy()
    blocks["population"] = blocks["POP20"].astype(int)
    blocks["housing_units"] = blocks["HOUSING20"].astype(int)
    blocks[["GEOID20", "population", "housing_units", "ALAND20", "geometry"]].to_file(out, driver="GeoJSON")
    _log("census_blocks_2020", source="US Census Bureau TIGER/Line 2020 tabulation blocks (POP20, HOUSING20)",
         url=url, records=len(blocks), total_population=int(blocks.population.sum()))


# --------------------------------------------------------------------------- documents
DOCS = {
    "princeton_bicycle_mobility_plan_2017.pdf":
        "https://www.princetonnj.gov/DocumentCenter/View/1695/2017-Princeton-Bicycle-Mobility-Plan-PDF",
}


def documents(force=False):
    for fname, url in DOCS.items():
        out = RAW / fname
        if out.exists() and not force:
            print(f" - {out.name} exists, skipping")
            continue
        r = _get(url, timeout=300)
        out.write_bytes(r.content)
        _log(fname, source="Municipality of Princeton", url=url, bytes=len(r.content))


STEPS = {
    "boundary": boundary,
    "dvrpc_lts": lambda force=False: dvrpc_layer("lts_network", "lts_network", force),
    "dvrpc_regional": lambda force=False: dvrpc_layer("regional_analysis", "lts_v3_regional_analysis", force),
    "dvrpc_crashes": lambda force=False: dvrpc_layer("crashes", "crash_newjersey", force),
    "dvrpc_bikecounts": lambda force=False: dvrpc_layer("bike_counts", "bicyclecounts", force),
    "osm_network": osm_network,
    "osm_pois": osm_pois,
    "osm_entrances": osm_entrances,
    "njdot_counts": njdot_counts,
    "census_blocks": census_blocks,
    "documents": documents,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", nargs="*", choices=list(STEPS))
    a = ap.parse_args()
    failures = []
    for name, fn in STEPS.items():
        if a.only and name not in a.only:
            continue
        print(f"[download] {name}")
        try:
            fn(force=a.force)
        except Exception as exc:
            print(f"   FAILED: {exc}")
            failures.append(name)
            _log(f"FAILED_{name}", error=str(exc))
    if failures:
        print("Failed steps:", failures)
        sys.exit(1)


if __name__ == "__main__":
    main()
