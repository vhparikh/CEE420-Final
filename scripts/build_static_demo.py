"""Build a static, server-free demo of the dashboard into demo/.

The live app (uvicorn app.server:app) computes any scenario on demand and includes the
AI assistant. This demo precomputes a grid of scenarios (LTS <= 2, 150 m allowance;
budgets in km and in medium-cost dollars; all objectives; all strategies except the
exact MILP) so the dashboard can be viewed from any browser without a backend. The
front end detects static mode (window.PBO_STATIC) and serves API calls from these files.

Usage:  python scripts/build_static_demo.py [--assets-only]
        (--assets-only re-copies the front end and findings without recomputing scenarios)
"""
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pbo import accessibility as acc  # noqa: E402
from pbo import candidates as candmod, destinations as destmod, scenario  # noqa: E402

OUT = ROOT / "demo"
BUDGETS = {
    "km": [round(x, 2) for x in np.arange(0, 4.01, 0.25)] + [5.0, 6.0, 8.0, 10.0],
    "usd_medium": [float(x) for x in range(0, 1_500_001, 50_000)] + [2_000_000.0, 2_500_000.0, 3_000_000.0],
}
STRATS = ["path_greedy", "master_plan", "shortest_gap", "random", "myopic_greedy"]
REC_KEYS = ["corridor_id", "rank", "label", "street", "from_street", "to_street", "length_m", "existing_lts",
            "intervention", "post_lts", "cost_low", "cost_medium", "cost_high", "budget_cost",
            "standalone_gain_pp", "leave_one_out_gain_pp", "role", "n_destinations_in_joined_islands",
            "destinations_in_joined_islands", "residents_in_joined_islands", "data_confidence"]


def r4(x):
    return round(float(x), 5)


def compact_metrics(m):
    out = {k: (r4(v) if isinstance(v, float) else v) for k, v in m.items() if k != "category_coverage"}
    out["category_coverage"] = {k: r4(v) for k, v in m["category_coverage"].items()}
    return out


def main():
    if "--assets-only" in sys.argv:
        copy_assets()
        print("copied front-end assets and findings into demo/")
        return
    t0 = time.time()
    E = scenario.engine()
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "data").mkdir(parents=True)
    (OUT / "data").mkdir(parents=True, exist_ok=True)
    meta = {
        "categories": destmod.CATEGORIES, "essential_categories": destmod.ESSENTIAL,
        "objectives": {k: v.to_dict() for k, v in acc.PRESET_OBJECTIVES.items()},
        "strategies": {k: v for k, v in scenario.STRATEGIES.items() if k != "milp"},
        "budget_units": {k: v for k, v in scenario.UNIT_LABEL.items() if k in BUDGETS},
        "defaults": {**scenario.DEFAULTS, "budget": 500000.0, "budget_unit": "usd_medium"},
        "disclaimer": scenario.DISCLAIMER, "assistant_available": False, "static": True,
        "grid": BUDGETS,
    }
    (OUT / "data" / "meta.json").write_text(json.dumps(meta))
    layers = E.layers(2, 150.0)
    for f in layers["network"]["features"]:
        p = f["properties"]
        for k in ("hw", "is_path", "in_princeton"):
            p.pop(k, None)
        f["geometry"]["coordinates"] = _round5(f["geometry"]["coordinates"])
    (OUT / "data" / "layers_2.json").write_text(json.dumps(layers, separators=(",", ":")))
    c, ce = E.candidates()
    corr = {r.corridor_id: {"label": r.label, "intervention": candmod.INTERVENTION_LABEL[r.intervention],
                            "post_lts": int(r.post_lts), "length_m": round(float(r.length_m), 1),
                            "cost_medium": round(float(r.cost_medium))} for r in c.itertuples()}
    seg = {}
    e = E.edges
    for r in e.itertuples():
        seg[int(r.eid)] = [None if r.speed_mph != r.speed_mph else float(r.speed_mph),
                           None if r.lanes_dir != r.lanes_dir else float(r.lanes_dir), r.hw, bool(r.is_path),
                           bool(r.in_princeton)]
    (OUT / "data" / "corridors.json").write_text(json.dumps({"corridors": corr, "segments": seg},
                                                            separators=(",", ":")))
    write_comp_pop(E)
    # scenarios
    detail, summary = {}, {}
    n = 0
    for unit, budgets in BUDGETS.items():
        for obj in acc.PRESET_OBJECTIVES:
            for strat in STRATS:
                for b in budgets:
                    r = E.run({"budget": b, "budget_unit": unit, "objective": obj, "strategy": strat},
                              set_current=False, detail=True)
                    key = f"{unit}|{obj}|{strat}|{b:g}"
                    summary[key] = {"before": r4(r["objective_metric"]["before"]),
                                    "after": r4(r["objective_metric"]["after"]), "spent": r4(r["spent"]),
                                    "length_km": r4(r["length_km"]), "n_selected": r["n_selected"],
                                    "solver_info": {k: (r4(v) if isinstance(v, float) else v)
                                                    for k, v in (r.get("solver_info") or {}).items()}}
                    detail[key] = {
                        "objective_metric": {k: r4(v) for k, v in r["objective_metric"].items()},
                        "metrics_after": compact_metrics(r["metrics_after"]), "spent": r4(r["spent"]),
                        "length_km": r4(r["length_km"]), "cost_usd": {k: round(v) for k, v in r["cost_usd"].items()},
                        "n_selected": r["n_selected"], "selected": r["selected"],
                        "island_merge": r["island_merge"], "corridor_island": r["corridor_island"],
                        "solver_info": summary[key]["solver_info"],
                        # per-corridor explanations only for the optimizer (keeps the demo small)
                        "recommendations": [{k: (round(x[k], 3) if isinstance(x[k], float) else x[k])
                                             for k in REC_KEYS} for x in r["recommendations"]]
                        if strat == "path_greedy" else [],
                        "projects": [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in p.items()}
                                     for p in r["projects"]],
                    }
                    n += 1
                print(f"  {unit} {obj} {strat}: {len(budgets)} scenarios ({time.time()-t0:.0f}s)", flush=True)
    base = {}
    for obj in acc.PRESET_OBJECTIVES:
        r = E.run({"budget": 0, "budget_unit": "km", "objective": obj}, set_current=False, detail=False)
        base[obj] = {"metrics_before": compact_metrics(r["metrics_before"]), "objective_label": r["objective_label"]}
    write_split(OUT / "data", detail, summary, base)
    copy_assets()
    sizes = {f.name: f.stat().st_size for f in (OUT / "data").iterdir()}
    print(f"built {n} scenarios in {time.time()-t0:.0f}s; sizes (MB):",
          {k: round(v / 1e6, 2) for k, v in sizes.items()})


def write_split(data_dir, detail, summary, base):
    """One file per (budget unit, objective) so the demo loads ~2 MB at a time."""
    groups = {}
    for key in detail:
        unit, obj = key.split("|")[:2]
        g = groups.setdefault(f"{unit}__{obj}", {"detail": {}, "summary": {}})
        g["detail"][key] = detail[key]
        g["summary"][key] = summary[key]
    for name, g in groups.items():
        (data_dir / f"sc_{name}.json").write_text(json.dumps(g, separators=(",", ":")))
    (data_dir / "base.json").write_text(json.dumps(
        {"base": base, "strategy_labels": scenario.STRATEGIES, "unit_labels": scenario.UNIT_LABEL,
         "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, separators=(",", ":")))


def write_findings(data_dir):
    """Compact study findings for the chat's study_findings tool (from results/experiments.json)."""
    from pbo import assistant

    ex = json.loads((ROOT / "results" / "experiments.json").read_text())
    d = ex["assistant_digest"]
    usd_tab = d["strategies"]["table"]["usd_medium"]
    out = {
        "summary": {**d["summary"], "note": "Percentages are shares of destination pairs connected by low-stress "
                                            "(LTS 1-2) routes unless stated; 150 m last-block allowance."},
        "strategies": {"metric": d["strategies"]["metric"], "budget_usd_rows": usd_tab,
                       "key": "path_greedy=optimizer, milp=exact solver, master_plan=2017 plan corridors, "
                              "shortest_gap=shortest gaps first, random=median of 100 random portfolios, "
                              "myopic_greedy=one-corridor-at-a-time greedy"},
        "robust": {"streets_selected_in_most_sensitivity_variants": d["robust_corridors"],
                   "variants": [v for v in d["sensitivity"] if v["unit"].startswith("usd")],
                   "note": "Values are the share of sensitivity variants (access radius, LTS threshold, inferred "
                           "LTS, service roads, parks, unit costs, curb-separated lanes) that select the street."},
        "trip_length": {**d["detour"], "note": "Detour-capped = low-stress route no longer than max(1.5x the shortest "
                                               "route, shortest + 400 m). Under this stricter test the optimizer's "
                                               "advantage over the 2017 plan mostly disappears."},
        "fairness": {"rows": [{k: r[k] for k in ("label", "km", "residents_newly_with_essential_access",
                                                 "eval_all_destinations", "eval_essential_services",
                                                 "eval_schools", "eval_underserved_essential")} for r in d["fairness"]],
                     "note": "Each row optimizes one priority at $500,000 and is scored on every metric (0-1)."},
        "method": {"text": " ".join(assistant.METHODOLOGY[k] for k in ("overview", "lts", "connectivity_metric",
                                                                     "candidates", "optimization"))},
        "costs": {"text": assistant.METHODOLOGY["costs"]},
        "limitations": {"text": assistant.METHODOLOGY["limitations"]},
        "data": {"text": assistant.METHODOLOGY["data_sources"]},
    }
    (data_dir / "findings.json").write_text(json.dumps(out, separators=(",", ":"), default=str))


def copy_assets():
    for f in (ROOT / "app" / "static").iterdir():
        if f.is_file():
            shutil.copy(f, OUT / f.name)
    html = (OUT / "index.html").read_text()
    html = html.replace("/static/", "./")
    html = html.replace("<head>", "<head>\n  <script>window.PBO_STATIC = true;</script>", 1)
    (OUT / "index.html").write_text(html)
    write_findings(OUT / "data")


def write_comp_pop(E):
    """Residents per baseline low-stress island (for destination popups in the demo)."""
    m = E.model(2, 150.0)
    labels = m.components(m.low_stress_mask())
    pop = {}
    for comp, p in zip(labels[m.orig_idx].tolist(), m.pop.tolist()):
        pop[str(comp)] = pop.get(str(comp), 0.0) + p
    (OUT / "data" / "comp_pop.json").write_text(json.dumps({"pop": pop, "total": float(m.pop.sum())}))


def _round5(c):
    if isinstance(c, (list, tuple)) and c and isinstance(c[0], (int, float)):
        return [round(c[0], 5), round(c[1], 5)]
    return [_round5(x) for x in c]


if __name__ == "__main__":
    main()
