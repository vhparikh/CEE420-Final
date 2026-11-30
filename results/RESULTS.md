# Results

Generated from `results/experiments.json` (2026-11-30T02:22:43Z). Figures: `results/figures/`; tables: `results/tables/`. All scenarios are exploratory; see `docs/LIMITATIONS.md`.

## 1. How fragmented is the low-stress network today?

- Bike-legal network in the routing extent: 776 km; low-stress (LTS 1-2): 603 km (77.8%).
- In Princeton: LTS 1 314 km, LTS 2 37 km, LTS 3 31 km, LTS 4 46 km.
- The low-stress network forms **377 islands** (51 of at least 1 km); the largest holds 310 km (51.3% of low-stress length). Size distribution: <0.1 km: 112, 0.1-1 km: 214, 1-10 km: 45, >=10 km: 6.
- **Destination pairs connected by low-stress routes: 66.2%** (with the 150 m last-block allowance; 39.4% with none; 48.4% if the low-stress route must be <= 1.5x the shortest route).
- Resident-to-destination accessibility: 62.1%; 6,465 of 30,617 residents (21%) have no essential service in their low-stress island.

| Destination type | Residents with low-stress access |
|---|---|
| Public library | 76.1% |
| Civic & community | 76.1% |
| Rail station | 76.1% |
| Commercial centres | 76.1% |
| University & institutes | 76.1% |
| Schools (K-12) | 76.3% |
| Parks & open space | 77.2% |
| Food & grocery | 77.4% |
| Pharmacy & health | 77.5% |

## 2. Optimizer vs baselines

**Primary metric: destination pairs connected, budget $500,000 (medium unit costs); today 66.2%**

| Strategy | After | Gain (pp) | Spent | km | Corridors | Detour-capped after |
|---|---|---|---|---|---|---|
| Optimizer (path greedy) | 92.7% | +26.5 | $393,716 | 3.63 | 24 | 59.3% |
| Exact MILP | 92.7% | +26.5 | $496,013 | 3.57 | 19 | 59.2% |
| Single-corridor greedy | 78.9% | +12.7 | $128,160 | 0.66 | 6 | 53.5% |
| Shortest gaps first | 74.6% | +8.4 | $494,994 | 4.41 | 40 | 52.4% |
| Random (median of 100) | 72.4% (5-95%: 68.2%-76.7%) | +6.2 | $498,407 | 3.68 | 20 | - |
| 2017 Plan corridors | 68.3% | +2.0 | $498,931 | 7.20 | 77 | 57.6% |

**Primary metric: destination pairs connected, budget 2.0 km; today 66.2%**

| Strategy | After | Gain (pp) | Spent | km | Corridors | Detour-capped after |
|---|---|---|---|---|---|---|
| Optimizer (path greedy) | 90.3% | +24.1 | 1.68 km | 1.68 | 26 | 57.3% |
| Exact MILP | 90.3% | +24.1 | 1.95 km | 1.95 | 27 | 57.3% |
| Single-corridor greedy | 78.9% | +12.7 | 0.62 km | 0.62 | 6 | 53.4% |
| Shortest gaps first | 76.8% | +10.5 | 2.00 km | 2.00 | 38 | 55.8% |
| Random (median of 100) | 72.4% (5-95%: 68.3%-76.7%) | +6.2 | 2.00 km | 2.00 | 15 | - |
| 2017 Plan corridors | 68.3% | +2.0 | 1.99 km | 1.99 | 76 | 59.5% |

**Secondary metric: residents -> all destinations, budget $500,000 (medium unit costs); today 62.1%**

| Strategy | After | Gain (pp) | Spent | km | Corridors | Detour-capped after |
|---|---|---|---|---|---|---|
| Optimizer (path greedy) | 88.3% | +26.2 | $499,017 | 3.87 | 43 | - |
| Exact MILP | 88.3% | +26.2 | $499,017 | 3.87 | 43 | - |
| Single-corridor greedy | 81.0% | +18.9 | $460,933 | 3.26 | 21 | - |
| Shortest gaps first | 71.5% | +9.4 | $494,934 | 4.76 | 41 | - |
| Random (median of 100) | 69.3% (5-95%: 65.0%-73.7%) | +7.2 | $499,286 | 2.94 | 23 | - |
| 2017 Plan corridors | 63.4% | +1.3 | $498,931 | 7.20 | 77 | - |

**Secondary metric: residents -> all destinations, budget 2.0 km; today 62.1%**

| Strategy | After | Gain (pp) | Spent | km | Corridors | Detour-capped after |
|---|---|---|---|---|---|---|
| Optimizer (path greedy) | 86.6% | +24.5 | 1.95 km | 1.95 | 38 | - |
| Exact MILP | 86.6% | +24.5 | 1.95 km | 1.95 | 38 | - |
| Single-corridor greedy | 80.1% | +18.0 | 1.89 km | 1.89 | 19 | - |
| Shortest gaps first | 74.0% | +11.9 | 2.00 km | 2.00 | 38 | - |
| Random (median of 100) | 67.4% (5-95%: 64.6%-72.3%) | +5.3 | 2.00 km | 2.00 | 13 | - |
| 2017 Plan corridors | 64.7% | +2.6 | 1.99 km | 1.99 | 76 | - |

### Connectivity vs budget (primary metric, %)

| Budget | Optimizer (path greedy) | Exact MILP | 2017 Plan corridors | Shortest gaps first | Random (median of 100) | Single-corridor greedy |
|---|---|---|---|---|---|---|
| 0.25 km | 78.9 | 78.9 | 68.3 | 72.4 | 70.3 | 74.6 |
| 0.5 km | 81.1 | 81.1 | 68.3 | 72.4 | 70.3 | 76.7 |
| 1 km | 83.4 | 83.4 | 68.3 | 74.6 | 70.3 | 78.9 |
| 1.5 km | 88.0 | 88.0 | 68.3 | 76.7 | 70.3 | 78.9 |
| 2 km | 90.3 | 90.3 | 68.3 | 76.8 | 72.4 | 78.9 |
| 3 km | 92.7 | 92.7 | 68.3 | 76.8 | 72.4 | 78.9 |
| 4 km | 92.7 | 92.7 | 68.3 | 76.8 | 74.6 | 78.9 |
| 6 km | 92.7 | 92.7 | 68.3 | 79.0 | 76.7 | 78.9 |

| Budget | Optimizer (path greedy) | Exact MILP | 2017 Plan corridors | Shortest gaps first | Random (median of 100) | Single-corridor greedy |
|---|---|---|---|---|---|---|
| $50k | 74.6 | 74.6 | 66.2 | 70.3 | 66.2 | 72.4 |
| $100k | 78.9 | 78.9 | 66.2 | 70.3 | 66.2 | 76.7 |
| $200k | 83.4 | 83.4 | 68.3 | 72.4 | 68.3 | 78.9 |
| $300k | 88.0 | 88.0 | 68.3 | 72.4 | 70.3 | 78.9 |
| $500k | 92.7 | 92.7 | 68.3 | 74.6 | 72.4 | 78.9 |
| $750k | 92.7 | 92.7 | 68.3 | 76.8 | 74.6 | 78.9 |
| $1,000k | 92.7 | 92.7 | 68.3 | 76.8 | 76.7 | 78.9 |
| $1,500k | 92.7 | 92.7 | 68.3 | 83.4 | 81.1 | 78.9 |
| $2,000k | 92.7 | 92.7 | 72.4 | 83.4 | 83.4 | 78.9 |

## 3. Is the optimizer near-optimal?

Synthetic grids (492 instances, exhaustive search as ground truth):

| Method | Optimal (%) | Mean % of optimum | Worst % of optimum |
|---|---|---|---|
| Exact MILP | 100.0 | 100.0 | 100 |
| Optimizer (path greedy) | 99.6 | 99.8 | 57 |
| Single-corridor greedy | 93.7 | 96.7 | 0 |
| Shortest gaps first | 72.8 | 86.1 | 0 |

On Princeton (34 MILP runs, 60 s limit, warm-started from greedy): solved to proven optimality in 20/34 runs. Greedy matched the MILP's value in 29/34 runs; the largest MILP improvement over greedy was 1.17 pp (residential_access, 200000 usd_medium).

## 4. Recommended portfolio at $500,000 (illustrative medium costs)

66.2% -> **92.7%** of destination pairs connected; 3.63 km; illustrative cost $157,270 (low) / $393,716 (medium) / $1,469,894 (high).

| # | Street | Extent | Length (m) | Intervention | Medium cost | Loss if removed (pp) |
|---|---|---|---|---|---|---|
| 1 | Bunn Drive | mid-block to McComb Road | 612 | Protected (separated) bike lane | $79,610 | 9.29 |
| 2 | Great Road | Drakes Corner Road to mid-block | 342 | Protected (separated) bike lane | $44,468 | 4.72 |
| 3 | Mount Lucas Road | Herrontown Road to Old Orchard Lane | 665 | Painted bike lane; Protected (separated) bike lane | $81,724 | 4.72 |
| 4 | Witherspoon Street | mid-block | 62 | Painted bike lane | $4,013 | 2.38 |
| 5 | Mercer Street Link | University Place to mid-block | 54 | Protected (separated) bike lane | $7,032 | 2.38 |
| 6 | Rosedale Road | Lambert Drive East to Fairway Drive | 42 | Protected (separated) bike lane | $5,440 | 2.38 |
| 7 | Pretty Brook Road | Grasmere Way to Brooks Bend | 80 | Protected (separated) bike lane | $10,409 | 2.38 |
| 8 | Nassau Street | Peck Place to mid-block | 49 | Painted bike lane | $3,185 | 2.38 |
| 9 | Harrison Street | Nassau Street to mid-block | 43 | Painted bike lane | $2,785 | 2.38 |
| 10 | Nassau Street | Evelyn Place to Princeton Avenue | 242 | Painted bike lane | $15,704 | 2.38 |
| 11 | Stuart Road | mid-block | 1 | Crossing improvement / short connector | $23,158 | 2.38 |
| 12 | Mount Lucas Road | Laurel Road to Jefferson Road | 254 | Painted bike lane | $16,533 | 2.38 |
| 13 | Jefferson Road | Mount Lucas Road to mid-block | 8 | Crossing improvement / short connector | $23,549 | 2.38 |
| 14 | Herrontown Road | mid-block | 86 | Painted bike lane | $5,572 | 2.38 |
| 15 | Princeton Avenue | Mount Lucas Road to Dunn Way | 124 | Painted bike lane | $8,092 | 2.38 |
| 16 | Drakes Corner Road | Great Road to mid-block | 961 | Painted bike lane | $62,441 | 2.38 |

**Check before acting:** recommended streets with recent or ongoing municipal work that the data may not reflect: Mount Lucas Road (sidepath extension paved by May 2026); Witherspoon Street (Phase II/III streetscape (sharrows only)); Harrison Street (N. Harrison interim buffered lanes (Oct 2025); S. Harrison has none).

## 5. Sensitivity and robustness

| Variant | Budget | Today | After | Edge overlap with base | Corridors |
|---|---|---|---|---|---|
| base | 2 km | 66.2% | 90.3% | 1.00 | 26 |
| base | $500k (usd_medium) | 66.2% | 92.7% | 1.00 | 24 |
| access_radius_0 | 2 km | 39.4% | 81.1% | 0.16 | 35 |
| access_radius_0 | $500k (usd_medium) | 39.4% | 83.4% | 0.33 | 35 |
| access_radius_100 | 2 km | 62.3% | 88.0% | 0.59 | 33 |
| access_radius_100 | $500k (usd_medium) | 62.3% | 90.3% | 0.84 | 28 |
| access_radius_250 | 2 km | 66.2% | 90.3% | 1.00 | 26 |
| access_radius_250 | $500k (usd_medium) | 66.2% | 92.7% | 1.00 | 24 |
| lts_threshold_1 | 2 km | 13.4% | 76.7% | 0.10 | 32 |
| lts_threshold_1 | $500k (usd_medium) | 13.4% | 78.9% | 0.06 | 32 |
| lts_threshold_3 | 2 km | 74.6% | 92.7% | 0.45 | 15 |
| lts_threshold_3 | $500k (usd_medium) | 74.6% | 92.7% | 0.22 | 9 |
| inferred_lts_plus1 | 2 km | 66.2% | 90.3% | 1.00 | 26 |
| inferred_lts_plus1 | $500k (usd_medium) | 66.2% | 92.7% | 1.00 | 24 |
| no_inferred_service_roads | 2 km | 56.1% | 83.6% | 0.12 | 6 |
| no_inferred_service_roads | $500k (usd_medium) | 56.1% | 83.6% | 0.37 | 6 |
| no_parks | 2 km | 70.3% | 100.0% | 0.61 | 25 |
| no_parks | $500k (usd_medium) | 70.3% | 100.0% | 0.48 | 22 |
| cost_low | $500k (usd_low) | 66.2% | 92.7% | 0.82 | 20 |
| cost_high | $500k (usd_high) | 66.2% | 78.9% | 0.38 | 11 |
| protected_curb | $500k (usd_medium) | 66.2% | 78.9% | 0.21 | 15 |

Robust streets (km, selected in >= 60% of 9 variants): State Road (89%), Stuart Road (89%), Bunn Drive (89%), Rosedale Road (78%), Nassau Street (78%), Mount Lucas Road (78%), Witherspoon Street (78%), Pretty Brook Road (67%), Jefferson Road (67%), Great Road (67%)

Robust streets (usd_medium, selected in >= 60% of 12 variants): Nassau Street (83%), Rosedale Road (83%), Stuart Road (83%), Mount Lucas Road (83%), Bunn Drive (83%), Witherspoon Street (83%), Pretty Brook Road (75%), Great Road (75%), Harrison Street (67%), Jefferson Road (67%)

## 6. Fairness: different objectives, different portfolios ($500k)

| Objective | km | Residents newly with essential access | Dest. pairs | Residents->all | Residents->essential | Residents->schools |
|---|---|---|---|---|---|---|
| All destination pairs (equal weight) | 3.63 | 1,858 | 92.7% | 81.8% | 85.0% | 85.0% |
| Destination pairs, essential services weighted 4x | 3.64 | 2,003 | 92.7% | 82.3% | 85.4% | 85.4% |
| Residents -> schools | 4.20 | 4,904 | 81.1% | 85.5% | 87.6% | 94.9% |
| Residents -> essential services | 4.22 | 4,395 | 85.7% | 86.3% | 93.2% | 93.2% |
| Residents -> all destinations | 3.87 | 4,674 | 88.0% | 88.3% | 91.7% | 94.2% |
| Residents -> essential services, currently underserved residents weighted 3x | 4.39 | 4,805 | 85.7% | 87.6% | 92.2% | 94.6% |

Everyone newly connected to an essential service was, by definition, previously underserved (no essential service in their low-stress island).

Baseline share of residents with low-stress access to an essential service: 78.9%.

## 7. Supplementary: crash overlay (descriptive only)

66 pedalcyclist crashes in Princeton 2017-2023 (NJTR-1 crash type 13); 54 (82%) within 20 m of an LTS 3-4 road; 5 within 20 m of the $500k portfolio (3.6 km). Crash counts reflect exposure and reporting, not risk.

## 8. AI assistant evaluation

16/16 questions passed every automated check (model `claude-opus-5-5`, 2026-11-30T02:55:09Z); 122 numbers in replies checked against tool outputs, 0 ungrounded. Per-check results: tool_selection 13/13, state_change 14/14, required_phrase 11/11, numeric_grounding 16/16, parameters 3/3, no_forbidden_phrase 4/4, clarify_or_default 1/1. Details: `evaluation/results/assistant_eval_results.md`.

