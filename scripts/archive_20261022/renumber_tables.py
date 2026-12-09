# -*- coding: utf-8 -*-
"""Renumber tables to first-citation order and fill the missing ablation table.

New scheme (order of first mention in the text):
  1 registry coverage        (§2.2)
  2 rule catalogue           (§2.2)
  3 label distribution       (§2.5)
  4 failure root cause       (§3.1)
  5 performance by layer     (§3.2)
  6 ablation                 (§3.4)
"""
from __future__ import annotations

import csv
from pathlib import Path

T = Path("outputs/tables")


def md_table(header: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


# ---------------- Table 1: registry coverage (English, verified against CSVs)
t1 = ["# Table 1. Registry coverage", "",
      md_table(
          ["Side", "Entries", "With mechanism flags", "Without flags", "Source"],
          [["A (foods / herbs)", "133", "35", "98",
            "NHC diet-therapy catalogue (106 entries) plus 27 evidence-extended additions"],
           ["B (ophthalmic drugs)", "62", "62", "0",
            "DailyMed labels, AAO PPP and textbooks; 38 class labels"]]),
      "",
      "Counts are taken directly from `data/seed/entities_a.csv` and `entities_b.csv`; "
      "mechanism flags are the strings the rule engine matches."]
(T / "table1_registry.md").write_text("\n".join(t1) + "\n", encoding="utf-8")

# ---------------- Table 3: label distribution (was table 4)
vd = list(csv.DictReader((T / "validation_distribution.csv").open(encoding="utf-8")))
t3 = ["# Table 3. Reference-label distribution per evaluation layer", "",
      md_table(["Layer", "Role", "Label semantics", "Level / status", "Cases"],
               [[r["dataset_id"], r["role"], r["label_semantics"], r["level_or_status"], r["count"]]
                for r in vd]),
      "",
      "The four layers differ in what a label means: `dev` and `intval` levels are "
      "rule-derived (design labels), `negval` is label absence, `layer1` expects UNKNOWN, "
      "and the 31 `inscope` cases carry literature-derived (provisional) grades."]
(T / "table3_validation.md").write_text("\n".join(t3) + "\n", encoding="utf-8")

# ---------------- Table 4: failure root cause (was table 5)
old5 = (T / "table5_failure_root_cause.md").read_text(encoding="utf-8")
t4 = old5.replace("# Table 5. Failure root-cause analysis",
                  "# Table 4. Failure root-cause analysis", 1)
(T / "table4_failure_root_cause.md").write_text(t4, encoding="utf-8")

# ---------------- Table 5: performance (was table 3)
old3 = (T / "table3_performance.md").read_text(encoding="utf-8")
t5 = old3.replace("# Table 3. Performance by evaluation layer",
                  "# Table 5. Performance by evaluation layer", 1)
(T / "table5_performance.md").write_text(t5, encoding="utf-8")

# ---------------- Table 6: ablation (missing, but cited by §3.4)
abl = list(csv.DictReader((T / "ablation_matrix.csv").open(encoding="utf-8")))
t6 = ["# Table 6. Component ablation (five configurations)", "",
      md_table(["Configuration", "Layer", "Predictions", "Accuracy", "Sensitivity (HIGH)", "Under-warning"],
               [[r["ablation_config"], r["dataset"], r["n"], r["accuracy"],
                 r["high_sensitivity"], r["under_warning_rate"]] for r in abl]),
      "",
      "`intval` columns use the 233-case consistency test (five seeds); `inscope` columns "
      "are the v2.2 eight-case subset (five seeds), kept for completeness and not the "
      "31-case series reported in §3.8."]
(T / "table6_ablation.md").write_text("\n".join(t6) + "\n", encoding="utf-8")

# ---------------- retire the old filenames
for stale in ["table3_performance.md", "table4_validation.md", "table5_failure_root_cause.md"]:
    p = T / stale
    if p.exists():
        p.unlink()
print("tables rebuilt:", sorted(p.name for p in T.glob("table*.md")))
