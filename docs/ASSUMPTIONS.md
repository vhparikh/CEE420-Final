# Assumptions

Each assumption gives where it lives in the code and how it is tested.

| # | Assumption | Where | How it is tested |
|---|---|---|---|
| A1 | Low-stress means LTS ≤ 2, the "interested but concerned" adult rider. | `scenario.DEFAULTS` | Thresholds 1 and 3 (sensitivity) |
| A2 | DVRPC's link LTS is correct for matched roads. When the two directions differ, the more stressful one applies. | `network.conflate_dvrpc` | 47 edges affected (audit) |
| A3 | Roads DVRPC lacks get DVRPC's rule table applied to OSM tags. Speed is imputed as 25 mph on local streets, 30 tertiary, 35 secondary, 40 primary, 45 trunk, 15 service; lanes as 1 per direction. | `network.DEFAULT_SPEED` | `inferred_lts_plus1`, `no_inferred_service_roads` |
| A4 | Off-street paths legal for bicycles are LTS 1. | `network.build` | none; it follows DVRPC's trail rule |
| A5 | US OSM convention: footways allow bicycles only if tagged `bicycle=yes/designated/permissive`. | `network._bike_legal` | Campus paths without tags are excluded (conservative) |
| A6 | Crossing a busy road at a junction carries no stress. | inherent to link-based LTS | Not testable with current data; see Limitations |
| A7 | One access node per destination or census block, with a 150 m last-block allowance. | `AccessModel._apply_access_radius` | Radii 0, 100 and 250 m |
| A8 | All 81 destinations are weighted equally in the primary metric. Residents are weighted by 2020 census population, including group quarters. | `PRESET_OBJECTIVES` | Six objectives (fairness) |
| A9 | An upgraded corridor gets the least intensive facility that reaches LTS ≤ 2 under DVRPC's table, and becomes low-stress end to end. | `lts.minimal_intervention` | Unit tests; right-of-way feasibility is not assessed |
| A10 | Corridors under 40 m are crossing or short-connector improvements and carry a crossing-treatment cost. | `candidates.SHORT_CONNECTOR_M` | Visible in the recommendation tables |
| A11 | Unit costs are 2025 USD planning-level figures from NJDOT TA guidance, FHWA/UNC 2013, MnDOT 2019 and the 2017 plan. Protected lanes use flexpost quick-build costs. | `config/costs.yaml` | Low/high scenarios and curb-separated variant |
| A12 | The 2017 plan's priority ordering is: priority streets first, then other plan corridors, cheapest first within each tier. | `master_plan.ordered_ids` | Disclosed; the plan itself gives no order |
| A13 | Network reachability is treated as symmetric (undirected graph). | `accessibility.AccessModel` | Not tested |
| A14 | A pair of places counts as accessible regardless of trip length (component metric). The detour-capped variant (1.5× or +400 m) is reported alongside. | `detour_connectivity` | Reported for every strategy |
