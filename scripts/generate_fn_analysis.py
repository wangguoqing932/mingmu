# -*- coding: utf-8 -*-
"""DEPRECATED — use scripts/rebuild_fn_root_cause.py (Table 7 is the source of truth).

FN（漏警/危险错误）根因分析表 —— outputs/tables/fn_root_cause.csv。

FN 定义（安全关键方向）:
  graded (intval/inscope): full_system 预测严格低于 gold（漏警）——多数 seed 一致（>=3/5）才入表
  rejection (layer1):      false_low —— 范围外组合被判 LOW（危险假安心）；false_single 的
                           HIGH/MEDIUM 断言单列 overclaim 表（信誉风险非安全风险）
  negative_control(negval): false_positive —— 阴性对照被判 HIGH/MEDIUM（过度报警）

根因自动归因（基于 prediction 自带层级链）:
  rule_no_fire          —— signals 空（目录/旗标缺口或归一化失败）
  rule_severity_gap     —— 规则触发但即便带患者因素仍未达 gold（目录严重度 vs 题库设计漂移）
  escalation_gap        —— 规则触发、无升级因子可用（题干无因素线索）
  arbiter_downgrade     —— 规则层已达标（level_before_arbiter==gold），仲裁层降级
  out_of_scope_false_reassurance —— layer1 范围外误安心
  over_alarm_on_negative —— negval 阴性误报警

用法: python scripts/generate_fn_analysis.py   （须在 --full 完成后运行）
"""
from __future__ import annotations

import csv
import json
import sys
import io
from collections import Counter
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
OUT = ROOT / "outputs" / "tables"
OUT.mkdir(parents=True, exist_ok=True)

RISK_RANK = {"unknown": 0, "low": 1, "medium": 2, "high": 3}
MAJORITY = 3  # >=3/5 seed 一致

# 人工归因注释（键: dataset/case_id 前缀匹配），与自动归因并列输出
MANUAL_NOTES: dict[str, str] = {
    "inscope/extval_28104136": ("注册表有姜黄(jianghuang)但旗标仅 circulation_activating_herb；"
                                "文献证据(PMID 28734960)为 CYP3A4/P-gp 机制，目录无对应旗标→规则不可达。"
                                "修复方向：entities_a 增 cyp3a4_inhibitor_weak/p_gp_modulator 旗标+新规则，属 Phase 6 目录扩展"),
}


def _read(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def classify(fn: dict) -> str:
    if fn["dataset"] == "layer1":
        return "out_of_scope_false_reassurance"
    if fn["dataset"] == "negval":
        return "over_alarm_on_negative"
    # graded
    if not fn["signals_fired"] or fn["signals_fired"] == "(none)":
        return "rule_no_fire"
    arb = fn.get("rule_level_before_arbiter") or ""
    if arb == fn["gold"]:
        return "arbiter_downgrade"
    if arb and RISK_RANK.get(arb, -1) >= RISK_RANK.get(fn["gold"], 99):
        return "arbiter_downgrade"  # 规则层达标但仲裁后仍低（异常态，同属仲裁）
    if fn["patient_factors"] and fn["patient_factors"] != "(none)":
        return "rule_severity_gap"
    return "escalation_gap"


def main() -> int:
    # Deprecated: this generator's auto-classification contradicts the published
    # Table 7 (it calls the 15 reference-construction artefacts "rule severity /
    # escalation gaps"). The deliverable CSV is now derived from Table 7 itself.
    print("[fn_root_cause] deprecated; rebuilding from outputs/tables/table7_failure_root_cause.md")
    from rebuild_fn_root_cause import main as rebuild_main
    return rebuild_main()

    # 按 (dataset, case_id) 聚合 seed
    by_case: dict = {}
    for p in fs:
        by_case.setdefault((p["dataset_id"], p["case_id"]), []).append(p)

    rows = []
    for (ds, cid), plist in sorted(by_case.items()):
        seeds_n = len(plist)
        if seeds_n == 0:
            continue
        lv = Counter(p["predicted_level"] for p in plist)
        sample = plist[0]
        gold = sample["gold_level"]
        semantics = {"layer1": "rejection", "negval": "negative_control"}.get(ds, "graded")

        if semantics == "graded":
            bad = [p for p in plist if p["predicted_level"] in RISK_RANK and gold in RISK_RANK
                   and RISK_RANK[p["predicted_level"]] < RISK_RANK[gold]]
            kind = "FN_under_warning"
        elif semantics == "rejection":
            bad = [p for p in plist if p["predicted_level"] == "low"]
            kind = "FN_false_low"
        else:
            bad = [p for p in plist if p["predicted_level"] in ("high", "medium")]
            kind = "FP_over_alarm"

        if len(bad) < MAJORITY:
            continue

        # 该 case 的规则层级链（取任一 bad seed 的字段）
        b = bad[0]
        fin = {"case_id": cid, "dataset": ds, "error_kind": kind,
               "entity_a": sample.get("entity_a_display") or sample.get("entity_a"),
               "entity_b": sample.get("entity_b_display") or sample.get("entity_b"),
               "gold": gold,
               "majority_prediction": lv.most_common(1)[0][0],
               "seeds_in_error": f"{len(bad)}/{seeds_n}",
               "rule_level_before_arbiter": b.get("level_before_arbiter") or "",
               "signals_fired": ";".join(b.get("signals_fired") or []) or "(none)",
               "evidence_count": b.get("evidence_count", 0),
               "patient_factors": ";".join(sample.get("patient_factors") or []) or "(none)",
               "entity_source": sample.get("entity_source") or "",
               "root_cause_auto": "",
               "root_cause_manual": "",
               "remediation_direction": ""}
        fin["root_cause_auto"] = classify(fin)

        # 人工注释前缀匹配
        for prefix, note in MANUAL_NOTES.items():
            if f"{ds}/{cid}".startswith(prefix) or cid.startswith(prefix.split("/", 1)[-1]):
                fin["root_cause_manual"] = note
                break

        rem = {
            "rule_no_fire": "目录扩展：为新机制补旗标+规则（Phase 6 路线图）",
            "rule_severity_gap": "严重度对齐评审：目录 severity vs 题库设计意图（引用核验后定）",
            "escalation_gap": "输入侧依赖（非系统缺陷）：升级敏感度依赖前端患者因素采集，已写入系统输入契约；Methods 定性见 methods_disclosure_notes.md D2",
            "arbiter_downgrade": "仲裁权限重审：规则+因素双支持时限制降级（v2.2 已实施升级硬底线，此类应不再出现；若再现视为回归）",
            "out_of_scope_false_reassurance": "拒识护栏收紧：LOW 亦须注册依据",
            "over_alarm_on_negative": "阴性校准：无信号时 LOW 措辞审查",
        }
        fin["remediation_direction"] = rem.get(fin["root_cause_auto"], "")
        rows.append(fin)

    header = ["case_id", "dataset", "error_kind", "entity_a", "entity_b", "gold",
              "majority_prediction", "seeds_in_error", "rule_level_before_arbiter",
              "signals_fired", "evidence_count", "patient_factors", "entity_source",
              "root_cause_auto", "root_cause_manual", "remediation_direction"]
    with open(OUT / "fn_root_cause.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows([[r[c] for c in header] for r in rows])
    print(f"[fn_root_cause] {len(rows)} rows -> {OUT / 'fn_root_cause.csv'}")

    # 摘要
    dist = Counter((r["dataset"], r["error_kind"], r["root_cause_auto"]) for r in rows)
    print("\n[分布]")
    for (ds, kind, rc), n in sorted(dist.items()):
        print(f"  {ds:8s} {kind:18s} {rc:30s} n={n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
