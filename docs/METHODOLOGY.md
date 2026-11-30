# Methodology

Code references are to `src/pbo/`. Numerical results are in `results/RESULTS.md` (generated).

## 1. Study area and network
- **Study area:** the Municipality of Princeton (OSM relation 961744, 47.7 km²).
- **Routing extent:** the study area plus a 1.5 km buffer, so routes that briefly leave town are not cut off.
- **Eligible investment area:** edges with at least 50% of their length inside Princeton (`candidates.eligible_edges`).
- **Graph (`network.py`):** an undirected OSM multigraph (OSMnx, simplified), keeping only bike-legal edges. The
  legality rules are in `_bike_legal`. Nodes are intersections and dead ends. Bridges and tunnels keep separate
  geometry, so crossing lines without a shared node are not connected.
- **LTS per edge (DVRPC conflation, see `DATA_AUDIT.md` §3):**
  - Road edges take DVRPC's published LTS. Where the two directions differ, the maximum is used.
  - Unmatched roads get DVRPC's rule table applied to OSM tags (`lts.py`), with imputation:
    - speed: NJ statutory 25 mph default on residential/local streets; class-typical speeds otherwise;
    - lanes: 1 per direction unless tagged.
  - Off-street paths are LTS 1, following DVRPC's rule for multi-use trails.

## 2. Destinations and origins (`destinations.py`)
- **Destinations:** 81 places from OSM in nine categories: schools, food & grocery, pharmacy & health, public
  library, civic & community, parks, rail station, commercial centres, university & institutes.
  - Classification rules, exclusions and de-duplication are documented in the code and in `DATA_AUDIT.md`.
- **Origins:** 327 populated 2020 census blocks, weighted by population.
- **Snapping:** each place gets one access node.
  - Points snap to the nearest node.
  - Polygons snap to the node inside the polygon nearest their representative point.
  - Census blocks snap to the nearest node on a road, not a path.
- **Last-block allowance** (`AccessModel._apply_access_radius`): a place whose access node touches no low-stress
  edge is re-attached to the nearest node within 150 m that does.
  - Preference goes to nodes whose baseline low-stress island has at least 300 m of street, so places are not
    stranded on 10 m driveway stubs.
  - The attachment is fixed from the baseline and reused in every scenario.
  - Sensitivity runs use 0, 100 and 250 m.

## 3. Connectivity metrics (`accessibility.py`)
- **Low-stress network:** every edge with LTS ≤ *t* (default *t* = 2), plus any edges upgraded in a scenario.
- **Connected:** two places are connected if their access nodes lie in the same connected component ("island")
  of the low-stress network.
- **Primary metric, destination-pair connectivity** (from our proposal):
  `C = Σ_{i<j} w_i w_j [comp(i)=comp(j)] / Σ_{i<j} w_i w_j`, with w = 1 for all 81 destinations. This
  reduces to `Σ_c n_c(n_c−1)/2 ÷ N(N−1)/2`.
- **Secondary metric, resident accessibility:**
  `A = Σ_{o,d} pop_o w_d [comp(o)=comp(d)] / Σ pop_o w_d`, over census blocks *o* and destinations *d*.
  The preset objectives choose different destination weights *w_d*:
  - all destinations;
  - schools only;
  - essential services (schools, food, health, library, civic, rail);
  - essential services with currently underserved residents weighted 3×. "Underserved" means residents whose
    baseline island has no essential destination.
- **Coverage by category:** the share of residents whose island contains at least one destination of that category.
- **Detour-constrained variant:** a pair counts only if the low-stress route is no longer than
  `max(1.5 × shortest bike-legal route, shortest + 400 m)`. It is reported for every strategy but not optimised.
- **Undirected graph:** one-way restrictions are ignored. The Princeton grid makes reachability nearly symmetric,
  and LTS-island analyses (DVRPC LINK; Furth et al.) are undirected.

## 4. Candidate interventions (`candidates.py`)
- **Eligible edges:** LTS > *t*, not an off-street path, at least 50% inside Princeton. Motorways are excluded
  earlier, as not bike-legal.
- **Corridors:** eligible edges are chained into corridors with the same street name. A chain breaks wherever it
  touches the low-stress network, branches, changes name, or passes a destination access node. The result is
  573 corridors covering 74.5 km.
- **Intervention type:** the *least intensive* facility that brings each edge to LTS ≤ *t* under DVRPC's table,
  tried in order:
  1. painted bike lane;
  2. buffered bike lane;
  3. protected (separated) bike lane;
  4. shared-use path.
  
  Post-upgrade LTS is therefore computed from the rule table, not assumed. In practice, edges at 35 mph or more
  get protected lanes and the rest get painted lanes.
- **Short corridors (< 40 m):** these are short hops across or along a busy road between two low-stress streets.
  They are labelled crossing / short-connector improvements, and their dollar cost adds a crossing-treatment item.
- **Cost (`config/costs.yaml`, `docs/COSTS.md`):**
  - length × unit cost per km of the intervention, in 2025 USD, with low/medium/high scenarios;
  - protected lanes are costed as flexpost quick-build by default; curb separation is a sensitivity case;
  - budgets can be in km of corridor (primary, a normalised budget) or in illustrative dollars.

## 5. Optimisation (`optimize.py`)
- **Decision:** a binary *x_k* for each corridor *k*. The total cost Σ c_k x_k must stay within budget *B*.
- **Effect of an upgrade:** it merges every baseline island the corridor touches. The problem is therefore a
  hypergraph over islands: nodes carry origin/destination weights, and each corridor is a hyperedge with a cost.
  This removes the need to re-run graph searches inside the optimiser. Value evaluation is a union-find over
  about 1,500 islands.
- **Objective:** maximise the metric (DD or OD). This is a budget-constrained connectivity (Steiner-forest-type)
  problem, which is NP-hard.
- **Exact method (`Problem.milp`):** a mixed-integer program with one single-commodity flow per source terminal.
  - Pair variable *y_ab* ≤ 1 can be positive only if flow from *a* reaches *b* through selected corridors.
  - Corridor capacity is ≤ M·x_k, with valid inequalities y_ab ≤ Σ x over corridors touching *a* (and *b*).
  - Before solving, the instance is pruned without changing the optimum: corridors touching < 2 live islands are
    removed, and unweighted islands touched by ≤ 1 live corridor are removed.
  - Solved with HiGHS (SciPy `milp`) under a time limit, warm-started from the greedy solution. The status and
    relative gap are reported.
- **Heuristic, the default (`Problem.path_greedy`):** on the bipartite island–corridor graph, run Dijkstra from
  every weighted island.
  - Corridor cost is split across its incidences, so a path through a corridor costs c_k.
  - At each step, add the corridor set on the path with the best *exact* gain per added cost.
  - A path of several corridors that is useless piece by piece is therefore valued as a whole. This captures
    complementarity, which a single-edge greedy cannot.
  - **Knapsack safeguard:** a second run is seeded with the single affordable path of largest absolute gain, and
    the better portfolio is kept.
- **Validation (`experiments.optimality_synthetic`):** on 492 synthetic grid instances with 4–15 useful
  candidates, compared against exhaustive search.
  - The exact MILP was always optimal.
  - Path-greedy was optimal on 99.6% (worst case 57% of optimum).
  - Single-corridor greedy was optimal on 93.7% (worst 0%).
  - On Princeton itself, MILP and greedy are compared at every budget in `results/tables/strategy_comparison.csv`.

## 6. Baselines (`optimize.py`, `master_plan.py`)
All baselines use the same network, candidates, costs, budget and metrics.
- **Existing network:** no investment.
- **Shortest gaps first:** "gap" corridors are those joining at least 2 islands that each have at least 300 m of
  low-stress street or contain destinations or residents. They are taken in ascending cost; any that no longer
  fit are skipped.
- **2017 Bicycle Mobility Plan:**
  - Plan facility lines were vectorised from Map 7 and Map 8, georeferenced to the OSM boundary with a median
    error of about 7–12 m, and spatially matched to candidates (25 m buffer, at least 50% of corridor length).
  - The result is 454 plan corridors.
  - Ordering: corridors on the plan's 11 "initial core network" priority streets (PDF p.98) come first, then the
    remaining plan corridors, cheapest first within each tier. The plan gives no ranked order, so this procedure
    is our disclosed assumption.
  - The plan's alignments are upgraded with *our* intervention and cost model. The comparison therefore tests
    *where* the plan invests, not its facility designs.
- **Random:** random order of gap corridors, filled to the budget; 100 trials, median plus the 5–95% band.
- **Single-corridor greedy (ablation):** marginal gain per cost, one corridor at a time.

## 7. Evaluation, sensitivity and fairness (`experiments.py`)
- **Budget sweeps:** 0.25–6 km and $50k–$2M (medium costs), for four objectives.
- **Reported per strategy and budget:**
  - metric before and after, in percentage points;
  - cost, km and number of corridors;
  - runtime;
  - all metrics cross-evaluated, including detour-constrained connectivity and coverage by category.
- **Sensitivity (12 variants):**
  - access radius 0, 100 and 250 m;
  - LTS threshold 1 and 3;
  - inferred-road LTS raised by one level;
  - inferred service roads removed;
  - parks excluded as destinations;
  - low and high unit costs;
  - curb-separated protected lanes.
  
  For each variant we report the baseline, the outcome and the edge-overlap (Jaccard) with the base portfolio.
  Streets selected in at least 60% of variants are called **robust**.
- **Fairness:** six objectives at $500k, each cross-evaluated on every metric. We also report:
  - residents (and underserved residents) newly connected to an essential service;
  - the census tracts reached;
  - portfolio overlap between objectives.

## 8. Dashboard and AI assistant
- **Dashboard:** FastAPI (`app/server.py`) and a static MapLibre front end (`app/static/`).
- **Shared engine:** both call `scenario.ScenarioEngine`, which holds one shared *current scenario*.
- **Assistant (`assistant.py`):** Claude (`claude-opus-5-5`) with 13 tools wrapping the engine. It can run
  scenarios, which updates the dashboard. It is instructed never to produce numbers that did not come from a tool.
- **Evaluation:** 16 representative questions (`evaluation/`) with automated checks for:
  - tool selection;
  - parameters;
  - state changes;
  - numeric grounding;
  - required and forbidden phrasing.
