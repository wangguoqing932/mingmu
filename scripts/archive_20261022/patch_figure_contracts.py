# -*- coding: utf-8 -*-
"""One-off: align figure contracts with the delivered 4+1 figure set (no placeholders)."""
from pathlib import Path

C = Path("outputs/figures/contracts")


def patch(path: Path, pairs: list[tuple[str, str]]) -> None:
    t = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert old in t, f"{path.name}: pattern not found -> {old[:60]!r}"
        t = t.replace(old, new, 1)
    path.write_text(t, encoding="utf-8")
    print(f"[ok] {path.name}")


# ---- figure3 = demo case (was figure4)
patch(C / "figure3_demo_case.yaml", [
    ("# Figure contract: Figure 4 — Demo Case Report", "# Figure contract: Figure 3 — Demo Case Report"),
    ("figure_id: figure4_demo_case", "figure_id: figure3_demo_case"),
    ("figure_number: 4", "figure_number: 3"),
    ("outputs/figures/source_data/figure4_demo_case.csv",
     "outputs/figures/source_data/figure3_demo_case.csv"),
])

# ---- figure4 = reasoning trace (was figure5)
patch(C / "figure4_reasoning_trace.yaml", [
    ("# Figure contract: Figure 5 — Reasoning Trace", "# Figure contract: Figure 4 — Reasoning Trace"),
    ("figure_id: figure5_reasoning_trace", "figure_id: figure4_reasoning_trace"),
    ("figure_number: 5", "figure_number: 4"),
    ("outputs/figures/source_data/figure5_reasoning_trace.csv",
     "outputs/figures/source_data/figure4_reasoning_trace.csv"),
])

# ---- figure2: real panels b/c, real facets
patch(C / "figure2_performance.yaml", [
    ('facets: ["dataset: development", "dataset: internal_consistency", "dataset: external_validation"]',
     'facets: ["dataset: intval (internal consistency test, n=233)", '
     '"dataset: inscope (external case series, n=31 x 5 runs)"]'),
    ("""    content: >-
      Writer-phase panel: confusion counts (full_system, external pooled) derivable
      from baseline_predictions.jsonl — renders as placeholder until nature-figure
      builds it (renderer single-grain constraint, D7).
    plot_type: heatmap
    rows: gold_level
    cols: predicted_level
    cells: proportion""",
     """    content: >-
      Full system on the external case series, five runs pooled (n=155):
      gold level (rows) x predicted level (columns), cell = proportion of all
      predictions. Diagonal = exact agreement (134/155); every off-diagonal mass
      is a downgrade (arbiter), never a false HIGH.
    csv_path: outputs/figures/source_data/figure2_confusion.csv
    plot_type: heatmap
    rows: gold_level
    cols: predicted_level
    cells: proportion"""),
    ("""    content: >-
      Writer-phase panel: conformance (intval consistency test) vs external
      transfer (inscope case series) per metric. Gap = intval - inscope:
      sens -0.316 / acc -0.298 / under-warning +0.328 (performance_by_dataset.csv
      generalization_gap column); renders as placeholder until nature-figure.
    plot_type: grouped_bar""",
     """    content: >-
      Conformance (intval consistency test, n=233) vs external transfer (inscope
      case series, n=155 pooled) per metric. gap = intval - inscope:
      sensitivity -0.047 / exact accuracy -0.058 / under-warning +0.088
      (figure2_generalization_gap.csv). The v2.2 n=8 subset gaps
      (-0.316/-0.298/+0.328) are reported in the text as history.
    csv_path: outputs/figures/source_data/figure2_generalization_gap.csv
    plot_type: grouped_bar"""),
    ("""    - column: context_chars""",
     """    - column: evidence_count
      note: "context char count was not recorded in eval v2 (see panel_d deviation note)\""""),
])

print("[done] contracts aligned")
