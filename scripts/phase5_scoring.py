# -*- coding: utf-8 -*-
"""Phase 5 共享计分模块——run_phase5_eval.py 与 generate_tables.py 的单一事实源。

语义（审查员 D3 定稿，2026-10-08）:
  graded           —— 4 级准确率 + high 敏感度 + 漏警率（pred 严格低于 gold）
  rejection        —— layer1 拒识：unknown 率 + false_low（危险假安心）+ false_specific（无依据断言）
  negative_control —— negval：特异度（pred ∈ {low,unknown}）+ 假阳性率（pred ∈ {high,medium}）
"""
from __future__ import annotations

from collections import Counter

RISK_RANK = {"unknown": 0, "low": 1, "medium": 2, "high": 3}
LEVELS = ["high", "medium", "low", "unknown", "error"]

SEMANTICS_BY_DATASET = {
    "layer1": "rejection",
    "negval": "negative_control",
    "inscope": "graded",
    "intval": "graded",
    "dev": "graded",
}


def semantics_for(ds_id: str) -> str:
    return SEMANTICS_BY_DATASET.get(ds_id, "graded")


def score_group(plist: list[dict], semantics: str) -> dict:
    n = len(plist)
    if n == 0:
        return {"n": 0}
    lv = Counter(p["predicted_level"] for p in plist)
    out: dict = {"n": n, "semantics": semantics,
                 "level_distribution": {k: lv.get(k, 0) for k in LEVELS}}
    n_eff = max(n - lv.get("error", 0), 1)
    out["error_rate"] = round(lv.get("error", 0) / n, 3)

    if semantics == "rejection":
        out["unknown_rate"] = round(lv.get("unknown", 0) / n_eff, 3)
        out["false_low"] = lv.get("low", 0)
        out["false_specific"] = lv.get("high", 0) + lv.get("medium", 0)
    elif semantics == "negative_control":
        out["specificity"] = round((lv.get("low", 0) + lv.get("unknown", 0)) / n_eff, 3)
        out["false_positive_rate"] = round((lv.get("high", 0) + lv.get("medium", 0)) / n_eff, 3)
    else:  # graded
        correct = sum(1 for p in plist if p["predicted_level"] == p["gold_level"])
        out["accuracy"] = round(correct / n_eff, 3)
        # Unknown rate is defined for every layer, not only the rejection layer:
        # abstention on a graded item is the lowest possible under-warning and must
        # be visible next to it (Table 6 / Table S1).  Same denominator as the
        # other graded metrics.
        out["unknown_rate"] = round(lv.get("unknown", 0) / n_eff, 3)
        high_gold = [p for p in plist if p["gold_level"] == "high"]
        if high_gold:
            out["high_sensitivity"] = round(
                sum(1 for p in high_gold if p["predicted_level"] == "high") / len(high_gold), 3)
    # Under-warning is defined on every layer (Table 6 / Table S1): on the
    # rejection and negative-control layers the reference is the expected
    # abstention / label-absence level, so an abstention is still a prediction
    # ranked below the reference.  Computing it only in the graded branch hid
    # the negval/layer1 cells and let rebuild_tables_v24b and this module
    # report different denominators.
    under = sum(1 for p in plist
                if p["predicted_level"] in RISK_RANK and p.get("gold_level") in RISK_RANK
                and RISK_RANK[p["predicted_level"]] < RISK_RANK[p["gold_level"]])
    out["under_warning_rate"] = round(under / n_eff, 3)
    return out


# 每种语义导出为 CSV 时的列顺序（generate_tables 使用）
METRIC_COLUMNS = {
    "graded": ["accuracy", "high_sensitivity", "under_warning_rate"],
    "rejection": ["unknown_rate", "false_low", "false_specific", "under_warning_rate"],
    "negative_control": ["specificity", "false_positive_rate", "under_warning_rate"],
}
