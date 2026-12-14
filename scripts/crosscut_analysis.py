# -*- coding: utf-8 -*-
"""横切分析脚本 v2（Phase 5 H1-H6 + 安全性报告义务）— layer-aware。

五项分析（PLAN §6 Phase 5）:
  1. 校准度: confidence_score vs 正确率 —— 仅 graded 数据集（intval+inscope），
     layer1/negval 无有意义"正确"概念（拒识/阴性语义），不混入
  2. FN 根因: 逐例归因 → 详表由 rebuild_fn_root_cause.py 从 Table 7 重建
     （fn_root_cause.csv），此处仅按语义给计数（seed 去重，多数决）
  3. 报警负担: 分数据集 + 池化两口径（池化=mixed 评估混合比，非临床真实先验）
  4. 亚组公平性: 按 patient_factors 字段分组（elderly_65_plus 等），
     仅 graded 数据集，报 accuracy + under_warning_rate
  5. 稳健性: 同义词扰动 —— TODO（需扰动集，诚实标注）

用法: python scripts/crosscut_analysis.py（在 run_phase5_eval --full 之后运行）
输入: outputs/baseline_predictions.jsonl
输出: outputs/crosscut_analysis.json
"""
from __future__ import annotations

import json
import sys
import io
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

RISK_RANK = {"unknown": 0, "low": 1, "medium": 2, "high": 3}
GRADED_DATASETS = {"intval", "inscope"}
MAJORITY = 3  # seed 多数决


def _perturbation_summary() -> dict:
    """B1v2: 读扰动产物（模板复述 + 字符噪声双臂）；缺失则如实 TODO。"""
    fp = ROOT / "outputs/phase5_perturbation_v2.json"
    if fp.exists():
        d = json.loads(fp.read_text(encoding="utf-8"))
        return {"design": "v2 two-arm (paraphrase + typo)", "arm_a_pass": d["arm_a_paraphrase"]["pass_drop_le_0.05"],
                "arm_a_max_drop": d["arm_a_paraphrase"]["max_drop"],
                "arm_b_dangerous": d["arm_b_typo"]["dangerous_wrong_entity_grading"],
                "overall_pass": d["overall_pass"], "detail": "outputs/phase5_perturbation_v2.json"}
    return "TODO — run scripts/run_perturbation_v2.py"


def main() -> int:
    preds_path = ROOT / "outputs/baseline_predictions.jsonl"
    if not preds_path.exists():
        print("[error] no predictions — run run_phase5_eval.py --full first")
        return 1

    preds = [json.loads(l) for l in preds_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    full = [p for p in preds if p["baseline_method"] == "full_system"]
    graded = [p for p in full if p["dataset_id"] in GRADED_DATASETS]
    print(f"predictions={len(preds)} full_system={len(full)} graded(full)={len(graded)}")

    # ── 1. 校准度（口径统一，审计五轮）：主报 = intval record-level（与 phase5_calibration.json 0.521 对齐）；
    #    graded 池化（含 inscope 40 行）仅作参考并列，不进论文
    def _ece(rows_list: list[dict]) -> tuple[float, int]:
        bins = defaultdict(lambda: {"n": 0, "correct": 0})
        for p in rows_list:
            conf = p.get("predicted_confidence")
            if conf is None:
                continue
            b = min(int(conf * 10), 9)
            bins[b]["n"] += 1
            if p["predicted_level"] == p["gold_level"]:
                bins[b]["correct"] += 1
        tot = sum(v["n"] for v in bins.values())
        val = sum(abs(v["correct"] / v["n"] - (i + 0.5) / 10) * v["n"]
                  for i, v in bins.items()) / max(tot, 1)
        return val, tot

    ece_intval, n_intval = _ece([p for p in full if p["dataset_id"] == "intval"])
    ece, total_conf = _ece(graded)
    print(f"[calibration] ECE intval(record-level)={ece_intval:.3f} n={n_intval} <- 论文主报（与校准档对齐）")
    print(f"[calibration] ECE graded-pooled={ece:.3f} n={total_conf} <- 参考值")

    # ── 2. FN/FP 计数（case 级，seed 去重；详表见 fn_root_cause.csv）──
    by_case = defaultdict(list)
    for p in full:
        by_case[(p["dataset_id"], p["case_id"])].append(p)
    fn_counts, fp_counts = Counter(), Counter()
    for (ds, _cid), plist in by_case.items():
        lv = Counter(p["predicted_level"] for p in plist)
        gold = plist[0]["gold_level"]
        if ds in GRADED_DATASETS:
            under = sum(n for lvl, n in lv.items()
                        if lvl in RISK_RANK and gold in RISK_RANK and RISK_RANK[lvl] < RISK_RANK[gold])
            if under >= MAJORITY:
                fn_counts[ds] += 1
        elif ds == "layer1":
            if lv.get("low", 0) >= MAJORITY:
                fn_counts[ds] += 1          # false_low = 危险假安心
            if lv.get("high", 0) + lv.get("medium", 0) >= MAJORITY:
                fp_counts[ds] += 1          # 无依据断言
        elif ds == "negval":
            if lv.get("high", 0) + lv.get("medium", 0) >= MAJORITY:
                fp_counts[ds] += 1          # 阴性误报警
    print(f"[FN/FP] FN(under/false_low)={dict(fn_counts)} FP(false_specific/over_alarm)={dict(fp_counts)}")

    # ── 3. 报警负担（分数据集 + 池化）──
    burden = {}
    for ds in ["intval", "negval", "layer1", "inscope"]:
        dp = [p for p in full if p["dataset_id"] == ds]
        alerts = sum(1 for p in dp if p["predicted_level"] in ("high", "medium"))
        burden[ds] = {"n": len(dp), "alerts": alerts,
                      "per_100": round(alerts / max(len(dp), 1) * 100, 1)}
    alerts_all = sum(1 for p in full if p["predicted_level"] in ("high", "medium"))
    print(f"[alert burden] per-dataset={ {d: b['per_100'] for d, b in burden.items()} } "
          f"pooled={alerts_all / max(len(full), 1) * 100:.1f}/100 (mixed 评估混合比，非临床先验)")

    # ── 4. 亚组公平性（graded，按 patient_factors 字段）──
    subgroups = defaultdict(lambda: {"n": 0, "correct": 0, "under": 0})
    for p in graded:
        factors = p.get("patient_factors") or []
        sg = "+".join(factors) if factors else "general"
        subgroups[sg]["n"] += 1
        if p["predicted_level"] == p["gold_level"]:
            subgroups[sg]["correct"] += 1
        if p["predicted_level"] in RISK_RANK and p["gold_level"] in RISK_RANK and \
                RISK_RANK[p["predicted_level"]] < RISK_RANK[p["gold_level"]]:
            subgroups[sg]["under"] += 1
    fairness = {}
    print("[subgroup fairness] (graded only)")
    for sg, d in sorted(subgroups.items()):
        fairness[sg] = {"n": d["n"], "accuracy": round(d["correct"] / max(d["n"], 1), 3),
                        "under_warning_rate": round(d["under"] / max(d["n"], 1), 3)}
        print(f"  {sg}: n={d['n']} acc={fairness[sg]['accuracy']} under={fairness[sg]['under_warning_rate']}")

    # ── 汇总 ──
    out = {
        "calibration_ece_intval_record_level": round(ece_intval, 3),
        "calibration_ece_intval_n": n_intval,
        "calibration_ece_graded_pooled_reference_only": round(ece, 3),
        "calibration_scope": "PRIMARY=intval record-level 0.521 (aligns phase5_calibration.json); graded-pooled value is REFERENCE ONLY — do not cite",
        "calibration_target": "<= 0.15",
        "fn_case_level_counts": dict(fn_counts),
        "fp_case_level_counts": dict(fp_counts),
        "fn_detail_table": "outputs/tables/fn_root_cause.csv",
        "alert_burden_per_dataset": burden,
        "alert_burden_pooled_per_100": round(alerts_all / max(len(full), 1) * 100, 1),
        "subgroup_fairness": fairness,
        "robustness_perturbation": _perturbation_summary(),
        "scoring_semantics_version": "layer-aware v2 (2026-10-08, reviewer D3)",
    }
    out_path = ROOT / "outputs/crosscut_analysis.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[written] {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
