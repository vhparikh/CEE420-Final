# DVRPC Level of Traffic Stress (LTS): How the Network We Use Was Built

This note records how DVRPC assigns LTS to the network we download from
`arcgis.dvrpc.org/.../transportation/lts_network/FeatureServer/0`. It is based on DVRPC's
own documentation and source code. Everything was retrieved and checked on 2026-11-30.
Where we could not verify something, we say **not verified**.

Primary sources:

- [S1] LINK docs, "Level of Traffic Stress": https://dvrpc.github.io/link-docs/how-it-works/lts/ (the assignment table is the image https://dvrpc.github.io/link-docs/assets/DVRPC_LTSTable.png)
- [S2] `dvrpc/gis-lts-calc`, README: https://github.com/dvrpc/gis-lts-calc (raw: https://raw.githubusercontent.com/dvrpc/gis-lts-calc/main/README.md)
- [S3] `sql/calculate_lts.sql`: https://raw.githubusercontent.com/dvrpc/gis-lts-calc/main/sql/calculate_lts.sql
- [S4] `lookups.example/lts_lookup.csv` and `bike_facility_lookup.csv`: https://raw.githubusercontent.com/dvrpc/gis-lts-calc/main/lookups.example/lts_lookup.csv, https://raw.githubusercontent.com/dvrpc/gis-lts-calc/main/lookups.example/bike_facility_lookup.csv
- [S5] `sql/conflate_speed_data.sql`: https://raw.githubusercontent.com/dvrpc/gis-lts-calc/main/sql/conflate_speed_data.sql
- [S6] `old_lts.py` (the legacy Visum-based script): https://raw.githubusercontent.com/dvrpc/gis-lts-calc/main/old_lts.py
- [S7] DVRPC catalog entry "Level of Traffic Stress (LTS) Network": https://catalog.dvrpc.org/dataset/dvrpc-level-of-traffic-stress-lts-network
- [S8] Published layer schema: https://arcgis.dvrpc.org/portal/rest/services/transportation/lts_network/FeatureServer/0?f=json
- [S9] Mekuria, Furth & Nixon (2012), *Low-Stress Bicycling and Network Connectivity*, MTI Report 11-19 (CA-MTI-12-1005), Mineta Transportation Institute: https://transweb.sjsu.edu/research/Low-Stress-Bicycling-and-Network-Connectivity (PDF: https://transweb.sjsu.edu/sites/default/files/1005-low-stress-bicycling-network-connectivity.pdf)
- [S10] DVRPC memo, "Bicycle LTS and Connectivity Analysis Documentation (PM 17012)", 2021-11-10: https://www.dvrpc.org/webmaps/bike-lts/pdf/BikeStressDocumentation_phase3_11-10-21.pdf

## 1. Origin of the rules

The table in [S1] carries the note "Adapted from: Lowry, Furth, Hadden-Loh. *Low-Stress
Neighborhood Bikeability Assessment to Prioritize Bicycle Infrastructure.* TRB 2016". The
2021 DVRPC memo [S10] describes the method as Lowry et al.'s "Marginal Rate of
Substitution (MRS)" stress factors, cut into four LTS bands (LTS 1 ≤10%, LTS 2 ≤30%,
LTS 3 ≤60%, LTS 4 no limit), with one change for residential roads. The journal version of
Lowry et al. is *Transportation Research Part A* 86:124-140 (2016),
https://doi.org/10.1016/j.tra.2016.02.003.

The rows for roads with no facility in the DVRPC table match Table 4 ("Mixed Traffic") of
the original Mineta report [S9]: 2-3 / 4-5 / 6+ lanes against ≤25 / 30 / 35+ mph.
Following Mekuria et al., signed routes and sharrows get the same LTS as no facility. [S9]
says LTS "is assumed to be unaffected by signage … shared-lane markings".

## 2. Assignment table (lanes × speed × facility → LTS)

The table below is transcribed from the image in [S1]. We checked it cell by cell against
`lts_lookup.csv` [S4], and the two are identical. "Speed band" gives the integer mph bounds
from [S4]. Both bounds are inclusive.

| # | Lanes (as labelled) | Lane bounds in code | Speed band (code) | No facility | Signed route | Sharrows | Bike lane | Buffered BL | Protected BL | Off-road trail |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 (residential) | 1-2, residential | ≤25 ("up to 25") | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| 2 | 2 (residential) | 1-2, residential | 26-65 ("30") | 2 | 2 | 2 | 1 | 1 | 1 | 1 |
| 3 | 2-3 lanes | 1-3 | ≤25 | 2 | 2 | 2 | 1 | 1 | 1 | 1 |
| 4 | 4-5 lanes | 4-5 | ≤25 | 3 | 3 | 3 | 2 | 2 | 1 | 1 |
| 5 | 2-3 lanes | 1-3 | 26-34 ("30") | 3 | 3 | 3 | 2 | 2 | 1 | 1 |
| 6 | 6+ lanes | 6-999 | ≤25 | 4 | 4 | 4 | 3 | 2 | 2 | 1 |
| 7 | 4-5 lanes | 4-5 | 26-34 | 4 | 4 | 4 | 3 | 2 | 2 | 1 |
| 8 | 6+ lanes | 6-999 | 26-34 | 4 | 4 | 4 | 3 | 2 | 2 | 1 |
| 9 | 2-3 lanes | 1-3 | ≥35 | 4 | 4 | 4 | 3 | 3 | 2 | 1 |
| 10 | 4-5 lanes | 4-5 | ≥35 | 4 | 4 | 4 | 3 | 3 | 2 | 1 |
| 11 | 6+ lanes | 6-999 | ≥35 | 4 | 4 | 4 | 4 | 3 | 3 | 1 |

How the code applies the table, per `calculate_lts.sql` [S3]:

- **Residential test.** The residential rows are used when `typeno IN ('72','79') AND numlanes IN (1,2)`. All other links use the non-residential rows.
  - For a residential link up to 65 mph, the result is never worse than LTS 2. The legacy script [S6] notes that this row was "modified to include speed up to 65 to capture everything".
- **Lane field.** The code matches on **`numlanes`**, not `totnumlanes`. It computes `totnumlanes = numlanes + "reversel~4"` but does not use it for the lookup. The legacy script [S6] used `TotNumLanes`. See §6.
- **Off-road trails** are LTS 1 in every row.
- **Dropped links.** The code assigns `-1` when lanes = 0 and `-2` when the facility code is 9, then removes both with `WHERE lts NOT IN (-1,-2)`.
  - Links matching no row get `lts` NULL. That includes a missing speed, a fractional speed between 25 and 26 or between 34 and 35, and a residential link over 65 mph. Because SQL `NULL NOT IN (…)` is not true, those links are also dropped.
  - So the published layer only contains links with LTS 1-4.

We checked that this rule set reproduces the published values. We downloaded the 3,730
directional links in the Princeton bounding box (−74.72, 40.32, −74.60, 40.40) from [S8].
Recomputing LTS from `numlanes`, `vehiclespeed`, `typeno` and `bike_facility` with the
table above matched the published `lts` on **3,730 / 3,730** links.

## 3. `bike_facility` codes

`bike_fac~1` codes from the README [S2] and `bike_facility_lookup.csv` [S4]:

| Code | Meaning [S2] | Lookup column [S4] | Treatment |
|---|---|---|---|
| 0 | No bike facility | `no_facility` | table column "No facility" |
| 1 | Sharrows | `sharrows` | same LTS as no facility |
| 2 | Bike Lane | `bike_lane` | |
| 3 | Buffered Bike Lane | `buffered` | |
| 4 | Multi-use Trail (lookup name: "Multi-use Trail / Off-Road") | `off_road` | always LTS 1 |
| 5 | Signed Bike Route | `signed_route` | same LTS as no facility |
| 6 | Protected Bike Lane | `protected` | |
| 9 | Opposite direction of one-way street | `opposite` | LTS −2 → **link removed** |

- **Codes 7 and 8 are undocumented.** The README says the field takes values "(0-9)" but defines only 0-6 and 9. Under [S3], an unmapped code would fall through to `ELSE -1` and be dropped. We did not verify whether codes 7 or 8 occur in DVRPC's input.
- **The published layer stores names, not codes.** `bike_facility` is a string such as `"Bike Lane"` [S8].
  - Region-wide counts (REST statistics query, 2026-11-30): No Facility 473,073; Multi-use Trail / Off-Road 8,933; Bike Lane 8,311; Signed Bike Route 2,842; Sharrows 2,444; Buffered Bike Lane 1,563; Protected Bike Lane 419.
  - The Princeton bbox contains only No Facility, Multi-use Trail / Off-Road, Bike Lane and Sharrows.
- **Facilities are coded per direction.** In Princeton, 8 roads (same `no`) have different facilities in the two directions, for example a bike lane in one direction only. 24 roads have different LTS in the two directions.

## 4. `typeno` (link type)

`typeno` is the link type from DVRPC's regional travel-demand model network (Visum). It is
documented only partly:

- **72 and 79 = residential.** README [S2]: "Road type code (72, 79 for residential)".
- **0-6, 10-19 and 80-99 are excluded** as "non-road link types" [S3].
- **Every other value is undocumented** in the sources we reviewed. The values present in the region are 7, 8, 21-23, 31-33, 41-43, 51, 52, 61, 62, 71-73, 75, 76 and 79 (REST statistics query).
  - The model's functional-class meaning of each code is **not verified**.
  - In the Princeton extract, every `typeno = 7` link (318 of them) is coded "Multi-use Trail / Off-Road". That is an observation, not a documented definition.
  - In one Princeton case, the two directions of the same `no` carry different `typeno` values (72 and 62).

## 5. Speed sources

From [S5], [S3] and the catalog [S7]:

1. **NJDOT posted speed limits.** These come from the NJDOT Straight Line Diagram speed export, mapped to geometry by SRI and milepost ("Primary" and "Express" route segments only; 99 and 0 excluded).
2. **PennDOT posted speed limits.** These come from an ArcGIS Hub dataset.
3. **Model speed.** This is the Visum field `vcur_prt~2`, described in the catalog as "modeled effective vehicle speeds". The 2021 memo [S10] says effective speed "is based on a road segment's functional classification and area type … meant to represent free flow speed".

How the speeds are combined:

- **Conflation.** Points are placed every 4 m along both networks (EPSG:26918) and matched within **15 m**. Each model link takes the DOT segment with the most matched points, with NJDOT preferred over PennDOT. **There is no minimum overlap threshold**, so a single matched point is enough.
- **Final speed.** The final `vehiclespeed` is `GREATEST(DOT posted speed, model speed)` when both exist, otherwise whichever exists.
  - DVRPC's 2021 rationale [S10]: "err on the side of caution and use the higher speed and therefore a higher LTS".
  - `final_speed_source` records the source: `njdot`, `penndot` or `model`.
  - The README's statement that the source is "penndot or original" is out of date relative to the SQL.
- **Princeton mix.** In the extract, 2,707 links take `njdot` speeds and 1,023 take `model` speeds.
  - Model speeds include non-round values such as 18, 23, 24, 28, 29 and 31 mph, and 0 mph on 53 trail links.
  - Trail links also carry NJDOT highway speeds (35-50 mph), which suggests the 15 m match spills over from adjacent roads. This has no effect for trails, which are always LTS 1.
  - Some residential-type links carry 35-50 mph NJDOT speeds. Whether those speeds are real or spill-over from crossing highways is **not verified**. The residential cap keeps them at LTS 2 regardless.

## 6. Lane counts: a caveat on the published values

- **The network is directional.** Every road appears as two directional links sharing the same `no`. In Princeton, reverse node pairs exist for 3,660 of 3,728 links. `numlanes` is the lane count for one direction: in Princeton, 3,634 links have `numlanes = 1` and `totnumlanes = 2`.
- **The table's lane labels appear to mean total lanes.** In the Mineta Table 4 [S9], which the table reproduces for the no-facility rows, "Street Width" is total lanes. The text explains that LTS 2 in mixed traffic requires "one lane per direction", and that corresponds to the "2-3 lanes" column.
- **The code matches on per-direction lanes.** The current code compares `numlanes` against those labels. As a result, a four-lane undivided road (`numlanes = 2`) is scored in the "2-3 lanes" row.
  - This reading is our inference from [S3], [S6], [S9] and the data. DVRPC does not document it.
- **Effect in Princeton is small.** Re-scoring with `totnumlanes` changes only **22 of 3,730** links, all from LTS 3 to LTS 4. Most Princeton roads have one lane per direction.
- **Decision for the project.** We use the published `lts` as-is and report this as a sensitivity item.

## 7. What the methodology does not model

The Mineta framework [S9] includes the following factors. DVRPC's link-level LTS (§2) does
not:

- **Intersections and crossings.** There are no intersection-approach criteria, such as pocket bike lanes or right-turn lanes (Mineta Tables 5-6), and no unsignalized-crossing criteria (Mineta Tables 7-8).
  - The 2021 DVRPC connectivity analysis [S10] did add turn LTS and turn costs: left turn = 2 × the to-link's LTS, and straight-through = the maximum LTS at the node.
  - Neither `gis-lts-calc` nor the LINK docs mention turns or crossings.
- **On-street parking, bike-lane width, and bike-lane blockage.** These drive Mineta Tables 2-3. They are absent from the lookup.
- **Traffic volume (ADT) and centerline presence.** These are discussed in [S9] and absent here. [S10] notes that volume data were judged too costly to collect region-wide.
- **Slope.** A `slope` field is carried through, but it does not enter the LTS lookup. In 2021 it was used only as a routing cost [S10].
- **Contraflow movement on one-way streets.** Code 9 links are removed, so travel against a one-way street is impossible in the published network.
- **Data quality outside the code.** Facility codes come from DVRPC's Bike Network Inventory, which is updated from user submissions verified by staff (https://dvrpc.github.io/link-docs/contact/changes/). We have not field-checked them for Princeton.

## 8. Data vintage

- **Published layer.** The catalog record [S7] was created on 2026-04-10 and modified on 2026-11-26. No as-of date for the attributes is given.
- **Network export.** The README's example input is `input/bike_network_dec1_2025_link`. That suggests an export dated 2025-12-01 but is **not verified** as the source of the published layer.
- **Legacy script.** The old script [S6] loaded the model version `TIM23_2020_forAnalysis_072920.ver` (TIM 2.3, July 2020).
- **Speed data.** The NJDOT speed CSV is a manual download, and its date is **not verified**.

## 9. Implications for our analysis

1. **Low-stress links.** "Low-stress" means published `lts ∈ {1,2}`. Because every residential link scores at most LTS 2, most neighbourhood streets in Princeton are low-stress by construction.
2. **Upgrade modelling.** Our upgrade model of "this segment becomes LTS ≤ 2" has no facility type behind it. It matches LINK's own assumption: "any improvements you draw on an LTS 3 or 4 road represent a facility that, if built, would reduce the stress level to a 1 or a 2", and "LINK does not recommend facility type" [S1].
   - Cost assumptions are therefore ours. They are not DVRPC's.
3. **Crossings are free.** In a node-link graph built from LTS ≤ 2 links, two low-stress streets that meet an arterial at the same node are connected. Crossing the arterial costs nothing.
   - That overstates baseline connectivity, and it also understates the value of crossing improvements, which we do not model. We must state this limitation.
4. **Directed vs undirected graph.** The network is directed: there are two links per road, the two directions can differ in LTS, and one-way contraflow links are removed.
   - If we build an undirected graph, we must state how directions are merged, for example by taking the maximum LTS of the two directions.
5. **Speed is the main lever.** Speed is the input most likely to misassign LTS, because of the 15 m conflation spill-over and `GREATEST`.
   - Sensitivity checks worth running: (a) rescore with `totnumlanes`; (b) rescore with DOT-only speed where available.
6. **Compatibility.** We do not alter DVRPC's rules. Any rescoring is reported as a sensitivity variant, so that our baseline stays comparable with LINK.
