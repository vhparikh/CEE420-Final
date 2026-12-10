# Princeton Bike Network Optimizer

**CEE 420: Urban AI · Diya Hundiwala and Vatsal Parikh · Princeton University**

Princeton has bike lanes and paths, but they do not yet form a continuous low-stress network. This project asks:

> **Which targeted bicycle infrastructure improvements would most increase low-stress connectivity to key
> destinations in Princeton under a fixed budget?**

We model Princeton's street network, score every segment with DVRPC's Level of Traffic Stress (LTS), and measure
how fragmented the low-stress (LTS 1–2) network is. We then pick a *portfolio* of hypothetical upgrades within a
budget and compare it with Princeton's 2017 Bicycle Mobility Plan, a shortest-gaps-first rule, random selection
and a single-corridor greedy rule. Results are explored in an interactive map dashboard with an AI planning
assistant that runs the same analysis engine.

> Exploratory planning scenarios based on public data and a simplified LTS model. Not an engineering study, cost
> estimate, or safety certification. See [docs/LIMITATIONS.md](docs/LIMITATIONS.md).

## Course deliverables
| Deliverable | Where |
|---|---|
| Final report (to the Municipality of Princeton) | Submitted on Canvas; every number in it comes from [`results/RESULTS.md`](results/RESULTS.md) |
| Poster | [`poster/princeton_bike_network_poster.pdf`](poster/princeton_bike_network_poster.pdf) |
| Reproducibility package | This repository; see [Reproduce everything](#reproduce-everything) |
| AI usage | [`docs/AI_USAGE.md`](docs/AI_USAGE.md) |

**Five-minute check:** install the dependencies (step 2 of the quick start), run `python -m pytest -q` (48 tests,
about 30 s), then start the dashboard with `uvicorn app.server:app --port 8000`.

## Try it
- **Static demo, nothing to install:** run `python3 -m http.server 8001 --directory demo` and open
  http://localhost:8001. It uses precomputed scenarios (budgets in $50K steps up to $2M). Its AI chat works only
  inside the hosted Claude artifact version, which is private to its owner.
- **Full app** (any budget or setting, the exact solver, the AI planning assistant): see the quick start below.

## Quick start: run the dashboard on your laptop
The processed data are committed, so nothing needs to be downloaded. Python 3.11 or newer is required.

1. Clone the repository:

```bash
git clone https://github.com/vhparikh/CEE420-Final.git && cd CEE420-Final
```

2. Create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
```

3. Optional, for the AI planning assistant: copy the example settings file, then put your key on the
   `ANTHROPIC_API_KEY=` line of `.env`. Skip this step and everything else still works.

```bash
cp .env.example .env
```

4. Start the dashboard, then open http://localhost:8000 in a browser:

```bash
uvicorn app.server:app --port 8000
```

### Using the dashboard
1. **Budget:** drag the slider or tap $250K / $500K / $1M / $2M.
2. **Priority:** All key places, Schools, Daily needs, or Underserved areas.
3. **Result:** the share of trips possible on comfortable streets, today versus with the upgrades.
4. **Where to build:** the ranked projects. Click one to zoom to it on the map; the numbered pins match the list.
5. **Same budget, other approaches:** the optimizer compared with the 2017 bike plan, shortest gaps first and
   random picks.
6. **Ask AI:** ask in plain English, for example "What if we had $1 million and focused on schools?". The
   assistant changes the plan for you and the map updates.
7. The **Today / With upgrades** switch on the map, and **How this works** at the top right.

To regenerate the results and figures, follow "Reproduce everything" below.

## Headline findings
<!-- HEADLINE:START -->
All numbers come from `results/RESULTS.md`, which is generated from `results/experiments.json`. The default
settings are LTS ≤ 2, a 150 m last-block allowance, and illustrative medium unit costs.

**Fragmentation today**
- Princeton's low-stress network is split into **377 islands**; the largest holds 51% of low-stress length.
- **66.2%** of pairs among 81 key destinations are connected by low-stress routes. Without the last-block
  allowance the figure is 39.4%, and with a 1.5× detour cap it is 48.4%.
- About 21% of residents have no school, grocery, health, library, civic or rail destination in their
  low-stress island.

**Optimizer vs. baselines at $500k**
- **Optimizer:** 92.7% of destination pairs connected (+26.5 points), using 3.6 km of upgrades.

| Strategy at $500k | Gain in destination pairs connected |
|---|---|
| Optimizer | +26.5 points |
| Single-corridor greedy | +12.7 points |
| Shortest gaps first | +8.4 points |
| Random (median of 100 trials) | +6.2 points |
| 2017 Bicycle Mobility Plan alignments | +2.0 points |

- The single-corridor greedy stalls at 78.9% at any budget. It cannot see corridors that only pay off together.

**Optimality check**
- Exact integer programming finds the same value as the optimizer on the primary metric at all 17 tested budgets
  (proven optimal in 14; the others stopped at the 60 s limit). On the residents metric it beats the greedy by up
  to 1.2 points.
- On 492 synthetic networks, the optimizer is exactly optimal 99.6% of the time.

**Trade-off: trip length**
- When low-stress routes must also be short (detour ≤ 1.5×), the gap largely closes. At $500k the optimizer
  reaches 59.3% against 57.6% for the 2017 plan, and at 2 km the plan is ahead (59.5% vs 57.3%).
- The optimizer links islands; the plan builds direct corridors such as Nassau Street. Both goals matter.

**Robust recommendations**
- These streets are selected in at least 2/3 of the sensitivity variants: **Bunn Drive, Mount Lucas Road,
  Stuart Road, Nassau Street and Witherspoon Street crossings, Rosedale Road, Great Road, Pretty Brook Road**.
- Check for recent work first: a Mount Lucas Road sidepath was paved in 2026.

**Fairness**
- The objective changes who benefits. At the same $500k, optimizing equal-weight destination pairs gives 1,858
  more residents low-stress access to an essential service. Optimizing for currently underserved residents gives
  4,805.

**AI assistant evaluation**
- 16/16 questions passed and 0 of 122 numbers were ungrounded.
- An earlier run had one arithmetic slip, which led to a fix; it is documented in `evaluation/results/`.
<!-- HEADLINE:END -->

## Repository map
| Path | What it is |
|---|---|
| `scripts/download_data.py` | Downloads raw data (DVRPC, OSM, Census, NJDOT, 2017 plan) into `data/raw/` with a retrieval log |
| `scripts/build_network.py` | Builds `data/processed/`: conflated network, destinations/origins, candidate corridors, 2017-plan matching |
| `scripts/data_audit.py` | Data-audit statistics (`docs/DATA_AUDIT_TABLES.md`) and the audit map |
| `scripts/run_experiments.py` | All experiments, then figures: `results/experiments.json`, `results/tables/`, `results/figures/` |
| `scripts/make_results_summary.py` | Writes `results/RESULTS.md` from the computed results |
| `scripts/build_static_demo.py` | Precomputes about 1,650 scenarios into `demo/`, a static, server-free copy of the dashboard |
| `src/pbo/` | The analysis package: `network`, `lts`, `destinations`, `accessibility`, `candidates`, `optimize`, `master_plan`, `scenario`, `experiments`, `figures`, `assistant`, `synthetic` |
| `app/` | Dashboard: FastAPI backend (`server.py`) and MapLibre front end (`static/`) |
| `evaluation/` | AI-assistant question set, evaluation harness and results |
| `tests/` | Unit tests on synthetic graphs and integration tests on the Princeton data |
| `config/` | Study area, cost assumptions |
| `data/reference/` | 2017 plan proposals (132 rows) and georeferenced plan map lines |
| `docs/` | Data audit, methodology, assumptions, limitations, data sources, costs, LTS method, related work, local context, AI usage |

## Reproduce everything
Requires Python ≥ 3.11 (developed on 3.13). Everything except the AI assistant runs without an API key.

1. Install the dependencies:

```bash
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
```

2. Download the raw data (about 70 MB, a few minutes):

```bash
python scripts/download_data.py
```

3. Build the network, destinations, candidates and 2017-plan matching (about 15 s). The processed outputs are
   already committed in `data/processed/`, so steps 2–3 can be skipped.

```bash
python scripts/build_network.py
```

4. Generate the data-audit tables and map:

```bash
python scripts/data_audit.py
```

5. Run all experiments and render the figures (about 30–45 min, dominated by exact-MILP checks; `--quick` takes about 10 min):

```bash
python scripts/run_experiments.py
```

6. Write the results summary:

```bash
python scripts/make_results_summary.py
```

7. Run the tests (48 tests, about 30 s). Optional end-to-end browser tests are in `tests/e2e/`: `hosted_chat_test.js` drives the hosted
   page's AI chat through `hosted_harness.py`, and `live_app_test.js` drives the local server app.

```bash
python -m pytest -q
```

8. Launch the dashboard, then open http://localhost:8000:

```bash
uvicorn app.server:app --port 8000
```

9. Optional: rebuild the static demo (`demo/`), which can be served by any static host and needs no server or
   API key:

```bash
python scripts/build_static_demo.py
```

10. Optional: enable the AI assistant. Copy `.env.example` to `.env` and set `ANTHROPIC_API_KEY`, then run the
   assistant evaluation, which calls the Claude API:

```bash
cp .env.example .env
```

```bash
python evaluation/run_assistant_eval.py
```

`data/raw/` is not committed (it is regenerated by step 2). `data/processed/` is committed so the dashboard and
experiments run without re-downloading. It contains OSM-derived data (© OpenStreetMap contributors, ODbL) and
attributes derived from DVRPC's LTS network.

## Method in one paragraph
The network uses OpenStreetMap topology, with DVRPC's published LTS conflated onto matched roads, DVRPC's own rule
table applied to roads DVRPC lacks, and off-street paths at LTS 1. Eighty-one key destinations (OSM) and 327
census blocks (30,681 residents, 30,617 of them in the modelled analysis) are snapped to the network with a 150 m last-block allowance. Connectivity is the
share of destination pairs (or resident–destination pairs) whose access points lie in the same low-stress island.
Candidate projects are 573 high-stress street corridors in Princeton. Each gets the least intensive facility that
reaches LTS 2 under DVRPC's table, with illustrative 2025 unit costs. Because an upgrade merges the islands it
touches, portfolio selection becomes a budgeted hypergraph-connectivity problem. We solve it with a path-based
greedy heuristic (captures complementary corridors, plus a knapsack safeguard), validated against an exact
multi-commodity-flow MILP (HiGHS) and exhaustive search. Details: [docs/METHODOLOGY.md](docs/METHODOLOGY.md).

## Documentation
- [Data audit](docs/DATA_AUDIT.md) · [generated audit tables](docs/DATA_AUDIT_TABLES.md)
- [Methodology](docs/METHODOLOGY.md) · [Assumptions](docs/ASSUMPTIONS.md) · [Limitations](docs/LIMITATIONS.md)
- [DVRPC LTS method](docs/LTS_METHODOLOGY_DVRPC.md) · [Related work and novelty](docs/RELATED_WORK.md)
- [Local context verification](docs/LOCAL_CONTEXT.md) · [Cost sources](docs/COSTS.md) · [Data sources](docs/DATA_SOURCES.md)
- [2017 plan extraction notes](data/reference/master_plan_2017_NOTES.md)
- [AI usage log](docs/AI_USAGE.md)

## Privacy and data ethics
Only public, aggregated data are used: census blocks, public road and POI data, and published plans. No personal
locations or individual records. The crash overlay uses DVRPC's public point layer and reports only aggregate
counts. The AI assistant sends the user's questions and tool outputs (network statistics) to the Claude API. It
does not send personal data unless a user types it.
