# -*- coding: utf-8 -*-
"""PLAN §5.3 推断统计：McNemar 检验 + 95% bootstrap CI + Holm 校正。

设计：
  - 配对单位 = case（seed 多数决正确性），避免 seed 间伪独立
  - McNemar：full_system vs 每个基线在 graded 数据集（intval 主报，inscope 合并报告）上的
    正确/错误不一致对 b/c，精确二项检验（n<25 用精确，否则 χ² 连续校正）
  - bootstrap CI：case 级重采样 1000 次，报 high_sens / accuracy / specificity 的百分位 CI
  - Holm 校正：3 个基线比较的 p 值族

用法: python scripts/stat_inference.py（在 eval 完成后运行）
输出: outputs/phase5_stat_inference.json
"""
from __future__ import annotations

import io
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

RISK_RANK = {"unknown": 0, "low": 1, "medium": 2, "high": 3}
BASELINES = ["pure_llm", "naive_rag", "lightrag"]
N_BOOT = 1000
MAJORITY = 3


def _read(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def case_majority_correct(plist: list[dict]) -> bool:
    """case 级多数决正确性（>=3/5 seed 判对）。"""
    c = sum(1 for p in plist if p["predicted_level"] == p["gold_level"])
    return c >= MAJORITY


def mcnemar_exact(b: int, c: int) -> float:
    """精确二项 McNemar p 值（双尾）。b/c = 两方向不一致对数。"""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def bootstrap_ci(values: list[float], stat_fn, n_boot: int = N_BOOT, seed: int = 42) -> tuple[float, float]:
    rng = random.Random(seed)
    n = len(values)
    stats = []
    for _ in range(n_boot):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        stats.append(stat_fn(sample))
    stats.sort()
    return (round(stats[int(0.025 * n_boot)], 3), round(stats[int(0.975 * n_boot)], 3))


def main() -> int:
    preds_path = ROOT / "outputs/baseline_predictions.jsonl"
    if not preds_path.exists():
        print("[FATAL] 无 predictions")
        return 1
    preds = _read(preds_path)
    fs = [p for p in preds if p["baseline_method"] == "full_system"]
    if not fs:
        print("[FATAL] 无 full_system 预测（v2.2 重跑未完成？）")
        return 1

    # case 级聚合：graded 数据集
    by_case: dict = defaultdict(dict)  # (ds, case_id) -> {method: [plist]}
    for p in preds:
        if p["dataset_id"] in ("intval", "inscope"):
            by_case[(p["dataset_id"], p["case_id"])].setdefault(p["baseline_method"], []).append(p)

    cases = {k: {m: case_majority_correct(v) for m, v in d.items()} for k, d in by_case.items()}

    out: dict = {"design": "case-level majority (>=3/5 seeds); McNemar exact; bootstrap 1000x percentile CI; Holm correction. intval framed as design-conformance test (A1 2026-10-09): thresholds are conformance targets, not validation claims",
                 "n_cases": {"intval": sum(1 for k in cases if k[0] == "intval"),
                             "inscope": sum(1 for k in cases if k[0] == "inscope")}}

    # ── McNemar: full_system vs 各基线（intval 主报）──
    pvals = []
    comp_rows = []
    for ds in ["intval", "inscope"]:
        for bl in BASELINES:
            b = sum(1 for k, m in cases.items() if k[0] == ds and m.get("full_system") and not m.get(bl))
            c = sum(1 for k, m in cases.items() if k[0] == ds and not m.get("full_system") and m.get(bl))
            p = mcnemar_exact(b, c)
            pvals.append(p)
            comp_rows.append({"dataset": ds, "baseline": bl, "fs_only_correct": b, "bl_only_correct": c,
                              "mcnemar_p": round(p, 5)})
    # Holm 校正（对全部比较族）
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    adjusted = [0.0] * len(pvals)
    m = len(pvals)
    run_max = 0.0
    for rank, idx in enumerate(order):
        adj = min(1.0, (m - rank) * pvals[idx])
        run_max = max(run_max, adj)
        adjusted[idx] = round(run_max, 5)
    for row, adj in zip(comp_rows, adjusted):
        row["holm_adjusted_p"] = adj
    out["mcnemar_full_system_vs_baselines"] = comp_rows

    # ── bootstrap CI（full_system，intval）──
    fs_intval: dict = defaultdict(list)
    for p in fs:
        if p["dataset_id"] == "intval":
            fs_intval[p["case_id"]].append(p)
    case_rows = list(fs_intval.values())
    acc_vals, sens_vals = [], []
    for plist in case_rows:
        lv = Counter(p["predicted_level"] for p in plist)
        final = lv.most_common(1)[0][0]
        gold = plist[0]["gold_level"]
        acc_vals.append(1.0 if final == gold else 0.0)
        if gold == "high":
            sens_vals.append(1.0 if final == "high" else 0.0)
    out["full_system_intval_point_and_ci"] = {
        "n_cases": len(case_rows),
        "accuracy": round(sum(acc_vals) / len(acc_vals), 3),
        "accuracy_ci95": bootstrap_ci(acc_vals, lambda s: sum(s) / len(s)),
        "high_sensitivity": round(sum(sens_vals) / len(sens_vals), 3),
        "high_sensitivity_ci95": bootstrap_ci(sens_vals, lambda s: sum(s) / len(s)),
    }

    # ── 验收线判定（PLAN Phase 2: sens>=0.70 spec>=0.60 4-level>=0.50）──
    acc = out["full_system_intval_point_and_ci"]["accuracy"]
    sens = out["full_system_intval_point_and_ci"]["high_sensitivity"]
    gold_nonhigh = [1.0 if (Counter(p["predicted_level"] for p in pl).most_common(1)[0][0] != "high")
                    else 0.0 for pl in case_rows if pl[0]["gold_level"] != "high"]
    spec = round(sum(gold_nonhigh) / len(gold_nonhigh), 3)
    out["design_conformance_check"] = {
        "criteria": "sens>=0.70, spec>=0.60, 4-level>=0.50 (conformance targets per A1 framing)",
        "high_sensitivity": sens, "specificity_high": spec, "exact_4_level_accuracy": acc,
        "sens_pass": sens >= 0.70, "spec_pass": spec >= 0.60, "acc_pass": acc >= 0.50,
        "overall": "PASS" if (sens >= 0.70 and spec >= 0.60 and acc >= 0.50) else "FAIL",
    }

    out_path = ROOT / "outputs/phase5_stat_inference.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[mcnemar] {json.dumps(comp_rows, indent=1)}")
    print(f"[intval CI] {json.dumps(out['full_system_intval_point_and_ci'])}")
    print(f"[conformance] {json.dumps(out['design_conformance_check'])}")
    print(f"[write] {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
