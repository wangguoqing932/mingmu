# -*- coding: utf-8 -*-
"""从 v2.4 冻结产物重建 Table 2/5/6/7（T1/T3 数据未变，不动）。

2026-12-13 起已停用：主稿表格由 8 张合并为 5 张（组件消融表与分层性能表合并为 Table 4，
文件 outputs/tables/table6_performance.md；失败根因表改为 Table 5），表注同日精简。
运行本脚本会覆盖合并后的表并重新生成已删除的 table5_ablation.md，因此入口直接中止。

文件编号即正文表号（首引顺序）：5 = component ablation, 6 = performance,
7 = failure root-cause。旧文件名 table6_ablation/table5_performance/
table4_failure_root_cause 已按同一映射改名，不再产出旧名。

  table2_rules.md                citation_count 列按交付版 rules.yaml 重算（sjw 恢复 28885074）
  table7_failure_root_cause.md   30 行 = intval 29 个多数决错例 + inscope 1 个（机制分类见 classify）
  table6_performance.md          层 × 方法（5 seeds 均值）；inscope 池化口径
  table5_ablation.md             六配置 × 两层（出自 run_ablation 的 ablation_matrix.csv）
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


# ─────────────────────────── Table 7 (failure root-cause) ─────────────────────────── #
FACTOR_EN = {"diabetic": "diabetes", "renal_impairment": "renal impairment",
             "elderly_65_plus": "elderly age", "long_term_anticoagulation": "long-term anticoagulation"}


def _load_rule_flags() -> dict[str, dict]:
    d = yaml.safe_load(io.open(ROOT / "configs/rules.yaml", encoding="utf-8"))
    rules = d["rules"] if isinstance(d, dict) and "rules" in d else d
    return {r["id"]: r for r in rules}


def classify(rule_level: str, gold: str, final: str, signals: frozenset[str],
             rule_flags: dict[str, dict]) -> tuple[str, str]:
    """返回 (root_cause, remediation)。"""
    if rule_level == gold:
        if RANK[final] < RANK[gold]:
            return ("arbiter downgrade (KG-integrated arbiter is more active in the downgrading direction)",
                    "Extend a downgrade floor to catalogue-backed MEDIUM verdicts and re-review the arbiter prompt (registered future work, §3.8).")
        return ("arbiter upgrade above catalogue severity (over-warning)",
                "Arbiter prompt/corridor review; catalogue severity-alignment review for the affected rule family.")
    if RANK[rule_level] < RANK[gold]:
        # 规则层低于参考：参考级预设了题面没有的患者因子升级（审查 07）。
        factors: set[str] = set()
        for rid in signals:
            r = rule_flags.get(rid, {})
            factors |= set(r.get("patient_factors") or [])
            factors |= set((r.get("escalation_map") or {}).keys())
        if len(factors) == 1:
            factor = FACTOR_EN.get(next(iter(factors)), next(iter(factors)))
            return (f"reference-level artefact: reference presumes a {factor} escalation that the stem "
                    "never states and the structured input did not carry; the rule layer grades per catalogue",
                    "State the factor in the stem and pass it in the structured input, or reset the reference to "
                    "the un-escalated severity; front-end capture of patient factors is a separate production requirement.")
        return ("rule-level under-grading: catalogue severity or escalation gap (patient-factor annotation)",
                "Severity-alignment review of the catalogue versus vignette design intent; escalation depends on patient-factor capture at the front end (input contract).")
    if "tannin_chelation_oral" in signals and "caffeine_iop_monitoring" in signals:
        # 参考只取鞣质规则 low，同一对上咖啡因规则 medium 同触（审查 07）。
        return ("reference-level artefact: reference takes the `tannin_chelation_oral` severity (LOW) alone; "
                "`caffeine_iop_monitoring` (MEDIUM) co-fires on the same pair",
                "Set the reference to the highest grade among all rules firing on the pair, or use a pair on "
                "which only the tannin rule fires.")
    return ("rule-level over-grading (rule fires above the reference on a no-interaction pair)",
            "Severity-alignment review: catalogue severity versus the design intent of the vignette.")


def rebuild_table7() -> None:
    base = load(ROOT / "outputs/baseline_predictions.jsonl")
    multi = load(ROOT / "outputs/inscope31_full_multirun.jsonl")
    rule_flags = _load_rule_flags()
    by_case = defaultdict(list)
    for r in base:
        if r["baseline_method"] == "full_system" and r["dataset_id"] == "intval":
            by_case[("intval", r["case_id"])].append(r)
    for r in multi:
        by_case[("inscope", r["case_id"])].append(r)

    rows = []
    rule_mismatch_ids: list[str] = []
    for (ds, cid), rs in sorted(by_case.items()):
        cnt = Counter(r["predicted_level"] for r in rs if r["predicted_level"] != "error")
        maj = cnt.most_common(1)[0][0]
        gold = rs[0]["gold_level"]
        if maj == gold:
            continue
        rule_level = Counter(r.get("level_before_arbiter") for r in rs).most_common(1)[0][0]
        signals = frozenset(Counter(tuple(sorted(r.get("signals_fired") or []))
                                    for r in rs).most_common(1)[0][0])
        a_en = FOOD_EN.get(rs[0]["entity_a"], rs[0]["entity_a_display"])
        b_en = DRUG_EN.get(rs[0]["entity_b"], rs[0]["entity_b_display"])
        pair = f"{a_en} × {b_en} (`{cid}`)"
        direction = "FN_under_warning" if RANK[maj] < RANK[gold] else "FP_over_warning"
        cause, rem = classify(rule_level, gold, maj, signals, rule_flags)
        if rule_level != gold:
            rule_mismatch_ids.append(cid)
        rows.append((ds, pair, direction, f"{gold} → {maj}", rule_level, cause, rem))

    # 审查 07：规则层失配行应为 15 条 —— 9 条参考级预设升级（intval_0028/0030/0032 糖尿病、
    # 0051/0053/0058/0060/0063/0064 肾损）+ 6 条只取鞣质规则 low（intval_0112–0117）。
    expected = {"intval_0028", "intval_0030", "intval_0032",
                "intval_0051", "intval_0053", "intval_0058", "intval_0060", "intval_0063", "intval_0064",
                "intval_0112", "intval_0113", "intval_0114", "intval_0115", "intval_0116", "intval_0117"}
    if set(rule_mismatch_ids) != expected:
        raise SystemExit(f"[table7] rule-layer mismatch rows changed: {sorted(rule_mismatch_ids)} — "
                         "review 07 wording must be re-checked before writing reference-artefact causes")

    lines = ["# Table 7. Failure root-cause analysis of every case-level discordant item",
             "",
             "| # | Pair | Set | Error | Reference → majority | Rule level before arbiter | Root cause | Remediation |",
             "|---|---|---|---|---|---|---|---|"]
    for i, (ds, pair, direction, ref, rule_level, cause, rem) in enumerate(rows, 1):
        lines.append(f"| {i} | {pair} | {ds} | {direction} | {ref} | {rule_level} | {cause} | {rem} |")
    lines += ["", f"{len(rows)} case-level majority discordances (intval {sum(1 for r in rows if r[0]=='intval')}, "
              "inscope 1); per-seed spread on the internal consistency test is reported as a range in §3.1, "
              "and Figure 3 describes arbiter behaviour on the external series only; run-level predictions are "
              "in the frozen prediction files (Data availability statement). "
              "The rule layer alone is deterministic and reproduces its pre-fix gradings byte-for-byte (Table 5)."]
    (T / "table7_failure_root_cause.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"  table7: {len(rows)} rows (rule-layer mismatches: {len(rule_mismatch_ids)})")


# ─────────────────────────── Table 6 (performance) ─────────────────────────── #
def metrics(rows: list[dict]) -> dict:
    n = len(rows)
    # Same denominator as phase5_scoring.score_group: error rows are excluded
    # from every rate, so Table 6 and Table S1 cannot diverge when a cell has
    # an unresolved prediction.
    n_eff = max(n - sum(1 for r in rows if r.get("predicted_level") == "error"), 1)
    high_gold = [r for r in rows if r["gold_level"] == "high"]
    sens = sum(1 for r in high_gold if r["predicted_level"] == "high") / len(high_gold) if high_gold else None
    acc = sum(1 for r in rows if r["predicted_level"] == r["gold_level"]) / n_eff
    under = sum(1 for r in rows if RANK.get(r["predicted_level"], -1) < RANK.get(r["gold_level"], -1)) / n_eff
    unk = sum(1 for r in rows if r["predicted_level"] == "unknown") / n_eff
    fp = sum(1 for r in rows if r["predicted_level"] in ("high", "medium")) / n_eff
    spec = 1 - fp
    return {"n": n, "acc": acc, "sens": sens, "under": under, "unk": unk, "spec": spec}


def fmt(x: float | None) -> str:
    return "" if x is None else f"{x:.3f}"


def rebuild_table6() -> None:
    base = load(ROOT / "outputs/baseline_predictions.jsonl")
    multi = load(ROOT / "outputs/inscope31_full_multirun.jsonl")
    ibase = load(ROOT / "outputs/inscope31_baselines.jsonl")
    methods = [("Full system (Mingmu)", "full_system"), ("Graph-retrieval RAG (LightRAG)", "lightrag"),
               ("Keyword (naive) RAG", "naive_rag"), ("Direct LLM", "pure_llm")]
    # 参考来源标记：每行在 Layer 单元格带标记，脚注定义。§ 设计标签 / † 文献衍生 /
    # ‡ 目录衍生 / ¶ 预期 UNKNOWN / ‖ 标签缺失；inscope 行为 †‡ 混合（7 + 24）。
    MARK = {"intval": " §", "negval": " ‖", "layer1": " ¶"}
    under_means: dict[tuple[str, str], float] = {}
    lines = ["# Table 6. Performance by evaluation layer and method (mean of five seeds; inscope pooled over five runs)",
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
            under_means[(layer, label)] = mt["under"]
            acc = fmt(mt["acc"]) if layer == "intval" else ""
            sens = fmt(mt["sens"]) if layer == "intval" else ""
            under = fmt(mt["under"]) if layer == "intval" else ""
            # 5.4：graded 层（intval）也要给 unknown_rate；abstention 是最低的
            # under-warning，不能只在 rejection 层可见（与 phase5_scoring 同口径）。
            unk = fmt(mt["unk"]) if layer in ("intval", "layer1") else ""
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
              "cases, author-assigned from the case report and abstract; one of the seven, turmeric × tacrolimus "
              "(PMID 28104136), is the remediation (development) case of Table 3, and §3.8 reports the sensitivity "
              "analysis that excludes it); ‡ catalogue-derived, not externally "
              "verified (the 24 in-scope registry pairs, whose reference is the rule catalogue's own severity); "
              "¶ expected UNKNOWN (115 real literature cases selected for this evaluation — a system answering "
              "UNKNOWN unconditionally would score identically); ‖ label absence (186 negative controls; absence "
              "of a label statement is not evidence of absence). The in-scope rows carry †‡ because they pool the "
              "7 literature-derived with the 24 catalogue-derived cases, so their accuracy mixes a provisional case "
              "series with a catalogue-consistency check and is not an external accuracy estimate.",
              "",
              "Means over five seeds (inscope: pooled over five runs, n = 155); blank (rendered as —) = omitted "
              "(not undefined): "
              "sensitivity is undefined on the rejection and negative-control layers and specificity on the graded "
              "layers, while under-warning is defined on every layer and is left out of the cells only for width "
              f"(five-seed means: negval full system {fmt(under_means[('negval', methods[0][0])])}, "
              f"Graph-retrieval RAG {fmt(under_means[('negval', methods[1][0])])}, "
              f"Keyword (naive) RAG {fmt(under_means[('negval', methods[2][0])])}, "
              f"Direct LLM {fmt(under_means[('negval', methods[3][0])])}; layer1 all four methods "
              f"{fmt(under_means[('layer1', methods[0][0])])}; per-seed values in Table S1). "
              "Under-warning counts every prediction ranked below the reference level (UNKNOWN < LOW < "
              "MEDIUM < HIGH), so abstentions enter it. No UNKNOWN for the full system on the graded layers means "
              "only that there were no abstentions: the full system's under-warning figures count both rule-level "
              "undergrades and "
              "arbiter downgrades. Of its 83 intval under-warnings (0.071 = 83/1,165), 46 were already below the "
              "reference level before arbitration (30 HIGH→MEDIUM, 16 MEDIUM→LOW) and 37 are arbiter downgrades; "
              "of its 18 in-scope under-warnings (0.116 = 18/155), 1 (`inscope_10994537`, ginkgo × warfarin, "
              "seed 456) was already below the reference before arbitration — the manuscript states that this "
              "case's HIGH cannot be verified from the material supplied, so it may be a reference-standard "
              "artefact. On the internal layer, keyword "
              "retrieval's 1.000 is entirely abstention (1,165/1,165 predictions), graph retrieval's 0.833 is "
              "91.7% abstention (890 of 971) and direct LLM's 0.397 is 7.1% abstention (33 of 462); on the 105 "
              "no-rule items the full system's no-signal default LOW is credited correct (525/525) where keyword "
              "retrieval abstains (525/525). The full per-seed matrix is Table S1. In-scope case-level majority "
              "results (the headline convention) are in §3.8. Part of the Chinese-language evidence is "
              "bibliographic-level (titles only), which caps the retrieval-based rows, while the rule layer holds "
              "catalogue severity directly: the comparison is asymmetric (see §3.8).",
              "",
              "Run vintage and rule form: the full-system rows (intval, negval, layer1 and inscope) come from the "
              "2026-10-22 four-layer rerun under the evaluated form `9ea0bd41` (16 rules / 38 citations). The three "
              "intval baseline rows (Graph-retrieval RAG, Keyword RAG, Direct LLM) and the same-named negval/layer1 "
              "baseline rows are the 2026-10-08/09 frozen baseline run, when the baseline form `7d4e9406` (15 rules / "
              "37 citations, before the turmeric rule) was in force; the LightRAG index was built against that "
              "snapshot and was not rebuilt. The baseline rows and the full-system rows are therefore not "
              "contemporaneous runs under one rule form. This is stated as run vintage, not per-row rule dependence: "
              "Direct LLM and Keyword RAG do not read `rules.yaml`, so `7d4e9406` marks their run vintage only; for "
              "the Graph-retrieval RAG rows `7d4e9406` also fixes the rule snapshot behind the retrieval index. The "
              "inscope baseline arms are 2026-10-22 runs under the evaluated form (S7)."]
    (T / "table6_performance.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("  table6: rebuilt")


# ─────────────────────────── Table 5 (component ablation) ─────────────────────────── #
def rebuild_table5() -> None:
    rows = list(csv.DictReader(io.open(T / "ablation_matrix.csv", encoding="utf-8")))
    lines = ["# Table 5. Component ablation (six configurations)",
             "",
             "| Configuration | Layer | Predictions | Accuracy | Sensitivity (HIGH) | Under-warning |",
             "|---|---|---|---|---|---|"]
    label = {"rule_only": "rule_only (deterministic)", "rule_kg": "rule+KG (no arbiter)",
             "rule_llm": "rule+LLM (no KG)",
             "kg_only": "KG-only (graph-RAG answering)", "llm_only": "LLM-only (direct answering)",
             "full": "full system"}
    def fmt3(v: str) -> str:
        try:
            return f"{float(v):.3f}"
        except (TypeError, ValueError):
            return v or ""
    for r in rows:
        n_pred = int(float(r["n"])) if r["n"] else 0
        lines.append(f"| {label.get(r['ablation_config'], r['ablation_config'])} | {r['dataset']} | "
                     f"{n_pred} | {fmt3(r['accuracy'])} | {fmt3(r['high_sensitivity'])} | {fmt3(r['under_warning_rate'])} |")
    lines += ["", "**Catalogue-consistency conformance test, not a comparative efficacy test.** All values in the table are "
              "record level (per prediction; n = 233 × 5 intval, 31 × 5 inscope). The reference is rule-derived for "
              "intval and for 24 of 31 in-scope items (catalogue-derived, not externally verified; the rule layer "
              "reproduces them 120/120 by construction); the other 7 carry literature-derived provisional references "
              "(Table 6 †, §2.5.1). Agreement therefore measures reproduction of the rule file and component "
              "behaviour, not clinical efficacy or safety; no between-configuration difference is read as a "
              "comparative claim. In the rule+KG arm every one of the 1,320 records "
              "carries n_kg_evidence = 2 graph-qualified evidence blocks (the quota maximum; the frozen replay "
              "predictions are deposited in the reviewer package and their SHA-256 is listed in its MANIFEST), so the arm "
              "is a KG-enabled replay, not a rule-only fallback; the graph blocks enter the confidence term "
              "and change it on all 795 signal-bearing rows (delta −0.003 to −0.035) while leaving the rule-derived "
              "level unchanged, which is why its level-based metrics equal rule_only by construction. Case-level "
              "five-seed majority values for the three matched-information arms: "
              "intval rule_only 216/233 (0.9270), rule+LLM 214/233 (0.9185), full 204/233 (0.8755); inscope "
              "rule_only 29/31 (0.9355), rule+LLM 29/31 (0.9355), full 30/31 (0.9677); literature-7 rule_only 5/7, "
              "rule+LLM 6/7, full 7/7. Exact McNemar on case-level majority: intval rule_only vs rule+LLM p = 0.50, "
              "rule+LLM vs full p = 0.0129; inscope rule_only vs rule+LLM p = 1.0, rule+LLM vs full p = 1.0; "
              "literature-7 p = 1.0 for both (b = 0, c = 1)."]
    (T / "table5_ablation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"  table5: {len(rows)} rows")


if __name__ == "__main__":
    raise SystemExit(
        "superseded 2026-12-13: the tables were merged (8 -> 5) and their notes shortened by hand; "
        "running this would overwrite outputs/tables/*.md. Edit those files directly.")
    rebuild_table2()
    rebuild_table7()
    rebuild_table6()
    rebuild_table5()
    print("[done] tables rebuilt from v2.4 frozen artifacts")
