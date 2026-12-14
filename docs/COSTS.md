# Illustrative Unit Costs for Bicycle Interventions

> **These are illustrative planning-level figures, not municipal construction estimates.**
> They come from national, other-state and older local planning documents plus NJDOT
> typical unit prices. They are **not** Princeton bid prices or engineer's estimates. Real
> projects in Princeton can cost several times more (see the Cherry Hill Road example
> below). The optimizer's primary budget is **length (km upgraded)**. The dollar mode
> (`config/costs.yaml`) exists only to show the order of magnitude of a portfolio's cost
> and how that changes the ranking.

Reference year: **2025 USD**. Sources accessed 2026-11-30.

## 1. Units and conventions

| Item | Unit |
|---|---|
| On-street types (painted, buffered, separated, advisory, boulevard) | USD per **centerline km** of street, treatment on **both sides / both directions** |
| Shared-use path | USD per km of **one** 10-ft two-way asphalt path |
| Crossing treatment | USD per intersection or crossing location |

- **Low**: construction items only, in the best case. Examples are installation alongside resurfacing, no removal of existing markings, and street width already available.
- **Medium**: the typical case. Items + partial re-layout + **25%** allowance for mobilization, traffic control (MPT) and contingency.
- **High**: full re-layout or premium materials (green paint, concrete) + **40%** allowance, or the upper end of current published ranges, whichever governs. The 40% follows the MnDOT high-range contingency. San Antonio's mobilization 15% + contingency 20% + traffic control 5% also sums to 40%. The 25% for medium is our interpolation.
- To convert per km to per mile, multiply by 1.609344.

## 2. Inflation adjustment

| Index | Base-year value | 2025 value | Factor to 2025 |
|---|---|---|---|
| FHWA NHCCI (annual mean of 4 quarters, 2003Q1 = 1.0) | 2012: 1.6016 · 2017: 1.6745 · 2022: 2.6014 · 2024: 3.2369 | 3.2254 | 2012: **2.014** · 2017: **1.926** · 2022: **1.240** · 2024: 0.996 |
| BLS CPI-U (CPIAUCNS, annual average) | 2012: 229.594 · 2017: 245.120 · 2022: 292.655 · 2024: 313.689 | 321.943 (mean of the 11 published months) | 2012: **1.402** · 2017: **1.313** · 2022: **1.100** · 2024: 1.026 |

- NHCCI data: the official quarterly series from U.S. DOT open data, resource `r94d-n4f9` (`https://data.transportation.gov/resource/r94d-n4f9.csv`). CPI data: FRED series `CPIAUCNS`.
- **NHCCI is the primary index.** It is the highway-construction index FHWA publishes. However, it is dominated by grading, bridge and concrete work. It rose about 57% from 2021 to 2025, while CPI rose about 19% over the same years. For paint-and-sign work, NHCCI probably overstates escalation, so we report both. Where we compare against older sources, the CPI-adjusted value is a soft lower bound and the NHCCI-adjusted value a soft upper bound.
- **NJDOT TA 2024 unit costs** were the edition in force during 2025. We use them unadjusted, since NHCCI 2024→2025 = 0.996. The 2026 edition is shown for comparison.
- **VDOT** does not state a dollar year. Its figures are used at face value as "current". Several VDOT crossing figures match the 2012-dollar values in Bushell et al. 2013 exactly: RRFB $22,250 average, $4,500–$52,000 range, islands up to $41,170. So VDOT appears to reuse them unadjusted, and those VDOT figures are likely understated.

## 3. Source figures (as published)

### Source links

The keys below match the source table and [`config/costs.yaml`](../config/costs.yaml), which also records which sources support each intervention. Page references in the source table identify the relevant cost figures. These links document the existing inputs; adding them does not change the cost assumptions or constitute a new verification of the sources.

| Key | Source link |
|---|---|
| `bushell_2013` | [UNC HSRC / FHWA: Costs for Pedestrian and Bicyclist Infrastructure Improvements — Summary of Study (2013)](https://www.pedbikeinfo.org/downloads/Countermeasure_Costs_Summary_Oct2013.pdf). This is the summary used here; the full report was not accessible during the original research. |
| `mndot_d1_2019` | [MnDOT District 1 Bicycle Plan (March 2019)](https://www.dot.state.mn.us/bike/documents/planning-research/district-1-bicycle-plan.pdf) |
| `princeton_bmp_2017` | [Princeton Bicycle Mobility Plan (2017)](https://www.princetonnj.gov/DocumentCenter/View/1695/2017-Princeton-Bicycle-Mobility-Plan-PDF), Table 6.2, printed p. 90 (PDF p. 98) |
| `vdot_treatments` | [Virginia DOT: Bicycle and pedestrian treatments](https://www.vdot.virginia.gov/doing-business/technical-guidance-and-support/transportation-and-mobility-planning/bicycle-and-pedestrian-accommodations/bicycle-and-pedestrian-treatments/) |
| `njdot_ta_2024` | [NJDOT Transportation Alternatives: Design Treatment Typical Costs, revised 2024](https://www.saferoutesnj.org/wp-content/uploads/2024/11/Design-Treatment-Typical-Costs-revised-2024.pdf) |
| `njdot_ta_2026` | [NJDOT Transportation Alternatives: Cost Estimate Guidelines, revised August 2026](https://www.saferoutesnj.org/wp-content/uploads/TA-Design-Treatment-Typical-Costs-Guidelines-Revised-August-2026.pdf) |
| `san_antonio_2025` | [San Antonio Bike Network Plan (2025), Appendix F: Cost Estimation Report](https://www.sa.gov/files/assets/main/v/1/transportation/documents/san-antonio-bike-plan-2025/appendix-f-cost-estimation.pdf) |
| `princeton_cherry_hill_sup` | [NJDOT FY2023 Bikeway Grant Awards](https://www.nj.gov/transportation/contribute/business/localaid/documents/FY23BikewayGrants.pdf) (grant amount); [Town Topics, January 4, 2023](https://www.towntopics.com/?p=67184) (project extent). The 485 m length is our own network measurement. |
| `nhcci` | [U.S. DOT: NHCCI quarterly data (CSV, resource `r94d-n4f9`)](https://data.transportation.gov/resource/r94d-n4f9.csv) |
| `cpi_u` | [FRED: CPI-U, all items, U.S. city average, not seasonally adjusted (`CPIAUCNS`)](https://fred.stlouisfed.org/series/CPIAUCNS), published by the U.S. Bureau of Labor Statistics |

### Published figures

| Key | Source | Dollar year | Facility | Published value | Unit | Reference |
|---|---|---|---|---|---|---|
| bushell_2013 | Bushell, Poole, Rodriguez & Zegeer (2013), *Costs for Pedestrian and Bicyclist Infrastructure Improvements*, UNC HSRC for FHWA. Summary of Study | 2012 | Bicycle lane | median $89,470; avg $133,170; min $5,360; max $536,680 (6 sources / 6 obs) | mile | Summary table, p. 2 |
| bushell_2013 | 〃 | 2012 | Multi-use trail, paved | median $261,000; avg $481,140; min $64,710; max $4,288,520 (11/42) | mile | 〃 |
| bushell_2013 | 〃 | 2012 | Signed bicycle route | median $27,240; avg $25,070 (3/6) | mile | 〃 |
| bushell_2013 | 〃 | 2012 | High-visibility crosswalk | median $3,070; avg $2,540 (4/4) | each | 〃 |
| bushell_2013 | 〃 | 2012 | RRFB | median $14,160; avg $22,250; min $4,520; max $52,310 (3/4) | each | 〃 |
| bushell_2013 | 〃 | 2012 | Pedestrian hybrid beacon | median $51,460; avg $57,680 (9/9) | each | 〃 |
| bushell_2013 | 〃 | 2012 | Shared lane marking / speed hump / curb extension | median $160 / $2,130 / $10,150 | each | 〃 |
| mndot_d1_2019 | MnDOT District 1 Bicycle Plan (Mar 2019) | 2017 (MnDOT 2017 statewide avg bid prices) | Bike lane (both sides) | $14,000–$20,000 | mile | pp. 24–25; appendix PDF pp. 57–62 |
| mndot_d1_2019 | 〃 | 2017 | Buffered bike lane | $17,000–$25,000 | mile | p. 25 |
| mndot_d1_2019 | 〃 | 2017 | Delineator-separated lane (tube delineators every 40 ft, both sides; $27.83 each) | $25,000–$36,000 | mile | p. 26; appendix |
| mndot_d1_2019 | 〃 | 2017 | Curb-separated lane (sidewalk-level, both sides, incl. sidewalk relocation, ADA ramps) | $1,900,000–$2,700,000 | mile | p. 26; appendix |
| mndot_d1_2019 | 〃 | 2017 | Shared-use path, 10-ft asphalt | $250,000–$360,000 | mile | p. 26; appendix |
| princeton_bmp_2017 | Princeton Bicycle Mobility Plan (2017), Table 6.2 "Order-of-Magnitude Costs" | not stated (assumed 2017) | Shared-use path | $578,800 | "lane mile" | printed p. 90 (PDF p. 98) |
| princeton_bmp_2017 | 〃 | 〃 | Standard bike lane / with green paint | $13,200 / $145,200 | lane mile | 〃 |
| princeton_bmp_2017 | 〃 | 〃 | Buffered bike lane / with green paint | $15,100 / $147,100 | lane mile | 〃 |
| princeton_bmp_2017 | 〃 | 〃 | Separated bike lane / with green paint | $41,500 / $173,500 | lane mile | 〃 |
| princeton_bmp_2017 | 〃 | 〃 | Shared-lane markings / enhanced (striping) / enhanced (green) | $6,600 / $22,600 / $138,600 | lane mile | 〃 |
| vdot_treatments | VDOT "Bicycle and pedestrian treatments" web page (updated Oct 9 2026) | not stated | Bike lane; buffered bike lane | $85,000–$320,000 (low: thermoplastic lines + signs; high: + continuous green in conflict areas) | mile | web page |
| vdot_treatments | 〃 | 〃 | Separated bike lane | $215,000–$760,000 (low: parking-separated; high: median) | mile | 〃 |
| vdot_treatments | 〃 | 〃 | Paved shared-use path | $250,000–$5,000,000 | mile | 〃 |
| vdot_treatments | 〃 | 〃 | RRFB; PHB; raised crosswalk | $4,500–$52,000 (avg $22,250); $230,000–$265,000; $5,000–$8,000 | each | 〃 |
| njdot_ta_2024 | NJDOT Transportation Alternatives, Design Treatment Typical Costs (2024) | 2024 | Bike lane striping, 4-in white thermoplastic | $2.50/LF ($13,200 per mile of line) | LF | p. 5 |
| njdot_ta_2024 | 〃 | 2024 | Bike symbol / sharrow / green thermoplastic | $150 ea / $300 ea / $15 per SF | each, SF | p. 5 |
| njdot_ta_2024 | 〃 | 2024 | Bike route signing; regulatory signs | $3,000/mile (20 signs at $150); $50/SF ($150–$450) | mile, each | pp. 2, 5 |
| njdot_ta_2024 | 〃 | 2024 | Shared-use path, 10-ft asphalt w/ DGA base | $150/LF | LF | p. 4 |
| njdot_ta_2024 | 〃 | 2024 | Continental crosswalk, thermoplastic | $3,000 | each | p. 2 |
| njdot_ta_2024 | 〃 | 2024 | RRFB solar (pair); PHB | $20,000; $170,000 | each | p. 3 |
| njdot_ta_2024 | 〃 | 2024 | Speed hump (speed table); neckdown; curb extension (simple); mini roundabout; diagonal diverter | $10,000; $8,000; $8,000; $40,000; $150,000 | each | pp. 3, 6 |
| njdot_ta_2024 | 〃 | 2024 | Ped heads + APS on existing signal; video detectors (pair) | $35,000; $30,000 | each | pp. 3–4 |
| njdot_ta_2026 | NJDOT TA, 2026 edition (Aug 2026) | 2026 | Changes vs 2024: PHB $200,000; speed hump $2,500 (now listed separately); mini roundabout $45,000; curb ext. $9,500; signs $60/SF, route sign $180; small new signal $400,000 | | | pp. 3–7 |
| san_antonio_2025 | San Antonio Bike Network Plan, App. F Cost Estimation Report (RS&H, 2025) | 2022 (CoSA 2022 Unit Price List / TxDOT) | Striped / buffered / protected lane, quick-build | $12,111 / $22,111 / $36,111 | 100 ft | printed pp. 6–8 |
| san_antonio_2025 | 〃 | 2022 | Protected full-build / raised protected | $73,871 / $88,071 | 100 ft | pp. 8–9 |
| san_antonio_2025 | 〃 | 2022 | Shared-use path (12-ft concrete) | $43,600 | 100 ft | p. 10 |
| san_antonio_2025 | 〃 | 2022 | Bike boulevard quick-build / full-build | $15,684.50 / $34,077 | 100 ft | p. 11 |
| san_antonio_2025 | 〃 | 2022 | Remove striping; RRFB assembly (single-sided) | $5.00/LF; $9,075 each | LF, each | pp. 20–22 |
| princeton_cherry_hill_sup | NJDOT FY2023 Bikeway Grant Awards; Town Topics (4 Jan 2023) | 2022 award | Princeton Cherry Hill Rd shared-use path extension, Foulet Dr → Crestview Dr | $750,000 grant | project | NJDOT award list; Town Topics |

**San Antonio caveat:** every San Antonio linear figure includes a 40-ft seal coat at $8,000 per 100 ft, which is roadway maintenance. The derived values below strip it out. The figures also price signs very richly ($2,000 every 200 ft). We use San Antonio only as an upper-bound cross-check.

**Unverified / not used:**
- Press reports (Princeton Packet, 30 Jul 2025) say Princeton awarded a **~$1.5M contract** to Earle Asphalt Co. in Dec 2024 for the Cherry Hill Rd extension. An earlier municipal engineer's estimate was **$824,927**. We could not open those articles (HTTP 403), so both figures are **unverified**.
- **No public cost figure was found for the Armour Road advisory bike lanes** (2025–26) or for the **Hamilton Avenue bikeway** NJDOT FY2026 grant application. Hamilton Avenue is not on the FY2026 award list.
- Searches of DVRPC and FHWA (Bikeway Selection Guide) found no current per-mile bikeway cost table. Those sources are not cited.
- The full Bushell et al. report (with definitions and the full 77-item list) was not reachable: HTTP 403 from pedbikeinfo.org, and the archive copy was blocked. Only the verified 2-page summary table is used. The summary does not say whether "bicycle lane per mile" means per lane-mile or per road-mile.

## 4. Source figures converted to 2025 USD per km

Per-km values for MnDOT, VDOT and San Antonio are per centerline km with both sides. Princeton BMP "lane mile" values were doubled for two sides, except the shared-use path. Bushell's unit is ambiguous and is shown as published.

| Facility | Source | Nominal per km | CPI → 2025 | NHCCI → 2025 |
|---|---|---|---|---|
| Painted lane | MnDOT 2019 | $8.7k–12.4k | $11.4k–16.3k | $16.8k–23.9k |
| Painted lane | Princeton BMP (×2) | $16.4k | $21.5k | $31.6k |
| Painted lane, green | Princeton BMP (×2) | $180k | $237k | $348k |
| Painted lane | Bushell median / avg | $55.6k / $82.7k | $78.0k / $116k | $112k / $167k |
| Painted / buffered lane | VDOT | $52.8k–198.8k | (no year) | (no year) |
| Buffered lane | MnDOT 2019 | $10.6k–15.5k | $13.9k–20.4k | $20.3k–29.9k |
| Buffered lane | Princeton BMP (×2) / green | $18.8k / $183k | $24.6k / $240k | $36.1k / $352k |
| Flexpost separated | MnDOT 2019 | $15.5k–22.4k | $20.4k–29.4k | $29.9k–43.1k |
| Separated | Princeton BMP (×2) / green | $51.6k / $216k | $67.7k / $283k | $99.3k / $415k |
| Separated (parking → median) | VDOT | $133.6k–472k | – | – |
| Protected quick-build (excl. seal coat) | San Antonio | $922k | $1.01M | $1.14M |
| Curb-separated (sidewalk level) | MnDOT 2019 | $1.18M–1.68M | $1.55M–2.20M | $2.27M–3.23M |
| Protected full-build / raised (excl. seal coat) | San Antonio | $2.16M / $2.63M | $2.38M / $2.89M | $2.68M / $3.26M |
| Shared-use path | NJDOT TA 2024 & 2026 ($150/LF) | $492k | – | – |
| Shared-use path | MnDOT 2019 | $155k–224k | $204k–294k | $299k–431k |
| Shared-use path | Bushell median / avg | $162k / $299k | $227k / $419k | $327k / $602k |
| Shared-use path | Princeton BMP | $360k | $472k | $693k |
| Shared-use path (12-ft concrete, excl. seal coat) | San Antonio | $1.17M | $1.28M | $1.45M |
| Shared-use path (actual, local) | Princeton Cherry Hill Rd: $750k grant ÷ ~0.485 km* | ≥ $1.55M (grant only) | – | – |
| Signed route | Bushell median | $16.9k | $23.7k | $34.1k |
| Bike boulevard quick / full (excl. seal coat) | San Antonio | $252k / $856k | $277k / $941k | $313k / $1.06M |

\*We measured the length ourselves: shortest path along "Cherry Hill Road" edges between the
Foulet Dr and Crestview Dr junctions in `data/raw/osm_network.graphml` (485 m). The grant
covers only part of the project cost, so this is a lower bound.

## 5. Derived 2025 values used by the optimizer (`config/costs.yaml`)

| Intervention | Low $/km | Medium $/km | High $/km | Low–High $/mile | Basis |
|---|---|---|---|---|---|
| Painted bike lane | 22,000 | 65,000 | 200,000 | 35k–322k | L: NJ bottom-up (2 thermo lines $16.4k + 26 symbols $3.9k + 7 signs $2.1k). M: + green at 4 conflict points + removal of 1 line, + 25%. H: VDOT upper |
| Buffered bike lane | 40,000 | 110,000 | 250,000 | 64k–402k | L: painted + 2 buffer lines + hatching. M: + green + removal of 2 lines, + 25%. H: between VDOT upper ($199k) and Princeton BMP green ($240k–352k) |
| Separated, flexpost | 60,000 | 130,000 | 400,000 | 97k–644k | L: buffered + ~328 posts (20-ft spacing; MnDOT unit price NHCCI-adj.). M: buffered-medium items + posts, + 25%, which agrees with Princeton BMP/VDOT low. H: Princeton BMP green (NHCCI) |
| Separated, curb/concrete | 500,000 | 1,600,000 | 3,200,000 | 0.8M–5.2M | L: VDOT median-separated upper. M: MnDOT low (CPI). H: MnDOT high (NHCCI), close to San Antonio raised |
| Shared-use path (10-ft asphalt) | 300,000 | 500,000 | 1,500,000 | 0.48M–2.4M | L: MnDOT/Bushell (NHCCI). M: NJDOT TA $150/LF. H: Princeton Cherry Hill grant ≥ $1.55M/km; San Antonio concrete $1.3M–1.45M |
| Bicycle boulevard | 15,000 | 80,000 | 370,000 | 24k–595k | L: NJ signs + sharrows + 2 speed humps ($2.5k). M: + 4 speed tables ($10k) + 2 neckdowns, + 25%. H: + mini roundabout + diagonal diverter + RRFB, + 40% |
| Advisory bike lane | 22,000 | 75,000 | 105,000 | 35k–169k | **Derived only.** L: lines at resurfacing (no removal). M: + double-yellow centerline removal ($5.50/LF), + 25%. H: + extra signs + green at 4 points, + 40% |
| Crossing treatment (per intersection) | 6,000 | 23,000 | 200,000 | – | L: 2 thermo continental crossings. M: solar RRFB pair + 1 crossing. H: PHB (NJ 2026) |

Optional point items in `costs.yaml → intersection_items`:
- Thermo crosswalk: $3,000.
- RRFB pair: $20,000.
- PHB: $170k–200k.
- Video bike detection: $30,000.
- Small new signal: $275k–400k.
- Speed hump: $2.5k–10k.
- Curb extension: $8k–9.5k.
- Raised crosswalk: $10,000.
- *Bike signal retrofit at an existing signal: $65,000.* This is an **analog** (NJ "ped heads + APS on existing signal" $35k + video detection $30k), not a published bike-signal cost, and is unverified as such.

Assumptions behind the bottom-up numbers:
- 1 km = 3,281 ft.
- One bike symbol every 250 ft per side and one sign every 1,000 ft per side, following MnDOT's quantity assumptions.
- Signs at ~$300 each (6 SF at NJ $50/SF).
- Hatching of 656 LF/km, scaled from MnDOT's 1,056 LF per mile.
- Flexposts at 20-ft spacing. MnDOT assumes 40 ft, so our posts cost is conservative.
- Line removal at $5.00/LF (San Antonio 2022) × CPI 1.100 ≈ $5.50/LF. NJ TA lists no removal item.
- Advisory-lane dashed lines are priced as continuous line. This is conservative, because dashes use about half the material.

## 6. What is included / excluded

**Included (varies by source):** labor and materials for pavement markings, signs, delineators, curbs and paths. Bushell's figures include mobilization and contractor profit. Our medium and high values also include an allowance for mobilization, MPT and contingency.

**Excluded everywhere unless noted:**
- **Design / engineering.** NJDOT TA recommends adding about 30% if not done in-house. This is exposed as the optional multiplier `optional_multipliers.design_engineering = 0.30`.
- **Right-of-way acquisition.** NJDOT notes it is common at intersections.
- **Utility relocation.** NJDOT warns it is often unreimbursed and drives schedule and cost.
- **Major drainage work.** Simple allowances only, in MnDOT's curb and path figures.
- **Roadway resurfacing or reconstruction.** San Antonio's seal coat was removed.
- Retaining walls, bridges, environmental mitigation, lighting.
- **Long-term maintenance.** Thermoplastic and flexposts need periodic replacement. Not costed.
- **Escalation beyond 2025.** NJDOT suggests 5% per year if construction is more than 1 year after the concept.

## 7. Geographic applicability caveats

- **National, other-state and older figures are not Princeton bids.** The sources are Minnesota statewide average bids, Virginia guidance, Texas city unit prices and a 2012 national median. We did not quantify a NJ regional cost factor, so none is applied. Princeton has site-specific cost drivers that these sources do not capture: mature street trees, historic-district constraints, narrow rights-of-way, on-street parking trade-offs and utility conflicts.
- **The NJDOT TA unit costs are the most locally relevant inputs.** They are typical statewide installed costs for small local projects, intended for conceptual estimates and "adjusted for project-specific conditions".
- **Local actuals can be far higher.** The Cherry Hill Rd path received a $750k grant for ~0.49 km, which is more than three times the NJDOT TA unit cost. A press-reported ~$1.5M contract (unverified) would mean about $3M/km. The *high* values are therefore not ceilings.
- **The Princeton BMP 2017 table** is local, but it is order-of-magnitude only. It excludes engineering, curbing, drainage and ROW, and its dollar year is not stated.
- Treating each street segment as an independent "per km" purchase ignores economies of scale and bundling with resurfacing. Bundling can cut paint-only projects to near the *low* values. The per-km values also do not include intersections along a corridor. Use `crossing_treatment` for those.

## 8. Statement of use

These figures exist so the optimizer can show an *illustrative* dollar view of portfolios that were selected on a length budget. The numbers are traceable to the sources above. They are **planning-level only**. They must not be presented as Princeton municipal construction estimates, as grant-application budgets, or as predictions of bid prices.
