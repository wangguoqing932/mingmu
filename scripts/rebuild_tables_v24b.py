# -*- coding: utf-8 -*-
"""从 v2.4 冻结产物重建 Table 2/4/5/6（T1/T3 数据未变，不动）。

  table2_rules.md               citation_count 列按交付版 rules.yaml 重算（sjw 恢复 28885074）
  table4_failure_root_cause.md  30 行 = intval 29 个多数决错例 + inscope 1 个（机制分类见 classify）
  table5_performance.md         层 × 方法（5 seeds 均值）；inscope 池化口径
  table6_ablation.md            五配置 × 两层（出自 run_ablation 的 ablation_matrix.csv）
"""
from __future__ import annotations

import csv
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
T = ROOT / "outputs" / "tables"
LEVELS = ["high", "medium", "low", "unknown"]
RANK = {"unknown": 0, "low": 1, "medium": 2, "high": 3}


def load(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


# ─────────────────────────── Table 2 ─────────────────────────── #
def rebuild_table2() -> None:
    d = yaml.safe_load(io.open(ROOT / "configs/rules.yaml", encoding="utf-8"))
    rules = d["rules"] if isinstance(d, dict) and "rules" in d else d
    cc = {r["id"]: len(r.get("citations", [])) for r in rules}
    lines = (T / "table2_rules.md").read_text(encoding="utf-8").splitlines()
    out = []
    for ln in lines:
        if ln.startswith("|") and "|" in ln[1:]:
            cells = [c.strip() for c in ln.split("|")[1:-1]]
            if cells and cells[0] in cc:
                cells[-1] = str(cc[cells[0]])
                ln = "| " + " | ".join(cells) + " |"
        out.append(ln)
    (T / "table2_rules.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"  table2: citation counts refreshed ({sum(cc.values())} citations / {len(cc)} rules)")


# 英文对子名（注册表别名多为中文变体/商品名，食物无英文别名——手译，与旧表口径一致）
FOOD_EN = {"洋葱": "onion", "hongcha": "black tea", "hongjiu": "red wine", "jiu": "alcohol",
           "shuifuhuo": "rapid water loading", "gaotangyinliao": "sugar-sweetened beverage",
           "gancao": "licorice", "xiancai": "amaranth greens", "tiancaigen": "beetroot",
           "bocai": "spinach", "qincai": "celery", "xigrapefruit": "grapefruit",
           "nongcha": "strong tea", "lvcha": "green tea"}
DRUG_EN = {"可乐定(眼部)": "clonidine (ophthalmic)", "甘油": "glycerol",
           "贝美前列素/噻吗洛尔": "bimatoprost/timolol", "毒扁豆碱": "physostigmine",
           "醋甲唑胺": "methazolamide", "噻吗洛尔": "timolol", "布林佐胺": "brinzolamide",
           "拉坦前列素/噻吗洛尔": "latanoprost/timolol", "倍他洛尔": "betaxolol",
           "双氯非那胺": "dichlorphenamide", "布林佐胺/噻吗洛尔": "brinzolamide/timolol",
           "布林佐胺/溴莫尼定": "brinzolamide/brimonidine", "乙酰唑胺": "acetazolamide",
           "溴莫尼定": "brimonidine", "他克莫司": "tacrolimus", "环孢素": "cyclosporine"}


# ─────────────────────────── Table 4 ─────────────────────────── #
def classify(rule_level: str, gold: str, final: str) -> tuple[str, str]:
    """返回 (root_cause, remediation)。"""
    if rule_level == gold:
        if RANK[final] < RANK[gold]:
            return ("arbiter downgrade (KG-integrated arbiter is more active in the downgrading direction)",
                    "Extend a downgrade floor to catalogue-backed MEDIUM verdicts and re-review the arbiter prompt (registered future work, §3.8).")
        return ("arbiter upgrade above catalogue severity (over-warning)",
                "Arbiter prompt/corridor review; catalogue severity-alignment review for the affected rule family.")
    if RANK[rule_level] < RANK[gold]:
        return ("rule-level under-grading: catalogue severity or escalation gap (patient-factor annotation)",
                "Severity-alignment review of the catalogue versus vignette design intent; escalation depends on patient-factor capture at the front end (input contract).")
    return ("rule-level over-grading (rule fires above the reference on a no-interaction pair)",
            "Severity-alignment review: catalogue severity versus the design intent of the vignette.")


def rebuild_table4() -> None:
    base = load(ROOT / "outputs/baseline_predictions.jsonl")
    multi = load(ROOT / "outputs/inscope31_full_multirun.jsonl")
    by_case = defaultdict(list)
    for r in base:
        if r["baseline_method"] == "full_system" and r["dataset_id"] == "intval":
            by_case[("intval", r["case_id"])].append(r)
    for r in multi:
        by_case[("inscope", r["case_id"])].append(r)

    rows = []
    for (ds, cid), rs in sorted(by_case.items()):
        cnt = Counter(r["predicted_level"] for r in rs if r["predicted_level"] != "error")
        maj = cnt.most_common(1)[0][0]
        gold = rs[0]["gold_level"]
        if maj == gold:
            continue
        rule_level = Counter(r.get("level_before_arbiter") for r in rs).most_common(1)[0][0]
        a_en = FOOD_EN.get(rs[0]["entity_a"], rs[0]["entity_a_display"])
        b_en = DRUG_EN.get(rs[0]["entity_b"], rs[0]["entity_b_display"])
        pair = f"{a_en} × {b_en} (`{cid}`)"
        direction = "FN_under_warning" if RANK[maj] < RANK[gold] else "FP_over_warning"
        cause, rem = classify(rule_level, gold, maj)
        rows.append((ds, pair, direction, f"{gold} → {maj}", rule_level, cause, rem))

    lines = ["# Table 4. Failure root-cause analysis of every case-level discordant item (v2.4 re-run)",
             "",
             "| # | Pair | Set | Error | Reference → majority | Rule level before arbiter | Root cause | Remediation |",
             "|---|---|---|---|---|---|---|---|"]
    for i, (ds, pair, direction, ref, rule_level, cause, rem) in enumerate(rows, 1):
        lines.append(f"| {i} | {pair} | {ds} | {direction} | {ref} | {rule_level} | {cause} | {rem} |")
    lines += ["", f"{len(rows)} case-level majority discordances (intval {sum(1 for r in rows if r[0]=='intval')}, "
              "inscope 1); per-run non-majority deviations are enumerated in Figure 3 (arbiter behaviour). "
              "The rule layer alone is deterministic and reproduces its pre-fix gradings byte-for-byte (Table 6)."]
    (T / "table4_failure_root_cause.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"  table4: {len(rows)} rows")


# ─────────────────────────── Table 5 ─────────────────────────── #
def metrics(rows: list[dict]) -> dict:
    n = len(rows)
    high_gold = [r for r in rows if r["gold_level"] == "high"]
    sens = sum(1 for r in high_gold if r["predicted_level"] == "high") / len(high_gold) if high_gold else None
    acc = sum(1 for r in rows if r["predicted_level"] == r["gold_level"]) / n
    under = sum(1 for r in rows if RANK.get(r["predicted_level"], -1) < RANK.get(r["gold_level"], -1)) / n
    unk = sum(1 for r in rows if r["predicted_level"] == "unknown") / n
    fp = sum(1 for r in rows if r["predicted_level"] in ("high", "medium")) / n
    spec = 1 - fp
    return {"n": n, "acc": acc, "sens": sens, "under": under, "unk": unk, "spec": spec}


def fmt(x: float | None) -> str:
    return "" if x is None else f"{x:.3f}"


def rebuild_table5() -> None:
    base = load(ROOT / "outputs/baseline_predictions.jsonl")
    multi = load(ROOT / "outputs/inscope31_full_multirun.jsonl")
    ibase = load(ROOT / "outputs/inscope31_baselines.jsonl")
    methods = [("Full system (Mingmu)", "full_system"), ("Graph-retrieval RAG (LightRAG)", "lightrag"),
               ("Keyword (naive) RAG", "naive_rag"), ("Direct LLM", "pure_llm")]
    # 参考来源标记：每行在 Layer 单元格带标记，脚注定义。§ 设计标签 / † 文献衍生 /
    # ‡ 目录衍生 / ¶ 预期 UNKNOWN / ‖ 标签缺失；inscope 行为 †‡ 混合（7 + 24）。
    MARK = {"intval": " §", "negval": " ‖", "layer1": " ¶"}
    lines = ["# Table 5. Performance by evaluation layer and method (mean of five seeds; inscope pooled over five runs)",
             "",
             "| Layer | Method | Cases (per seed) | Accuracy | Sensitivity (HIGH) | Under-warning | Unknown rate | Specificity |",
             "|---|---|---|---|---|---|---|---|"]
    for layer, ds_rows in [("intval", [r for r in base if r["dataset_id"] == "intval"]),
                           ("negval", [r for r in base if r["dataset_id"] == "negval"]),
                           ("layer1", [r for r in base if r["dataset_id"] == "layer1"])]:
        per_case = len({r["case_id"] for r in ds_rows})
        for label, m in methods:
            sub = [r for r in ds_rows if r["baseline_method"] == m]
            mt = metrics(sub)
            acc = fmt(mt["acc"]) if layer == "intval" else ""
            sens = fmt(mt["sens"]) if layer == "intval" else ""
            under = fmt(mt["under"]) if layer == "intval" else ""
            unk = fmt(mt["unk"]) if layer == "layer1" else ""
            spec = fmt(mt["spec"]) if layer == "negval" else ""
            lines.append(f"| {layer}{MARK[layer]} | {label} | {per_case} | {acc} | {sens} | {under} | {unk} | {spec} |")
    inscope_rows = [(r["case_id"], r["seed"]) for r in multi]
    for label, src in [("Full system (Mingmu)", multi)] + [
            (lb, [r for r in ibase if r["baseline_method"] == m]) for lb, m in methods[1:]]:
        mt = metrics(src)
        lines.append(f"| inscope †‡ | {label} | 31 | {fmt(mt['acc'])} | {fmt(mt['sens'])} | "
                     f"{fmt(mt['under'])} | {fmt(mt['unk'])} |  |")
    lines += ["",
              "Provenance of the reference, marked on each row: § design label (rule severity plus escalation; "
              "scored as design conformance, not validation); † literature-derived, provisional (the 7 in-scope "
              "cases, author-assigned from the case report and abstract); ‡ catalogue-derived, not externally "
              "verified (the 24 in-scope registry pairs, whose reference is the rule catalogue's own severity); "
              "¶ expected UNKNOWN (115 rejection cases, constructed for this evaluation — a system answering "
              "UNKNOWN unconditionally would score identically); ‖ label absence (186 negative controls; absence "
              "of a label statement is not evidence of absence). The in-scope rows carry †‡ because they pool the "
              "7 literature-derived with the 24 catalogue-derived cases, so their accuracy mixes a provisional case "
              "series with a catalogue-consistency check and is not an external accuracy estimate.",
              "",
              "Means over five seeds (inscope: pooled over five runs, n = 155); blank = metric undefined "
              "for that layer (sensitivity on the rejection and negative-control layers, specificity on the graded "
              "layers). The full per-seed matrix is Table S1. In-scope case-level majority results (the headline "
              "convention) are in §3.8. Part of the Chinese-language evidence is bibliographic-level (titles only), "
              "which caps the retrieval-based rows, while the rule layer holds catalogue severity directly: the "
              "comparison is asymmetric (see §3.8)."]
    (T / "table5_performance.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("  table5: rebuilt")


# ─────────────────────────── Table 6 ─────────────────────────── #
def rebuild_table6() -> None:
    rows = list(csv.DictReader(io.open(T / "ablation_matrix.csv", encoding="utf-8")))
    lines = ["# Table 6. Component ablation (five configurations, v2.4 re-run)",
             "",
             "| Configuration | Layer | Predictions | Accuracy | Sensitivity (HIGH) | Under-warning |",
             "|---|---|---|---|---|---|"]
    label = {"rule_only": "rule_only (deterministic)", "rule_kg": "rule+KG (no arbiter)",
             "kg_only": "KG-only (graph-RAG answering)", "llm_only": "LLM-only (direct answering)",
             "full": "full system"}
    for r in rows:
        n_pred = int(float(r["n"])) if r["n"] else 0
        lines.append(f"| {label.get(r['ablation_config'], r['ablation_config'])} | {r['dataset']} | "
                     f"{n_pred} | {r['accuracy']} | {r['high_sensitivity']} | {r['under_warning_rate']} |")
    lines += ["", "**Catalogue-consistency conformance test, not a comparative efficacy test.** The reference is "
              "rule-derived for both layers (design label for intval; for the in-scope series 7 literature-derived "
              "cases plus 24 catalogue-derived cases whose reference is the rule file's own severity, not externally "
              "verified), so agreement measures reproduction of the rule file and component behaviour, not clinical "
              "efficacy or safety; no difference between configurations is read as a comparative claim. rule_only and "
              "rule_kg are deterministic at the grading level (no arbiter); they reproduce their pre-fix gradings "
              "exactly. kg_only reuses the graph-RAG baseline runs and llm_only the direct-LLM runs; full is the v2.4 "
              "re-run. n = predictions (31 cases × 5 runs on inscope, 233 cases × 5 seeds on intval). Part of the "
              "Chinese-language evidence is bibliographic-level (titles only), which caps the retrieval and "
              "direct-answering rows."]
    (T / "table6_ablation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"  table6: {len(rows)} rows")


if __name__ == "__main__":
    rebuild_table2()
    rebuild_table4()
    rebuild_table5()
    rebuild_table6()
    print("[done] tables rebuilt from v2.4 frozen artifacts")
