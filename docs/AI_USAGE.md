# AI usage log

The course requires an accurate account of AI use. This log separates what AI tools produced from what the
students verified.

## Tools
- **Codex (2026-12-01):** reviewed the repository against the supplied syllabus and assembled a 48 × 36 inch PDF poster from existing figures and results; checked the poster layout and PDF dimensions. This does not replace student verification.
- **ChatGPT:** brainstorming and drafting the proposal (per the proposal's AI note).
- **Claude (claude.ai):** checking data sources, gathering supporting evidence, editing the proposal.
- **Claude Code (coding agent, Anthropic Claude models, cloud session on 2026-11-30):** implemented the
  repository end to end, with several parallel sub-agents for research and front-end work.
- **Claude API (`claude-opus-5-5`):** powers the in-app planning assistant at run time.
- **Claude (Blob agent, 2026-12-09 to 2026-12-14):** drafted and revised the final report from this repository's documentation and results, and tidied the repository for submission (README, `.gitignore`, `.env.example`).
- **ChatGPT / Codex (December 2026):** reviewed and revised the final report.

## What the coding agent produced (2026-11-30)
| Area | Agent output | Files |
|---|---|---|
| Data acquisition | Download scripts; switched to an Overpass mirror and TIGER `POP20` when the default endpoints failed | `scripts/download_data.py` |
| Data audit | Audit statistics, maps and narrative | `scripts/data_audit.py`, `docs/DATA_AUDIT*.md` |
| Related work | Review of DVRPC LINK and the literature, with novelty claims bounded | `docs/RELATED_WORK.md` |
| LTS method | Read DVRPC's code; transcribed the rule table; verified it against the published data (3,730/3,730 links) | `docs/LTS_METHODOLOGY_DVRPC.md`, `src/pbo/lts.py` |
| Local context | Checked the six problem-statement claims against news, minutes and plans | `docs/LOCAL_CONTEXT.md` |
| Costs | Unit-cost research and inflation adjustment | `config/costs.yaml`, `docs/COSTS.md` |
| 2017 plan | Extracted 132 proposals and vectorised and georeferenced the plan maps | `data/reference/master_plan_2017_*` |
| Analysis code | Network conflation, destinations, metrics, candidates, optimiser (greedy and MILP), baselines, experiments, figures | `src/pbo/*.py` |
| App | FastAPI backend, MapLibre front end, Claude tool-calling assistant | `app/`, `src/pbo/assistant.py` |
| Tests and evaluation | Unit and integration tests; 16-question assistant evaluation, run three times (a grader bug and one real assistant arithmetic slip were found and fixed; see `evaluation/README.md`) | `tests/`, `evaluation/` |
| Static demo | Precomputed scenario grid, a static API shim, and a private Claude artifact for viewing without a server | `scripts/build_static_demo.py`, `app/static/static-api.js`, `demo/` |

### Problems the agent found and fixed (worth understanding before presenting)
- **Truncated download.** DVRPC REST offset paging silently returned 1,998 of 5,831 links. Downloads now page by object id.
- **Wrong LTS from conflation:**
  - DVRPC trail links were being matched onto parallel roads.
  - Parking or frontage service roads were inheriting arterial LTS.
  
  Both are now excluded from matching.
- **Boolean bug.** A boolean column read back from GeoPackage as the string "False" made every road look residential.
- **Knapsack failure.** The ratio greedy could spend a tight budget on a cheap spur and miss a better link. A
  safeguard was added, with a regression test.
- **Snapping artefacts.** Destinations snapped onto 10 m driveway stubs. The last-block allowance now prefers
  substantial islands.

## Claims that need human verification before the report
1. The six local-context verdicts in `docs/LOCAL_CONTEXT.md`, especially claim 1 (Harrison St), which the agent
   could **not** verify. It found sharrows rather than bike lanes.
2. The spot-checked LTS of recommended corridors against Street View or field visits (e.g. Bunn Drive, Great
   Road, Mount Lucas Road).
3. The 2017 plan extraction: compare a sample of rows in `master_plan_2017_proposals.csv` with Map 7 and Map 8.
4. The cost sources cited in `docs/COSTS.md`.
5. Whether any recommended project is already built or under way.

## Student verification (Diya Hundiwala and Vatsal Parikh)
| Item | Verified by | Date | Notes |
|---|---|---|---|
| Local-context claims in `docs/LOCAL_CONTEXT.md` checked against cited sources | Diya | 2026-12-14 | I opened the sources and verified things that were flagged. I prompted the coding agent to make corrections were necessary. |
| Recommended project locations checked against dated imagery and municipal updates | Diya | 2026-12-14 | I chose a handful of locations to verify (Bunn Drive, Mount Lucas Road, Harrison Street) and they seemed to make sense to me. |
| Sample of the 2017 plan extraction compared with Maps 7 and 8 | Diya | 2026-12-14 | I confirmed a few including BMP17-011, BMP17-045, and BMP17-060, and they seemed to match up. |
| Cost sources and units in `docs/COSTS.md` reviewed | Diya | 2026-12-14 | Based on my limited knowledge about economics and urban studies, the data in this file seemed reasonable to me. I appreciated that it had the sources listed, but I noticed that the actual URLs were excluded. I prompted my coding agent to retrive the actual URLs and insert them because I think that would be useful for future reference.|
| Poster and demo access inspected | Diya | 2026-12-14 | The poster was submitted and we iterated on it outside this repo. Therefore, I removed any poster artifacts from this repo; the one we submitted on Canvas and presented in person is the final one. In terms of demo access, I made sure this repo was public so someone can set it up and run an instance of it. |
| LTS classifications and network connections spot-checked | Vatsal | 2026-12-14 | I looked into a handful of recommended segments, including Bunn Drive, Great Road, and Mount Lucas Road, in Google Street View against their LTS scores. The all seemed to be fast or multi-lane roads with no bike lanes, so a LTS 3/4 made sense. I also checked the dashboard map that the low-stress streets on either side of these gaps were truly disconnected today. |
| Destination and origin attachments inspected | Vatsal | 2026-12-14 | I looked at a few destinations and census blocks. While looking into population totals, I found that the report and repo had different resident counts. I traced this to 64 residents in blocks off the bike-legal network. Thus, I prompted my agent to explain the difference in the report. |
| Selected headline results and portfolio costs recalculated | Vatsal | 2026-12-14 | I compared the reports main numbers with results.md, and I also re-added the project costs in the recommended-projects table to confirm the total. Everything matched. |
| Dashboard interactions tested | Vatsal | 2026-12-14 | I tested the dashboard locally from a fresh clone and tried the budget slider, the four priorities, the project list and Today / With upgrades map toggle. The numbers I saw matched with results.md as well and all 48 tests passed. |
| AI assistant answers checked against their tool outputs | Vatsal | 2026-12-14 | I asked the AI assistant a few questions, such as changing the budget and focusing on specific schools, and checked that the numbers it gave matched the tool outputs and the dashboard. I also read the evaluation results in the evaluation folder, including the earlier unspent-budget error and its fix. |

Not independently verified: every network segment, destination, 2017 plan entry and construction-cost assumption. No comprehensive field survey was conducted.
