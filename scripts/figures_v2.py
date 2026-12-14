# -*- coding: utf-8 -*-
"""Render all five Mingmu figures with one visual language (run: python scripts/figures_v2.py)."""
from __future__ import annotations

import csv
import statistics
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import figstyle_mm as S

ROOT = Path(".")
SRC = ROOT / "outputs" / "figures" / "source_data"


# ---------------------------------------------------------------- helpers
def read_csv(name: str) -> list[dict]:
    with (SRC / name).open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def box(ax, x, y, w, h, title, body="", kind="io", tsize=6.2, bsize=4.9):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.22,rounding_size=1.0",
                                linewidth=0.95, edgecolor=S.EDGE[kind],
                                facecolor=S.TINT[kind], zorder=2))
    ax.text(x + w / 2, y + h - 2.0, title, ha="center", va="top",
            fontsize=tsize, fontweight="bold", color=S.INK, zorder=3)
    if body:
        ax.text(x + w / 2, y + h - 5.0, body, ha="center", va="top",
                fontsize=bsize, color=S.SOFT_INK, zorder=3, linespacing=1.35)


def flow(ax, x1, y1, x2, y2, label="", dashed=False):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=8, linewidth=0.95, color=S.GUIDE,
                                 linestyle=(0, (3, 2)) if dashed else "solid",
                                 shrinkA=0, shrinkB=0, zorder=1))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.2, label, ha="center",
                va="bottom", fontsize=4.6, color=S.MUTED, style="italic")


# ---------------------------------------------------------------- Figure 1
def fig1() -> None:
    """Architecture schematic: one filled block per role, in the project palette.

    Six colours, six roles; dark hairline borders and dark type keep the pastel
    fills readable. The rule layer carries the warmest block, so the eye lands on
    the only layer that may set the grade.
    """
    from matplotlib.patches import Rectangle

    S.apply_style()
    fig = plt.figure(figsize=(S.fs.mm_to_inch(160), S.fs.mm_to_inch(62)))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 38)
    ax.axis("off")

    STROKE = "#2E2E2E"
    LIGHT = "#4E4E4E"
    C = {
        "query": "#DBDAD3",
        "rule": "#F39F4E",
        "arbiter": "#EEB7D3",
        "report": "#FFDF97",
        "store": "#98CFE6",
        "graph": "#ADE7A8",
    }

    def box(x, y, w, h, title, body, fill, note=None, tsize=6.5, bsize=5.2):
        ax.add_patch(Rectangle((x, y), w, h, linewidth=0.7, edgecolor=STROKE,
                               facecolor=fill, zorder=2))
        ax.text(x + w / 2, y + h - 2.1, title, ha="center", va="top",
                fontsize=tsize, fontweight="bold", color="#1A1A1A", zorder=3)
        if body:
            ax.text(x + w / 2, y + h - 4.6, body, ha="center", va="top",
                    fontsize=bsize, color="#262626", zorder=3, linespacing=1.5)
        if note:
            ax.text(x + w / 2, y + 1.4, note, ha="center", va="bottom",
                    fontsize=4.6, color="#3E3E3E", style="italic", zorder=3)

    def arrow(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                     mutation_scale=7, linewidth=0.7,
                                     color=STROKE, shrinkA=0, shrinkB=0, zorder=1))

    # ---- one grid: six equal boxes, aligned columns and rows
    W, H = 19.0, 12.5
    TOP_Y, BOT_Y = 21.5, 4.0
    XS = (4.8, 28.6, 52.4, 76.2)          # four stage columns, equal gaps
    MID_TOP = TOP_Y + H / 2               # 27.75: horizontal connector line

    # ---- decision path (top row)
    box(XS[0], TOP_Y, W, H, "Query", "food or herb\n+ ophthalmic or oral drug\n+ patient factors",
        C["query"], note="unregistered → UNKNOWN", tsize=6.2, bsize=5.0)
    box(XS[1], TOP_Y, W, H, "Rule engine", "16 rules · 41 citations\ndeterministic",
        C["rule"], note="owns the grade", tsize=6.2, bsize=5.0)
    box(XS[2], TOP_Y, W, H, "LLM arbiter", "±1 grade maximum\nnever HIGH → LOW",
        C["arbiter"], note="escalation floor", tsize=6.2, bsize=5.0)
    box(XS[3], TOP_Y, W, H, "Report", "grade\nrule IDs\nevidence\naudit chain",
        C["report"], tsize=6.2, bsize=5.0)

    # ---- one fused retrieval layer (two equal cells, shared border) under rule + arbiter
    half = (XS[2] + W - XS[1]) / 2
    box(XS[1], BOT_Y, half, H, "Evidence store", "225 curated chunks\nA×5 > E×1 · top-5",
        C["store"], tsize=5.8, bsize=4.9)
    box(XS[1] + half, BOT_Y, half, H, "Knowledge graph", "1,867 nodes · 2,342 edges\nfills ≤2 of 5 slots",
        C["graph"], tsize=5.8, bsize=4.9)

    # ---- connectors (horizontal at the shared mid-line, vertical on box centres)
    for i in range(3):
        arrow(XS[i] + W, MID_TOP, XS[i + 1], MID_TOP)
    ax.text((XS[2] + W + XS[3]) / 2, MID_TOP + 1.6, "±1", ha="center", va="bottom",
            fontsize=4.8, color=LIGHT, style="italic", zorder=4)
    c_rule, c_arb = XS[1] + W / 2, XS[2] + W / 2
    arrow(c_rule, TOP_Y, c_rule, BOT_Y + H)
    arrow(c_arb, BOT_Y + H, c_arb, TOP_Y)
    ax.text(c_rule + 1.2, (TOP_Y + BOT_Y + H) / 2, "signals", ha="left", va="center",
            fontsize=4.8, color=LIGHT, style="italic", zorder=4)
    ax.text(c_arb + 1.2, (TOP_Y + BOT_Y + H) / 2, "top-5 evidence", ha="left", va="center",
            fontsize=4.8, color=LIGHT, style="italic", zorder=4)

    # ---- stage numbers, centred over each top box
    for n, x in enumerate(XS, 1):
        ax.text(x + W / 2, 35.8, str(n), fontsize=4.7, color=LIGHT, ha="center", va="center")

    S.save(fig, "figure1_architecture")


# ---------------------------------------------------------------- Figure 2
def fig2() -> None:
    S.apply_style()
    perf = read_csv("figure2_performance.csv")
    conf = read_csv("figure2_confusion.csv")
    # figure2_generalization_gap.csv retired (NUMBERS-04); panel c now renders
    # figure2_subset_accuracy.csv.

    fig = plt.figure(figsize=(S.fs.mm_to_inch(180), S.fs.mm_to_inch(136)))
    gs = fig.add_gridspec(2, 2, left=0.10, right=0.93, top=0.95, bottom=0.07,
                          hspace=0.34, wspace=0.30)

    methods = ["full_system", "lightrag", "naive_rag", "pure_llm"]
    ds_order = [("intval", "Internal consistency test (n = 233)"),
                ("inscope", "External series (31 items × 5 runs)")]

    # ---- panel a: high-risk sensitivity, mean ± SD across seeds
    ax = fig.add_subplot(gs[0, 0])
    rows = []
    for di, (ds, _) in enumerate(ds_order):
        base = di * 5
        for mi, m in enumerate(methods):
            vals = [float(r["sensitivity_high"]) for r in perf if r["dataset_id"] == ds and r["method"] == m]
            rows.append((base + (3 - mi), m, statistics.fmean(vals), statistics.pstdev(vals), ds))
    for y, m, mean, sd, ds in rows:
        ax.errorbar(mean, y, xerr=sd, fmt="o", ms=4.2, color=S.METHOD[m],
                    ecolor=S.METHOD[m], elinewidth=0.8, capsize=0, zorder=3)
    ax.set_yticks([r[0] for r in rows])
    ax.set_yticklabels([S.METHOD_LABEL[r[1]] for r in rows])
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.7, 8.7)
    ax.set_xlabel("High-risk sensitivity (mean ± SD across 5 seeds)")
    for di, (_, lab) in enumerate(ds_order):
        ax.text(-0.02, di * 5 + 3.55, lab, transform=ax.get_yaxis_transform(),
                ha="right", va="bottom", fontsize=4.8, color=S.MUTED, style="italic")
    S.panel_label(ax, "a", -0.42, 1.10)

    # ---- panel b: confusion matrix, external series pooled
    ax = fig.add_subplot(gs[0, 1])
    levels = ["high", "medium", "low", "unknown"]
    mat = np.zeros((4, 4))
    cnt = {}
    for r in conf:
        i, j = levels.index(r["gold_level"]), levels.index(r["predicted_level"])
        mat[i, j] = float(r["proportion"])
        cnt[(i, j)] = int(r["count"])
    im = ax.pcolormesh(np.arange(5), np.arange(5), mat, cmap=S.HEAT,
                       vmin=0, vmax=mat.max(), edgecolors="white", linewidth=0.8)
    ax.set_xlim(0, 4)
    ax.set_ylim(4, 0)
    ax.set_xticks(np.arange(4) + 0.5)
    ax.set_xticklabels(levels)
    ax.set_yticks(np.arange(4) + 0.5)
    ax.set_yticklabels(levels)
    ax.tick_params(length=0)
    ax.set_xlabel("Predicted level")
    ax.set_ylabel("Reference level")
    for i in range(4):
        for j in range(4):
            v = mat[i, j]
            if v >= 0.005:
                ax.text(j + 0.5, i + 0.5, f"{cnt[(i, j)]}\n{v*100:.0f}%", ha="center", va="center",
                        fontsize=4.6, color="white" if v > 0.25 else S.INK, linespacing=1.1)
            else:
                ax.text(j + 0.5, i + 0.5, "0", ha="center", va="center", fontsize=4.2, color=S.FAINT)
    for s in ax.spines.values():
        s.set_visible(False)
    # vector colour bar: fig.colorbar() embeds a raster image in the SVG
    cax = ax.inset_axes([1.045, 0.0, 0.035, 1.0])
    edges = np.linspace(0, mat.max(), 65)
    cax.pcolormesh(np.array([0, 1]), edges,
                   np.linspace(0, mat.max(), 64).reshape(-1, 1),
                   cmap=S.HEAT, vmin=0, vmax=mat.max())
    cax.set_xticks([])
    cax.set_ylim(0, mat.max())
    ticks = np.arange(0, mat.max() + 0.001, 0.1)
    cax.set_yticks(ticks)
    cax.set_yticklabels([f"{v:.1f}" for v in ticks])
    cax.yaxis.tick_right()
    cax.tick_params(length=1.5, labelsize=4.5)
    cax.set_ylabel("share of 155 predictions", fontsize=5)
    cax.yaxis.set_label_position("right")
    for side in cax.spines.values():
        side.set_linewidth(0.4)
    S.panel_label(ax, "b", -0.16, 1.08)

    # ---- panel c: external accuracy by subset (literature cases vs registry-scope pairs)
    ax = fig.add_subplot(gs[1, 0])
    sub = read_csv("figure2_subset_accuracy.csv")
    subsets = [("literature", "Literature (n = 7)", S.METHOD["full_system"]),
               ("registry_scope", "Registry-scope (n = 24)", S.METHOD["lightrag"])]
    xpos = np.arange(len(methods))
    width = 0.36
    for k, (skey, slab, colr) in enumerate(subsets):
        vals = [next(float(r["accuracy"]) for r in sub if r["method"] == m and r["subset"] == skey)
                for m in methods]
        off = (-0.5 + k) * width
        ax.bar(xpos + off, vals, width=width, color=colr, edgecolor="none", label=slab, zorder=3)
        for xi, v in zip(xpos + off, vals):
            ax.text(xi, v + 0.025, f"{v:.2f}", ha="center", va="bottom", fontsize=4.3, color=S.INK)
    ax.set_xticks(xpos)
    ax.set_xticklabels(["Full\nsystem", "Graph\nRAG", "Keyword\nRAG", "Direct\nLLM"], fontsize=4.6)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Exact four-level accuracy")
    S.panel_label(ax, "c", -0.30, 1.10)

    # ---- panel d: run-to-run stability (seed strips + mean)
    ax = fig.add_subplot(gs[1, 1])
    for di, (ds, _) in enumerate(ds_order):
        base = di * 5
        for mi, m in enumerate(methods):
            vals = [float(r["exact_4_level_accuracy"]) for r in perf if r["dataset_id"] == ds and r["method"] == m]
            y = base + (3 - mi)
            ax.scatter(np.array(vals) + np.linspace(-0.012, 0.012, len(vals)), [y] * len(vals),
                       s=10, color=S.DOT_FAINT, edgecolor="none", zorder=2)
            ax.plot(statistics.fmean(vals), y, "D", ms=3.8, color=S.METHOD[m], zorder=3)
    ax.set_yticks([r[0] for r in rows])
    ax.set_yticklabels([S.METHOD_LABEL[r[1]] for r in rows])
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.7, 8.7)
    ax.set_xlabel("Exact four-level accuracy (5 seeds; diamond = mean)")
    for di, (_, lab) in enumerate(ds_order):
        ax.text(-0.02, di * 5 + 3.55, lab, transform=ax.get_yaxis_transform(),
                ha="right", va="bottom", fontsize=4.8, color=S.MUTED, style="italic")
    S.panel_label(ax, "d", -0.30, 1.10)

    S.save(fig, "figure2_performance")


# ---------------------------------------------------------------- Figure 3
def fig3() -> None:
    """Arbiter behaviour: rule level -> final level, and changes per run."""
    S.apply_style()
    trans = read_csv("figure3_arbiter_transitions.csv")
    per = read_csv("figure3_changes_per_run.csv")

    fig = plt.figure(figsize=(S.fs.mm_to_inch(180), S.fs.mm_to_inch(58)))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.0], left=0.13, right=0.97,
                          top=0.90, bottom=0.24, wspace=0.52)

    # ---- a: transition table
    ax = fig.add_subplot(gs[0])
    before = ["high", "medium"]
    after = ["high", "medium", "low"]
    mat = np.zeros((2, 3))
    for r in trans:
        mat[before.index(r["before"]), after.index(r["after"])] = int(r["count"])
    row_tot = mat.sum(axis=1)
    ax.pcolormesh(np.arange(4), np.arange(3), mat, cmap=S.HEAT, vmin=0, vmax=mat.max(),
                  edgecolors="white", linewidth=1.2)
    from matplotlib.patches import Rectangle
    for i in range(2):
        for j in range(3):
            v = int(mat[i, j])
            if v == 0:
                # a real zero, not missing data: faint cell + "0" so the corner does not read as blank
                ax.add_patch(Rectangle((j, i), 1, 1, facecolor="#F2F2F2", edgecolor="white",
                                       linewidth=1.2, zorder=1.5))
                ax.text(j + 0.5, i + 0.5, "0", ha="center", va="center",
                        fontsize=5.0, color=S.MUTED)
                continue
            share = v / row_tot[i] * 100
            ax.text(j + 0.5, i + 0.5, f"{v}\n{share:.0f}%", ha="center", va="center",
                    fontsize=5.2, color="white" if mat[i, j] > mat.max() * 0.55 else S.INK,
                    linespacing=1.25)
    ax.set_xlim(0, 3)
    ax.set_ylim(2, 0)
    ax.set_xticks(np.arange(3) + 0.5)
    ax.set_xticklabels(after)
    ax.set_yticks(np.arange(2) + 0.5)
    ax.set_yticklabels([f"{lvl}\n(n = {int(n)})" for lvl, n in zip(before, row_tot)])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xlabel("Final level (after arbitration)")
    ax.set_ylabel("Rule level (before arbitration)")
    S.panel_label(ax, "a", -0.22, 1.10)

    # ---- b: changes per run
    ax = fig.add_subplot(gs[1])
    seeds = [r["seed"] for r in per]
    changed = [int(r["changed"]) for r in per]
    n = int(per[0]["n"])
    ys = np.arange(len(seeds))[::-1]
    ax.barh(ys, changed, height=0.55, color=S.METHOD["lightrag"], edgecolor="none")
    for y, c in zip(ys, changed):
        ax.text(c - 0.15, y, f"{c}/{n}", va="center", ha="right",
                fontsize=5.2, color=S.INK)
    mean = statistics.fmean(changed)
    ax.axvline(mean, color=S.MUTED, linewidth=0.7, linestyle=(0, (3, 2)))
    ax.text(mean + 0.12, ys[0] + 0.75, f"mean {mean:.1f}", fontsize=4.8, color=S.MUTED)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"run {s}" for s in seeds])
    ax.set_xlim(0, max(changed) + 1.0)  # dynamic ceiling — never truncate a bar
    ax.set_xlabel("Cases whose level changed")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    S.panel_label(ax, "b", -0.30, 1.10)

    S.save(fig, "figure3_arbiter_behaviour")


# ---------------------------------------------------------------- Figure 4
def fig4() -> None:
    S.apply_style()
    cases = read_csv("figure4_cases_per_layer.csv")
    comp = read_csv("figure4_grade_composition.csv")

    fig = plt.figure(figsize=(S.fs.mm_to_inch(180), S.fs.mm_to_inch(88)))
    gs = fig.add_gridspec(2, 1, left=0.16, right=0.97, top=0.95, bottom=0.12, hspace=0.55)

    ax = fig.add_subplot(gs[0])
    labels = {"dev": "Development", "intval": "Consistency test", "negval": "Negative controls",
              "layer1": "Out-of-scope rejection",
              "inscope": "External series (7 literature + 24 registry-scope)"}
    order = ["dev", "intval", "negval", "layer1", "inscope"]
    ys = np.arange(len(order))[::-1]
    vals = [int(next(r["n"] for r in cases if r["dataset"] == d)) for d in order]
    ax.barh(ys, vals, height=0.66, color=S.METHOD["lightrag"], edgecolor="none")
    for y, v in zip(ys, vals):
        ax.text(v + 5, y, f"{v}", va="center", fontsize=5.2, color=S.INK)
    ax.set_yticks(ys)
    ax.set_yticklabels([labels[d] for d in order])
    ax.set_xlim(0, 360)
    ax.set_xlabel("Cases")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    S.panel_label(ax, "a", -0.28, 1.10)

    ax = fig.add_subplot(gs[1])
    graded = ["dev", "intval", "inscope"]
    ys = np.arange(len(graded))[::-1]
    left = np.zeros(len(graded))
    for lv in ["high", "medium", "low"]:
        vals = np.array([float(next((r["proportion"] for r in comp
                                     if r["case_id"] == d and r["layer"] == lv), 0)) for d in graded])
        ax.barh(ys, vals, left=left, height=0.55, color=S.SEVERITY[lv],
                edgecolor="white", linewidth=0.6, label=lv.capitalize())
        for y, v, l0 in zip(ys, vals, left):
            if v >= 0.08:
                ax.text(l0 + v / 2, y, f"{v*100:.0f}%", ha="center", va="center",
                        fontsize=4.8, color=S.INK)
        left += vals
    ax.set_yticks(ys)
    ax.set_yticklabels([labels[d] for d in graded])
    ax.set_xlim(0, 1.004)
    ax.set_xlabel("Share of reference grades")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.34), ncol=3, fontsize=5)
    S.panel_label(ax, "b", -0.28, 1.10)
    S.save(fig, "figure4_evaluation_design")


# ---------------------------------------------------------------- Figure 5
def fig5() -> None:
    S.apply_style()
    comp = read_csv("figure5_failure_modes.csv")
    methods = ["full_system", "lightrag", "naive_rag", "pure_llm"]

    fig = plt.figure(figsize=(S.fs.mm_to_inch(180), S.fs.mm_to_inch(64)))
    ax = fig.add_axes([0.21, 0.30, 0.76, 0.62])
    ys = np.arange(len(methods))[::-1]
    left = np.zeros(len(methods))
    for lv in ["high", "medium", "low", "unknown"]:
        vals = np.array([float(next(r["proportion"] for r in comp
                                    if r["case_id"] == m and r["layer"] == lv)) for m in methods])
        ax.barh(ys, vals, left=left, height=0.55, color=S.SEVERITY[lv],
                edgecolor="white", linewidth=0.6, label=lv.capitalize())
        for y, v, l0 in zip(ys, vals, left):
            if v >= 0.07:
                ax.text(l0 + v / 2, y, f"{v*100:.0f}%", ha="center", va="center", fontsize=4.8,
                        color=S.INK)
        left += vals
    ax.set_yticks(ys)
    ax.set_yticklabels([S.METHOD_LABEL[m] for m in methods])
    ax.set_xlim(0, 1)
    ax.set_xlabel("Share of the 155 pooled predictions per method")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.26), ncol=4, fontsize=5)
    S.save(fig, "figure5_failure_modes")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    # Figure-number badges were removed at the author's request: the legends and the
    # submission file names identify each figure, and the in-canvas stamp competed with
    # the panel labels. Renders therefore carry no "Figure N" corner mark.


# ---------------------------------------------------------------- Figure 2 (stem figure6)
def fig6(out: str = "outputs/figures") -> None:
    """Worked example: (a) the screening report as displayed, (b) its five-stage trace.

    Layout fixed by the author on 2026-12-13: a white ground, the report page at the
    top under the caption "(a) Screening report as displayed", and the trace as five tinted,
    hairline-outlined boxes with small arrows under "(b) Five-stage trace of the same case".
    Lettering is sentence case throughout; grades and identifiers keep their own form
    (HIGH, MEDIUM, EV1-EV5, KG).

    Not in __main__: panel (a) is a capture of app/demo_en.py, a build input written by
    scripts/capture_demo_ui.py.
    """
    S.apply_style()
    import json
    recs = [json.loads(l) for l in (ROOT / "outputs/inscope31_full_multirun.jsonl")
            .read_text(encoding="utf-8").splitlines() if l.strip()]
    r = next(x for x in recs if x["case_id"] == "inscope_10994537" and x["seed"] == 42)
    demo = json.loads((ROOT / "demo/ginkgo_warfarin_example.json").read_text(encoding="utf-8"))

    from matplotlib.image import imread
    from matplotlib.patches import FancyArrowPatch, Rectangle
    # Build input: the English report page (app/demo_en.py), captured by
    # scripts/capture_demo_ui.py.
    ui = imread(ROOT / "outputs/figures/_ui_shot.png")

    seeds = [x for x in recs if x["case_id"] == r["case_id"]]
    same = sum(x["predicted_level"] == r["predicted_level"] for x in seeds)
    stages = [
        ("Query", [demo["food"], "× " + demo["drug"], "no patient factors"]),
        ("Rule layer", ["Ginkgo–anticoagulant", "bleeding", "MEDIUM · pharmacodynamic"]),
        ("Evidence", [f"{r['evidence_count']} chunks ({r['kg_evidence_count']} from KG)",
                      "EV1–EV5", "grades B/C"]),
        ("LLM arbiter", ["MEDIUM → HIGH", "bounded ±1", f"same in {same}/{len(seeds)} runs"]),
        ("Report", ["HIGH", f"confidence {r['predicted_confidence']:.3f}", "rule ID · EV1–EV5"]),
    ]

    # ---- geometry in mm: PX is one pixel of the 600 dpi canvas, K one pixel of the trace
    # panel, which is drawn 4075 px wide and scaled onto the page column
    PAPER, INK, MUTED, HAIR, ARROW = "#FFFFFF", "#161616", "#6F6A62", "#D2CCC0", "#827D74"
    TINTS = ["#F2F1EC", "#F7EDEA", "#EAF1F3", "#F3ECEF", "#F7F1E3"]
    PX = 25.4 / 600
    K = PX * 4075 / 4275
    W = 181.0
    X0, IMG_W = 100 * PX, 4075 * PX
    TOP, LABEL_H, GAP = 40 * PX, 70 * PX, 50 * PX
    img_h = IMG_W * ui.shape[0] / ui.shape[1]
    img_y = TOP + LABEL_H
    b_y = img_y + img_h + GAP
    BOX_TOP = b_y + 150 * K
    BOX_H = 600 * K
    H = BOX_TOP + BOX_H + 130 * K + 60 * PX

    fig = plt.figure(figsize=(S.fs.mm_to_inch(W), S.fs.mm_to_inch(H)))
    fig.add_artist(Rectangle((0, 0), 1, 1, transform=fig.transFigure, facecolor=PAPER,
                             edgecolor="none", zorder=-10))

    # ---- the capture, then an overlay axes measured in mm from the top-left corner
    ax_img = fig.add_axes([X0 / W, (H - img_y - img_h) / H, IMG_W / W, img_h / H])
    ax_img.imshow(ui, interpolation="antialiased")
    ax_img.axis("off")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")

    def caption(letter: str, text: str, y: float) -> None:
        ax.text(X0 - 0.15, y, letter, fontsize=5.8, fontweight="bold", color=INK,
                ha="left", va="center")
        ax.text(X0 + 4.3, y + 0.05, text, fontsize=5.2, color=MUTED, ha="left", va="center")

    # ---- (a) the report as displayed
    caption("(a)", "Screening report as displayed", TOP + 1.05)

    # ---- (b) the same case as a five-stage trace: one tinted box per stage
    caption("(b)", "Five-stage trace of the same case", b_y + 1.05)
    M, G, BW = 90 * K, 46 * K, 782 * K
    for i, (title, body) in enumerate(stages):
        x = M + i * (BW + G)
        ax.add_patch(Rectangle((x, BOX_TOP), BW, BOX_H, facecolor=TINTS[i],
                               edgecolor=HAIR, linewidth=0.3))
        cx = x + BW / 2
        ax.text(cx, BOX_TOP + 75 * K, title, ha="center", va="center", fontsize=5.4,
                fontweight="bold", color=INK)
        for j, line in enumerate(body):
            ax.text(cx, BOX_TOP + (180 + 62 * j) * K, line, ha="center", va="center",
                    fontsize=5.0, color=INK)
        if i < len(stages) - 1:
            ax.add_patch(FancyArrowPatch((x + BW + 8 * K, BOX_TOP + BOX_H / 2),
                                         (x + BW + 38 * K, BOX_TOP + BOX_H / 2),
                                         arrowstyle="-|>", mutation_scale=4.5, linewidth=0.45,
                                         color=ARROW, shrinkA=0, shrinkB=0))

    # pad 0: the white ground runs to the edge of the file
    if Path(out).as_posix() == "outputs/figures":
        for ext in ("svg", "pdf", "tiff", "png"):
            stale = Path(out, "figure6_worked_example." + ext)
            if stale.exists():
                try:
                    stale.unlink()
                except OSError:
                    pass
        S.fs.save_pub_figure(fig, Path(out) / "figure6_worked_example",
                             formats=["svg", "pdf", "tiff", "png"], dpi=600, pad=0.0)
        print("[figure]", "figure6_worked_example")
    else:  # a scratch directory: a preview is enough
        S.fs.save_pub_figure(fig, Path(out) / "figure6_worked_example", formats=["png"],
                             dpi=300, pad=0.0)
        print("[figure]", Path(out) / "figure6_worked_example.png")
