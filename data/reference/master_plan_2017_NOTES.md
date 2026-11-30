# Princeton Bicycle Mobility Plan (2017): extraction notes

Source: `data/raw/princeton_bicycle_mobility_plan_2017.pdf` (122 PDF pages; the running header reads "Princeton Bicycle Master Plan" / BMP).
Output: `data/reference/master_plan_2017_proposals.csv` (132 rows).

**Page convention.** `PDFnn` is the 1-based PDF page index. `pNN` is the page number printed in the plan. For the body of the plan, printed = PDF − 8. For example, Map 7 is on PDF89 = p81.

## 1. Plan structure

| Ch. | Title | Printed pages | PDF pages |
|---|---|---|---|
| – | Introduction (0.1 Developing the BMP, 0.2 How it will be used) | 2–3 | 10–11 |
| 01 | Planning Context and Goals (geography, demographics, policies/previous studies) | 4–11 | 12–19 |
| 02 | Developing the Vision (outreach, survey, Wikimap, **2.5 Goals/Metrics**) | 12–27 | 20–35 |
| 03 | Why Bicycling in Princeton (safety, equity, economics, health, environment) | 28–35 | 36–43 |
| 04 | Bicycling in Princeton Today (crashes, LTS, **4.4 existing bicycle paths**, parking) | 36–57 | 44–65 |
| 05 | Bicycle Facility Design (on-street, boulevards, shared-use paths, intersections, wayfinding) | 58–75 | 66–83 |
| **06** | **Bicycle Network: the recommendations** | **76–93** | **84–101** |
| 07 | Bicycle Parking | 94–101 | 102–109 |
| 08 | Programs and Policies | 102–111 | 110–119 |

The PDF ends with the Chapter 8 pages and the back cover. **Appendices A–E are not included.** Several of them would have been the primary sources for this task:
- Appendix C: segment-by-segment corridor narrative (cited on PDF88/p80).
- Appendix D: "improvements listed by corridor and facility type in the table" (cited on PDF98/p90).
- Appendix E: Nassau Street separated-bike-lane alternatives (cited on PDF98/p90).

There is therefore **no corridor recommendation table in this PDF**. The corridor list was transcribed from the network maps.

### Pages that hold the recommendations
- **PDF84–87 (p76–79)**, section 6.1: how the network and facility types were chosen. Map 6 (desire lines and LTS) is on PDF86/p78. Figure 6.1 (trade-offs) is on PDF87/p79.
- **PDF88 (p80)**, section 6.2: **Table 6.1, Total Mileage of Proposed Bicycle Network (by type)**. Also covers D&R Canal Trail improvements (continues on PDF90/p82).
- **PDF89 (p81)**: **Map 07, Proposed Bicycle Network** (whole municipality).
- **PDF90 (p82)**: North Harrison Street road diet (Clearview Ave to Terhune Rd), with existing and proposed cross-sections.
- **PDF91 (p83)**: **Map 08, Proposed Bicycle Network: Central Core**.
- **PDF92–93 (p84–85)**: Prospect Avenue corridor (bicycle boulevard plus a long-term shared street).
- **PDF94–95 (p86–87)**, section 6.3: impact on stress level. Figures 6.2/6.3 and Map 9 (Proposed Network LTS).
- **PDF96–98 (p88–90)**, section 6.4: Implementation and **Project Prioritization**, potential trade-offs, the priority-project list, and **Table 6.2, Order-of-Magnitude Costs**.
- **PDF97 (p89)**: "The Princeton Wiggle" (downtown bike-boulevard alternative).
- **PDF98–100 (p90–92)**: network gaps: Nassau Street, Witherspoon Street, and the Hamilton Avenue corridor.

## 2. Table 6.1 (PDF88/p80), verbatim

| Facility Type | Length (miles) | % of Network |
|---|---|---|
| Improved Shared-Use Path | 18.7 | 28% |
| New Shared-Use Path | 10.9 | 16% |
| Separated Bicycle Lane | 0.4 | 1% |
| Bicycle Lane | 9.0 | 13% |
| Bicycle Lane + Shared-Use Path | 0.9 | 1% |
| Bicycle Lane + Shared-Lane Markings | 0.4 | 1% |
| Bicycle Boulevard | 12.1 | 18% |
| Shared-Lane Markings | 2.2 | 3% |
| Enhanced Shared-Lane Markings | 3.9 | 6% |
| Pipeline Recreational Trail | 7.5 | 11% |
| Complete Street Corridor Plan | 1.1 | 2% |
| **TOTAL** | **67.0** | 100% |

The plan says the network is "a long-term vision ... that can be implemented incrementally over time" (PDF84/p76). The network is "conceptual in nature"; detailed design happens project by project (PDF96/p88).

## 3. Prioritization scheme (PDF96/p88 and PDF98/p90)

The plan has **no numbered tiers or phases**. Its scheme has four parts.

**Two drivers of prioritization (PDF96/p88):**
> "Two factors should help drive project prioritization:
> - Build out the network around projects already identified in the Municipality's six-year capital program
> - Target projects that improve access to schools and major activity hubs (downtown, Princeton Shopping Center, train station, D&R Canal)"
>
> "Through these strategies, Princeton can create an initial core that improves bicycle mobility to major destinations. Over time, additional links can be added..."

**Mix of project types (PDF96/p88):**
> "Priority projects include a mix of both low hanging and more transformative projects. Low hanging fruit, such as bicycle boulevard improvements, restriping, or enhancements to existing paths can be implemented relatively quickly and at lower cost. Transformative projects, such as the proposed Nassau Street Complete Street Plan and Harrison Street road diet, require more substantial investment..."

**Priority projects for an initial core network (PDF98/p90), as listed:**
1. Hodge Road/Hamilton Avenue (Elm Road to NJ Route 27)
2. Prospect Avenue (NJ Route 27 to Washington Road)
3. Walnut Lane/Chestnut Street/Olden Street (Terhune Road to Princeton Station)
4. Terhune Road (Walnut Lane to Harrison Street)
5. Harrison Street (Terhune Road to Hamilton Avenue)
6. Franklin Avenue (Walnut Lane to Leavitt Lane)
7. Leavitt Lane (Franklin Avenue to Hamilton Avenue)
8. Guyot Avenue/Path (Walnut Lane to John Street)
9. Nassau Street (US 206 to Harrison St)
10. Elm Road / Lovers Lane (Mountain Avenue to Mercer Street)
11. Johnson Trolley Path (Elm Road to Rosedale Road)

The numbering above is ours; the plan lists these as bullets. In the CSV, `priority` contains "Priority project (p90): <corridor>" for every map segment on one of these corridors.
- 35 rows carry a priority label.
- Where a segment's membership is our inference rather than explicit, the label ends with "[membership inferred]". Examples: Cleveland Lane/Lafayette Road as the Elm Road end of Hodge Road, Snowden Lane as the NJ 27 end of Hamilton Avenue, and the Roper Lane and campus links toward the station.

**Near-term vs long-term wording (PDF94/p86, PDF100/p92):**
- Nassau Street is "a critical gap in the low-stress network in the near-term", to be addressed by a Complete Street Corridor Plan.
- Hamilton Avenue corridor: "In the near-term, the proposed enhanced shared-lane markings" with bike lanes in the long term.
- Witherspoon Street: on-road bike lanes as the corridor evolves.
- Prospect Avenue between Washington Road and Murray Place: "long-term vision ... shared street" (PDF92/p84).

**Potential trade-offs listed (PDF96/p88):**
- Speed-limit reduction: all bicycle boulevards (20 mph), NJ Route 27, Snowden Lane/Van Dyke Road, Washington Road.
- On-street parking impacts: Harrison Street (Prospect Ave to Carnegie Lake), Hodge Road (Library Place to US 206), Library Place (Hodge Rd to Mercer St), Mercer Street (Library Place to Lovers Lane), NJ Route 27 (Washington Rd to US 206), Riverside Drive (NJ 27 to Prospect Ave; southbound side only).
- Right-of-way impacts: minor, for widened or new shared-use paths.

**Order-of-magnitude costs, Table 6.2 (PDF98/p90), per lane-mile:**
| Facility | Cost |
|---|---|
| Shared-use path | $578,800 |
| Standard bike lane | $13,200 ($145,200 with green paint) |
| Buffered lane | $15,100 ($147,100 with green paint) |
| Separated lane | $41,500 ($173,500 with green paint) |
| Shared-lane markings | $6,600 |
| Green-box shared-lane markings | $11,900 |
| Enhanced shared-lane markings | $22,600 ($138,600 with green paint) |

## 4. Goals and priority destinations

**Vision (Ch. 2).** A town where users of all ages and abilities can safely and comfortably ride.

**Goals (PDF34/p26):**
1. Policy: advance the Complete Streets Policy and Master Plan.
2. Safety: prioritize those with limited options, including school-age children.
3. Accessibility and Comfort: a low-stress network for all ages and abilities.
4. Connectivity and Convenience: a core network connecting schools, offices, the public library, parks, local shopping and neighborhoods, and the region.
5. Mobility: short local trips; relieve downtown congestion and parking.
6. Health.
7. Equity and Social Justice.
8. Awareness and Mutual Respect.
9. Process and Implementation.

**Metrics (PDF34/p26):**
- One new bike facility project every year.
- Double the number of students biking to school within 5 years.
- All residents within ½ mile of a low-stress facility in 5 years, and within ¼ mile in 10 years.
- Double bike-to-work by 2025.
- Annual bike counts.
- Bike share by 2017.
- A Vision Zero initiative.
- Double downtown bike parking in 5 years.
- Silver Bicycle Friendly Community status.

**Design target.** LTS 1 for the whole network, aimed at the ~60% "interested but concerned" population and children aged 12–18 (PDF85/p77).

**Key destinations the network must link (PDF84/p76):**
- Schools
- The downtown core
- Princeton University
- The library
- Parks and regional trails
- The Princeton train station
- Princeton Shopping Center

The prioritization text repeats this list as schools plus the downtown, Princeton Shopping Center, the train station and the D&R Canal (PDF96/p88).

## 5. How the CSV was built

1. **Text.** All 122 pages were extracted with pdfplumber, and the Chapter 6 text was read in full. Chapter 6 is real text, not scanned images. The text gives the priority list, the trade-off lists and the named-corridor narratives, but no per-segment table.
2. **Maps.** Map 7 and Map 8 are vector drawings. Each legend symbol uses a distinct stroke recipe (casing colour, inner colour, dash/dot overlay), so every facility polyline on the map could be classified by style. For example, a bicycle boulevard is an orange line with a white dotted overlay, and a new shared-use path is a blue line with a dashed overlay.
3. **Georeferencing.** Map 7 was georeferenced with an affine fit (ICP) of the drawn municipal boundary to the OSM Princeton boundary (`data/raw/princeton_boundary.geojson`); the median residual is about 7–12 m. Map 8 was tied to Map 7 exactly through the shared boundary path.
4. **Street names.** Each polyline was matched to named OSM streets (`data/raw/osm_network.graphml`). From/to limits were taken from the cross streets at the ends of each run.
5. **Visual check.** Labelled renders of both maps were reviewed (renders and code are in the scratchpad folder, see the end of this file).
6. **Cross-check against Table 6.1.** Map-measured totals agree closely with the table:

| Type | Map-measured (mi) | Table 6.1 (mi) |
|---|---|---|
| Bicycle boulevard | 11.9 | 12.1 |
| Bicycle lane | 8.4 | 9.0 |
| Improved + new shared-use path | 30.3 | 29.6 |
| Shared-lane markings | 2.3 | 2.2 |
| Enhanced shared-lane markings | 4.0 | 3.9 |
| Complete Street Corridor Plan | 1.08 | 1.1 |
| Separated bicycle lane | 0.47 | 0.4 |
| Bicycle lane + path | 0.88 | 0.9 |
| Pipeline trail | 7.3 | 7.5 |

   The one mismatch is **Bicycle Lane + Shared-Lane Markings: 1.05 mi on the map vs 0.4 mi in the table.** Improved vs new shared-use path also splits differently: 17.9/12.5 mi on the map vs 18.7/10.9 mi in the table.
7. **`plan_length_miles` is left blank on every row.** The plan states no per-segment lengths; those were in the missing Appendix D. Each map row's `notes` gives an approximate map-measured length instead, clearly labelled as not plan-stated.
8. **Facility categories.**

| Plan type | `facility_category` |
|---|---|
| Bicycle Lane | `bike_lane` |
| Bicycle Lane + Path, Bicycle Lane + Shared Lane | `bike_lane` (the combination is kept in `proposed_facility`) |
| Washington Road "Buffered Bicycle Lane" callout | `buffered_lane` |
| North Harrison Street road diet (separated NB / buffered SB) | `protected_lane` |
| Shared-Lane Markings and Enhanced Shared Markings | `shared_lane_sharrow` |
| Improved and New Shared-Use Path, D&R Canal "double track" | `shared_use_path` |
| Complete Street Corridor Plan (Nassau St) | `other` |
| Pipeline Recreational Trail (off-road recreational) | `other` |
| Prospect Ave long-term shared street | `other` |

9. **Confidence.**
   - **High:** the style classification and OSM street match are unambiguous and the item is corroborated by text or is a clear, long segment.
   - **Medium:** map-only items, or items with inferred limits.
   - **Low:** unnamed or off-street alignments, campus paths, and tiny stubs.

## 6. Counts of proposals (rows) by category

| facility_category | rows | map-measured mi (approx.) |
|---|---|---|
| shared_use_path | 48 (29 improved, 18 new, 1 text-only D&R Canal) | 30.1 |
| bike_boulevard | 40 | 11.3 |
| bike_lane | 19 (10 plain, 4 lane + path, 3 lane + shared lane, 2 text-only long-term) | 9.6 |
| shared_lane_sharrow | 19 (12 enhanced, 7 standard) | 6.1 |
| other | 4 (Nassau Complete Street Plan, 2 Pipeline Trail rows, Prospect Ave shared street) | 8.3 |
| buffered_lane | 1 (Washington Road) | 0.67 |
| protected_lane | 1 (North Harrison Street) | 0.47 |
| advisory_lane, signed_route | 0 | – |
| **Total** | **132** (129 map_transcription, 3 text) | – |

The rows are mostly one per street, split at the legend-style changes drawn on the map. The plan's own corridor segmentation (Appendix D) was not available.

Confidence: 80 high, 40 medium, 12 low.

## 7. Limitations and ambiguities

- **Appendices C/D/E are missing.** Segment limits are therefore inferred from the drawn line ends and OSM cross streets, not from a plan table. The plan may have grouped streets into different corridors; the priority list hints at its corridor naming.
- **Map vs text conflicts:**
  - Mount Lucas Road paths are "new" in the text (PDF94/p86) but "improved" on the map.
  - Stockton Street (US 206) from Lovers Lane to Bayard Lane is NEW on Map 7 and IMPROVED on Map 8.
  - Prospect Avenue from Washington Road to Murray Place is drawn as a bicycle boulevard, but the text gives a long-term shared street.
  - The Washington Road lane is drawn with the plain Bicycle Lane symbol but labelled "Buffered Bicycle Lane".
  - Hulfish Street is named in the "Wiggle" bike-boulevard route but drawn as Enhanced Shared Markings.
- **Map-only items (no text mention).** These are medium or low confidence:
  - Bicycle boulevards: the many local streets (Harris Rd, Clay St, Edgerstoune Rd, Winant Rd, Olden Ln/Battle Rd/College Rd, Princeton Ave/Broadmead/Lake Ln, Elm Drive on campus, eastern Terhune Rd, Mansgrove Rd, Littlebrook/Tyson/Poe).
  - Shared-use paths: most path segments.
  - Unnamed connectors: the Princeton High School link, Community Park School link, Terhune Rd–River Rd path, Bunn Dr–Van Dyke Rd path, and campus paths.
- **Tiny pieces.** Some very short pieces (<0.05 mi), probably cartographic connectors, are kept as low-confidence rows: Breckridge Rd stub, Spruce Circle, Mansgrove stubs, and the Mercer/Quaker connector. One 0.01 mi Shared-Lane-Markings sliver on Nassau St at Harrison St was dropped.
- **Map 8 artifact.** Map 8 contains a hidden or clipped pipeline-style path through the core (Terhune Rd–Valley Rd–Mountain Ave) that is not visible on the rendered page. It was ignored.
- **Lines extending past the municipal boundary.** Some proposed lines extend beyond Princeton: Great Road and Cherry Hill Road north, River Road toward Rocky Hill, US 206/Mercer Road toward Lawrence, Rosedale Road west, and the Dinky path to Princeton Junction. Map-measured lengths include those extensions.
- **Private-road and campus names.** Street names follow OSM. "Rollingmead" in OSM is "Rollingmead Street" in the plan text. Campus paths (Elm Drive, McCosh Walk, Tilghman Walk) are Princeton University private ways.
- **Intersection improvements are not in the CSV.** Maps 7/8 show point treatments: roundabout, RRFB, HAWK, bike box, crosswalk enhancements and traffic signal. Examples include RRFBs on Great Road and US 206/Mercer Road, a HAWK on Rosedale Road, roundabouts on Mount Lucas Road/Community Park, crosswalk enhancements on Valley Road, and a bike box on Washington Road at the canal. Program and policy recommendations (Ch. 8) and parking recommendations (Ch. 7) were also left out.

## 8. Existing facilities reported in the plan (as of 2017)

| Facility | Type | Plan description | Page |
|---|---|---|---|
| NJ Route 27 (Nassau St), Harrison Street, Witherspoon Street, Paul Robeson Pl/Wiggins St/Hamilton Ave | Shared-lane markings (sharrows) | Network implemented by the former Township/Borough with NJDOT and Mercer County after the 2010 PBAC sharrows report | PDF18/p10 |
| D&R Canal Trail | Off-road trail (dirt/crushed gravel/aggregate, unlit) | 77-mile regional trail; at-grade crossings at Harrison St, Washington Rd, Alexander Rd, Quaker Rd | PDF57/p49 |
| Alexander Street/Road path | Sidepath (asphalt, 5–6 ft) | 0.8 mi, Train Station/University to D&R Canal, eastbound side | PDF59/p51 |
| Quaker Road sidepath | Sidepath (dirt/gravel) | 1.4 mi, D&R Canal to near Mercer Rd | PDF59/p51 |
| Mercer Road sidepath | Sidepath (narrow, uneven) | 1.4 mi, Lovers Lane to Hale Drive | PDF59/p51 |
| Rt 206 – Stockton Street sidepath | Sidepath (asphalt, 5–6 ft) | 0.6 mi, US 206 southbound, Cambelton Rd to Edgerstoune Rd | PDF59/p51 |
| Rosedale Road sidepath | Sidepath (asphalt) | 1.5 mi, Elm Road to Province Line Road | PDF59/p51 |
| Rt 206 – State Road sidepath | Sidepath (asphalt) | 0.57 mi, Cherry Hill Rd to Mountain Ave, then northbound side to Community Park South | PDF59/p51 |
| Mountain Avenue | Sidepath | Mentioned as connected to the Rt 206 – State Road path | PDF59/p51 |
| Guyot Avenue path | Path (asphalt) | 0.22 mi, neighborhoods to High School/Middle School/Community Park | PDF63/p55 |
| Elm Road/Great Road sidepath | Sidepath (asphalt, not continuous) | 2 mi northbound, US 206 to mid-block before Drakes Corner Rd; 0.3 mi concrete sidewalk-like segment between Cleveland Ln and Westerly Rd | PDF63/p55 |
| Mt. Lucas Road sidepath | Sidepath (asphalt) | ~1.1 mi, Terhune Rd to Ewing St, then to north of Stuart Rd; resumes ~0.47 mi to Princeton Ave | PDF63/p55 |
| Bunn Drive sidepath | Sidepath (asphalt) | 1.25 mi, NE neighborhoods to Princeton Shopping Center | PDF63/p55 |
| Path from Elm Road to Johnson Park School; Trolley Track Trail (Institute Woods); Province Line Road bike/ped bridge over Stony Brook; Cherry Valley Road sidepath terminus | Paths (photo captions) | Condition notes only | PDF61–62/p53–54 |

The plan reports **no existing conventional on-street bike lanes** in Princeton. It notes the lack of dedicated bicycle facilities as a key barrier (PDF10/p2; PDF51/p43).

## 9. Reproducibility

Scratch scripts and intermediate files are in `/tmp/claude-0/-home-user-CEE420-Final/09aea27c-b57c-534b-8489-cd04b898b7d0/scratchpad/plan2017/`. That folder is not durable.

| File | What it does / holds |
|---|---|
| `extract.py` | Text dump |
| `georef.py`, `georef91.py` | Affine fits |
| `feats.py` | Style-classified, georeferenced polylines; output `feats.gpkg`, layers `p89`/`p91`, EPSG:32618 |
| `name.py` | OSM name matching |
| `runs_p89.csv` | Per-street runs |
| `build.py` | Builds the CSV |
| `p89_labeled.png`, `tile89_*.png`, `tile91_*.png` | Labelled map renders |
