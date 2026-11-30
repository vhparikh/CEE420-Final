"""Publication-quality figures for the poster and report (results/figures/*.png|pdf).

Every figure is computed from processed data or results/experiments.json.
Colour roles follow a validated categorical order (dataviz reference palette);
LTS uses a blue (low stress) <-> red (high stress) diverging scale, which stays
legible for colour-vision deficiencies, with proposed upgrades in violet.
"""
from __future__ import annotations

import json

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from . import config, destinations as destmod  # noqa: E402
from .scenario import ScenarioEngine  # noqa: E402

FIG = config.RESULTS_DIR / "figures"
FIG.mkdir(parents=True, exist_ok=True)

TEXT, TEXT2, GRID = "#191919", "#666666", "#e4e4e4"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
STRAT_COLOR = {"path_greedy": SERIES[0], "master_plan": SERIES[1], "shortest_gap": SERIES[2], "random": SERIES[3],
               "myopic_greedy": SERIES[4], "milp": "#0e3d7e"}
STRAT_LABEL = {"path_greedy": "Optimizer (path greedy)", "milp": "Exact MILP", "master_plan": "2017 Plan corridors",
               "shortest_gap": "Shortest gaps first", "random": "Random (median, 5-95% band)",
               "myopic_greedy": "Single-corridor greedy"}
LTS_COLOR = {1: "#1757ac", 2: "#84b9f3", 3: "#f4a582", 4: "#c0392b"}
UPGRADE = "#6a4ce2"
SOURCE = "Data: DVRPC LTS network; OpenStreetMap contributors (ODbL); US Census 2020; Princeton 2017 Bicycle Mobility Plan."

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": TEXT,
    "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.titleweight": "bold", "axes.titlesize": 13,
    "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "legend.frameon": True,
    "legend.facecolor": "white", "legend.edgecolor": "#dddddd", "legend.framealpha": 0.92,
    "figure.dpi": 100, "savefig.dpi": 300, "savefig.bbox": "tight",
})


def _save(fig, name, source=SOURCE):
    if source:
        fig.text(0.01, -0.035, source, fontsize=7, color=TEXT2, ha="left", va="top")
    fig.savefig(FIG / f"{name}.png")
    fig.savefig(FIG / f"{name}.pdf")
    plt.close(fig)
    print("  wrote", name)


class Ctx:
    def __init__(self):
        self.E = ScenarioEngine()
        self.edges = self.E.edges
        self.boundary = gpd.read_file(config.PROCESSED_DIR / "princeton_boundary.geojson").to_crs(config.PROJECTED_CRS)
        p = config.RESULTS_DIR / "experiments.json"
        self.ex = json.loads(p.read_text()) if p.exists() else None

    def map_axes(self, figsize=(9, 9), ax=None):
        if ax is None:
            fig, ax = plt.subplots(figsize=figsize)
        else:
            fig = ax.figure
        ax.set_axis_off()
        minx, miny, maxx, maxy = self.boundary.total_bounds
        pad = 250
        ax.set_xlim(minx - pad, maxx + pad)
        ax.set_ylim(miny - pad, maxy + pad)
        ax.set_aspect("equal")
        self.boundary.boundary.plot(ax=ax, color="#555555", linewidth=0.9, linestyle=(0, (4, 2)), zorder=6)
        _scalebar(ax)
        return fig, ax


def _scalebar(ax, km=1):
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    x, y = x0 + 0.04 * (x1 - x0), y0 + 0.04 * (y1 - y0)
    ax.plot([x, x + km * 1000], [y, y], color=TEXT, linewidth=2.5, solid_capstyle="butt", zorder=10)
    ax.text(x + km * 500, y + 0.012 * (y1 - y0), f"{km} km", ha="center", fontsize=8, color=TEXT, zorder=10)
    ax.annotate("N", xy=(x1 - 0.04 * (x1 - x0), y0 + 0.12 * (y1 - y0)),
                xytext=(x1 - 0.04 * (x1 - x0), y0 + 0.05 * (y1 - y0)),
                arrowprops=dict(arrowstyle="-|>", color=TEXT, lw=1.5), ha="center", fontsize=9, color=TEXT)


# ------------------------------------------------------------------------- maps
def fig_existing_network(c: Ctx):
    e = c.edges
    fig, ax = c.map_axes()
    e[~e.is_path].plot(ax=ax, color="#cfcfcf", linewidth=0.5)
    fac = {"trail": ("Off-street path / trail", SERIES[5], 1.1), "bike_lane": ("Bike lane", SERIES[0], 2.0),
           "buffered": ("Buffered bike lane", SERIES[6], 2.0), "protected": ("Protected bike lane", SERIES[6], 2.0),
           "sharrows": ("Sharrows (shared lane)", SERIES[1], 1.6)}
    handles = [Line2D([], [], color="#cfcfcf", lw=1.5, label="Street (no bike facility)")]
    for f, (lab, col, lw) in fac.items():
        sub = e[e.facility == f]
        if len(sub):
            sub.plot(ax=ax, color=col, linewidth=lw, zorder=3)
            handles.append(Line2D([], [], color=col, lw=2.5, label=f"{lab}  ({sub.length_m.sum()/1000:.0f} km)"))
    handles.append(Line2D([], [], color="#555555", lw=1, ls="--", label="Municipal boundary"))
    ax.legend(handles=handles, loc="upper left", fontsize=8.5)
    ax.set_title("Existing bicycle infrastructure in and around Princeton")
    _save(fig, "fig01_existing_network")


def fig_lts(c: Ctx):
    e = c.edges
    fig, ax = c.map_axes()
    for l in (1, 2, 3, 4):
        sub = e[e.lts == l]
        sub.plot(ax=ax, color=LTS_COLOR[l], linewidth=0.6 if l < 3 else 1.5, zorder=2 + l)
    km = e[e.in_princeton].groupby("lts").length_m.sum() / 1000
    names = {1: "LTS 1 - most ages and abilities", 2: "LTS 2 - most adults", 3: "LTS 3 - confident riders",
             4: "LTS 4 - strong and fearless"}
    handles = [Line2D([], [], color=LTS_COLOR[l], lw=3, label=f"{names[l]}  ({km.get(l, 0):.0f} km in Princeton)")
               for l in (1, 2, 3, 4)]
    ax.legend(handles=handles, loc="upper left", fontsize=8.5, title="Level of Traffic Stress", title_fontsize=9)
    ax.set_title("Level of Traffic Stress (LTS) by segment")
    _save(fig, "fig02_lts_map")


def _components(c: Ctx, eids=()):
    m = c.E.model()
    mask = m.low_stress_mask(list(eids))
    labels = m.components(mask)
    e = c.edges.copy()
    pos = e.eid.map(m.eid_pos)
    e["comp"] = labels[m.eu[pos.values]]
    e["low"] = mask[pos.values]
    comp_len = e[e.low].groupby("comp").length_m.sum().sort_values(ascending=False)
    return e, comp_len


def _plot_islands(c: Ctx, ax, eids=(), n_color=7):
    e, comp_len = _components(c, eids)
    top = list(comp_len.index[:n_color])
    e[~e.low].plot(ax=ax, color="#e9e9e9", linewidth=0.8, zorder=1)
    small = e[e.low & ~e.comp.isin(top)]
    small.plot(ax=ax, color="#9a9a9a", linewidth=0.6, zorder=2)
    handles = []
    for i, cid in enumerate(top):
        sub = e[e.low & (e.comp == cid)]
        sub.plot(ax=ax, color=SERIES[i], linewidth=0.9, zorder=3)
        handles.append(Line2D([], [], color=SERIES[i], lw=3, label=f"Island {i+1}: {comp_len[cid]/1000:.0f} km"))
    handles.append(Line2D([], [], color="#9a9a9a", lw=3, label=f"{len(comp_len)-len(top)} smaller islands"))
    handles.append(Line2D([], [], color="#e9e9e9", lw=3, label="High-stress (LTS 3-4)"))
    if len(eids):
        c.edges[c.edges.eid.isin(eids)].plot(ax=ax, color=UPGRADE, linewidth=2.6, zorder=5)
        handles.append(Line2D([], [], color=UPGRADE, lw=3, label="Hypothetical upgrades"))
    return handles, comp_len


def fig_islands(c: Ctx):
    fig, ax = c.map_axes()
    handles, comp_len = _plot_islands(c, ax)
    ax.legend(handles=handles, loc="upper left", fontsize=8.5)
    ax.set_title(f"Princeton's low-stress network is split into {len(comp_len)} islands")
    _save(fig, "fig03_low_stress_islands")


def fig_destinations(c: Ctx):
    fig, ax = c.map_axes()
    o = c.E.origins.copy()
    o["dens"] = o.population / (o.geometry.area / 1e6)
    o.plot(ax=ax, column="dens", cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
        "b", ["#ffffff", "#cce3fd", "#6aabf1", "#1b64be"]), vmax=np.percentile(o.dens, 95), linewidth=0, zorder=1,
           alpha=0.9)
    c.edges[~c.edges.is_path].plot(ax=ax, color="#d5d5d5", linewidth=0.35, zorder=2)
    groups = {"Schools": (["school"], SERIES[1], "o"),
              "Essential services": (["grocery", "health", "library", "civic", "transit"], SERIES[7], "s"),
              "Parks & open space": (["park"], SERIES[5], "^"),
              "University & institutes": (["university"], SERIES[6], "D"),
              "Commercial centres": (["commercial"], SERIES[3], "P")}
    d = c.E.dest
    handles = []
    for lab, (cats, col, mk) in groups.items():
        sub = d[d.category.isin(cats)]
        ax.scatter(sub.geometry.x, sub.geometry.y, s=46, c=col, marker=mk, edgecolors="white", linewidths=1.2,
                   zorder=5)
        handles.append(Line2D([], [], marker=mk, color="w", markerfacecolor=col, markersize=9,
                              label=f"{lab} ({len(sub)})"))
    handles.append(matplotlib.patches.Patch(color="#6aabf1", label="Residential density (2020 census blocks)"))
    ax.legend(handles=handles, loc="upper left", fontsize=8.5)
    ax.set_title(f"{len(d)} key destinations and {int(c.E.origins.population.sum()):,} residents")
    _save(fig, "fig04_destinations")


def _headline(c: Ctx):
    if c.ex:
        return c.ex["headline_scenario"]
    return c.E.run({"budget": 500000, "budget_unit": "usd_medium"}, set_current=False)


def fig_recommendations(c: Ctx):
    h = _headline(c)
    _, ce = c.E.candidates()
    eids = ce[ce.corridor_id.isin(h["selected"])].eid.tolist()
    fig, ax = c.map_axes()
    e = c.edges
    e[e.lts <= 2].plot(ax=ax, color="#b6d5f8", linewidth=0.6, zorder=1)
    e[e.lts >= 3].plot(ax=ax, color="#f4a582", linewidth=1.2, zorder=2)
    sel = e[e.eid.isin(eids)]
    sel.plot(ax=ax, color=UPGRADE, linewidth=3.2, zorder=5)
    # label the top projects
    for i, p in enumerate(h["projects"][:8]):
        g = e[e.eid.isin(ce[ce.corridor_id.isin(p["corridor_ids"])].eid)].geometry.union_all()
        pt = g.centroid
        ax.annotate(f"{i+1}", (pt.x, pt.y), xytext=(8, 8), textcoords="offset points", fontsize=8, weight="bold",
                    color="white", zorder=11,
                    bbox=dict(boxstyle="circle,pad=0.25", fc=UPGRADE, ec="white", lw=1))
    lines = [f"{i+1}. {p['street']} ({p['extent']}) - {p['length_m']:.0f} m" for i, p in enumerate(h["projects"][:8])]
    ax.text(0.01, 0.99, "Top projects (by connectivity lost if removed)\n" + "\n".join(lines), transform=ax.transAxes,
            ha="left", va="top", fontsize=7.4, color=TEXT,
            bbox=dict(fc="white", ec="#cccccc", alpha=0.95, boxstyle="round,pad=0.4"), zorder=9)
    handles = [Line2D([], [], color="#b6d5f8", lw=3, label="Low-stress (LTS 1-2)"),
               Line2D([], [], color="#f4a582", lw=3, label="High-stress (LTS 3-4)"),
               Line2D([], [], color=UPGRADE, lw=3.5, label=f"Recommended upgrades ({h['length_km']:.1f} km)")]
    ax.legend(handles=handles, loc="lower right", fontsize=8.5)
    om = h["objective_metric"]
    ax.set_title(f"Optimizer portfolio at ${h['params']['budget']/1e3:.0f}k (illustrative medium costs): "
                 f"{100*om['before']:.0f}% -> {100*om['after']:.0f}% of destination pairs connected", fontsize=11)
    _save(fig, "fig05_recommended_improvements")


def fig_before_after(c: Ctx):
    h = _headline(c)
    _, ce = c.E.candidates()
    eids = ce[ce.corridor_id.isin(h["selected"])].eid.tolist()
    fig, axes = plt.subplots(1, 2, figsize=(15, 7.8))
    for ax, ids, title in [(axes[0], (), "Today"), (axes[1], eids, "After the $500k optimizer portfolio")]:
        c.map_axes(ax=ax)
        handles, comp_len = _plot_islands(c, ax, ids, n_color=5)
        ax.legend(handles=handles, loc="upper left", fontsize=7.5)
        ax.set_title(f"{title}: largest island {comp_len.iloc[0]/1000:.0f} km of {comp_len.sum()/1000:.0f} km "
                     f"low-stress", fontsize=11)
    fig.suptitle("Upgrades merge disconnected low-stress islands", x=0.01, ha="left", fontsize=14, weight="bold")
    _save(fig, "fig06_before_after_islands")


def fig_plan_vs_optimizer(c: Ctx):
    h = _headline(c)
    _, ce = c.E.candidates()
    plan = c.E.plan_matched()
    pe = ce[ce.corridor_id.isin(plan[plan.in_plan].corridor_id)].eid
    oe = ce[ce.corridor_id.isin(h["selected"])].eid
    fig, ax = c.map_axes()
    e = c.edges
    e.plot(ax=ax, color="#e3e3e3", linewidth=0.5, zorder=1)
    e[e.eid.isin(pe)].plot(ax=ax, color=SERIES[1], linewidth=2.0, zorder=3)
    e[e.eid.isin(oe)].plot(ax=ax, color=UPGRADE, linewidth=3.4, zorder=4)
    both = set(pe) & set(oe)
    handles = [Line2D([], [], color=SERIES[1], lw=3, label=f"2017 Plan alignments on high-stress streets "
                                                            f"({e[e.eid.isin(pe)].length_m.sum()/1000:.0f} km)"),
               Line2D([], [], color=UPGRADE, lw=3.5, label=f"Optimizer $500k portfolio ({h['length_km']:.1f} km; "
                                                          f"{e[e.eid.isin(both)].length_m.sum()/1000:.1f} km overlap)")]
    ax.legend(handles=handles, loc="upper left", fontsize=8.5)
    ax.set_title("2017 Bicycle Mobility Plan vs. optimizer recommendations")
    _save(fig, "fig13_plan_vs_optimizer")


# ------------------------------------------------------------------------- charts
def fig_curves(c: Ctx):
    st = pd.DataFrame(c.ex["strategies"])
    st = st[st.objective == "all_destinations"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), sharey=True)
    for ax, unit, xl in [(axes[0], "km", "Budget: km of corridor upgraded"),
                         (axes[1], "usd_medium", "Budget: illustrative 2025 USD (medium unit costs)")]:
        s = st[st.budget_unit == unit]
        base = s.baseline.iloc[0]
        xs = [0] + sorted(s.budget.unique())
        ax.axhline(100 * base, color=TEXT2, lw=1, ls=(0, (3, 3)))
        ax.text(xs[-1], 100 * base + 1, f"Today: {100*base:.0f}%", ha="right", fontsize=8, color=TEXT2)
        rnd = s[s.strategy == "random"].sort_values("budget")
        ax.fill_between([0] + list(rnd.budget), [100 * base] + list(100 * rnd.random_p5),
                        [100 * base] + list(100 * rnd.random_p95), color=STRAT_COLOR["random"], alpha=0.18, lw=0)
        for strat in ["random", "myopic_greedy", "shortest_gap", "master_plan", "path_greedy"]:
            g = s[s.strategy == strat].sort_values("budget")
            ax.plot([0] + list(g.budget), [100 * base] + list(100 * g.value), color=STRAT_COLOR[strat], lw=2,
                    marker="o", ms=4.5, label=STRAT_LABEL[strat], zorder=3 if strat == "path_greedy" else 2)
        m = s[s.strategy == "milp"].sort_values("budget")
        if len(m):
            ax.scatter(m.budget, 100 * m.value, marker="D", s=40, facecolors="none", edgecolors=STRAT_COLOR["milp"],
                       lw=1.4, zorder=4, label="Exact MILP (check)")
        ax.set_xlabel(xl)
        if unit.startswith("usd"):
            ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
                lambda v, _: f"${v/1e6:.1f}M" if v >= 1e6 else f"${v/1e3:.0f}k"))
        ax.set_ylim(max(0, 100 * base - 10), 100)
    axes[0].set_ylabel("Destination pairs connected by\nlow-stress routes (%)")
    h, l = axes[0].get_legend_handles_labels()
    order = [l.index(x) for x in [STRAT_LABEL["path_greedy"], "Exact MILP (check)", STRAT_LABEL["myopic_greedy"],
                                  STRAT_LABEL["shortest_gap"], STRAT_LABEL["random"], STRAT_LABEL["master_plan"]]
             if x in l]
    fig.legend([h[i] for i in order], [l[i] for i in order], loc="lower center", ncol=3, fontsize=9,
               bbox_to_anchor=(0.5, -0.12))
    fig.suptitle("Connectivity gained per unit of investment, by strategy", x=0.01, ha="left", fontsize=14,
                 weight="bold")
    _save(fig, "fig07_connectivity_vs_budget")


def fig_strategy_bars(c: Ctx):
    st = pd.DataFrame(c.ex["strategies"])
    s = st[(st.objective == "all_destinations") & (st.budget_unit == "usd_medium") & (st.budget == 500_000)]
    order = ["path_greedy", "milp", "myopic_greedy", "shortest_gap", "random", "master_plan"]
    s = s.set_index("strategy").loc[[o for o in order if o in s.strategy.values]]
    base = 100 * s.baseline.iloc[0]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    y = np.arange(len(s))[::-1]
    gains = 100 * s.value - base
    ax.barh(y, gains, color=[STRAT_COLOR[k] for k in s.index], height=0.6)
    for yi, (k, r) in zip(y, s.iterrows()):
        lbl = f"+{100*r.value-base:.1f} pp  ({100*r.value:.1f}%)"
        if k == "random":
            lbl += f"  [5-95%: {100*r.random_p5:.1f}-{100*r.random_p95:.1f}%]"
        ax.text(100 * r.value - base + 0.4, yi, lbl, va="center", fontsize=9, color=TEXT)
    ax.set_yticks(y, [STRAT_LABEL[k] for k in s.index])
    ax.set_xlabel(f"Gain in destination pairs connected (percentage points over today's {base:.1f}%)")
    ax.set_xlim(0, max(gains) * 1.45)
    ax.grid(axis="y", visible=False)
    ax.set_title("Same $500k budget, different strategies")
    _save(fig, "fig08_strategy_comparison_500k")


def fig_category(c: Ctx):
    st = pd.DataFrame(c.ex["strategies"])
    s = st[(st.objective == "all_destinations") & (st.budget_unit == "usd_medium") & (st.budget == 500_000)]
    after = s.set_index("strategy").loc["path_greedy", "category_coverage"]
    plan = s.set_index("strategy").loc["master_plan", "category_coverage"]
    before = c.ex["baseline"]["radius_150"]["category_coverage"]
    cats = sorted(before, key=lambda k: before[k])
    fig, ax = plt.subplots(figsize=(9, 4.6))
    y = np.arange(len(cats))
    ax.hlines(y, [100 * before[k] for k in cats], [100 * after[k] for k in cats], color="#cfcfcf", lw=3, zorder=1)
    ax.scatter([100 * before[k] for k in cats], y, color=TEXT2, s=55, zorder=3, label="Today")
    ax.scatter([100 * plan[k] for k in cats], y, color=STRAT_COLOR["master_plan"], s=55, marker="s", zorder=3,
               label="2017 Plan corridors, $500k")
    ax.scatter([100 * after[k] for k in cats], y, color=STRAT_COLOR["path_greedy"], s=70, zorder=4,
               label="Optimizer, $500k")
    for yi, k in zip(y, cats):
        ax.text(100 * after[k] + 1, yi, f"{100*after[k]:.0f}%", va="center", fontsize=8.5, color=TEXT)
    ax.set_yticks(y, [destmod.CATEGORIES[k] for k in cats])
    ax.set_xlabel("Residents with a low-stress connection to at least one destination of the type (%)")
    lo = min(min(before.values()), min(plan.values())) * 100
    ax.set_xlim(max(0, lo - 6), 100)
    ax.legend(loc="lower left", fontsize=8.5)
    ax.grid(axis="y", visible=False)
    ax.set_title("Access by destination type")
    ax.text(0, 1.01, "Nearly identical across types: one large low-stress island contains at least one destination of "
                     "every type,\nso access depends mainly on which island residents live in.", transform=ax.transAxes,
            fontsize=8.5, color=TEXT2, va="bottom")
    ax.title.set_position((0, 1.12))
    _save(fig, "fig09_access_by_category")


def fig_fairness(c: Ctx):
    rows = pd.DataFrame(c.ex["fairness"]["rows"])
    short = {"all_destinations": "All destination pairs", "essential_pairs": "Essential pairs (4x)",
             "schools": "Residents -> schools", "essential_services": "Residents -> essential",
             "residential_access": "Residents -> all", "underserved_essential": "Underserved residents (3x)"}
    metrics = {"eval_all_destinations": "Destination\npairs", "eval_residential_access": "Residents ->\nall",
               "eval_essential_services": "Residents ->\nessential", "eval_schools": "Residents ->\nschools",
               "eval_underserved_essential": "Underserved-\nweighted"}
    M = rows.set_index("objective")[list(metrics)] * 100
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.8), gridspec_kw={"width_ratios": [1.35, 1]})
    ax = axes[0]
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("seq", ["#cce3fd", "#519ced", "#1757ac", "#0e3d7e"])
    im = ax.imshow(M.values, cmap=cmap, vmin=M.values.min() - 2, vmax=100, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M.values[i, j]
            ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=9,
                    color="white" if v > M.values.mean() else TEXT)
    ax.set_xticks(range(M.shape[1]), list(metrics.values()), fontsize=8.5)
    ax.set_yticks(range(M.shape[0]), [short[k] for k in M.index], fontsize=9)
    ax.set_xlabel("Evaluated on metric (%)")
    ax.set_ylabel("Optimized for")
    ax.grid(False)
    ax.set_title("Each objective wins on its own metric", fontsize=11.5)
    ax2 = axes[1]
    r = rows.set_index("objective").loc[M.index]
    y = np.arange(len(r))
    ax2.barh(y, r.residents_newly_with_essential_access, color=SERIES[0], height=0.6)
    for yi, (k, rr) in zip(y, r.iterrows()):
        ax2.text(rr.residents_newly_with_essential_access + 60, yi, f"{rr.residents_newly_with_essential_access:,.0f}",
                 va="center", fontsize=9)
    ax2.set_ylim(len(r) - 0.5, -0.5)  # same row order as the heatmap
    ax2.set_yticks(y, [""] * len(y))
    ax2.set_xlim(0, r.residents_newly_with_essential_access.max() * 1.18)
    ax2.set_xlabel("Residents newly given a low-stress connection\nto an essential service (all previously underserved)")
    ax2.grid(axis="y", visible=False)
    ax2.set_title("Who benefits ($500k, medium costs)", fontsize=11.5)
    fig.suptitle("Different definitions of 'accessibility' produce different portfolios", x=0.01, ha="left",
                 fontsize=14, weight="bold")
    _save(fig, "fig10_fairness_objectives")


def fig_sensitivity(c: Ctx):
    rob = c.ex["sensitivity"]["robustness"]["usd_medium"]
    freq = pd.Series(rob["street_frequency"]).sort_values(ascending=True)
    freq = freq[freq >= 0.3].tail(18)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.4), gridspec_kw={"width_ratios": [1, 1.1]})
    ax = axes[0]
    cols = [SERIES[0] if f >= 0.6 else "#9dc8f7" for f in freq]
    ax.barh(range(len(freq)), 100 * freq.values, color=cols, height=0.65)
    ax.set_yticks(range(len(freq)), freq.index, fontsize=8.5)
    ax.axvline(60, color=TEXT2, lw=1, ls=(0, (3, 3)))
    ax.text(61, -0.9, "robust (>= 60%)", fontsize=8, color=TEXT2)
    ax.set_xlabel(f"Share of {rob['n_variants']} sensitivity variants selecting the street (%)")
    ax.set_xlim(0, 105)
    ax.grid(axis="y", visible=False)
    ax.set_title("Which recommendations are robust? ($500k)", fontsize=11.5)
    v = pd.DataFrame(c.ex["sensitivity"]["variants"].values())
    v = v[v.budget_unit.str.startswith("usd")]
    v = v.set_index("variant")
    ax2 = axes[1]
    y = np.arange(len(v))[::-1]
    ax2.hlines(y, 100 * v.baseline, 100 * v.value, color="#cfcfcf", lw=3)
    ax2.scatter(100 * v.baseline, y, color=TEXT2, s=40, label="Today", zorder=3)
    ax2.scatter(100 * v.value, y, color=SERIES[0], s=55, label="After optimizer portfolio", zorder=3)
    for yi, (k, r) in zip(y, v.iterrows()):
        ax2.text(max(100 * r.value, 100 * r.baseline) + 1, yi, f"overlap {r.jaccard_vs_base_edges:.2f}", va="center",
                 fontsize=7.5, color=TEXT2)
    ax2.set_yticks(y, [k.replace("_", " ") for k in v.index], fontsize=8.5)
    ax2.set_xlabel("Destination pairs connected (%)")
    ax2.set_xlim(0, 118)
    ax2.legend(loc="lower left", fontsize=8)
    ax2.grid(axis="y", visible=False)
    ax2.set_title("Sensitivity of baseline and outcome to assumptions", fontsize=11.5)
    _save(fig, "fig11_sensitivity")


def fig_optimality(c: Ctx):
    o = c.ex["optimality_synthetic"]
    ks = ["milp", "path_greedy", "myopic_greedy", "shortest_gap"]
    labs = ["Exact MILP", "Optimizer (path greedy)", "Single-corridor greedy", "Shortest gaps first"]
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    y = np.arange(len(ks))[::-1]
    ax.barh(y, [o[k]["pct_optimal"] for k in ks], color=[STRAT_COLOR[k] for k in ks], height=0.6)
    for yi, k in zip(y, ks):
        ax.text(o[k]["pct_optimal"] + 1, yi, f"{o[k]['pct_optimal']:.1f}% optimal; mean {100*o[k]['mean_ratio']:.1f}% "
                                            f"of optimum; worst {100*o[k]['min_ratio']:.0f}%", va="center", fontsize=8.5)
    ax.set_yticks(y, labs)
    ax.set_xlim(0, 175)
    ax.set_xlabel(f"Share of {o['n_instances']} synthetic instances solved optimally (vs exhaustive search)")
    ax.grid(axis="y", visible=False)
    ax.set_title("Validating the optimizer against exhaustive search")
    _save(fig, "fig12_optimality_validation", source="Synthetic grid networks (5x5, 6x6) with 4-15 useful candidates.")


def make_all():
    c = Ctx()
    print("figures ->", FIG)
    for f in (fig_existing_network, fig_lts, fig_islands, fig_destinations, fig_recommendations, fig_before_after,
              fig_plan_vs_optimizer):
        f(c)
    if c.ex:
        for f in (fig_curves, fig_strategy_bars, fig_category, fig_fairness, fig_sensitivity, fig_optimality):
            try:
                f(c)
            except Exception as exc:  # keep going; report
                print("  FAILED", f.__name__, exc)
