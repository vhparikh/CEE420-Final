# Data sources and attribution

| Dataset | Publisher | URL | Retrieved | Use | Licence / terms |
|---|---|---|---|---|---|
| Level of Traffic Stress network | DVRPC | https://catalog.dvrpc.org/dataset/dvrpc-level-of-traffic-stress-lts-network (REST: arcgis.dvrpc.org/portal/rest/services/transportation/lts_network/FeatureServer/0) | 2026-11-30 | LTS for roads | No licence stated in catalog; attribution "DVRPC" given; only derived attributes redistributed |
| LTS methodology & code | DVRPC | https://dvrpc.github.io/link-docs/ ; https://github.com/dvrpc/gis-lts-calc | 2026-11-30 | Rule table (`src/pbo/lts.py`) | Docs / public repo |
| LTS regional connectivity analysis | DVRPC | https://catalog.dvrpc.org/dataset/level-of-traffic-stress-lts-regional-connectivity-analysis | 2026-11-30 | Context | as above |
| NJ crash data points (NJDOT, 2017-2023) | DVRPC / NJDOT | https://catalog.dvrpc.org/dataset/new-jersey-crash-data-points | 2026-11-30 | Supplementary overlay | Public |
| Bicycle count locations | DVRPC | https://catalog.dvrpc.org/dataset/bicycle-count-locations | 2026-11-30 | Audit only | Public |
| Street network, paths, POIs, boundary | OpenStreetMap contributors | via OSMnx / Overpass (maps.mail.ru mirror) | 2026-11-30 | Topology, names, destinations | ODbL 1.0, "© OpenStreetMap contributors" |
| 2020 census tabulation blocks (POP20) | US Census Bureau | https://www2.census.gov/geo/tiger/TIGER2020/TABBLOCK20/tl_2020_34_tabblock20.zip | 2026-11-30 | Residential origins | Public domain |
| Traffic counts | NJDOT (NJ Open Data) | https://data.nj.gov/Transportation/Traffic-Counts-Data/c74r-6c8d | 2026-11-30 | Audit only | Public |
| 2017 Princeton Bicycle Mobility Plan | Municipality of Princeton | https://www.princetonnj.gov/DocumentCenter/View/1695/2017-Princeton-Bicycle-Mobility-Plan-PDF | 2026-11-30 | Baseline, context, cost table | Public document |
| Princeton Master Plan (2023) | Municipality of Princeton | https://www.princetonnj.gov/339/Master-Plan | 2026-11-30 | Context | Public document |
| Unit costs | NJDOT TA program, FHWA/UNC HSRC, MnDOT, others | see `docs/COSTS.md` | 2026-11-30 | Illustrative costs | Public documents |
| Basemap tiles (dashboard only) | CARTO / OSM | basemaps.cartocdn.com | live | Display | CARTO attribution required |

Local news and advocacy sources used to verify the problem statement are cited in `docs/LOCAL_CONTEXT.md`.
Related work and LTS references are in `docs/RELATED_WORK.md` and `docs/LTS_METHODOLOGY_DVRPC.md`.
