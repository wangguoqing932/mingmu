# -*- coding: utf-8 -*-
"""Table 3 becomes a per-dataset summary; the 80-row per-seed matrix moves to Table S1."""
from __future__ import annotations

import csv
import statistics
from collections import defaultdict
from pathlib import Path

T = Path("outputs/tables")
SUP = Path("docs/manuscript_supplementary")
SUP.mkdir(parents=True, exist_ok=True)

rows = list(csv.DictReader((T / "performance_matrix.csv").open(encoding="utf-8")))
COLS = ["dataset", "method", "seed", "n", "semantics", "accuracy", "high_sensitivity",
        "under_warning_rate", "unknown_rate", "false_low", "false_specific", "specificity",
        "false_positive_rate", "error_rate"]

# ---------------- Table S1: the full per-seed matrix ----------------
s1 = ["# Table S1. Per-seed performance matrix (80 rows: 4 evaluation layers x 4 methods x 5 seeds)", "",
      "Values are per-seed predictions; `n` is the number of predictions in that cell "
      "(cases x repeats). Blank cells mean the metric is undefined for that layer "
      "(sensitivity on the rejection and negative-control layers, specificity on the graded layers).", "",
      "| " + " | ".join(COLS) + " |", "|" + "|".join(["---"] * len(COLS)) + "|"]
for r in rows:
    s1.append("| " + " | ".join(r.get(c, "") for c in COLS) + " |")
(SUP / "table_S1_per_seed_performance.md").write_text("\n".join(s1) + "\n", encoding="utf-8")
print("S1 rows:", len(rows))

# ---------------- Table 3: per dataset x method summary ----------------
def mean(vals):
    vals = [float(v) for v in vals if v not in ("", None)]
    return statistics.fmean(vals) if vals else None


def fmt(v):
    return "" if v is None else f"{v:.3f}"


groups = defaultdict(list)
for r in rows:
    groups[(r["dataset"], r["method"])].append(r)

order_ds = ["intval", "negval", "layer1", "inscope"]
order_m = ["full_system", "lightrag", "naive_rag", "pure_llm"]
label = {"full_system": "Full system (Mingmu)", "lightrag": "Graph-retrieval RAG (LightRAG)",
         "naive_rag": "Keyword (naive) RAG", "pure_llm": "Direct LLM"}

out = ["# Table 3. Performance by evaluation layer and method (mean of five seeds)", "",
       "| Layer | Method | Cases (per seed) | Accuracy | Sensitivity (HIGH) | Under-warning | Unknown rate | Specificity |",
       "|---|---|---|---|---|---|---|---|"]
for ds in order_ds:
    for m in order_m:
        g = groups.get((ds, m))
        if not g:
            continue
        out.append(f"| {ds} | {label[m]} | {g[0]['n']} | {fmt(mean([r['accuracy'] for r in g]))} | "
                   f"{fmt(mean([r['high_sensitivity'] for r in g]))} | "
                   f"{fmt(mean([r['under_warning_rate'] for r in g]))} | "
                   f"{fmt(mean([r['unknown_rate'] for r in g]))} | "
                   f"{fmt(mean([r['specificity'] for r in g]))} |")
out += ["",
        "Means over five seeds; blank = metric undefined for that layer (sensitivity on the "
        "rejection and negative-control layers, specificity on the graded layers). "
        "The full per-seed matrix (80 rows) is Table S1.",
        ""]
(T / "table3_performance.md").write_text("\n".join(out), encoding="utf-8")
print("table3 rows:", len(out) - 6)
