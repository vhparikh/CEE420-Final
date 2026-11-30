"""Write results/RESULTS.md from results/experiments.json (+ assistant eval if present).

Every number in RESULTS.md is read from computed outputs, so the summary cannot drift
from the analysis. Usage:  python scripts/make_results_summary.py
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pbo import destinations as destmod  # noqa: E402

R = ROOT / "results"
ex = json.loads((R / "experiments.json").read_text())
L = []
pct = lambda v: f"{100*v:.1f}%"  # noqa: E731
LAB = {"path_greedy": "Optimizer (path greedy)", "milp": "Exact MILP", "master_plan": "2017 Plan corridors",
       "shortest_gap": "Shortest gaps first", "random": "Random (median of 100)", "myopic_greedy": "Single-corridor greedy"}


def md_table(df):
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in df.itertuples(index=False)]
    return out


b = ex["baseline"]
b150, b0 = b["radius_150"], b["radius_0"]
L += ["# Results", "",
      f"Generated from `results/experiments.json` ({ex['generated_utc']}). Figures: `results/figures/`; "
      "tables: `results/tables/`. All scenarios are exploratory; see `docs/LIMITATIONS.md`.", ""]
L += ["## 1. How fragmented is the low-stress network today?", ""]
L += [f"- Bike-legal network in the routing extent: {b150['network_km']:.0f} km; low-stress (LTS 1-2): "
      f"{b150['low_stress_km']:.0f} km ({pct(b150['low_stress_share'])}).",
      f"- In Princeton: " + ", ".join(f"LTS {k} {v:.0f} km" for k, v in b["princeton_km_by_lts"].items()) + ".",
      f"- The low-stress network forms **{b150['n_low_stress_components']} islands** "
      f"({b150['n_components_ge_1km']} of at least 1 km); the largest holds {b150['largest_component_km']:.0f} km "
      f"({pct(b150['largest_component_share'])} of low-stress length). Size distribution: "
      + ", ".join(f"{k} km: {v}" for k, v in b["component_size_distribution_km"].items()) + ".",
      f"- **Destination pairs connected by low-stress routes: {pct(b150['conn_all_destinations'])}** "
      f"(with the 150 m last-block allowance; {pct(b0['conn_all_destinations'])} with none; "
      f"{pct(b150['detour_all_destinations'])} if the low-stress route must be <= 1.5x the shortest route).",
      f"- Resident-to-destination accessibility: {pct(b150['conn_residential_access'])}; "
      f"{b['n_underserved_residents']:,.0f} of {b['n_residents_modelled']:,.0f} residents "
      f"({100*b['n_underserved_residents']/b['n_residents_modelled']:.0f}%) have no essential service in their "
      "low-stress island.", ""]
cov = b150["category_coverage"]
L += md_table(pd.DataFrame([{"Destination type": destmod.CATEGORIES[k], "Residents with low-stress access": pct(v)}
                            for k, v in sorted(cov.items(), key=lambda kv: kv[1])]))
L += [""]

st = pd.DataFrame(ex["strategies"])
L += ["## 2. Optimizer vs baselines", ""]
for obj, title in [("all_destinations", "Primary metric: destination pairs connected"),
                   ("residential_access", "Secondary metric: residents -> all destinations")]:
    for unit, b_ in [("usd_medium", 500_000), ("km", 2.0)]:
        s = st[(st.objective == obj) & (st.budget_unit == unit) & (st.budget == b_)].set_index("strategy")
        if s.empty:
            continue
        rows = []
        for k in ["path_greedy", "milp", "myopic_greedy", "shortest_gap", "random", "master_plan"]:
            if k not in s.index:
                continue
            r = s.loc[k]
            extra = f" (5-95%: {pct(r.random_p5)}-{pct(r.random_p95)})" if k == "random" else ""
            rows.append({"Strategy": LAB[k], "After": pct(r.value) + extra, "Gain (pp)": f"{r.gain_pp:+.1f}",
                         "Spent": f"${r.spent:,.0f}" if unit != "km" else f"{r.spent:.2f} km",
                         "km": f"{r.km:.2f}", "Corridors": int(r.n_selected),
                         "Detour-capped after": pct(r.detour_all_destinations) if "detour_all_destinations" in r and
                         pd.notna(r.get("detour_all_destinations")) else "-"})
        bl = s.baseline.iloc[0]
        budget_txt = f"${b_:,.0f} (medium unit costs)" if unit != "km" else f"{b_} km"
        L += [f"**{title}, budget {budget_txt}; today {pct(bl)}**", ""]
        L += md_table(pd.DataFrame(rows)) + [""]

L += ["### Connectivity vs budget (primary metric, %)", ""]
for unit in ("km", "usd_medium"):
    p = st[(st.objective == "all_destinations") & (st.budget_unit == unit)].pivot_table(
        index="budget", columns="strategy", values="value")
    p = (100 * p).round(1)
    p.index = [f"{x:g} km" if unit == "km" else f"${x/1e3:,.0f}k" for x in p.index]
    p = p[[c for c in LAB if c in p.columns]].rename(columns=LAB)
    L += md_table(p.reset_index().rename(columns={"index": "Budget"})) + [""]

L += ["## 3. Is the optimizer near-optimal?", ""]
o = ex["optimality_synthetic"]
L += [f"Synthetic grids ({o['n_instances']} instances, exhaustive search as ground truth):", ""]
L += md_table(pd.DataFrame([{"Method": LAB.get(k, k), "Optimal (%)": f"{o[k]['pct_optimal']:.1f}",
                             "Mean % of optimum": f"{100*o[k]['mean_ratio']:.1f}",
                             "Worst % of optimum": f"{100*o[k]['min_ratio']:.0f}"}
                            for k in ["milp", "path_greedy", "myopic_greedy", "shortest_gap"]])) + [""]
ms = st[st.strategy == "milp"].copy()
if len(ms):
    gr = st[st.strategy == "path_greedy"].set_index(["objective", "budget_unit", "budget"]).value
    ms["greedy"] = [gr.loc[(r.objective, r.budget_unit, r.budget)] for r in ms.itertuples()]
    ms["diff_pp"] = 100 * (ms.value - ms.greedy)
    n_opt = ms.milp_status.str.contains("Optimal").sum()
    L += [f"On Princeton ({len(ms)} MILP runs, 60 s limit, warm-started from greedy): solved to proven optimality "
          f"in {n_opt}/{len(ms)} runs. Greedy matched the MILP's value in {(ms.diff_pp.abs() < 0.005).sum()}/{len(ms)} "
          f"runs; the largest MILP improvement over greedy was {ms.diff_pp.max():.2f} pp "
          f"({ms.loc[ms.diff_pp.idxmax(), 'objective']}, {ms.loc[ms.diff_pp.idxmax(), 'budget']:g} "
          f"{ms.loc[ms.diff_pp.idxmax(), 'budget_unit']}).", ""]

h = ex["headline_scenario"]
L += [f"## 4. Recommended portfolio at ${h['params']['budget']:,.0f} (illustrative medium costs)", "",
      f"{pct(h['objective_metric']['before'])} -> **{pct(h['objective_metric']['after'])}** of destination pairs "
      f"connected; {h['length_km']:.2f} km; illustrative cost ${h['cost_usd']['low']:,.0f} (low) / "
      f"${h['cost_usd']['medium']:,.0f} (medium) / ${h['cost_usd']['high']:,.0f} (high).", ""]
L += md_table(pd.DataFrame([{"#": i + 1, "Street": p["street"], "Extent": p["extent"],
                             "Length (m)": f"{p['length_m']:.0f}", "Intervention": "; ".join(p["interventions"]),
                             "Medium cost": f"${p['cost_medium']:,.0f}",
                             "Loss if removed (pp)": f"{p['leave_one_out_gain_pp']:.2f}"}
                            for i, p in enumerate(h["projects"])])) + [""]

# Cross-check against facilities reported built or under way 2024-2026 (docs/LOCAL_CONTEXT.md)
RECENT = {"Mount Lucas Road": "sidepath extension paved by May 2026",
          "North Harrison Street": "interim buffered lanes Clearview-Terhune (Oct 2025)",
          "Harrison Street": "N. Harrison interim buffered lanes (Oct 2025); S. Harrison has none",
          "Armour Road": "advisory bike lanes (spring 2026)", "Cherry Hill Road": "shared-use path (2025-26)",
          "Washington Road": "University green lanes with delineators (Sept 2024)",
          "Witherspoon Street": "Phase II/III streetscape (sharrows only)",
          "Hamilton Avenue": "bikeway grant application 2025, project on hold"}
hits = [(p["street"], RECENT[p["street"]]) for p in h["projects"] if p["street"] in RECENT]
if hits:
    L += ["**Check before acting:** recommended streets with recent or ongoing municipal work that the data may not "
          "reflect: " + "; ".join(f"{s_} ({w})" for s_, w in dict(hits).items()) + ".", ""]

sens = ex["sensitivity"]
L += ["## 5. Sensitivity and robustness", ""]
v = pd.DataFrame(sens["variants"].values())
v["Today"] = v.baseline.map(pct)
v["After"] = v.value.map(pct)
v["Edge overlap with base"] = v.jaccard_vs_base_edges.map(lambda x: f"{x:.2f}")
v["Budget"] = v.apply(lambda r: f"{r.budget:g} km" if r.budget_unit == "km" else f"${r.budget/1e3:.0f}k ({r.budget_unit})",
                      axis=1)
L += md_table(v[["variant", "Budget", "Today", "After", "Edge overlap with base", "n_selected"]].rename(
    columns={"variant": "Variant", "n_selected": "Corridors"})) + [""]
for unit, r in sens["robustness"].items():
    f = {k: x for k, x in r["street_frequency"].items() if x >= 0.6}
    L += [f"Robust streets ({unit}, selected in >= 60% of {r['n_variants']} variants): "
          + (", ".join(f"{k} ({100*x:.0f}%)" for k, x in sorted(f.items(), key=lambda kv: -kv[1])) or "none"), ""]

fa = ex["fairness"]
L += ["## 6. Fairness: different objectives, different portfolios ($500k)", ""]
fr = pd.DataFrame(fa["rows"])
L += md_table(pd.DataFrame({
    "Objective": fr.label, "km": fr.km.map(lambda x: f"{x:.2f}"),
    "Residents newly with essential access": fr.residents_newly_with_essential_access.map(lambda x: f"{x:,.0f}"),
    "Dest. pairs": fr.eval_all_destinations.map(pct), "Residents->all": fr.eval_residential_access.map(pct),
    "Residents->essential": fr.eval_essential_services.map(pct), "Residents->schools": fr.eval_schools.map(pct)})) + [""]
L += ["Everyone newly connected to an essential service was, by definition, previously underserved (no essential "
      "service in their low-stress island).", ""]
L += [f"Baseline share of residents with low-stress access to an essential service: "
      f"{pct(fa['baseline_essential_access_share'])}.", ""]

cr = ex.get("crashes", {})
if cr.get("available"):
    L += ["## 7. Supplementary: crash overlay (descriptive only)", "",
          f"{cr['n_bicycle_crashes']} pedalcyclist crashes in Princeton {cr['years'][0]}-{cr['years'][-1]} "
          f"(NJTR-1 crash type 13); {cr['bike_crashes_within_20m_of_high_stress_roads']} "
          f"({100*cr['bike_crashes_within_20m_of_high_stress_roads']/max(1,cr['n_bicycle_crashes']):.0f}%) within 20 m "
          f"of an LTS 3-4 road; {cr['bike_crashes_within_20m_of_selected']} within 20 m of the $500k portfolio "
          f"({cr['selected_km']:.1f} km). Crash counts reflect exposure and reporting, not risk.", ""]

ev = ROOT / "evaluation" / "results" / "assistant_eval_results.json"
if ev.exists():
    e = json.loads(ev.read_text())["summary"]
    L += ["## 8. AI assistant evaluation", "",
          f"{e['n_passed']}/{e['n']} questions passed every automated check (model `{e['model']}`, {e['run_utc']}); "
          f"{e['numbers_checked']} numbers in replies checked against tool outputs, {e['numbers_ungrounded']} ungrounded. "
          "Per-check results: " + ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in e["by_check"].items()) +
          ". Details: `evaluation/results/assistant_eval_results.md`.", ""]
(R / "RESULTS.md").write_text("\n".join(L) + "\n")
print("wrote results/RESULTS.md")
