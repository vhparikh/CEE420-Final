# Report and poster guide

This maps each required section of the final report and poster to the material in this repository. Numbers
should be copied from `results/RESULTS.md`, which is generated from the experiment outputs, so they stay
consistent. Do not retype numbers from memory.

## Poster (problem / data / method / findings / limitations)
| Panel | Content | Use |
|---|---|---|
| Problem | Princeton's lanes don't form a network. Question: which upgrades most increase low-stress connectivity under a budget? | Verified local context: `docs/LOCAL_CONTEXT.md`. Use "most often named as dangerous" (2022 open house), not "hardest to ride". Harrison St → Southern Way is **unverified**. |
| Data | DVRPC LTS, OSM, Census 2020, 2017 plan | `results/figures/fig02_lts_map.png`, `fig04_destinations.png`; audit facts in `docs/DATA_AUDIT.md` §2 |
| Baseline | Low-stress islands; % of destination pairs connected | `fig03_low_stress_islands.png`; RESULTS §1 |
| Method | Graph → islands → candidate corridors → budgeted portfolio (path greedy validated by MILP) | `docs/METHODOLOGY.md` §4–5; `fig12_optimality_validation.png` |
| Findings | Optimizer vs 2017 plan vs shortest gaps vs random at equal budget | `fig07_connectivity_vs_budget.png`, `fig08_strategy_comparison_500k.png`, `fig05_recommended_improvements.png`, `fig06_before_after_islands.png`, `fig13_plan_vs_optimizer.png` |
| Fairness | Objectives change who benefits | `fig10_fairness_objectives.png`, `fig09_access_by_category.png` |
| Robustness | Which recommendations survive changed assumptions | `fig11_sensitivity.png`; RESULTS §5 |
| Limitations | Crossings not modelled, data vintage, illustrative costs, last-block sensitivity | `docs/LIMITATIONS.md` (top 4 items) |
| Try it | Dashboard + AI assistant | QR code to the static demo; live app `uvicorn app.server:app` |

## Report outline (addressed to the Municipality of Princeton)
1. **Problem and motivation:** `LOCAL_CONTEXT.md` (verified claims only) and the 2023 Master Plan "Five C's".
2. **Related work:** `RELATED_WORK.md`. Be careful with novelty: budgeted bike-network optimisation exists
   (Lim et al. 2022; Natera Orozco et al. 2020; Mesbah et al. 2012). DVRPC LINK scores single segments and
   does not optimise portfolios. Our contribution is a portfolio optimiser on DVRPC LTS for Princeton,
   compared with the town's own plan, plus an AI interface.
3. **Data sources:** `DATA_SOURCES.md`, `DATA_AUDIT.md`.
4. **Methodology:** `METHODOLOGY.md`, `ASSUMPTIONS.md`, `LTS_METHODOLOGY_DVRPC.md`, `COSTS.md`.
5. **Findings:** RESULTS §1–4, with the figures listed above. Name the recommended projects with their
   extents, and cross-check each against `LOCAL_CONTEXT.md` for projects already built or under way.
6. **Evaluation:** RESULTS §2–3 (strategies, optimality) and §8 (AI assistant evaluation).
7. **Honest limitations:** `LIMITATIONS.md`.
8. **Stakeholder implications:**
   - Municipal staff get a transparent ranking with stated trade-offs.
   - Residents see that different objectives favour different neighbourhoods (RESULTS §6).
   - The University campus carries a large census population (dorms), which pulls resident-weighted objectives
     toward campus.
   - Recommendations on state roads (US 206, NJ 27) need NJDOT involvement.
9. **Privacy:** only aggregated public data are used (census blocks, public POIs, published plans). Crash data
   are reported only in aggregate. The assistant sends questions and network statistics to the Claude API and
   stores no personal data.
10. **Fairness:** RESULTS §6 and `fig10`. Explain that "maximising connectivity" is a value choice:
    equal-weight destination pairs, residents to essential services, and an underserved-weighted objective each
    produce different portfolios.
11. **Reproducibility appendix:** the README "Reproduce everything" commands, the test count (`pytest -q`) and
    the data retrieval date.
12. **AI usage disclosure:** `AI_USAGE.md`. Complete the student-verification table honestly.
