# -*- coding: utf-8 -*-
"""Draw the two schematic figures the auto-renderer cannot produce.

F1 — three-layer architecture (end-to-end pipeline + traceability)
F3 — worked-example audit chain (licorice x acetazolamide)

Both use the writer skill's shared style core (figure_style.py), so fonts, colours
and export policy match the data figures exactly.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

SKILL_SCRIPTS = Path(r"C:\Users\Administrator\.dsh\skills\medical-agent-writer\scripts")
sys.path.insert(0, str(SKILL_SCRIPTS))
import figure_style as fs  # noqa: E402
import figstyle_mm as mm  # noqa: E402  (project palette, mingmu-2)

OUT = Path("outputs/figures")
P = fs.PALETTE


def box(ax, x, y, w, h, title, body="", fc=None, ec=None, fs_title=6.2, fs_body=5.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.25,rounding_size=0.9",
                                linewidth=0.7, edgecolor=ec or P["neutral_dark"],
                                facecolor=fc or "white", zorder=2))
    ax.text(x + w / 2, y + h - 2.1, title, ha="center", va="top",
            fontsize=fs_title, fontweight="bold", color=P["neutral_dark"], zorder=3)
    if body:
        ax.text(x + w / 2, y + h - 5.4, body, ha="center", va="top",
                fontsize=fs_body, color=P["neutral_dark"], zorder=3, linespacing=1.35)


def arrow(ax, x1, y1, x2, y2, label="", color=None, fs=4.6):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=6, linewidth=0.7,
                                 color=color or P["neutral_mid"], zorder=1,
                                 shrinkA=0, shrinkB=0))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.1, label, ha="center", va="bottom",
                fontsize=fs, color=P["neutral_dark"])


def draw_f1() -> None:
    fs.apply_publication_style(font_size=7, axes_linewidth=0.8)
    fig = plt.figure(figsize=(fs.mm_to_inch(180), fs.mm_to_inch(96)))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 52)
    ax.axis("off")

    tint = {"det": mm.TINT["deterministic"], "ret": mm.TINT["retrieval"],
            "arb": mm.TINT["arbitration"], "out": mm.TINT["out"]}
    y0, h = 30, 15

    box(ax, 1, y0, 12, h, "Query", "food/herb\n+ drug\n+ patient factors", tint["out"])
    box(ax, 16, y0, 13, h, "Normalize", "registries\n133 x 62\nUNKNOWN if absent", tint["det"])
    box(ax, 32, y0, 14, h, "Rule engine", "16 rules\n38 citations\nowns the grade", tint["det"])
    box(ax, 49, 34, 15, 14, "Evidence store", "risk-guided\nA x5 > E x1\ntop-5 chunks", tint["ret"])
    box(ax, 49, 18, 15, 14, "Knowledge graph", "LightRAG\n1,867 nodes\n2,342 edges", tint["ret"])
    box(ax, 67, y0, 14, h, "LLM arbiter", "±1 grade max\nescalation floor\nblocks HIGH downgrade", tint["arb"])
    box(ax, 84, y0, 15, h, "Report", "rule IDs\nevidence [EVn]\narbitration chain", tint["out"])

    arrow(ax, 13, y0 + 7.5, 16, y0 + 7.5)
    arrow(ax, 29, y0 + 7.5, 32, y0 + 7.5)
    arrow(ax, 46, y0 + 11, 49, 39)
    arrow(ax, 46, y0 + 4, 49, 25)
    arrow(ax, 64, 41, 67, 39)
    arrow(ax, 64, 25, 67, 34)
    arrow(ax, 81, y0 + 7.5, 84, y0 + 7.5)

    # layer key (one row, evenly spaced, no overlap)
    key = [("Deterministic: owns the grade", tint["det"]),
           ("Retrieval: evidence only", tint["ret"]),
           ("Arbitration: ±1 + floor", tint["arb"]),
           ("Input / output", tint["out"])]
    x = 8
    for label, color in key:
        w = 19
        ax.add_patch(FancyBboxPatch((x, 11), 1.6, 1.6,
                                    boxstyle="round,pad=0.15,rounding_size=0.3",
                                    linewidth=0.4, edgecolor=P["neutral_mid"],
                                    facecolor=color, zorder=2))
        ax.text(x + 2.6, 11.8, label, fontsize=5.0, va="center",
                color=P["neutral_dark"])
        x += w + 2

    ax.text(50, 4.2,
            "Every report carries the fired rule IDs with mechanisms, the numbered evidence chunks ([EV1]-[EV5]) and the\n"
            "recorded arbitration chain (rule level -> arbiter level -> final level). Unregistered entities are rejected as\n"
            "UNKNOWN at the top level, never reported as LOW.",
            ha="center", va="center", fontsize=5.2, color=P["neutral_dark"], linespacing=1.5)

    fs.save_pub_figure(fig, OUT / "figure1_architecture",
                       formats=["svg", "pdf", "tiff", "png"], dpi=600)
    plt.close(fig)
    print("[f1] drawn")


def draw_f3() -> None:
    fs.apply_publication_style(font_size=7, axes_linewidth=0.8)
    fig = plt.figure(figsize=(fs.mm_to_inch(180), fs.mm_to_inch(64)))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 38)
    ax.axis("off")

    tint = {"in": mm.TINT["in"], "det": mm.TINT["deterministic"],
            "ret": mm.TINT["retrieval"], "arb": mm.TINT["arbitration"],
            "out": "#FDF3F3"}

    box(ax, 1, 20, 17, 14, "Input",
        "licorice (gancao)\n+ acetazolamide\npatient: age >= 65", tint["in"])
    box(ax, 22, 20, 18, 14, "Step 1 - rule engine",
        "flag: glycyrrhizin\nrule: glycyrrhizin_hypokalemia_cai\nlevel HIGH (escalated)", tint["det"])
    box(ax, 44, 20, 18, 14, "Step 2 - retrieval",
        "5 chunks: A x1, B x2, C x2\nCNKI cases + label text\nlevels C-B", tint["ret"])
    box(ax, 66, 20, 16, 14, "Step 3 - arbiter",
        "pre-arbiter HIGH\nverdict HIGH\nfloor not needed", tint["arb"])
    box(ax, 86, 20, 13, 14, "Report",
        "HIGH (conf 0.80)\nK+ monitoring\nfully traceable", tint["out"])

    for x in (18, 40, 62, 82):
        arrow(ax, x, 27, x + 4, 27)

    ax.text(50, 13.5,
            "Worked example of the audit chain: the deterministic rule engine sets the grade, retrieval only supplies evidence,\n"
            "and the arbiter stays inside the ±1 corridor. Every element above is recoverable from the report object, which is\n"
            "why the same case can be re-audited years later without rerunning the pipeline.",
            ha="center", va="top", fontsize=5.2, color=P["neutral_dark"], linespacing=1.5)

    fs.save_pub_figure(fig, OUT / "figure3_demo_case",
                       formats=["svg", "pdf", "tiff", "png"], dpi=600)
    plt.close(fig)
    print("[f3] drawn")


if __name__ == "__main__":
    draw_f1()
    draw_f3()
