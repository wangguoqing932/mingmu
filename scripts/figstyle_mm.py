# -*- coding: utf-8 -*-
"""Shared visual language for every Mingmu figure.

PROJECT-LEVEL STYLE OVERRIDE (v1).
The skill's shared core (figure_style.py) supplies rcParams and the 600 dpi exporter;
this module adds the project palette on top instead of editing the skill's PALETTE,
so other projects are unaffected. If the palette changes, bump PALETTE_VERSION and
update the contracts' color_palette blocks in the same commit.

One palette, one type scale, one export policy. All five figures import from here so
that a colour means the same thing in Figure 2 and in Figure 5.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

PALETTE_VERSION = "mingmu-3"

SKILL = Path(r"C:\Users\Administrator\.zcode\skills\medical-agent-writer\scripts")
sys.path.insert(0, str(SKILL))
import figure_style as fs  # noqa: E402  (rcParams + 600 dpi exporter)

# ---------------------------------------------------------------- palette
# mingmu-2: anchored on NEJM/Lancet reference hues (ggsci nejm/lancet), low
# saturation, colourblind-safe. Design semantics unchanged from mingmu-1:
# the proposed system reads as the darkest / most saturated element and the
# baselines recede; severity encodes warmth; schematics stay near-white.
METHOD = {
    "full_system": "#F39F4E",   # palette orange — the proposed system
    "lightrag": "#98CFE6",      # palette blue — strongest baseline
    "naive_rag": "#ADE7A8",     # palette green — weaker baseline
    "pure_llm": "#DBDAD3",      # palette grey — ungrounded baseline
}
METHOD_LABEL = {
    "full_system": "Full system (Mingmu)",
    "lightrag": "Graph RAG",
    "naive_rag": "Keyword RAG",
    "pure_llm": "Direct LLM",
}

# Severity: warm-to-cool ordinal ramp, colour-blind distinguishable by lightness too.
SEVERITY = {
    "high": "#F39F4E",    # palette orange
    "medium": "#FFDF97",  # palette yellow
    "low": "#ADE7A8",     # palette green
    "unknown": "#DBDAD3", # palette grey
}

# Significance markers share the severity-red hue (darker step), one source of truth.
SIGNIF = {"*": "#BC3C29", "**": "#8F2D20"}

# Layer tints for the two schematics (F1, F3); edges carry the semantic hue.
TINT = {
    "io": "#DBDAD3",
    "in": "#DBDAD3",
    "out": "#DBDAD3",
    "deterministic": "#F39F4E",
    "retrieval": "#98CFE6",
    "arbitration": "#EEB7D3",
}
EDGE = {
    "io": "#6E6E6E",
    "in": "#6E6E6E",
    "out": "#6E6E6E",
    "deterministic": "#B8702E",
    "retrieval": "#3E8FB5",
    "arbitration": "#B06C92",
}

INK = "#1A1A1A"
MUTED = "#595959"
GRID = "#E3E6E8"
LINE_NEUTRAL = "#A9B0B7"  # brackets / guide lines that must not compete with data

# Neutral print-greys for non-semantic marks (schematic body text, arrows,
# zero-cell annotations, dumbbell connectors, background strip dots).
SOFT_INK = "#3A3A3A"
GUIDE = "#555555"
FAINT = "#B5B5B5"
CONNECT = "#C9C9C9"
DOT_FAINT = "#BDBDBD"

HEAT = LinearSegmentedColormap.from_list(
    "mingmu_blues", ["#FFFFFF", "#E7F3F9", "#98CFE6", "#4E93B4", "#265C74"])


def apply_style(font: float = 6.5, line: float = 0.6) -> None:
    fs.apply_publication_style(font_size=font, axes_linewidth=line)
    plt.rcParams.update({
        "axes.edgecolor": "#333333",
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlesize": font,
        "axes.titleweight": "bold",
        "axes.labelsize": font,
        "xtick.labelsize": font - 0.5,
        "ytick.labelsize": font - 0.5,
        "legend.fontsize": font - 0.7,
        "legend.frameon": False,
        "grid.color": GRID,
        "grid.linewidth": 0.4,
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
    })


def panel_label(ax, letter: str, x: float = -0.14, y: float = 1.08,
                size: float | None = None) -> None:
    ax.text(x, y, letter, transform=ax.transAxes, fontsize=size or 8.5,
            fontweight="bold", va="top", ha="left", color=INK)


def save(fig, name: str) -> None:
    out = Path("outputs/figures") / name
    for ext in ("svg", "pdf", "tiff", "png"):
        stale = out.with_suffix("." + ext)
        if stale.exists():
            try:
                stale.unlink()
            except OSError:
                pass
    fs.save_pub_figure(fig, out, formats=["svg", "pdf", "tiff", "png"], dpi=600, pad=0.02)
    plt.close(fig)
    print("[figure]", name)
