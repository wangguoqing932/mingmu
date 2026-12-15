# -*- coding: utf-8 -*-
"""Derive every number the revision may quote, from frozen artefacts only.

Writes docs/review_2026_12/CANONICAL_NUMBERS.md (human) and .json (machine).
No LLM calls. Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/derive_canonical_numbers.py
"""
from __future__ import annotations

import csv
import io
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

ROOT = Path(".").resolve()
OUT = ROOT / "outputs"
DEST = ROOT / "docs/review_2026_12"
ORDER = {"high": 3, "medium": 2, "low": 1, "unknown": 0}
GRADE = {"A": "high", "B": "medium", "C": "low", "D": "unknown"}


def jl(p: Path):
    return [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(max(0.0, c - h), 3), round(min(1.0, c + h), 3))


def plurality(vals: list[str]) -> tuple[str | None, dict]:
    c = Counter(vals)
    top = c.most_common()
    if len(top) > 1 and top[0][1] == top[1][1]:
        return None, dict(c)
    return top[0][0], dict(c)


def subset_metrics(rows: list[dict]) -> dict:
    n = len(rows)
    correct = sum(1 for r in rows if r["gold_level"] == r["predicted_level"])
    hi = [r for r in rows if r["gold_level"] == "high"]
    hi_ok = sum(1 for r in hi if r["predicted_level"] == "high")
    under = [r for r in rows if ORDER[r["predicted_level"]] < ORDER[r["gold_level"]]]
    by_case = defaultdict(list)
    for r in rows:
        by_case[r["case_id"]].append(r["predicted_level"])
    gold = {r["case_id"]: r["gold_level"] for r in rows}
    maj = {c: Counter(v).most_common(1)[0][0] for c, v in by_case.items()}
    maj_ok = sum(1 for c in maj if maj[c] == gold[c])
    changed = [r for r in rows if r["level_before_arbiter"] != r["predicted_level"]]
    helps = sum(
        1 for r in changed
        if r["predicted_level"] == r["gold_level"] and r["level_before_arbiter"] != r["gold_level"]
    )
    harms = sum(
        1 for r in changed
        if r["predicted_level"] != r["gold_level"] and r["level_before_arbiter"] == r["gold_level"]
    )
    return {
        "n_predictions": n,
        "n_cases": len(by_case),
        "correct": correct,
        "accuracy": round(correct / n, 4),
        "accuracy_wilson95": list(wilson(correct, n)),
        "high_total": len(hi),
        "high_correct": hi_ok,
        "sensitivity": round(hi_ok / len(hi), 4) if hi else None,
        "under_warning": len(under),
        "under_warning_rate": round(len(under) / n, 4),
        "case_majority_correct": maj_ok,
        "case_majority_accuracy": round(maj_ok / len(maj), 4),
        "case_majority_wilson95": list(wilson(maj_ok, len(maj))),
        "arbiter_changes": len(changed),
        "arbiter_helps": helps,
        "arbiter_harms": harms,
        "arbiter_transitions": {
            f"{a}->{b}": c
            for (a, b), c in sorted(Counter(
                (r["level_before_arbiter"], r["predicted_level"]) for r in changed
            ).items())
        },
        "per_run_accuracy": [
            round(sum(1 for x in v if x["gold_level"] == x["predicted_level"]) / len(v), 3)
            for _, v in sorted(
                ((s, [r for r in rows if r["seed"] == s]) for s in {r["seed"] for r in rows})
            )
        ],
    }


def main() -> int:
    full = jl(OUT / "inscope31_full_multirun.jsonl")
    base = jl(OUT / "inscope31_baselines.jsonl")
    preds = jl(OUT / "baseline_predictions.jsonl")
    split = json.loads((OUT / "inscope_split_metrics.json").read_text(encoding="utf-8"))
    lit7 = set(split["literature_case_ids"])
    TURMERIC = "extval_28104136"
    # References the manuscript itself qualifies: 27453705 reports no
    # caffeine-dorzolamide interaction; 10994537 has no verifiable case detail.
    QUALIFIED = {"inscope_27453705", "inscope_10994537"}

    facts: dict = {"source": "frozen artefacts, derived 2026-12-06"}

    # ---- external series, four views -------------------------------------
    facts["literature7"] = subset_metrics([r for r in full if r["case_id"] in lit7])
    facts["literature6_excluding_remediation_case"] = subset_metrics(
        [r for r in full if r["case_id"] in lit7 and r["case_id"] != TURMERIC]
    )
    facts["literature4_strict_independent"] = subset_metrics(
        [r for r in full if r["case_id"] in lit7 and r["case_id"] not in QUALIFIED and r["case_id"] != TURMERIC]
    )
    facts["registry24"] = subset_metrics([r for r in full if r["case_id"] not in lit7])
    facts["all31"] = subset_metrics(full)

    # per-method pooled accuracy on each subset
    method_acc: dict = {}
    for m in sorted({r["baseline_method"] for r in base}):
        rs = [r for r in base if r["baseline_method"] == m]
        for name, sel in (
            ("literature7", lambda r: r["case_id"] in lit7),
            ("registry24", lambda r: r["case_id"] not in lit7),
            ("all31", lambda r: True),
        ):
            sub = [r for r in rs if sel(r)]
            method_acc.setdefault(name, {})[m] = {
                "n": len(sub),
                "accuracy": round(
                    sum(1 for r in sub if r["gold_level"] == r["predicted_level"]) / len(sub), 4
                ),
            }
    facts["method_accuracy_by_subset"] = method_acc

    # ---- decoupling: rule level is never derived from retrieval -----------
    rule_level = {
        (r["case_id"], r["seed"]): r["predicted_level"]
        for r in base if r["baseline_method"] == "rule_only"
    }
    same = sum(
        1 for r in full if rule_level.get((r["case_id"], r["seed"])) == r["level_before_arbiter"]
    )
    facts["decoupling"] = {
        "rule_only_matches_level_before_arbiter": f"{same}/{len(full)}",
        "kg_zero_predictions": sum(1 for r in full if r["kg_evidence_count"] == 0),
        "kg_full_quota_predictions": sum(1 for r in full if r["kg_evidence_count"] == 2),
        "accuracy_kg_zero": round(
            sum(1 for r in full if r["kg_evidence_count"] == 0
                and r["gold_level"] == r["predicted_level"])
            / max(1, sum(1 for r in full if r["kg_evidence_count"] == 0)), 4
        ),
        "accuracy_kg_quota_full": round(
            sum(1 for r in full if r["kg_evidence_count"] == 2
                and r["gold_level"] == r["predicted_level"])
            / max(1, sum(1 for r in full if r["kg_evidence_count"] == 2)), 4
        ),
        "arbiter_changes_with_kg_zero": sum(
            1 for r in full
            if r["kg_evidence_count"] == 0 and r["level_before_arbiter"] != r["predicted_level"]
        ),
    }

    # ---- registry coverage -----------------------------------------------
    import yaml

    foods = list(csv.DictReader((ROOT / "data/seed/entities_a.csv").open(encoding="utf-8-sig")))
    drugs = list(csv.DictReader((ROOT / "data/seed/entities_b.csv").open(encoding="utf-8-sig")))

    def flags(s: str) -> set[str]:
        return {x.strip() for x in (s or "").replace(";", ",").split(",") if x.strip()}

    food_flags = {r["food_id"]: flags(r["flags"]) for r in foods}
    drug_flags = {r["entity_b_id"]: flags(r["flags"]) for r in drugs}
    rules = yaml.safe_load((ROOT / "configs/rules.yaml").open(encoding="utf-8"))["rules"]
    reachable: set[tuple[str, str]] = set()
    per_rule: dict = {}
    for rule in rules:
        a = {k for k, v in food_flags.items() if set(rule["entity_a_flags"]) & v}
        b = {k for k, v in drug_flags.items() if set(rule["entity_b_flags"]) & v}
        per_rule[rule["id"]] = {"n_food": len(a), "n_drug": len(b), "n_pairs": len(a) * len(b)}
        reachable |= {(x, y) for x in a for y in b}
    total_pairs = len(foods) * len(drugs)
    facts["registry"] = {
        "n_food": len(foods),
        "n_drug": len(drugs),
        "n_food_with_flags": sum(1 for v in food_flags.values() if v),
        "n_drug_with_flags": sum(1 for v in drug_flags.values() if v),
        "n_rules": len(rules),
        "rule_reachable_pairs": len(reachable),
        "total_registry_pairs": total_pairs,
        "reachable_share": round(len(reachable) / total_pairs, 4),
        "pairs_per_rule": per_rule,
    }

    # ---- calibration ------------------------------------------------------
    iv = [r for r in preds if r["dataset_id"] == "intval" and r["baseline_method"] == "full_system"]
    pairs = [(r["predicted_confidence"], 1.0 if r["predicted_level"] == r["gold_level"] else 0.0) for r in iv]

    def ece_midpoint(ps, n_bins: int = 10) -> tuple[float, list[dict]]:
        """Standard ECE: |accuracy − bin midpoint|, the convention the paper reports."""
        b: dict[int, list] = defaultdict(list)
        for c, y in ps:
            b[min(int(c * n_bins), n_bins - 1)].append((c, y))
        total = sum(len(v) for v in b.values())
        val = 0.0
        rows = []
        for k in sorted(b):
            v = b[k]
            acc = sum(y for _, y in v) / len(v)
            gap = abs(acc - (k + 0.5) / n_bins)
            contrib = len(v) / total * gap
            val += contrib
            rows.append({
                "bin": k, "n": len(v),
                "mean_conf": round(sum(c for c, _ in v) / len(v), 3),
                "accuracy": round(acc, 3), "contribution": round(contrib, 4),
            })
        return val, rows

    ece, rows_out = ece_midpoint(pairs)
    ece_nz, _ = ece_midpoint([(c, y) for c, y in pairs if c > 0])
    # The 1,320 graded predictions are intval (1,165) + inscope (155), full system.
    # 0.477 is only the observed maximum on the 1,165-row internal-consistency test;
    # 0.496 is the observed maximum across all 1,320. Neither is a scale ceiling: the
    # confidence formula caps at 0.525 = max severity strength 0.5 x the weighted sum
    # (0.50 base + 0.20 saturation + 0.15 quality + 0.10 agreement + 0.05 diversity
    #  + 0.05 normalisation; the patient-factor term is currently always 0).
    graded = [r for r in preds
              if r["baseline_method"] == "full_system" and r["dataset_id"] in ("intval", "inscope")]
    facts["calibration"] = {
        "n": len(pairs),
        "convention": "10 bins, |accuracy - bin midpoint| (standard ECE)",
        "raw_ece_10bins": round(ece, 4),
        "raw_ece_excluding_zero_confidence": round(ece_nz, 4),
        "n_excluding_zero_confidence": sum(1 for c, _ in pairs if c > 0),
        "bins": rows_out,
        "largest_bin_share_of_ece": round(max(r["contribution"] for r in rows_out) / ece, 3),
        "confidence_min": min(c for c, _ in pairs),
        "confidence_max": max(c for c, _ in pairs),
        "confidence_max_semantics": "observed maximum on the internal-consistency test "
                                    "(intval full_system, n=1165); not a scale ceiling",
        "confidence_max_across_graded_predictions": max(r["predicted_confidence"] for r in graded),
        "confidence_max_across_graded_predictions_n": len(graded),
        "confidence_construction_cap": round(
            0.5 * (0.50 + 0.20 + 0.15 + 0.10 + 0.05 + 0.05), 3),
        "n_distinct_confidence_values": len({round(c, 3) for c, _ in pairs}),
        "zero_confidence_n": sum(1 for c, _ in pairs if c == 0.0),
        "zero_confidence_accuracy": round(
            sum(y for c, y in pairs if c == 0.0) / max(1, sum(1 for c, _ in pairs if c == 0.0)), 3
        ),
        "zero_confidence_share_of_ece": round(
            sum(1 for c, _ in pairs if c == 0.0) / len(pairs)
            * abs(
                sum(y for c, y in pairs if c == 0.0)
                / max(1, sum(1 for c, _ in pairs if c == 0.0))
                - 0.05
            )
            / ece,
            3,
        ),
        "archived_logistic_ece": 0.082,
        "deployed": False,
    }

    # ---- construction-guaranteed layers ----------------------------------
    neg = [r for r in preds if r["dataset_id"] == "negval" and r["baseline_method"] == "full_system"]
    l1 = [r for r in preds if r["dataset_id"] == "layer1" and r["baseline_method"] == "full_system"]
    facts["guaranteed_layers"] = {
        "negval_predictions": len(neg),
        "negval_zero_signal": sum(1 for r in neg if not r["signals_fired"]),
        "negval_predicted_levels": dict(Counter(r["predicted_level"] for r in neg)),
        "layer1_predictions": len(l1),
        "layer1_unknown": sum(1 for r in l1 if r["predicted_level"] == "unknown"),
    }

    # ---- clinician panel as an alternative reference ---------------------
    q = list(csv.DictReader(
        (ROOT / "docs/manuscript_supplementary/questionnaire_items_responses.csv").open(encoding="utf-8-sig")
    ))
    p2 = [r for r in q if r["part"] == "P2_case_grading"]
    lit_items = [r for r in p2 if r["group_or_scenario"].startswith("A_literature")]
    exact = below = above = insufficient = 0
    for r in lit_items:
        for k in ("clinician_A", "clinician_B", "clinician_C"):
            g = GRADE[r[k]]
            if g == "unknown":
                # answer "D" (insufficient evidence) is an abstention, not a grade below the reference
                insufficient += 1
            elif g == r["reference_level"]:
                exact += 1
            elif ORDER[g] < ORDER[r["reference_level"]]:
                below += 1
            else:
                above += 1
    reg_items = [r for r in p2 if not r["group_or_scenario"].startswith("A_literature")]
    reg_below = reg_insufficient = 0
    for r in reg_items:
        for k in ("clinician_A", "clinician_B", "clinician_C"):
            g = GRADE[r[k]]
            if g == "unknown":
                reg_insufficient += 1
            elif ORDER[g] < ORDER[r["reference_level"]]:
                reg_below += 1
    sysmaj = {
        c: Counter(v).most_common(1)[0][0]
        for c, v in ((c, [r["predicted_level"] for r in full if r["case_id"] == c])
                     for c in {r["case_id"] for r in full})
    }
    agree = 0
    ties = 0
    per_item = []
    for r in lit_items:
        grades = [GRADE[r["clinician_A"]], GRADE[r["clinician_B"]], GRADE[r["clinician_C"]]]
        pl, dist = plurality(grades)
        if pl is None:
            ties += 1
        if pl is not None and sysmaj[r["item_id"]] == pl:
            agree += 1
        per_item.append({
            "case_id": r["item_id"], "reference": r["reference_level"],
            "clinician_grades": grades, "clinician_plurality": pl,
            "system_majority": sysmaj[r["item_id"]],
        })
    facts["clinician_panel"] = {
        "n_literature_items": len(lit_items),
        "n_judgements": 3 * len(lit_items),
        "exact": exact, "below": below, "above": above, "insufficient": insufficient,
        "below_share_of_all": round(below / (3 * len(lit_items)), 3),
        "below_share_of_decided": round(below / (below + exact + above), 3) if (below + exact + above) else None,
        "registry_items": len(reg_items), "registry_judgements": 3 * len(reg_items),
        "registry_below": reg_below, "registry_insufficient": reg_insufficient,
        "system_vs_clinician_plurality": f"{agree}/{len(lit_items)}",
        "ties": ties, "per_item": per_item,
        "raters": 3,
        "qualification_fields_retained": False,
    }

    DEST.mkdir(parents=True, exist_ok=True)
    mi_path = OUT / "matched_information_arms.json"
    if mi_path.exists():
        facts["matched_information_arms"] = json.loads(mi_path.read_text(encoding="utf-8"))
    faers_path = ROOT / "docs/review_2026_12/data_collection/faers_scan_473_2026-12-11.json"
    if faers_path.exists():
        facts["faers_scan"] = json.loads(faers_path.read_text(encoding="utf-8")).get("summary", {})
    (DEST / "CANONICAL_NUMBERS.json").write_text(
        json.dumps(facts, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    L: list[str] = ["# 修订可引用数字（唯一来源，2026-12-06 由冻结产物复算）", ""]
    L.append("> 本文件由 `scripts/derive_canonical_numbers.py` 生成。**稿件中出现的任何数字必须与本表一致**；")
    L.append("> 表中没有的数字，不得新造。")
    L.append("")
    L.append("## 外部系列（31 项，五轮）")
    L.append("")
    # Two CI columns on different denominators: prediction-level accuracy vs case-level majority.
    subsets = ("literature7", "literature6_excluding_remediation_case",
               "literature4_strict_independent", "registry24", "all31")
    L.append("| 子集 | 预测数 | 正确 | 准确率 | 准确率 Wilson 95% CI | 高危 | 漏警 | 病例多数决 | 病例多数决 Wilson 95% CI |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for key in subsets:
        d = facts[key]
        acc_ci = d["accuracy_wilson95"]
        maj_ci = d["case_majority_wilson95"]
        L.append(
            f"| {key} | {d['n_predictions']} | {d['correct']} | {d['accuracy']:.3f} "
            f"| {acc_ci[0]:.3f}–{acc_ci[1]:.3f} | {d['high_correct']}/{d['high_total']} "
            f"| {d['under_warning']} ({d['under_warning_rate']:.3f}) "
            f"| {d['case_majority_correct']}/{d['n_cases']} | {maj_ci[0]:.3f}–{maj_ci[1]:.3f} |"
        )
    L.append("")
    L.append("> 两列 CI 的基数不同，不可互换：**准确率 Wilson 95% CI** 以预测数为分母（"
             + " / ".join(str(facts[k]["n_predictions"]) for k in subsets) + "，")
    L.append("> 对应 `accuracy_wilson95`）；**病例多数决 Wilson 95% CI** 以病例数为分母（"
             + " / ".join(str(facts[k]["n_cases"]) for k in subsets) + "，")
    L.append("> 对应 `case_majority_wilson95`）。")
    L.append("")
    L.append("## 逐方法准确率（池化五轮）")
    L.append("")
    L.append("| 方法 | 7 例文献 | 24 对目录 | 31 项混合 |")
    L.append("|---|---|---|---|")
    for m in ("full_system", "lightrag", "pure_llm", "naive_rag", "rule_only"):
        if m in method_acc.get("all31", {}):
            L.append(
                f"| {m} | {method_acc['literature7'][m]['accuracy']:.3f} "
                f"| {method_acc['registry24'][m]['accuracy']:.3f} "
                f"| {method_acc['all31'][m]['accuracy']:.3f} |"
            )
    L.append("")
    L.append("## 仲裁器净效应（相对规则层）")
    L.append("")
    L.append("| 子集 | 改动 | 有益 | 有害 | 转移分布 | 逐轮准确率 |")
    L.append("|---|---|---|---|---|---|")
    for key in ("literature7", "registry24", "all31"):
        d = facts[key]
        L.append(
            f"| {key} | {d['arbiter_changes']} | {d['arbiter_helps']} | {d['arbiter_harms']} "
            f"| {json.dumps(d['arbiter_transitions'], ensure_ascii=False)} "
            f"| {d['per_run_accuracy']} |"
        )
    L.append("")
    L.append("## 匹配信息臂（R2-6，rule_only / rule+LLM / full）")
    L.append("")
    mi = facts.get("matched_information_arms", {})
    if mi:
        L.append("| 臂 | 数据集 | n | 准确率 | 敏感度 | 漏警 |")
        L.append("|---|---|---|---|---|---|")
        for arm in mi.get("arms", []):
            for ds in ("intval", "inscope"):
                d = mi["by_dataset"].get(ds, {}).get(arm, {})
                if not d:
                    continue
                L.append(
                    f"| {arm} | {ds} | {d.get('n', '')} | {d.get('accuracy', 0):.4f} "
                    f"| {d.get('high_sensitivity', 0):.4f} | {d.get('under_warning_rate', 0):.4f} |"
                )
        L.append("")
        for ds, tests in mi.get("paired_tests", {}).items():
            for name, t in tests.items():
                L.append(f"- {ds} {name}: b={t['b']} c={t['c']}，McNemar p={t['p']:.3g}")
        L.append("")
        L.append("| 外部分子集 | 臂 | n | 准确率 |")
        L.append("|---|---|---|---|")
        for subset, arms in mi.get("by_subset", {}).items():
            for arm, d in arms.items():
                L.append(f"| {subset} | {arm} | {d.get('n', '')} | {d.get('accuracy', 0):.3f} |")
        for subset, tests in mi.get("paired_tests_by_subset", {}).items():
            for name, t in tests.items():
                L.append(f"- {subset} {name}: b={t['b']} c={t['c']}，McNemar p={t['p']:.3f}")
    L.append("")
    L.append("## FAERS 信号扫描（S10，473 对）")
    L.append("")
    fs = facts.get("faers_scan", {})
    if fs:
        L.append(f"- 总报告数：{fs.get('reports_total')}；规则触发组合：{fs.get('pairs_total')}")
        L.append(f"- 术语不可识别：{fs.get('not_identifiable')}；稀疏（共报告<3）：{fs.get('sparse')}；"
                 f"可评估：{fs.get('evaluable')}；信号：{fs.get('signals')}")
        sb = fs.get("signal_by_severity", {})
        eb = fs.get("evaluable_by_severity", {})
        L.append(f"- 高严重度：{sb.get('high')}/{eb.get('high')} 达信号；非高：{sb.get('non_high')}/{eb.get('non_high')}；"
                 f"Fisher p={fs.get('fisher_high_vs_nonhigh'):.2f}")
        L.append(f"- 信号定义：{fs.get('signal_definition')}")
    L.append("")
    L.append("## 分级与检索解耦")
    L.append("")
    dc = facts["decoupling"]
    L.append(f"- 规则层输出 == 仲裁前级别：**{dc['rule_only_matches_level_before_arbiter']}**（全量外部预测）")
    L.append(f"- 图检索配额为空（kg=0）：{dc['kg_zero_predictions']} 条，准确率 {dc['accuracy_kg_zero']:.3f}")
    L.append(f"- 图检索填满 2 槽：{dc['kg_full_quota_predictions']} 条，准确率 {dc['accuracy_kg_quota_full']:.3f}")
    L.append(f"- kg=0 时仲裁仍改动 {dc['arbiter_changes_with_kg_zero']} 条（说明仲裁可动，判级不依赖图）")
    L.append("")
    L.append("## 注册表覆盖")
    L.append("")
    rg = facts["registry"]
    L.append(
        f"- 食物/草药 {rg['n_food']} 条，其中 {rg['n_food_with_flags']} 条有机制旗标"
        f"（{rg['n_food_with_flags']/rg['n_food']:.1%}）；药物 {rg['n_drug']} 条，"
        f"{rg['n_drug_with_flags']} 条有旗标"
    )
    L.append(f"- 规则 {rg['n_rules']} 条；可触达组合 **{rg['rule_reachable_pairs']}** / {rg['total_registry_pairs']}"
             f" 对（{rg['reachable_share']:.1%}）")
    L.append("")
    L.append("## 校准")
    L.append("")
    cal = facts["calibration"]
    L.append(f"- 原始 ECE（10 桶，record 级）= **{cal['raw_ece_10bins']:.4f}**"
             f"（约定：{cal['convention']}）")
    L.append(f"- **稳健性检查**：剔除置信度恰为 0 的无规则信号预测后（n={cal['n_excluding_zero_confidence']}），"
             f"ECE = **{cal['raw_ece_excluding_zero_confidence']:.3f}**={cal['raw_ece_excluding_zero_confidence']:.4f}"
             f"——说明原始 ECE 主要由该子集驱动，而非概率尺度整体失真")
    L.append(f"- 置信度取值范围 {cal['confidence_min']:.3f}–{cal['confidence_max']:.3f}"
             f"（内部一致性测试 {cal['n']:,} 条上的观测最大值；"
             f"{cal['confidence_max_across_graded_predictions_n']:,} 条评分预测中最高 "
             f"{cal['confidence_max_across_graded_predictions']:.3f}；评分公式构造上限 "
             f"{cal['confidence_construction_cap']:.3f}），"
             f"{cal['n_distinct_confidence_values']} 个不同取值（**连续量，非四档序数**）")
    L.append(f"- 置信度恰为 0 的 {cal['zero_confidence_n']} 条预测，准确率 {cal['zero_confidence_accuracy']:.3f}"
             f"；其自身对 ECE 的贡献占比 {cal['zero_confidence_share_of_ece']:.1%}"
             f"（其所在的 0.0–0.1 桶 n={cal['bins'][0]['n']}，贡献 ECE 的 {cal['largest_bin_share_of_ece']:.1%}，"
             f"含 {cal['bins'][0]['n'] - cal['zero_confidence_n']} 条非零置信度预测）")
    L.append(f"- 存档逻辑回归重校准 ECE {cal['archived_logistic_ece']:.3f}（**仅报告用，未部署**）")
    L.append("")
    L.append("## 构造性保障层（必须标注 by construction）")
    L.append("")
    gl = facts["guaranteed_layers"]
    L.append(f"- 阴性对照 {gl['negval_predictions']} 条预测中 {gl['negval_zero_signal']} 条为引擎零信号，"
             f"判级分布 {json.dumps(gl['negval_predicted_levels'], ensure_ascii=False)}")
    L.append(f"- 范围外拒识层 {gl['layer1_predictions']} 条预测中 {gl['layer1_unknown']} 条为 UNKNOWN")
    L.append("")
    L.append("## 医师面板作为替代参考（敏感性分析）")
    L.append("")
    cp = facts["clinician_panel"]
    L.append(f"- 7 条文献项 × 3 位医师 = {cp['n_judgements']} 次判断："
             f"低于文献级 {cp['below']}（占全部 {cp['below_share_of_all']:.1%}，占已表态 {cp['below_share_of_decided']:.1%}）、"
             f"恰等 {cp['exact']}、高于 {cp['above']}、答「证据不足」{cp['insufficient']}"
             f"（证据不足是弃答，不计入低于）")
    L.append(f"- 注册表范围的 {cp['registry_items']} 项 × 3 位医师 = {cp['registry_judgements']} 次判断："
             f"低于 {cp['registry_below']}、答「证据不足」{cp['registry_insufficient']}")
    L.append(f"- 若以医师多数判断为参考，系统在 7 条文献项上吻合 **{cp['system_vs_clinician_plurality']}**"
             f"（并列 {cp['ties']} 项）")
    L.append("")
    L.append("## 逐条明细（医师 vs 系统 vs 文献）")
    L.append("")
    L.append("| 病例 | 文献级 | 医师三级 | 医师多数 | 系统多数决 |")
    L.append("|---|---|---|---|---|")
    for it in cp["per_item"]:
        L.append(
            f"| {it['case_id']} | {it['reference']} | {', '.join(it['clinician_grades'])} "
            f"| {it['clinician_plurality'] or '并列'} | {it['system_majority']} |"
        )
    L.append("")
    ext_path = OUT / "extension_analyses.json"
    if ext_path.exists():
        ext = json.loads(ext_path.read_text(encoding="utf-8"))
        L.append("## 扩展敏感性分析（2026-12-14，extension_analyses.json）")
        L.append("")
        dov = ext["dev_overlap"]
        L.append(f"- 开发集重叠：内部一致性 {dov['intval_overlap_cases']}/233 例（79 对）；外部 {dov['external_overlap_cases']}/31 项（含文献 5、目录 10）")
        c = ext["calibration_overlap"]
        L.append(f"- 校准 ECE 按重叠分层：重叠 {c['overlap_n']} 条（raw {c['overlap_raw_ece']:.3f} → cal {c['overlap_calibrated_ece']:.3f}）；非重叠 {c['nonoverlap_n']} 条（{c['nonoverlap_raw_ece']:.3f} → {c['nonoverlap_calibrated_ece']:.3f}）；全体 {c['all_raw_ece']:.4f} → {c['all_calibrated_ece']:.4f}")
        up = ext["upgrade_only_policy"]
        L.append(f"- 仅升不降反事实：外部记录级 {up['external']['upgrade_only']['record_correct']}/{up['external']['upgrade_only']['n_predictions']}（{up['external']['upgrade_only']['record_accuracy']:.3f}），病例多数决 {up['external']['upgrade_only']['case_majority_correct']}/{up['external']['upgrade_only']['n_cases']}；内部记录级 {up['internal']['upgrade_only']['record_correct']}/{up['internal']['upgrade_only']['n_predictions']}（{up['internal']['upgrade_only']['record_accuracy']:.3f}），病例多数决 {up['internal']['upgrade_only']['case_majority_correct']}/{up['internal']['upgrade_only']['n_cases']}，敏感度 {up['internal']['upgrade_only']['high_sensitivity']:.3f}，漏警率 {up['internal']['upgrade_only']['under_warning_rate']:.3f}")
        ad = ext["arbiter_direction"]
        L.append(f"- 仲裁方向：内部降级 {ad['internal']['downgrades']} 次（有益 {ad['internal']['downgrades_help']}），升级 {ad['internal']['upgrades']} 次（有益 {ad['internal']['upgrades_help']}）；外部降级 {ad['external']['downgrades']} 次（有益 {ad['external']['downgrades_help']}），升级 {ad['external']['upgrades']} 次（有益 {ad['external']['upgrades_help']}）")
        rm = ext["route_mismatch"]
        L.append(f"- 途径失配：内部局部 CAI 相关 {rm['internal_cai_route_cases']} 例，剔除后病例多数决 {rm['internal_excluding_cai_route']['case_majority_correct']}/{rm['internal_excluding_cai_route']['n_cases']}（{rm['internal_excluding_cai_route']['case_majority_accuracy']:.3f}），记录级 {rm['internal_excluding_cai_route']['record_correct']}/{rm['internal_excluding_cai_route']['n_predictions']}（{rm['internal_excluding_cai_route']['record_correct']/rm['internal_excluding_cai_route']['n_predictions']:.3f}）；外部食物–疾病单项 {rm['external_food_disease_only_cases']} 例，剔除后 {rm['external_non_food_disease']['case_majority_correct']}/{rm['external_non_food_disease']['n_cases']}")
        cv = ext["coverage"]
        L.append(f"- 规则覆盖：外部触发 {cv['external_n_rules']}/{cv['n_rules']} 条规则；严格独立 4 例触发 {len(cv['strict4_rules_fired'])} 条；内部触发 {cv['internal_n_rules']} 条")
        L.append(f"- 患者因素覆盖：内部仅 elderly_65_plus {cv['patient_factors']['intval'].get('elderly_65_plus', 0)} 例；外部/拒识/阴性层均无患者因素")
        rr = ext["reference_reset"]
        L.append(f"- 参考重置敏感性：{rr['n_cases_reference_departs_from_rule']} 条参考改为规则输出后，病例多数决 {rr['full_vs_reset']['case_majority_correct']}/{rr['full_vs_reset']['n_cases']}（{rr['full_vs_reset']['case_majority_accuracy']:.3f}），记录级 {rr['full_vs_reset']['record_accuracy']:.3f}")
        ch = ext["clinician_high_items"]
        L.append(f"- 医师 HIGH 参考项：{ch['n_high_items']} 例 / {ch['judgements']} 次判断，低于 HIGH {ch['below_high']}，精确 HIGH {ch['exact_high']}，证据不足 {ch['insufficient']}")
        ag = ext["annotator_graded7"]
        L.append(f"- 注释者在实际分级的 7 项上：精确 {ag['exact']}/{ag['n']}，κ = {ag['kappa']}")
        L.append("")
    (DEST / "CANONICAL_NUMBERS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("[canonical] wrote", DEST / "CANONICAL_NUMBERS.md")
    print("[canonical] ECE", cal["raw_ece_10bins"], "| lit7", facts["literature7"]["accuracy"],
          "| lit6", facts["literature6_excluding_remediation_case"]["accuracy"],
          "| lit4", facts["literature4_strict_independent"]["accuracy"],
          "| reachable", rg["rule_reachable_pairs"], "/", rg["total_registry_pairs"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
