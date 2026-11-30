# Related Work: DVRPC LINK and Bicycle-Network Optimization

This note places the Princeton Bike Network Optimizer (CEE 420) beside DVRPC's tools and
the academic literature. Sources were retrieved and checked on 2026-11-30. Each claim
carries a URL. Anything we could not confirm is marked **not verified**.
For DVRPC's LTS assignment rules, see `docs/LTS_METHODOLOGY_DVRPC.md`.

## 1. What DVRPC LINK does (verified)

**Purpose.** LINK is "a web-based tool that helps users understand the potential
connectivity benefit of improving or building new bicycle or pedestrian facilities." Users
"draw or upload locations of potential … improvements to view the resulting connected areas
and the estimated number of connected people, jobs, services, and other amenities"
(https://dvrpc.github.io/link-docs/). DVRPC announced its release on 2025-01-24
(https://www.dvrpc.org/news/2025/new-tool-highlights-connectivity-benefits).

**Method: islands of connectivity.** Low-stress (LTS 1-2) streets form "islands" separated
by higher-stress roads. A drawn segment is credited with the people, jobs and other
attributes in the islands it touches, "along with the people who actually live along the
segment" (https://dvrpc.github.io/link-docs/how-it-works/islands/). The backend code
(https://github.com/dvrpc/LTS_island_connectivity, file
`lts_island_connectivity/connections.py`) implements this as follows:

1. Buffer the study segment by 30 m (`__buffer_study_segment`, default `distance=30`, "30m (100 ft)").
2. Select every precomputed low-stress island that intersects the buffer (`__generate_proximate_islands`).
3. Form a "blob": the islands buffered by 100 (map units), unioned with the segment buffer (`__generate_proximate_blobs`). Parking lots and school or park parcels are also folded in.
4. Sum the attributes inside the blob.
   - Polygon attributes such as census population are area-weighted and rounded to the nearest 100 (`int(round(sum_poly, -2))`).
   - Point attributes such as stations and essential services are counted.
5. If the connected islands exceed 300 miles, use a 15-minute bikeshed/isochrone instead (`__decide_scope(mileage=300)`, `__create_isochrone(travel_time=15)`). The docs describe the same rule (https://dvrpc.github.io/link-docs/getting-started/Interpreting-the-results/).

**Outputs.** Each study reports (Interpreting-the-results page):

- miles of low-stress islands
- total population and nine population subgroups (disabled, ethnic minority, female, foreign-born, limited English, low-income, older adults, racial minority, youth)
- jobs (LODES 8)
- nearby Circuit Trails, essential services and rail stations
- bicyclist and pedestrian crashes within the segment buffer (last 5 years)

Results can be downloaded as CSV or GeoJSON, or shared as a public page
(https://dvrpc.github.io/link-docs/getting-started/download-and-use/).

**Single vs combined segments.** Segments can be analyzed one at a time or combined. A
combined run gives "the combined connectivity benefit, assuming all facilities are
implemented" (https://dvrpc.github.io/link-docs/getting-started/analyzing-multiple-segments/).
The docs warn that summing separately run segments "is useful for prioritization, but should
not be used to aggregate, or it will include double counting"
(https://dvrpc.github.io/link-docs/how-it-works/sidewalk/).

**Upgrade assumption.** "LINK assumes that any improvements you draw on an LTS 3 or 4 road
represent a facility that, if built, would reduce the stress level to a 1 or a 2", and "LINK
does not recommend facility type" (https://dvrpc.github.io/link-docs/how-it-works/lts/).

**Regional Connectivity Analysis.** "DVRPC ran the tool on all LTS 3 and 4 roads in the
region." Roads were first cut into pieces by dissolving on lanes, speed, type, LTS score,
bike facilities and county. Each piece's attributes are those "along the segment, but also
within the low-stress islands accessible from that segment"
(https://catalog.dvrpc.org/dataset/level-of-traffic-stress-lts-regional-connectivity-analysis).

- The web map is a JavaScript app (https://cloud.dvrpc.org/webmaps/link/regional-connectivity-analysis). Its embedded help text, read from the app bundle, says symbology "is created dynamically using quantile breaks, depending on the current County and attribute selected", and that "ONLY LTS 3 and 4 segments" are shown.
- The layer `lts_v3_regional_analysis` has these fields: `seg_name`, `network_type`, `highest_comfort_level`, `miles`, `total_pop`, the nine subgroups, `total_jobs` and `co_name` (https://arcgis.dvrpc.org/portal/rest/services/transportation/lts_v3_regional_analysis/FeatureServer/0?f=json).

**Data vintages.** The two documentation pages disagree.

- The Sources page lists ACS 2020-2024, LODES 8 (2020), NJDOT/PennDOT crashes 2019-2023, and transit 2023 (https://dvrpc.github.io/link-docs/data/sources/).
- The Interpreting-the-results page still says ACS 2017-2021.

**Predecessor: the 2021 DVRPC Bicycle LTS and Connectivity Analysis.** This was Phase 3 of
PM 17012 (https://www.dvrpc.org/webmaps/bike-lts/pdf/BikeStressDocumentation_phase3_11-10-21.pdf;
product page https://www.dvrpc.org/Products/WEB20036).

- **Method.** It computed shortest paths between census-block centroids on a network with LTS 4 removed. It then ranked LTS 3 segments by how many shortest paths used them, with variants for trails, transit, schools and equity (IPD) weighting.
- **Stated caveat.** "the number of connections enabled by each segment is based on every LTS 3 road being part of the low-stress network. It would be impossible to make improvements to all LTS 3 roads at the same time. Therefore, these results serve to rank LTS 3 roads by their relative potential impact."
- **Study area.** The memo describes a Southeastern Pennsylvania working group and a "five-county study area". Whether Mercer County, NJ (Princeton) was covered is **not verified**.

## 2. What LINK does not do (as far as the public record shows)

- **No portfolio selection under a budget, and no optimization.**
  - No LINK documentation page we read mentions cost, budget or optimization.
  - The 2025 release note describes "data-driven insights for prioritizing projects" but no automatic selection.
  - The production front-end bundle (`/webmaps/link/static/js/main.ebc51768.js`, about 2.3 MB) contains 0 occurrences of "budget", "optimi" or "cost".
  - The backend's `StudySegment` class evaluates the geometry a user supplies.
  - Users choose segments. LINK scores them.
  - DVRPC may have internal tools that are not public: **not verified**.
- **No cost data.** LINK has no construction cost, segment length cost, or benefit-per-dollar output.
- **No marginal or interaction-aware benefit.**
  - The Regional Analysis scores each LTS 3/4 piece in isolation, against today's network.
  - The 2021 ranking scored each LTS 3 segment as if all LTS 3 roads were already improved.
  - Neither accounts for complementarity (two gaps that only pay off together) or redundancy (two gaps that connect the same islands). The LINK docs themselves warn about double counting.
- **Gross, not incremental, totals.** As far as we can read the code, the reported totals cover everything inside the connected islands. They do not report a before-and-after difference in origin-destination connectivity.
  - A segment touching one large island is credited with that whole island's population, even if it joins nothing new. This is our reading of `connections.py`; DVRPC does not state it as a limitation.
- **No origin-destination path metric with a detour limit.** LINK's island scoring in `connections.py` uses no O-D shortest paths, and the backend README lists pgRouting "for isochrone creation". How the precomputed islands are built (from the repo's Makefile) is **not verified**. The 2021 analysis did use shortest paths.
- **No intersection or crossing stress.** See `LTS_METHODOLOGY_DVRPC.md` §7.

## 3. How our project differs

| Aspect | LINK / DVRPC | Princeton Bike Network Optimizer |
|---|---|---|
| Question | "What does *this* drawn project connect?" | "Which *set* of upgrades should we fund under budget B?" |
| Candidate generation | User draws or uploads; regional run scores every LTS 3/4 piece | All LTS 3/4 segments in Princeton (`config/study_area.yaml`: investment buffer 50 m around the municipal boundary) |
| Benefit metric | Gross people/jobs/services in touched islands (area-weighted) | Low-stress (LTS 1-2) connectivity between destination pairs, recomputed for the whole portfolio |
| Interactions | Ignored, or all-at-once (combined study) | Modelled by the integer program (portfolio-level objective) |
| Cost / budget | None | Explicit hypothetical costs and budget constraint |
| Comparison | None built in | Baselines: shortest-gap-first, 2017 Princeton Bicycle Mobility Plan, random |
| Interface | Web map + CSV/GeoJSON | Map dashboard + LLM tool-calling planning assistant |
| Data | DVRPC LTS network (same source) | Same DVRPC LTS layer, plus the Regional Analysis layer as a reference |

Our upgrade assumption (LTS 3/4 → LTS ≤ 2, facility type unspecified) follows LINK's. Our
results can therefore be checked against LINK's regional per-segment scores for Princeton.

## 4. Academic literature (each item verified by DOI or publisher page)

**LTS foundations**

- **Mekuria, M. C., Furth, P. G., & Nixon, H. (2012). *Low-Stress Bicycling and Network Connectivity*. MTI Report 11-19 (CA-MTI-12-1005), Mineta Transportation Institute, San José State University.** https://transweb.sjsu.edu/research/Low-Stress-Bicycling-and-Network-Connectivity
  - Defines LTS 1-4 and the "islands" picture.
  - Two points are "connected" at a given LTS if a path on links within that stress level exists that is no more than 25% longer than the most direct path.
  - San José case study: 4.7% of work trips up to 6 miles are connected at LTS 2 at baseline, and that share "would almost triple" with a 32-mile slate of improvements.
- **Furth, P. G., Mekuria, M. C., & Nixon, H. (2016). Network Connectivity for Low-Stress Bicycling. *Transportation Research Record* 2587(1):41-49.** https://doi.org/10.3141/2587-06
  - Peer-reviewed version.
  - Proposes the fraction of demand-weighted O-D pairs connected without high stress or excessive detour as a network measure.
- **Lowry, M. B., Furth, P., & Hadden-Loh, T. (2016). Prioritizing new bicycle facilities to improve low-stress network connectivity. *Transportation Research Part A* 86:124-140.** https://doi.org/10.1016/j.tra.2016.02.003
  - This is the method DVRPC's LTS table is adapted from.
  - Per DVRPC's summary (2021 memo above), it covers MRS-based stress factors, a "percent of residents that can reach a majority of important destinations" metric, and a weighted-centrality link-importance measure. We did not read the full text.

**Network design and gap-closing optimization**

- **Mesbah, M., Thompson, R., & Moridpour, S. (2012). Bilevel Optimization Approach to Design of Network of Bike Lanes. *Transportation Research Record* 2284(1):21-28.** https://doi.org/10.3141/2284-03
  - Bilevel program choosing links for bike lanes. The upper level weighs cyclist and car-user benefits; the lower level models traffic and bike demand.
- **Natera Orozco, L. G., Battiston, F., Iñiguez, G., & Szell, M. (2020). Data-driven strategies for optimal bicycle network growth. *Royal Society Open Science* 7(12):201130.** https://doi.org/10.1098/rsos.201130
  - Finds that real bicycle networks are "hundreds of disconnected patches".
  - Uses greedy algorithms to add "the most critical missing links", so that "small but focused investments" raise connectedness and directness "given a limited budget".
- **Olmos, L. E., Tadeo, M. S., Vlachogiannis, D., et al. (2020). A data science framework for planning the growth of bicycle infrastructures. *Transportation Research Part C* 115:102640.** https://doi.org/10.1016/j.trc.2020.102640
  - Uses phone-based travel demand plus percolation theory to "prioritize paths with high potential demand that benefit overall connectivity". Case study: Bogotá.
- **Lim, J., Dalmeijer, K., Guhathakurta, S., & Van Hentenryck, P. (2022). The Bicycle Network Improvement Problem. *Journal of Transportation Engineering, Part A: Systems* 148(11):04022095.** https://doi.org/10.1061/JTEPBS.0000742 (arXiv: https://arxiv.org/abs/2107.04451)
  - The closest prior work to ours.
  - It "find[s] the best way to improve the safety of a bicycle network for a given budget". It is a mixed-integer linear program over O-D pairs, minimizing a piecewise-linear penalty on route deviations and solved with Benders decomposition, with a Midtown Atlanta case study.
  - It also treats sequential improvements and uneven costs.
- **Szell, M., Mimar, S., Perlman, T., Ghoshal, G., & Sinatra, R. (2022). Growing urban bicycle networks. *Scientific Reports* 12:6765.** https://doi.org/10.1038/s41598-022-10783-y
  - Synthetic network growth in 62 cities. Finds "initially decreasing returns on investment until a critical threshold".
- **Ospina, J. P., Duque, J. C., Botero-Fernández, V., & Montoya, A. (2022). The maximal covering bicycle network design problem. *Transportation Research Part A* 159:222-236.** https://doi.org/10.1016/j.tra.2022.02.004
  - Title and metadata verified. Details of the formulation are **not verified** (we could not read the abstract).

## 5. Claims we can and cannot make about novelty

**We can say (with the citations above):**

1. DVRPC's public LINK tool scores user-supplied or individually pre-segmented projects. It does not select a budget-constrained portfolio, model costs, or run an optimizer (LINK docs, release note, front-end bundle, backend `connections.py`).
2. DVRPC's published prioritizations are rankings of individual segments. That covers the 2021 LTS 3 shortest-path ranking and the Regional Connectivity Analysis. DVRPC itself notes that they assume either all-LTS-3-improved or isolated evaluation, and that summed individual results double count.
3. Our project adds four things on top of DVRPC's LTS data for Princeton:
   - portfolio-level, interaction-aware selection under an explicit budget (integer program)
   - comparison against named baselines, including the municipality's 2017 plan
   - an O-D-based low-stress connectivity metric
   - a conversational planning interface

**We cannot say:**

1. That budget-constrained optimization of bicycle-network upgrades is new. Mesbah et al. (2012), Lim et al. (2022), Natera Orozco et al. (2020) and Ospina et al. (2022) all address it. Lim et al. is essentially the same problem class (MILP, budget, O-D connectivity with a safety layer).
2. That DVRPC has never optimized portfolios internally. We can only say no public documentation shows it.
3. That our connectivity numbers are directly comparable to LINK's. LINK reports gross population and jobs in touched islands. We measure O-D connectivity.
4. That we are the first to analyze low-stress connectivity in Princeton. **Not verified**: we have not reviewed whether the 2017 Princeton Bicycle Mobility Plan or other local studies used LTS.
5. Anything about real-world costs or facility feasibility. Like LINK, we assume an unspecified facility that lowers LTS to ≤ 2.

**Suggested framing:** "An applied, reproducible integration of DVRPC's LTS network with a
budget-constrained portfolio optimizer (in the tradition of Lim et al. 2022 and Natera Orozco
et al. 2020), evaluated against planning baselines for Princeton, NJ, and exposed through a
map and LLM assistant. It complements LINK's per-project scoring rather than replacing it."
