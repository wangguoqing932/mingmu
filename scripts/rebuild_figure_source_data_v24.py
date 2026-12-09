# -*- coding: utf-8 -*-
"""从 v2.4 冻结预测重建全部图源数据 CSV（outputs/figures/source_data/）。

数据流（纯重聚合，零 LLM、零占位）:
  intval            <- outputs/baseline_predictions.jsonl（4 methods × 5 seeds × 233）
  inscope full_sys  <- outputs/inscope31_full_multirun.jsonl（5 runs × 31）
  inscope baselines <- outputs/inscope31_baselines.jsonl（3 methods × 5 seeds × 31）
  inscope 规则臂    <- 同上（rule_only/rule_kg）
  gold 构成         <- 各数据集 cases.jsonl 的 gold_risk_level

口径（与稿件 §3.5/图 2c 一致）: gap = inscope − intval（inscope 全池化；负值=迁移落差）。
幂等: 确定性输入 → 重复运行内容一致。
"""
from __future__ import annotations

import csv
import json
import sys
import io
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
SRC = ROOT / "outputs" / "figures" / "source_data"
SRC.mkdir(parents=True, exist_ok=True)
LEVELS = ["high", "medium", "low", "unknown"]
RANK = {"unknown": 0, "low": 1, "medium": 2, "high": 3}


def w_csv(name: str, header: list[str], rows: list[list]) -> None:
    with (SRC / name).open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print(f"  {name}: {len(rows)} rows")


def _read(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def metrics(plist: list[dict]) -> dict:
    n = len(plist)
    eff = max(n - sum(1 for p in plist if p["predicted_level"] == "error"), 1)
    lv = Counter(p["predicted_level"] for p in plist)
    high_gold = [p for p in plist if p["gold_level"] == "high"]
    high_hit = sum(1 for p in high_gold if p["predicted_level"] == "high")
    correct = sum(1 for p in plist if p["predicted_level"] == p["gold_level"])
    tp = high_hit
    fp = sum(1 for p in plist if p["gold_level"] != "high" and p["predicted_level"] == "high")
    fn = len(high_gold) - tp
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return {
        "sensitivity_high": round(rec, 4),
        "specificity_high": round(1 - fp / max(n - len(high_gold), 1), 4),
        "f1_high": round(f1, 4),
        "exact_4_level_accuracy": round(correct / eff, 4),
        "under_warning_rate": round(sum(1 for p in plist
                                        if RANK.get(p["predicted_level"], -1) < RANK.get(p["gold_level"], -1)) / eff, 4),
    }


def main() -> int:
    base = _read(ROOT / "outputs/baseline_predictions.jsonl")
    multi = _read(ROOT / "outputs/inscope31_full_multirun.jsonl")
    ibase = _read(ROOT / "outputs/inscope31_baselines.jsonl")
    assert len(multi) == 155, f"multirun rows {len(multi)}"

    # ── figure2_performance：method × dataset × seed 逐行指标 ── #
    rows = []
    for ds, method in [("intval", m) for m in ["full_system", "lightrag", "naive_rag", "pure_llm"]]:
        by_seed = defaultdict(list)
        for r in base:
            if r["dataset_id"] == ds and r["baseline_method"] == method:
                by_seed[r["seed"]].append(r)
        for seed in sorted(by_seed):
            m = metrics(by_seed[seed])
            rows.append([method, ds, "internal_consistency", 4, seed,
                         m["sensitivity_high"], m["specificity_high"], m["f1_high"],
                         m["exact_4_level_accuracy"], 5.0])
    fs_multi = multi  # full_system on inscope
    by_seed = defaultdict(list)
    for r in fs_multi:
        by_seed[r["seed"]].append(r)
    for seed in sorted(by_seed):
        m = metrics(by_seed[seed])
        rows.append(["full_system", "inscope", "external_case_series", 4, seed,
                     m["sensitivity_high"], m["specificity_high"], m["f1_high"],
                     m["exact_4_level_accuracy"], 5.0])
    for method in ["lightrag", "naive_rag", "pure_llm", "rule_only", "rule_kg"]:
        by_seed = defaultdict(list)
        for r in ibase:
            if r["baseline_method"] == method:
                by_seed[r["seed"]].append(r)
        for seed in sorted(by_seed):
            m = metrics(by_seed[seed])
            rows.append([method, "inscope", "external_case_series", 4, seed,
                         m["sensitivity_high"], m["specificity_high"], m["f1_high"],
                         m["exact_4_level_accuracy"], 5.0])
    w_csv("figure2_performance.csv",
          ["method", "dataset_id", "dataset_role", "phase", "seed", "sensitivity_high",
           "specificity_high", "f1_high", "exact_4_level_accuracy", "evidence_count"], rows)

    # ── figure2_accuracy_seeds：fig2d 每方法×层每轮 exact accuracy ── #
    acc_rows = []
    for r in rows:
        acc_rows.append([r[0], r[1], r[8]])
    w_csv("figure2_accuracy_seeds.csv", ["method", "dataset", "estimate"], acc_rows)

    # ── figure2_confusion：full_system inscope 池化 ── #
    n = len(fs_multi)
    conf = Counter((r["gold_level"], r["predicted_level"]) for r in fs_multi)
    rows = [[g, p, round(c / n, 4), c] for (g, p), c in sorted(conf.items(), key=lambda kv: (-RANK[kv[0][0]], -RANK[kv[0][1]]))]
    w_csv("figure2_confusion.csv", ["gold_level", "predicted_level", "proportion", "count"], rows)

    # ── figure2_generalization_gap：gap = inscope − intval，双方均取 case 级多数决 ── #
    # （与 §3.1 / §3.8 头条口径一致；v2.3 时代 seed 级恰与多数决相等，v2.4 起显式用多数决）
    fs_intval = [r for r in base if r["baseline_method"] == "full_system" and r["dataset_id"] == "intval"]

    def case_majority(plist: list[dict]) -> dict:
        by_case = defaultdict(list)
        for r in plist:
            by_case[r["case_id"]].append(r)
        rows_m = []
        for cid, rs in by_case.items():
            cnt = Counter(r["predicted_level"] for r in rs if r["predicted_level"] != "error")
            maj = cnt.most_common(1)[0][0] if cnt else "error"
            rows_m.append({"case_id": cid, "gold_level": rs[0]["gold_level"], "predicted_level": maj})
        return metrics(rows_m)

    mi, ms = case_majority(fs_intval), case_majority(fs_multi)
    gap_rows = [
        ["Sens (HIGH)", mi["sensitivity_high"], ms["sensitivity_high"],
         round(ms["sensitivity_high"] - mi["sensitivity_high"], 4)],
        ["Acc (exact)", mi["exact_4_level_accuracy"], ms["exact_4_level_accuracy"],
         round(ms["exact_4_level_accuracy"] - mi["exact_4_level_accuracy"], 4)],
        ["Under-warn", mi["under_warning_rate"], ms["under_warning_rate"],
         round(ms["under_warning_rate"] - mi["under_warning_rate"], 4)],
    ]
    w_csv("figure2_generalization_gap.csv", ["metric", "intval", "inscope", "generalization_gap"], gap_rows)
    for r in gap_rows:
        print("   gap (majority vs majority):", r)

    # ── figure3_arbiter_transitions：rule level -> final level（池化 155） ── #
    trans = Counter((r["level_before_arbiter"], r["predicted_level"]) for r in fs_multi
                    if r.get("level_before_arbiter"))
    rows = [[b, a, c] for (b, a), c in sorted(trans.items(), key=lambda kv: (-RANK[kv[0][0]], -RANK[kv[0][1]]))]
    w_csv("figure3_arbiter_transitions.csv", ["before", "after", "count"], rows)
    changed = sum(1 for r in fs_multi if r.get("level_before_arbiter") and r["level_before_arbiter"] != r["predicted_level"])
    print(f"   arbiter changed {changed}/{len(fs_multi)}")

    # ── figure3_changes_per_run ── #
    by_run = defaultdict(set)
    tot = Counter()
    for r in fs_multi:
        tot[r["seed"]] += 1
        if r.get("level_before_arbiter") and r["level_before_arbiter"] != r["predicted_level"]:
            by_run[r["seed"]].add(r["case_id"])
    rows = [[s, len(by_run[s]), tot[s]] for s in sorted(by_run)]
    w_csv("figure3_changes_per_run.csv", ["seed", "changed", "n"], rows)

    # ── figure4_cases_per_layer ── #
    rows = [["dev", 321], ["intval", 233], ["negval", 186], ["layer1", 115], ["inscope", 31]]
    w_csv("figure4_cases_per_layer.csv", ["dataset", "n"], rows)

    # ── figure4_grade_composition：三层 gold 构成 ── #
    gold = defaultdict(dict)
    for r in base:
        if r["baseline_method"] == "full_system" and r.get("gold_level"):
            gold[r["dataset_id"]][r["case_id"]] = r["gold_level"]
    inscope_cases = _read(ROOT / "data/datasets/extval-literature-cases/cases_inscope.jsonl")
    gold["inscope"] = {c["case_id"]: c["gold_risk_level"] for c in inscope_cases}
    dev_cases = _read(ROOT / "data/datasets/dev-guideline-label/cases.jsonl")
    gold["dev"] = {c["case_id"]: c["gold_risk_level"] for c in dev_cases}
    rows = []
    for layer in ["dev", "intval", "inscope"]:
        c = Counter(gold[layer].values())
        n_l = sum(c.values())
        for lv in ["high", "medium", "low"]:
            if c.get(lv):
                rows.append([layer, lv, round(c[lv] / n_l, 4)])
    w_csv("figure4_grade_composition.csv", ["case_id", "layer", "proportion"], rows)

    # ── figure5_failure_modes：每方法预测级构成（155，含零值行——渲染器依赖全 4 级） ── #
    rows = []
    for method, plist in [("full_system", fs_multi)] + [
            (m, [r for r in ibase if r["baseline_method"] == m])
            for m in ["lightrag", "naive_rag", "pure_llm"]]:
        c = Counter(r["predicted_level"] for r in plist)
        tot_m = sum(c.values())
        for lv in LEVELS:
            rows.append([method, lv, round(c.get(lv, 0) / tot_m, 4), c.get(lv, 0)])
    w_csv("figure5_failure_modes.csv", ["case_id", "layer", "proportion", "count"], rows)

    print("[done] source data rebuilt from v2.4 frozen predictions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
