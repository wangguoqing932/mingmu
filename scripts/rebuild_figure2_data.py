# -*- coding: utf-8 -*-
"""Rebuild Figure 2 source data from the v2.4 frozen predictions (no placeholders).

Outputs
-------
outputs/figures/source_data/figure2_performance.csv   per method x dataset x seed
outputs/figures/source_data/figure2_confusion.csv     full_system, inscope pooled (n=155)
outputs/figures/source_data/figure2_generalization_gap.csv
outputs/figures/source_data/figure5_failure_modes.csv per-method level composition (n=155)

Rules
-----
- intval  : baseline_predictions.jsonl (graded rows, 4 methods x 5 seeds x 233 cases)
- inscope : inscope31_full_multirun.jsonl (full_system) + inscope31_baselines.jsonl
- No re-scoring, no LLM calls: pure re-aggregation of frozen predictions.
"""
from __future__ import annotations

import csv
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(".").resolve()
SRC = ROOT / "outputs" / "figures" / "source_data"
LEVELS = ["high", "medium", "low", "unknown"]
METHODS = ["full_system", "lightrag", "naive_rag", "pure_llm"]


def load_jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def metrics(rows: list[dict]) -> dict:
    n = len(rows)
    gold_high = [r for r in rows if r["gold_level"] == "high"]
    tp = sum(1 for r in gold_high if r["predicted_level"] == "high")
    fn = len(gold_high) - tp
    gold_neg = [r for r in rows if r["gold_level"] != "high"]
    tn = sum(1 for r in gold_neg if r["predicted_level"] != "high")
    fp = len(gold_neg) - tn
    correct = sum(1 for r in rows if r["gold_level"] == r["predicted_level"])
    sens = tp / (tp + fn) if tp + fn else 0.0
    spec = tn / (tn + fp) if tn + fp else 1.0
    prec = tp / (tp + fp) if tp + fp else 0.0
    f1 = 2 * prec * sens / (prec + sens) if prec + sens else 0.0
    under = sum(1 for r in rows
                if r["gold_level"] in LEVELS and r["predicted_level"] in LEVELS
                and LEVELS.index(r["predicted_level"]) > LEVELS.index(r["gold_level"]))
    ev = [r["evidence_count"] for r in rows if isinstance(r.get("evidence_count"), (int, float))]
    return {"n": n, "acc": correct / n if n else 0.0, "sens": sens, "spec": spec,
            "f1": f1, "under": under / n if n else 0.0,
            "ev": statistics.fmean(ev) if ev else 0.0}


def main() -> int:
    preds = load_jsonl(ROOT / "outputs" / "baseline_predictions.jsonl")
    intval = [r for r in preds if r["dataset_id"] == "intval" and r["expected_behavior"] == "graded"]
    base = load_jsonl(ROOT / "outputs" / "inscope31_baselines.jsonl")
    multi = load_jsonl(ROOT / "outputs" / "inscope31_full_multirun.jsonl")

    rows_out: list[dict] = []

    # ---- intval: one row per method x seed
    for method in METHODS:
        per_seed = defaultdict(list)
        for r in intval:
            if r["baseline_method"] == method:
                per_seed[r["seed"]].append(r)
        for seed in sorted(per_seed):
            m = metrics(per_seed[seed])
            rows_out.append({
                "method": method, "dataset_id": "intval",
                "dataset_role": "internal_consistency", "phase": 4, "seed": seed,
                "sensitivity_high": f"{m['sens']:.3f}", "specificity_high": f"{m['spec']:.3f}",
                "f1_high": f"{m['f1']:.3f}", "exact_4_level_accuracy": f"{m['acc']:.3f}",
                "evidence_count": f"{m['ev']:.1f}"})

    # ---- inscope: full_system from the 5-run protocol, baselines from their own file
    full_by_seed = defaultdict(list)
    for r in multi:
        full_by_seed[r["seed"]].append(r)
    for seed in sorted(full_by_seed):
        m = metrics(full_by_seed[seed])
        rows_out.append({
            "method": "full_system", "dataset_id": "inscope",
            "dataset_role": "external_validation", "phase": 4, "seed": seed,
            "sensitivity_high": f"{m['sens']:.3f}", "specificity_high": f"{m['spec']:.3f}",
            "f1_high": f"{m['f1']:.3f}", "exact_4_level_accuracy": f"{m['acc']:.3f}",
            "evidence_count": f"{m['ev']:.1f}"})
    base_by = defaultdict(list)
    for r in base:
        base_by[(r["baseline_method"], r["seed"])].append(r)
    for method in ["lightrag", "naive_rag", "pure_llm"]:
        for seed in sorted({s for (mm, s) in base_by if mm == method}):
            m = metrics(base_by[(method, seed)])
            rows_out.append({
                "method": method, "dataset_id": "inscope",
                "dataset_role": "external_validation", "phase": 4, "seed": seed,
                "sensitivity_high": f"{m['sens']:.3f}", "specificity_high": f"{m['spec']:.3f}",
                "f1_high": f"{m['f1']:.3f}", "exact_4_level_accuracy": f"{m['acc']:.3f}",
                "evidence_count": f"{m['ev']:.1f}"})

    cols = ["method", "dataset_id", "dataset_role", "phase", "seed", "sensitivity_high",
            "specificity_high", "f1_high", "exact_4_level_accuracy", "evidence_count"]
    with (SRC / "figure2_performance.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows_out)

    # ---- confusion matrix: full_system, inscope pooled (n=155)
    pooled = [r for r in multi]
    cm = Counter((r["gold_level"], r["predicted_level"]) for r in pooled)
    total = sum(cm.values())
    with (SRC / "figure2_confusion.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["gold_level", "predicted_level", "proportion", "count"])
        w.writeheader()
        for g in LEVELS:
            for p in LEVELS:
                w.writerow({"gold_level": g, "predicted_level": p,
                            "proportion": f"{cm[(g, p)] / total:.4f}",
                            "count": cm[(g, p)]})

    # ---- generalization gap (v2.4, pooled semantics on both sides)
    intval_pooled = metrics([r for r in intval if r["baseline_method"] == "full_system"])
    inscope_pooled = metrics(pooled)
    pairs = [("Sens (HIGH)", intval_pooled["sens"], inscope_pooled["sens"]),
             ("Acc (exact)", intval_pooled["acc"], inscope_pooled["acc"]),
             ("Under-warn", intval_pooled["under"], inscope_pooled["under"])]
    with (SRC / "figure2_generalization_gap.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["metric", "intval", "inscope", "generalization_gap"])
        for name, a, b in pairs:
            w.writerow([name, f"{a:.3f}", f"{b:.3f}", f"{b - a:+.3f}"])

    # ---- figure 5: per-method level composition on the external series (n=155 each)
    comp_rows = []
    for method, rows in [("full_system", pooled),
                         ("lightrag", base_by and [r for r in base if r["baseline_method"] == "lightrag"]),
                         ("naive_rag", [r for r in base if r["baseline_method"] == "naive_rag"]),
                         ("pure_llm", [r for r in base if r["baseline_method"] == "pure_llm"])]:
        cnt = Counter(r["predicted_level"] for r in rows)
        n = sum(cnt.values())
        for lv in LEVELS:
            comp_rows.append({"case_id": method, "layer": lv,
                              "proportion": f"{cnt[lv] / n:.4f}", "count": cnt[lv]})
    with (SRC / "figure5_failure_modes.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["case_id", "layer", "proportion", "count"])
        w.writeheader()
        w.writerows(comp_rows)

    print("[figure2] rows:", len(rows_out))
    print("[figure2] intval full_system  sens/acc/under: "
          f"{intval_pooled['sens']:.3f}/{intval_pooled['acc']:.3f}/{intval_pooled['under']:.3f}")
    print("[figure2] inscope full_system pooled sens/acc/under: "
          f"{inscope_pooled['sens']:.3f}/{inscope_pooled['acc']:.3f}/{inscope_pooled['under']:.3f}")
    print("[figure2] per-run acc:", {s: round(metrics(v)["acc"], 4) for s, v in sorted(full_by_seed.items())})
    print("[figure2] confusion diagonal:", {g: cm[(g, g)] for g in LEVELS})
    print("[figure5] composition methods:",
          {m: dict(Counter(r["predicted_level"] for r in rows))
           for m, rows in [("full_system", pooled),
                           ("lightrag", [r for r in base if r["baseline_method"] == "lightrag"]),
                           ("naive_rag", [r for r in base if r["baseline_method"] == "naive_rag"]),
                           ("pure_llm", [r for r in base if r["baseline_method"] == "pure_llm"])]})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
