# -*- coding: utf-8 -*-
"""Rebuild the per-dataset performance matrix / validation distribution for the v2.4
31-case external series (the old rows were the v2.2 8-case layer)."""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

T = Path("outputs/tables")
LEVELS = ["high", "medium", "low", "unknown"]


def load(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def metrics(rows: list[dict]) -> dict:
    n = len(rows)
    gold = Counter(r["gold_level"] for r in rows)
    high = gold["high"]
    tp = sum(1 for r in rows if r["gold_level"] == "high" and r["predicted_level"] == "high")
    correct = sum(1 for r in rows if r["gold_level"] == r["predicted_level"])
    under = sum(1 for r in rows if r["gold_level"] in LEVELS and r["predicted_level"] in LEVELS
                and LEVELS.index(r["predicted_level"]) > LEVELS.index(r["gold_level"]))
    unknown = sum(1 for r in rows if r["predicted_level"] == "unknown")
    false_low = sum(1 for r in rows
                    if r["gold_level"] in ("high", "medium") and r["predicted_level"] == "low")
    return {
        "accuracy": f"{correct / n:.3f}", "high_sensitivity": f"{tp / high:.3f}" if high else "",
        "under_warning_rate": f"{under / n:.3f}", "unknown_rate": f"{unknown / n:.3f}",
        "false_low": false_low, "specificity": "", "false_positive_rate": "", "error_rate": "0.0",
    }


multi = load(Path("outputs/inscope31_full_multirun.jsonl"))
base = load(Path("outputs/inscope31_baselines.jsonl"))

rows_new: list[dict] = []
by_seed = defaultdict(list)
for r in multi:
    by_seed[r["seed"]].append(r)
for seed in sorted(by_seed):
    m = metrics(by_seed[seed])
    rows_new.append({"dataset": "inscope", "method": "full_system", "seed": seed, "n": len(by_seed[seed]),
                     "semantics": "graded", **m})
by = defaultdict(list)
for r in base:
    by[(r["baseline_method"], r["seed"])].append(r)
for method in ["lightrag", "naive_rag", "pure_llm"]:
    for seed in sorted({s for (m_, s) in by if m_ == method}):
        m = metrics(by[(method, seed)])
        rows_new.append({"dataset": "inscope", "method": method, "seed": seed,
                         "n": len(by[(method, seed)]), "semantics": "graded", **m})

# keep non-inscope rows, replace inscope rows
old = list(csv.DictReader((T / "performance_matrix.csv").open(encoding="utf-8")))
fields = list(old[0].keys())
kept = [r for r in old if r["dataset"] != "inscope"]
with (T / "performance_matrix.csv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=fields)
    w.writeheader()
    w.writerows(kept + [{f: r.get(f, "") for f in fields} for r in rows_new])
print(f"performance_matrix: {len(kept)} kept + {len(rows_new)} inscope rows")

# validation_distribution: inscope gold counts
gold = Counter(r["gold_level"] for r in by_seed[sorted(by_seed)[0]])
vd = list(csv.DictReader((T / "validation_distribution.csv").open(encoding="utf-8")))
vfields = list(vd[0].keys())
kept_vd = [r for r in vd if r["dataset_id"] != "inscope"]
for lvl in ("high", "medium", "low"):
    if gold.get(lvl):
        kept_vd.append({"dataset_id": "inscope", "role": "in_scope_positive",
                        "label_semantics": "gold_risk_level", "level_or_status": lvl,
                        "count": gold[lvl]})
with (T / "validation_distribution.csv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=vfields)
    w.writeheader()
    w.writerows(kept_vd)
print("validation_distribution inscope:", dict(gold), "total", sum(gold.values()))


def md_table(name: str, title: str, fieldnames: list[str], rows: list[dict], note: str) -> None:
    out = [f"# {title}", "", "| " + " | ".join(fieldnames) + " |",
           "|" + "|".join(["---"] * len(fieldnames)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(f, "")) for f in fieldnames) + " |")
    out += ["", note]
    (T / name).write_text("\n".join(out) + "\n", encoding="utf-8")
    print("wrote", name, len(rows), "rows")


md_table("table3_performance.md", "table3_performance", fields,
         kept + [{f: r.get(f, "") for f in fields} for r in rows_new],
         "inscope rows: v2.4, 31 cases per seed (five seeds); intval/negval/layer1 rows: "
         "frozen phase-5 predictions. Under-warning = predicted level below reference level.")
md_table("table4_validation.md", "table4_validation", vfields, kept_vd,
         "inscope: 31 in-scope literature cases (15 HIGH / 16 MEDIUM reference grades).")
