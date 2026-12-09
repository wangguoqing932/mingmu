# -*- coding: utf-8 -*-
"""Layout polish pass: tighter canvases, no dead space, consistent panel furniture."""
from pathlib import Path

p = Path("scripts/figures_v2.py")
t = p.read_text(encoding="utf-8")


def replace_between(text: str, start_marker: str, end_marker: str, new: str) -> str:
    i = text.index(start_marker)
    j = text.index(end_marker, i)
    return text[:i] + new + text[j:]


# ---------------- F1: fill the canvas, drop the clashing arrow label, widen Report
fig1 = '''def fig1() -> None:
    S.apply_style()
    fig = plt.figure(figsize=(S.fs.mm_to_inch(180), S.fs.mm_to_inch(64)))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 33)
    ax.axis("off")

    y, h = 13.5, 14.5
    box(ax, 1, y, 13.5, h, "Query", "food / herb\\n+ drug\\n+ patient factors", "io")
    box(ax, 17.5, y, 14.5, h, "Normalize", "133 × 62 registries\\nUNKNOWN if absent", "deterministic")
    box(ax, 35, y, 14.5, h, "Rule engine", "16 rules\\n37 citations\\nowns the grade", "deterministic")

    ax.add_patch(FancyBboxPatch((51.5, 4.6), 19.5, 25.6,
                                boxstyle="round,pad=0.3,rounding_size=1.2",
                                linewidth=0.5, linestyle=(0, (3, 2)),
                                edgecolor=S.EDGE["retrieval"], facecolor="none", zorder=1))
    ax.text(61.2, 30.8, "retrieval", ha="center", va="bottom", fontsize=5.0,
            color=S.EDGE["retrieval"], style="italic")
    box(ax, 53.3, 18.4, 16, 9.6, "Evidence store", "A×5 > E×1, top-5 chunks", "retrieval", 5.5, 4.5)
    box(ax, 53.3, 6.6, 16, 9.6, "Knowledge graph", "1,867 nodes / 2,342 edges", "retrieval", 5.5, 4.5)

    box(ax, 74, y, 13, h, "LLM arbiter", "±1 grade\\nescalation floor", "arbitration")
    box(ax, 90, y, 9, h, "Report", "rule IDs\\nevidence\\nchain", "io", 5.6, 4.5)

    flow(ax, 14.5, y + 7.2, 17.5, y + 7.2)
    flow(ax, 32, y + 7.2, 35, y + 7.2)
    flow(ax, 49.5, y + 10.5, 53.3, 22.4)
    flow(ax, 49.5, y + 4, 53.3, 12)
    flow(ax, 69.3, 22.4, 74, y + 10)
    flow(ax, 69.3, 12, 74, y + 4.5)
    flow(ax, 87, y + 7.2, 90, y + 7.2, "±1")

    keys = [("deterministic", "rule layer owns the grade"),
            ("retrieval", "evidence only, never grades"),
            ("arbitration", "bounded ±1 review"),
            ("io", "input / output")]
    x = 4
    for kind, label in keys:
        ax.add_patch(FancyBboxPatch((x, 2.2), 1.9, 1.9,
                                    boxstyle="round,pad=0.12,rounding_size=0.4",
                                    linewidth=0.5, edgecolor=S.EDGE[kind],
                                    facecolor=S.TINT[kind]))
        ax.text(x + 3.0, 3.15, label, fontsize=4.7, va="center", color=S.MUTED)
        x += 24.5

    ax.text(50, 0.55,
            "Every report carries the fired rule IDs, numbered evidence chunks ([EV1]–[EV5]) "
            "and the recorded arbitration chain — unregistered entities are answered UNKNOWN, never LOW.",
            ha="center", va="center", fontsize=4.8, color=S.MUTED)
    S.save(fig, "figure1_architecture")


'''
t = replace_between(t, "def fig1() -> None:", "# ---------------------------------------------------------------- Figure 2", fig1)

# ---------------- F2: tighter canvas, clearer furniture
t = t.replace('fig = plt.figure(figsize=(S.fs.mm_to_inch(180), S.fs.mm_to_inch(150)))',
              'fig = plt.figure(figsize=(S.fs.mm_to_inch(180), S.fs.mm_to_inch(136)))')
t = t.replace('hspace=0.42, wspace=0.34)', 'hspace=0.34, wspace=0.30)')

# annotate zero cells so the empty rows do not read as missing data
t = t.replace('''            v = mat[i, j]
            if v >= 0.005:
                ax.text(j, i, f"{cnt[(i, j)]}\\n{v*100:.0f}%", ha="center", va="center",
                        fontsize=4.6, color="white" if v > 0.25 else S.INK, linespacing=1.1)''',
              '''            v = mat[i, j]
            if v >= 0.005:
                ax.text(j, i, f"{cnt[(i, j)]}\\n{v*100:.0f}%", ha="center", va="center",
                        fontsize=4.6, color="white" if v > 0.25 else S.INK, linespacing=1.1)
            else:
                ax.text(j, i, "0", ha="center", va="center", fontsize=4.2, color="#B5B5B5")''')

# panel c legend to the free upper-left corner
t = t.replace('''              loc="lower right", fontsize=5, handletextpad=0.2, borderaxespad=0.3)''',
              '''              loc="upper left", fontsize=5, handletextpad=0.2, borderaxespad=0.3)''')

# panel d: dataset group labels, matching panel a
t = t.replace('''    ax.set_xlabel("Exact four-level accuracy (5 seeds; diamond = mean)")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    S.panel_label(ax, "d", -0.30, 1.10)''',
              '''    ax.set_xlabel("Exact four-level accuracy (5 seeds; diamond = mean)")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    for di, (_, lab) in enumerate(ds_order):
        ax.text(-0.02, di * 5 + 3.55, lab, transform=ax.get_yaxis_transform(),
                ha="right", va="bottom", fontsize=4.8, color=S.MUTED, style="italic")
    S.panel_label(ax, "d", -0.30, 1.10)''')

# ---------------- F3: tighter canvas
fig3 = '''def fig3() -> None:
    S.apply_style()
    fig = plt.figure(figsize=(S.fs.mm_to_inch(180), S.fs.mm_to_inch(50)))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 28)
    ax.axis("off")

    steps = [
        ("Input", "licorice + acetazolamide\\nage ≥ 65", "io"),
        ("1 · rule engine", "glycyrrhizin_hypokalemia_cai\\nHIGH, escalated by age", "deterministic"),
        ("2 · retrieval", "5 chunks (A×1, B×2, C×2)\\nlevels C–B", "retrieval"),
        ("3 · arbiter", "pre-arbiter HIGH\\nverdict HIGH, floor idle", "arbitration"),
        ("Report", "HIGH, confidence 0.80\\npotassium monitoring", "io"),
    ]
    w, h, gap = 16.5, 12.5, 3.8
    x = 1.0
    for i, (title, body, kind) in enumerate(steps):
        box(ax, x, 8.5, w, h, title, body, kind)
        if i:
            ax.text(x - gap / 2, 24.2, f"{i}", ha="center", va="center", fontsize=4.5,
                    color="white",
                    bbox=dict(boxstyle="circle,pad=0.26", fc=S.EDGE[kind], ec="none"))
        x += w + gap
    for i in range(len(steps) - 1):
        x1 = 1.0 + i * (w + gap) + w
        flow(ax, x1, 14.75, x1 + gap, 14.75)

    ax.text(50, 3.4,
            "One real case end to end: the rule layer sets the grade, retrieval only supplies evidence, "
            "the arbiter stays inside ±1.\\nEvery element is recoverable from the report object, so the case "
            "can be re-audited without rerunning the pipeline.",
            ha="center", va="center", fontsize=4.8, color=S.MUTED, linespacing=1.55)
    S.save(fig, "figure3_demo_case")


'''
t = replace_between(t, "def fig3() -> None:", "# ---------------------------------------------------------------- Figure 4", fig3)

# ---------------- F4: shorter canvas, legend closer
t = t.replace('fig = plt.figure(figsize=(S.fs.mm_to_inch(180), S.fs.mm_to_inch(118)))',
              'fig = plt.figure(figsize=(S.fs.mm_to_inch(180), S.fs.mm_to_inch(96)))')
t = t.replace('hspace=0.55)', 'hspace=0.42)')
t = t.replace('bbox_to_anchor=(0.5, -0.42), ncol=3, fontsize=5)',
              'bbox_to_anchor=(0.5, -0.34), ncol=3, fontsize=5)')

# ---------------- F5: shorter canvas
t = t.replace('fig = plt.figure(figsize=(S.fs.mm_to_inch(180), S.fs.mm_to_inch(78)))\n    ax = fig.add_axes([0.22, 0.24, 0.74, 0.66])',
              'fig = plt.figure(figsize=(S.fs.mm_to_inch(180), S.fs.mm_to_inch(64)))\n    ax = fig.add_axes([0.21, 0.30, 0.76, 0.62])')
t = t.replace('bbox_to_anchor=(0.5, -0.30), ncol=4, fontsize=5)',
              'bbox_to_anchor=(0.5, -0.26), ncol=4, fontsize=5)')

p.write_text(t, encoding="utf-8")
print("layout polish applied")
