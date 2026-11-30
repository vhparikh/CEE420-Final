# Data audit

This is the Phase 0 audit required by the project brief. All numbers below are computed by
`scripts/data_audit.py`; the full generated tables are in [`DATA_AUDIT_TABLES.md`](DATA_AUDIT_TABLES.md).
Downloads are logged with timestamps in `data/raw/download_log.json` (written by `scripts/download_data.py`).
Retrieval date for everything: **2026-11-30**.

## 1. URL verification

| Brief URL | Status | Notes / replacement |
|---|---|---|
| catalog.dvrpc.org/dataset/dvrpc-level-of-traffic-stress-lts-network | OK | Downloaded via the ArcGIS FeatureServer REST endpoint listed in the catalog (`.../transportation/lts_network/FeatureServer/0`). |
| dvrpc.github.io/link-docs/how-it-works/lts/ | OK | Rule table verified against `gis-lts-calc` (see `LTS_METHODOLOGY_DVRPC.md`). |
| github.com/dvrpc/gis-lts-calc | OK | Read via raw.githubusercontent.com. Rules reproduce 3,730/3,730 published Princeton links. |
| catalog.dvrpc.org/dataset/level-of-traffic-stress-lts-regional-connectivity-analysis | OK | 211 segments in our bbox. |
| catalog.dvrpc.org/dataset/new-jersey-crash-data-points | OK | NJDOT crash records 2017-2023 (the brief's "2001-present" NJTR-1 archive is not what DVRPC republishes). |
| catalog.dvrpc.org/dataset/bicycle-count-locations | OK | 22 records in Princeton. |
| princetonnj.gov/DocumentCenter/View/1695/... (2017 plan) | OK | 29 MB, 122-page text PDF. Appendices A-E are **not** in this PDF. |
| princetonnj.gov/339/Master-Plan | OK | Reviewed by the context-verification agent (`LOCAL_CONTEXT.md`). |
| data.nj.gov/resource/c74r-6c8d.csv | OK | Socrata API; filtered to the study bbox. |
| data.census.gov | **Replaced** | `api.census.gov` returned empty responses from our host; we use the 2020 TIGER/Line tabulation-block file, which carries `POP20`/`HOUSING20` from the same PL 94-171 release. Total = 30,681 = Princeton's 2020 census count. |
| overpass-api.de (OSMnx default) | **Replaced** | Connection resets from our host; `maps.mail.ru/osm/tools/overpass` mirror used (configured in `config/study_area.yaml`). |
| pedbikeinfo.org cost summary | OK | Summary table only; full report blocked (HTTP 403). See `COSTS.md`. |

## 2. Dataset-by-dataset findings

### DVRPC LTS network (primary source of stress scores)
- **Coverage:** 3,031 directional links (1,527 roads, 292.5 km) intersect Princeton. 27 links in the routing bbox
  lie outside DVRPC's counties (`county_code = 0`); Somerset and Middlesex roads in the 1.5 km routing buffer are
  not covered.
- **Schema:** `no`, `fromnodeno`, `tonodeno`, `typeno`, `length` (string, e.g. "0.089mi"), `bike_facility`
  (string label, not the numeric code), `slope`, `county_code`, `totnumlanes`, `numlanes`, `vehiclespeed`,
  `final_speed_source`, `lts`. **No street names.** No missing values in the critical fields.
- **LTS in Princeton (undirected km):** LTS 1 173.0, LTS 2 42.5, LTS 3 29.8, LTS 4 47.2.
- **Facilities:** 6.4 km bike lane, 3.8 km sharrows, 40.8 km multi-use trail. No buffered or protected lanes.
- **Direction:** the network is directional; 20 Princeton roads have a different LTS in each direction.
- **Topology:** fully connected as a road graph (1 component, 1,129 nodes). Its low-stress subgraph has 61 components.
- **Vintage:** the catalog record was modified 2026-11-26. The attribute as-of date is not stated (probably a late-2025 network export; not verified).
- **Licence:** none stated in the catalog. We redistribute only derived attributes, with attribution.
- **Gaps:** most off-street paths are missing (only 7% of OSM `path` length lies within 15 m of a DVRPC link),
  as are some local streets (John St, Birch Ave, Hoover Ave and others, 11.6 km of residential). Facilities
  built in 2025-26 may not be reflected (interim North Harrison buffered lanes, Armour Road advisory lanes;
  see `LOCAL_CONTEXT.md`).

### OpenStreetMap (topology, names, paths, destinations)
- 21,910 undirected edges in the routing extent. After removing non-bike-legal edges (motorways, steps,
  private access, driveways and parking aisles, and footways without `bicycle=yes|designated|permissive`),
  11,619 edges and 9,760 nodes remain.
- **Tag completeness on roads:** `maxspeed` 62% missing, `lanes` 63% missing, `cycleway*` 92-99% missing, `name` 1% missing.
  Because of this, OSM alone could not support a reliable LTS: applying DVRPC's rules to OSM tags (with imputed
  speed/lanes) reproduces DVRPC's LTS on only **64.5%** of matched roads (90.9% within one level).
- **Grade separation:** OSMnx keeps bridges and tunnels as separate edges with no shared node, so lines that
  cross without a junction are not connected.
- **Licence:** ODbL; attribution "© OpenStreetMap contributors" is on every map and figure.

### Destinations (OSM POIs)
- 1,412 POI features were downloaded. Classification rules (`src/pbo/destinations.py`) and de-duplication
  (same category with the same name within 600 m, or any feature within 60 m; polygons and `amenity`-tagged
  features preferred) produce **81 destinations**:

  | Category | Count |
  |---|---|
  | Parks & open space | 31 |
  | Schools (K-12) | 17 |
  | University & institutes | 9 |
  | Pharmacy & health | 8 |
  | Food & grocery | 7 |
  | Civic & community | 5 |
  | Commercial centres | 2 |
  | Public library | 1 |
  | Rail station | 1 |
- **Exclusions:**
  - school sub-buildings tagged only `building=school` (e.g. "Mackay Campus Center");
  - closed or non-K-12 institutions;
  - the 2,362 ha D&R Canal State Park polygon, which has no meaningful single access point;
  - the campus-wide "Princeton University" polygon, since the campus is represented by its libraries and colleges.
- **Gaps:** OSM is thin on retail and health (e.g. few pharmacies tagged as amenities). These gaps are recorded,
  not filled with hand-typed coordinates.
- **Snapping:** all 81 destinations snap within 98 m. Polygons snap to the node inside the polygon nearest
  its representative point.

### Residential origins (Census 2020)
- 327 populated blocks inside Princeton; total population 30,681.
- Snapped to the nearest road node: median 70 m, 95th percentile 142 m.
- Includes group quarters (dormitories), so campus blocks carry large populations. This matters for the
  fairness discussion.

### Supplementary datasets
- **Crashes (DVRPC/NJDOT, 2017-2023):** 2,765 crashes in Princeton, 66 involving pedalcyclists (crash type 13).
  Used only as a contextual overlay, because crash counts reflect exposure and reporting.
- **NJDOT traffic counts:** 167 records at 40 Princeton stations, 2012-2021. Not used: DVRPC's LTS does not use volume.
- **DVRPC bicycle counts:** 22 Princeton records. Too sparse for demand modelling.
- **DVRPC regional connectivity analysis:** 211 segments with population and equity attributes. Reviewed for context.

## 3. DVRPC vs OSM comparison and the architecture decision

| | DVRPC LTS | OSM |
|---|---|---|
| LTS | authoritative, published, rules verified | must be inferred; key tags 62-99% missing |
| Street names | none | 99% of roads |
| Off-street paths | 40.8 km (about 7% of OSM `path` length) | complete, incl. campus and park paths |
| Coverage outside DVRPC counties | no | yes |
| Topology | model network | fine-grained, bridges and tunnels preserved |

**Decision: a hybrid network with OSM topology and DVRPC stress scores.**
- **Topology:** OSM edges legal for bicycles.
- **Stress on matched roads:** road edges receive DVRPC LTS by geometric conflation. A DVRPC link matches an OSM
  edge if it lies within a 12 m buffer, covers at least 50% of the shorter of the two, and passes a bearing check
  for short overlaps. Where the two directions differ, the maximum LTS is taken.
- **Stress elsewhere:** unmatched roads get the same DVRPC rules applied to OSM tags; off-street paths get LTS 1.
- **Exclusions from matching:**
  - Service roads, so parking-lot drives next to arterials do not inherit the arterial's LTS.
  - DVRPC trail links, so sidepaths do not mark a road as having a trail.
- **Provenance:** every edge records its `lts_source`. In Princeton, LTS comes from DVRPC for 226 km and from OSM
  inference for 79 km (mostly service roads at 15 mph). The other 123 km are off-street paths given LTS 1.
  See `results/figures/audit_lts_source.png`.

This keeps the research contribution on optimisation rather than re-deriving a stress classification, and every
LTS value carries a confidence label.

## 4. Major risks recorded

1. **Crossings are free.** LTS is link-based, so the model assumes riders can cross arterials at every junction.
   Connectivity is likely overstated.
2. **Last-block allowance.** The baseline is sensitive to how destinations attach to the network: 39.4% of
   destination pairs are connected with no allowance, 66.2% with 150 m. Both are reported, and 150 m is the default.
3. **Recent construction.** Facilities built in 2025-26 may be missing, so the tool could recommend something
   already built. Recommendations are cross-checked against `LOCAL_CONTEXT.md`.
4. **OSM-inferred LTS.** It is less reliable. The sensitivity variant `inferred_lts_plus1` raises inferred road
   LTS by one level.
5. **Costs.** They are national and NJ planning-level figures, not Princeton bids (`COSTS.md`).
