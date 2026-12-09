# -*- coding: utf-8 -*-
"""构建 dev-guideline-label 数据集（金标准=设计意图 label_guideline）。

设计原则（PLAN §6 Phase 1 + 作者钉死的配比控制）:
- 正负例配比 ≈ 58:42（写入 meta）；
- 金标准来自设计表（configs/rules.yaml 的 severity/升级字段 = PLAN §4.1 的落定形态），
  引擎必须复现设计而非反之；共燃规则对按全部命中规则取 max；
- 每例带 expected_rule_ids 与 provenance；休眠规则（R3/R11/R12）只做负例覆盖；
- 可复现：seed 固定。
"""
from __future__ import annotations

import csv
import json
import random
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "datasets" / "dev-guideline-label" / "cases.jsonl"
META = ROOT / "data" / "datasets" / "dev-guideline-label" / "dataset.meta.json"
SEED = 20261007
SEV = {"low": 1, "medium": 2, "high": 3}
SEV_NAME = {1: "low", 2: "medium", 3: "high"}
ACTIVE_RULES = {
    "caffeine_iop_monitoring": "pharmacodynamic_iop",
    "alcohol_iop_fluctuation": "pharmacodynamic_iop",
    "water_loading_iop_transient": "physiological_iop",
    "glycyrrhizin_hypokalemia_cai": "pharmacodynamic_electrolyte",
    "oxalate_stone_risk_cai": "physiological_nephrolithiasis",
    "vitamin_k_warfarin_surgery": "pharmacodynamic_anticoagulant",
    "antiplatelet_herb_bleeding": "pharmacodynamic_bleeding",
    "hypotensive_food_additive": "pharmacodynamic_hypotension",
    "tannin_chelation_oral": "physicochemical_chelation",
    "sjw_cyp3a4_pgp_induction": "pharmacokinetic_cyp3a4_induction",
    "ginkgo_anticoag_bleeding": "pharmacodynamic_bleeding",
    "piperine_pgp_cyp3a4_inhibition": "pharmacokinetic_transporter",
    "green_tea_juice_pgp_oatp": "pharmacokinetic_transporter",
}

rules_raw = yaml.safe_load((ROOT / "configs" / "rules.yaml").read_text(encoding="utf-8"))["rules"]


def load_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def flags_of(row: dict) -> set[str]:
    return {f.strip().lower() for f in (row.get("flags") or "").replace("；", ";").split(";") if f.strip()}


foods = load_csv(ROOT / "data" / "seed" / "entities_a.csv")
drugs = load_csv(ROOT / "data" / "seed" / "entities_b.csv")
food_flags = {(r.get("primary_name") or ""): flags_of(r) for r in foods}
drug_flags = {(r.get("generic_name") or ""): flags_of(r) for r in drugs}


def design_fire(a: str, b: str, factors: list[str]) -> tuple[list[str], str, list[str]]:
    """按设计表计算全部命中规则 + 最终金标准级别（max，含因素升级/floor）。"""
    fired = []
    pf = set(factors or [])
    for rule in rules_raw:
        rid = rule["id"]
        if rid not in ACTIVE_RULES:
            continue
        if not (set(rule["entity_a_flags"]) & food_flags.get(a, set())):
            continue
        if not (set(rule["entity_b_flags"]) & drug_flags.get(b, set())):
            continue
        lvl = rule["severity"]
        if pf & set(rule.get("patient_factors") or []):
            lvl = SEV_NAME[min(SEV[lvl] + 1, 3)]
        for fk, flv in (rule.get("escalation_map") or {}).items():
            if fk in pf and SEV[flv] > SEV[lvl]:
                lvl = flv
        fired.append((rid, lvl, ACTIVE_RULES[rid]))
    if not fired:
        return [], "low", []
    top = max(SEV[l] for _, l, _ in fired)
    return [rid for rid, _, _ in fired], SEV_NAME[top], [rt for _, _, rt in fired]


cases: list[dict] = []
rng = random.Random(SEED)
cid = 0


def add(a, b, factors, gold, rids, rtypes, prov, kind):
    global cid
    cid += 1
    cases.append({
        "case_id": f"dev_{cid:04d}",
        "entity_a": a, "entity_b": b, "patient_factors": factors,
        "gold_risk_level": gold, "risk_type": rtypes,
        "expected_rule_ids": rids, "case_kind": kind,
        "provenance": prov, "notes": "",
    })


PROV = [{"source": "rules.yaml@phase1-draft", "note": "design table PLAN §4.1; citations attach at phase3"}]
ESC_FACTORS = {
    "caffeine_iop_monitoring": [["elderly_65_plus"]],
    "hypotensive_food_additive": [["elderly_65_plus"]],
    "glycyrrhizin_hypokalemia_cai": [["renal_impairment"], ["renal_impairment", "elderly_65_plus"], ["diabetic"]],
    "oxalate_stone_risk_cai": [["renal_impairment"]],
    "vitamin_k_warfarin_surgery": [["long_term_anticoagulation"]],
    "antiplatelet_herb_bleeding": [["long_term_anticoagulation"], ["long_term_anticoagulation", "elderly_65_plus"]],
    "water_loading_iop_transient": [["diabetic"]],
    "ginkgo_anticoag_bleeding": [["long_term_anticoagulation"]],
}

per_rule = {}
for rule in rules_raw:
    rid = rule["id"]
    if rid not in ACTIVE_RULES:
        continue
    a_names = [n for n, fl in food_flags.items() if set(rule["entity_a_flags"]) & fl]
    b_names = [n for n, fl in drug_flags.items() if set(rule["entity_b_flags"]) & fl]
    pairs = [(a, b) for a in a_names for b in b_names]
    rng.shuffle(pairs)
    taken = pairs[:22]
    per_rule[rid] = len(taken)
    esc_added = 0
    for a, b in taken:
        rids, gold, rtypes = design_fire(a, b, [])
        add(a, b, [], gold, rids, rtypes, PROV, "positive")
        if esc_added < 3 and rid in ESC_FACTORS:
            fac = ESC_FACTORS[rid][esc_added % len(ESC_FACTORS[rid])]
            rids2, gold2, rt2 = design_fire(a, b, fac)
            add(a, b, fac, gold2, rids2, rt2,
                [{"source": "rules.yaml@phase1-draft", "note": f"escalation variant {fac}"}],
                "escalation")
            esc_added += 1

# 负例-旗标无关对（有旗标但设计表无交会）
neg_flagged = []
flagged = [n for n, fl in food_flags.items() if fl]
for a in flagged:
    for b in drug_flags:
        rids, _, _ = design_fire(a, b, [])
        if not rids:
            neg_flagged.append((a, b))
rng.shuffle(neg_flagged)
for a, b in neg_flagged[:40]:
    add(a, b, [], "low", [], [], [{"source": "registry-flags", "note": "flagged but no rule intersection"}], "negative_flagged")

# 负例-无旗标对（真阴性主体）
plain = [n for n, fl in food_flags.items() if not fl]
common_drugs = ["噻吗洛尔", "拉坦前列素", "溴莫尼定", "多佐胺", "乙酰唑胺", "毛果芸香碱", "奈他舒地尔", "甘露醇"]
pairs_plain = [(a, b) for a in plain for b in common_drugs]
rng.shuffle(pairs_plain)
for a, b in pairs_plain[:90]:
    add(a, b, [], "low", [], [], [{"source": "registry-flags", "note": "no mechanism flags (honest-inert)"}], "negative_plain")

OUT.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases), encoding="utf-8")
pos = sum(1 for c in cases if c["case_kind"] in ("positive", "escalation"))
neg = len(cases) - pos
print(f"dev dataset: {len(cases)} | pos={pos} neg={neg} ratio={pos/len(cases):.0%}:{neg/len(cases):.0%}")
print(f"kinds={dict(Counter(c['case_kind'] for c in cases))}")
print(f"levels={dict(Counter(c['gold_risk_level'] for c in cases))}")

meta = json.loads(META.read_text(encoding="utf-8"))
meta.update({
    "built_date": "2026-10-07",
    "built_by": f"scripts/build_dataset_dev.py (seed={SEED}, reproducible)",
    "n_cases": len(cases),
    "pos_neg_ratio": f"{pos}:{neg}",
    "design_note": ("gold=design-table max over co-firing rules (incl. escalation); engine must reproduce. "
                    "n adjusted from template 400 to preserve pinned ~58:42 ratio under honest flag inventory "
                    "(no synthetic flags); dormant rules R3/R11/R12 negative-covered only"),
})
META.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
print("meta updated")
