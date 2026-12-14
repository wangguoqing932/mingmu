# -*- coding: utf-8 -*-
"""生成 executor→writer 交接门要求的 6 张表（outputs/tables/*.csv）v2 — layer-aware。

表清单（validate_handoff 硬指标）:
  1. registry_summary.csv         — 实体注册表概览
  2. rule_list.csv                — 规则清单
  3. performance_matrix.csv       — 4 基线 × 数据集 × seed，layer-aware 指标
  4. validation_distribution.csv  — 验证集分布（按语义：layer1=UNKNOWN 拒识目标，非 gold 准确率）
  5. dataset_summary.csv          — 数据集汇总
  6. performance_by_dataset.csv   — full_system 逐数据集（layer1 以拒识语义呈现，含 entity_queryable 拆分）
                                     no transfer/generalisation gap is computed (NUMBERS-04 retired it;
                                     the mixed 31-item series cannot support a gap estimate)

用法: python scripts/generate_tables.py   （须在 run_phase5_eval.py --full 完成后运行）
"""
from __future__ import annotations

import csv
import json
import sys
import io
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from phase5_scoring import score_group, semantics_for, METRIC_COLUMNS  # noqa: E402

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
OUT = ROOT / "outputs" / "tables"
OUT.mkdir(parents=True, exist_ok=True)


def w_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print(f"  {path.name}: {len(rows)} rows")


def _read(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    print("=== Generating 6 tables (layer-aware v2) ===\n")

    # ── 1. registry_summary ──
    foods = list(csv.DictReader(open(ROOT / "data/seed/entities_a.csv", encoding="utf-8-sig", newline="")))
    drugs = list(csv.DictReader(open(ROOT / "data/seed/entities_b.csv", encoding="utf-8-sig", newline="")))
    flagged_foods = sum(1 for r in foods if (r.get("flags") or "").strip())
    flagged_drugs = sum(1 for r in drugs if (r.get("flags") or "").strip())
    w_csv(OUT / "registry_summary.csv",
          ["entity_side", "total", "with_flags", "without_flags", "registry_source"],
          [["A (foods)", len(foods), flagged_foods, len(foods) - flagged_foods, "NHC catalog 106 + ext 27"],
           ["B (drugs)", len(drugs), flagged_drugs, len(drugs) - flagged_drugs, "DailyMed/AAO PPP/权威书籍 62 种 14 类"]])

    # ── 2. rule_list ──
    import yaml
    rules = yaml.safe_load(open(ROOT / "configs/rules.yaml", encoding="utf-8"))["rules"]
    rule_rows = []
    for r in rules:
        rule_rows.append([r["id"], r["severity"], r["risk_type"],
                          "; ".join(r.get("entity_a_flags") or []),
                          "; ".join(r.get("entity_b_flags") or []),
                          ", ".join(r.get("patient_factors") or []) or "-",
                          "; ".join(f"{k}:{v}" for k, v in (r.get("escalation_map") or {}).items()) or "-",
                          len(r.get("citations") or [])])
    w_csv(OUT / "rule_list.csv",
          ["rule_id", "severity", "risk_type", "entity_a_flags", "entity_b_flags",
           "patient_factors", "escalation_map", "citation_count"],
          rule_rows)

    # ── predictions ──
    preds_path = ROOT / "outputs/baseline_predictions.jsonl"
    preds = _read(preds_path) if preds_path.exists() else []
    if not preds:
        print("[FATAL] baseline_predictions.jsonl 为空——先运行 run_phase5_eval.py --full")
        return 1
    seeds = sorted(set(p["seed"] for p in preds))

    # The external in-scope baselines and the five full-system runs live in their own
    # frozen files (they are not rows of baseline_predictions.jsonl).  The per-seed
    # matrix must include them or it silently drops 25 of its 90 cells; Table S1 and
    # the unknown-rate columns are derived from this matrix.
    matrix_preds = list(preds)
    for rel in ("outputs/inscope31_full_multirun.jsonl", "outputs/inscope31_baselines.jsonl"):
        p = ROOT / rel
        if p.exists():
            matrix_preds.extend(_read(p))
    dedup: dict[tuple, dict] = {}
    for p in matrix_preds:
        dedup.setdefault((p["dataset_id"], p["baseline_method"], p["seed"], p["case_id"]), p)
    matrix_preds = list(dedup.values())

    agg: dict = {}
    for p in matrix_preds:
        agg.setdefault((p["dataset_id"], p["baseline_method"], p["seed"]), []).append(p)

    # ── 3. performance_matrix（layer-aware） ──
    header = ["dataset", "method", "seed", "n", "semantics",
              "accuracy", "high_sensitivity", "under_warning_rate",
              "unknown_rate", "false_low", "false_specific",
              "specificity", "false_positive_rate", "error_rate"]
    rows = []
    for (ds, method, seed), plist in sorted(agg.items()):
        sem = semantics_for(ds)
        s = score_group(plist, sem)
        row = [ds, method, seed, s["n"], sem]
        for col in ["accuracy", "high_sensitivity", "under_warning_rate",
                    "unknown_rate", "false_low", "false_specific",
                    "specificity", "false_positive_rate", "error_rate"]:
            row.append(s.get(col, ""))
        rows.append(row)
    w_csv(OUT / "performance_matrix.csv", header, rows)

    # ── 4. validation_distribution（语义感知） ──
    ext = ROOT / "data/datasets/extval-literature-cases"
    val_rows = []

    def add_dist(ds_id: str, role: str, label: str, cases: list[dict], field: str):
        dist = Counter(str(c.get(field)) for c in cases)
        for level, count in sorted(dist.items()):
            val_rows.append([ds_id, role, label, level, count])

    add_dist("dev", "dev_tuning", "gold_risk_level",
             _read(ROOT / "data/datasets/dev-guideline-label/cases.jsonl"), "gold_risk_level")
    add_dist("intval", "internal", "gold_risk_level",
             _read(ROOT / "data/datasets/intval-exam-bank/cases.jsonl"), "gold_risk_level")
    add_dist("negval", "in_scope_negative", "expected(negative_control)",
             _read(ext / "negval.jsonl"), "gold_risk_level")
    # layer1：按拒识语义呈现（gold 是 UNKNOWN 拒识目标，非准确率目标）
    add_dist("layer1", "out_of_scope_detection", "expected_behavior",
             _read(ext / "cases.jsonl"), "expected_behavior")
    add_dist("inscope", "in_scope_positive", "gold_risk_level",
             _read(ext / "cases_inscope.jsonl"), "gold_risk_level")
    w_csv(OUT / "validation_distribution.csv",
          ["dataset_id", "role", "label_semantics", "level_or_status", "count"], val_rows)

    # ── 5. dataset_summary ──
    n_intval = len(_read(ROOT / "data/datasets/intval-exam-bank/cases.jsonl"))
    n_negval = len(_read(ext / "negval.jsonl"))
    n_layer1 = len(_read(ext / "cases.jsonl"))
    n_inscope = len(_read(ext / "cases_inscope.jsonl"))
    n_dev = sum(1 for _ in open(ROOT / "data/datasets/dev-guideline-label/cases.jsonl", encoding="utf-8"))
    ds_rows = [
        ["dev-guideline-label", "development", "guideline", "label_guideline", n_dev, 320,
         "development set; engine reproduces the design table (321/321)"],
        ["intval-exam-bank", "internal_consistency", "exam_bank",
         "rule_engine_design_intent conformance (design-table gold; 216/233 rule-reproduction verified)",
         n_intval, 233,
         "A1: consistency test (216/233 rule-reproduction); 128 anchored for sensitivity analysis"],
        ["extval-literature-cases", "external_case_series", "literature",
         "provisional literature-derived grades for the 7 case reports; "
         "catalogue-derived reference for the 24 registry-scope pairs",
         n_layer1, 100,
         f"layer1 rejection ({n_layer1}) + inscope graded series ({n_inscope}) + negval ({n_negval} pairs)"],
    ]
    w_csv(OUT / "dataset_summary.csv",
          ["dataset_id", "role", "source_type", "ground_truth_method", "n_cases", "expected_n", "note"], ds_rows)

    # ── 6. performance_by_dataset（full_system，seeds 池化，layer1 拆分） ──
    # NUMBERS-04: no transfer/generalisation gap is computed. The old gap column
    # subtracted the 204/233 internal case-majority value from the 30/31 mixed
    # in-scope value (+0.092), i.e. it compared a catalogue-derived internal
    # reference with a series that mixes 24 catalogue-scope pairs into the
    # denominator. The manuscript reports the two series separately and makes no
    # transfer claim, so the column is removed rather than left to drift.
    by_rows = []
    for ds in ["intval", "negval", "layer1", "inscope"]:
        plist = [p for p in preds if p["dataset_id"] == ds and p["baseline_method"] == "full_system"]
        sem = semantics_for(ds)
        s = score_group(plist, sem)
        row = [ds, s["n"], s["n"] // 5, sem]
        for col in ["accuracy", "high_sensitivity", "under_warning_rate",
                    "unknown_rate", "false_low", "false_specific",
                    "specificity", "false_positive_rate", "error_rate"]:
            row.append(s.get(col, ""))
        by_rows.append(row)
        # layer1 拆分：可构造实体查询 vs pair_unavailable
        if ds == "layer1":
            for sub, tag in [(lambda p: bool(p.get("entity_a")), "layer1_entity_queryable"),
                             (lambda p: not p.get("entity_a"), "layer1_pair_unavailable")]:
                sp = [p for p in plist if sub(p)]
                s2 = score_group(sp, sem)
                row2 = [tag, s2.get("n", 0), s2.get("n", 0) // 5, sem]
                for col in ["accuracy", "high_sensitivity", "under_warning_rate",
                            "unknown_rate", "false_low", "false_specific",
                            "specificity", "false_positive_rate", "error_rate"]:
                    row2.append(s2.get(col, ""))
                by_rows.append(row2)
    w_csv(OUT / "performance_by_dataset.csv",
          ["dataset", "n_predictions", "n_cases", "semantics",
           "accuracy", "high_sensitivity", "under_warning_rate",
           "unknown_rate", "false_low", "false_specific",
           "specificity", "false_positive_rate", "error_rate"], by_rows)

    print(f"\n[done] {len(list(OUT.glob('*.csv')))} tables written to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
