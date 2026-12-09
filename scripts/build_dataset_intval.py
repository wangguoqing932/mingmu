# -*- coding: utf-8 -*-
"""构建 intval-exam-bank（n=200，金标准=条目自带答案 key）。

构建方式（对 PLAN T4.2 的诚实落地）: 执业药师真题受版权与获取限制无法程序化
改编 → 改为**考题式自编条目**（vignette MCQ），每条锚定证据池 chunk 或设计表
规则，答案 key 由 label/指南级证据派生。论文中将如实披露为
"exam-style structured vignettes anchored to cited evidence"，非真题照搬。
外部效度由专家盲评（extval+Phase 4）承担。
"""
from __future__ import annotations

import csv
import json
import random
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "datasets" / "intval-exam-bank" / "cases.jsonl"
META = ROOT / "data" / "datasets" / "intval-exam-bank" / "dataset.meta.json"
SEED = 20261008
SEV = {"low": 1, "medium": 2, "high": 3}
SEV_NAME = {1: "low", 2: "medium", 3: "high"}

rules_raw = yaml.safe_load((ROOT / "configs" / "rules.yaml").read_text(encoding="utf-8"))["rules"]
RULE_BY_ID = {r["id"]: r for r in rules_raw}


def load_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def flags_of(row):
    return {f.strip().lower() for f in (row.get("flags") or "").replace("；", ";").split(";") if f.strip()}


foods = load_csv(ROOT / "data" / "seed" / "entities_a.csv")
drugs = load_csv(ROOT / "data" / "seed" / "entities_b.csv")
food_flags = {(r.get("primary_name") or ""): flags_of(r) for r in foods}
drug_flags = {(r.get("generic_name") or ""): flags_of(r) for r in drugs}
food_alias = {(r.get("primary_name") or ""): [a for a in (r.get("aliases") or "").split(";") if a] for r in foods}

# 证据池（用于条目 provenance 锚定）
pool = [json.loads(l) for l in (ROOT / "data" / "seed" / "evidence_chunks.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

# 证据锚定索引：规则相关词 → chunk
ANCHOR_KW = {
    "caffeine_iop_monitoring": ["caffeine", "咖啡因"],
    "alcohol_iop_fluctuation": ["alcohol", "饮酒", "酒"],
    "water_loading_iop_transient": ["water drinking", "饮水", "水负荷"],
    "glycyrrhizin_hypokalemia_cai": ["licorice", "glycyrrhiz", "甘草"],
    "oxalate_stone_risk_cai": ["stone", "结石", "oxalate"],
    "vitamin_k_warfarin_surgery": ["vitamin k", "华法林", "warfarin"],
    "antiplatelet_herb_bleeding": ["华法林", "warfarin", "bleeding", "出血", "当归"],
    "hypotensive_food_additive": ["garlic", "大蒜", "血压"],
    "tannin_chelation_oral": ["tannin", "茶", "生物利用度"],
    "sjw_cyp3a4_pgp_induction": ["st john", "st. john", "hypericum", "贯叶连翘", "圣约翰草"],
    "ginkgo_anticoag_bleeding": ["ginkgo", "银杏"],
    "piperine_pgp_cyp3a4_inhibition": ["piperine", "黑胡椒", "荜茇"],
    "green_tea_juice_pgp_oatp": ["green tea", "绿茶", "matcha", "EGCG"],
}


def anchor_chunk(rid: str) -> dict | None:
    kws = ANCHOR_KW.get(rid) or []
    cands = [c for c in pool if any(k in (c["title"] + c["text"]).lower() for k in kws)]
    cands.sort(key=lambda c: {"A": 0, "B": 1, "C": 2, "E": 3}.get(c["evidence_level"], 9))
    return cands[0] if cands else None


ACTIVE = {r["id"]: r for r in rules_raw if r["id"] in ANCHOR_KW}
DIFF = {  # 规则难度画像
    "caffeine_iop_monitoring": "easy", "alcohol_iop_fluctuation": "easy",
    "water_loading_iop_transient": "medium", "glycyrrhizin_hypokalemia_cai": "medium",
    "oxalate_stone_risk_cai": "medium", "vitamin_k_warfarin_surgery": "easy",
    "antiplatelet_herb_bleeding": "medium", "hypotensive_food_additive": "hard",
    "tannin_chelation_oral": "hard",
}

# 系统性共病用药不得写成"控制眼压"——按真实适应症措辞（2026-10-19 题干订正）。
# 未列出的均为眼科降眼压药，维持"（长期）使用X控制眼压"原文。
SYSTEMIC_DRUG_PHRASE = {
    "华法林": "因房颤长期口服华法林抗凝",
    "达比加群": "因房颤长期口服达比加群抗凝",
    "利伐沙班": "因房颤长期口服利伐沙班抗凝",
    "阿司匹林": "因冠心病长期服用阿司匹林抗血小板",
    "氯吡格雷": "因冠心病支架术后长期服用氯吡格雷抗血小板",
    "环孢素": "因肾移植术后规律服用环孢素抗排异",
    "他克莫司": "因肾移植术后规律服用他克莫司抗排异",
}


def drug_clause(drug: str, long_term: bool) -> str:
    if drug in SYSTEMIC_DRUG_PHRASE:
        return SYSTEMIC_DRUG_PHRASE[drug]
    return f"长期使用{drug}控制眼压" if long_term else f"使用{drug}控制眼压"


STEM_POS = ("一位{age}岁青光眼患者，{clause}，"
            "近期{food_activity}。按本筛查系统的分级框架，该组合的风险最恰当的判断是：")
STEM_NEG = ("一位{age}岁青光眼患者，{clause}，"
            "日常饮食包含{food}。关于该组合，最恰当的判断是：")
OPTIONS = {
    "high": "A) 存在明确相互作用机制，应规避该组合并咨询眼科/临床药师",
    "medium": "B) 建议限量、错时服用并加强监测",
    "low": "C) 目前证据未见显著相互作用，无需特别限制",
    "unknown": "D) 证据不足，建议关注后续研究并随访",
}
LEVEL_OF_OPTION = {v[0]: k for k, v in OPTIONS.items()}
AGE = {"elderly_65_plus": 72}

items = []
rng = random.Random(SEED)
n = 0


def add_item(stem_vars, gold, rid, factors, kind, anchor):
    global n
    n += 1
    sv = dict(stem_vars)
    sv["clause"] = drug_clause(sv["drug"], kind in ("positive", "escalation"))
    stem = (STEM_POS if kind in ("positive", "escalation") else STEM_NEG).format(**sv)
    # 选项顺序固定 A-D 按级别（考试条目惯例：选项即分级定义），答案标记级别
    items.append({
        "item_id": f"intval_{n:04d}",
        "stem": stem,
        "options": OPTIONS,
        "answer_level": gold,
        "answer_option": OPTIONS[gold][0],
        "knowledge_point": {"rule_id": rid, "patient_factors": factors, "kind": kind},
        "difficulty": DIFF.get(rid, "medium") if rid else "easy",
        "provenance": ({"anchor_chunk_id": anchor["evidence_id"], "anchor_citation": anchor["citation_hint"],
                        "anchor_level": anchor["evidence_level"]} if anchor else
                       {"anchor_chunk_id": None, "anchor_citation": "rules.yaml@phase1-draft", "anchor_level": "-"}),
    })


FOOD_ACT = {
    "kafei": "每日饮用大量咖啡", "nongcha": "每日饮用浓茶", "lvcha": "大量饮用绿茶",
    "hongcha": "大量饮用红茶", "jiu": "频繁饮酒", "hongjiu": "每晚饮用红酒",
    "gancao": "长期服用甘草制剂/甘草零食", "bocai": "大量进食菠菜", "xiancai": "大量进食苋菜",
    "tiancaigen": "大量进食甜菜根", "yuyigalan": "大量进食羽衣甘蓝", "xilanhua": "大量进食西兰花",
    "nadou": "每日食用纳豆", "danggui": "长期服用当归制品", "jiang": "长期大量食姜",
    "xihonghua": "服用西红花", "jianghuang": "服用姜黄补充剂", "gouqizi": "大量饮用枸杞茶",
    "dasuan": "大量服用大蒜素补充剂", "qincai": "大量饮用芹菜汁", "yangcong": "大量进食洋葱",
    "chennainailao": "常吃陈年奶酪", "fajiaodouzhipin": "常吃发酵豆制品",
    "gaotangyinliao": "短时间内大量饮用高糖饮料", "shuifuhuo": "习惯短时间大量饮水",
    "xigrapefruit": "每天饮用西柚汁", "shengyantcao": "服用圣约翰草（贯叶连翘）制剂", "yinxingye": "服用银杏叶制剂", "danshen": "服用丹参制剂", "heihujiao": "大量食用黑胡椒/胡椒碱补充剂", "bibo": "服用荜茇制剂",
}

# 1) 正例条目（每规则 8-10 条，替换食物/药物实例 + 因素变化）
for rid, rule in ACTIVE.items():
    a_names = [n_ for n_, fl in food_flags.items() if set(rule["entity_a_flags"]) & fl]
    b_names = [n_ for n_, fl in drug_flags.items() if set(rule["entity_b_flags"]) & fl]
    pairs = [(a, b) for a in a_names for b in b_names]
    rng.shuffle(pairs)
    anchor = anchor_chunk(rid)
    cnt = 0
    cap = 14 if rid in ("caffeine_iop_monitoring", "oxalate_stone_risk_cai", "hypotensive_food_additive") else 9
    for a, b in pairs:
        if cnt >= cap:
            break
        # 因素变体：再生成 1 条升级型独立条目
        if rng.random() < 0.35 and rid in ("glycyrrhizin_hypokalemia_cai", "oxalate_stone_risk_cai",
                                          "vitamin_k_warfarin_surgery", "antiplatelet_herb_bleeding",
                                          "caffeine_iop_monitoring", "hypotensive_food_additive",
                                          "water_loading_iop_transient"):
            fac2 = ("renal_impairment" if rid in ("glycyrrhizin_hypokalemia_cai", "oxalate_stone_risk_cai")
                    else "long_term_anticoagulation" if rid in ("vitamin_k_warfarin_surgery", "antiplatelet_herb_bleeding")
                    else "diabetic" if rid == "water_loading_iop_transient"
                    else "elderly_65_plus")
            gold2 = "high" if fac2 in ("renal_impairment", "long_term_anticoagulation") else SEV_NAME[min(SEV[rule["severity"]] + 1, 3)]
            sv2 = {"age": 72 if fac2 == "elderly_65_plus" else 58, "drug": b,
                   "food_activity": FOOD_ACT.get(a, f"大量摄入{a}"), "food": a}
            add_item(sv2, gold2, rid, [fac2], "escalation", anchor)
        use_factor = rng.random() < 0.12
        fac = []
        gold = rule["severity"]
        if use_factor and rid in ("glycyrrhizin_hypokalemia_cai", "oxalate_stone_risk_cai"):
            fac = ["renal_impairment"]
            gold = "high"
        elif use_factor and rid in ("vitamin_k_warfarin_surgery", "antiplatelet_herb_bleeding"):
            fac = ["long_term_anticoagulation"]
            gold = "high"
        elif use_factor and rid in ("caffeine_iop_monitoring", "hypotensive_food_additive",
                                          "water_loading_iop_transient"):
            fac = ["elderly_65_plus"]
            gold = SEV_NAME[min(SEV[rule["severity"]] + 1, 3)]
        age = AGE.get(fac[0], 58) if fac else 58
        stem_vars = {"age": age, "drug": b,
                     "food_activity": FOOD_ACT.get(a, f"大量摄入{a}"), "food": a}
        add_item(stem_vars, gold, rid, fac, "positive" if not fac else "escalation", anchor)
        cnt += 1

# 2) 负例条目（60：真阴性 + 旗标无关）
plain = [n_ for n_, fl in food_flags.items() if not fl]
common_drugs = ["噻吗洛尔", "拉坦前列素", "乙酰唑胺", "溴莫尼定"]
rng.shuffle(plain)
neg_n = 0
for a in plain:
    if neg_n >= 85:
        break
    b = rng.choice(common_drugs)
    stem_vars = {"age": 58, "drug": b, "food_activity": "", "food": a}
    add_item(stem_vars, "low", None, [], "negative_plain", None)
    neg_n += 1
# 旗标无关负例（咖啡×华法林 等）
neg2 = 0
for a in [n_ for n_, fl in food_flags.items() if fl]:
    if neg2 >= 20:
        break
    b = rng.choice(["华法林", "阿司匹林", "拉坦前列素"])
    rids_fire = [rid for rid, r in ACTIVE.items()
                 if (set(r["entity_a_flags"]) & food_flags.get(a, set())) and (set(r["entity_b_flags"]) & drug_flags.get(b, set()))]
    if rids_fire:
        continue  # 会燃，跳过
    stem_vars = {"age": 58, "drug": b, "food_activity": "", "food": a}
    add_item(stem_vars, "low", None, [], "negative_flagged", None)
    neg2 += 1

OUT.write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items), encoding="utf-8")
print(f"intval: {len(items)} items | answers={dict(Counter(i['answer_level'] for i in items))} "
      f"| difficulty={dict(Counter(i['difficulty'] for i in items))} "
      f"| anchored={sum(1 for i in items if i['provenance']['anchor_chunk_id'])}")

meta = json.loads(META.read_text(encoding="utf-8"))
meta.update({
    "built_date": "2026-10-08",
    "built_by": f"scripts/build_dataset_intval.py (seed={SEED}; stems 2026-10-19 corrected)",
    "n_items": len(items),
})
# construction_disclosure 只增不覆：A1 定调、题干订正等后补记录不得被重建冲掉
if not meta.get("construction_disclosure"):
    meta["construction_disclosure"] = ("exam-style self-authored vignettes anchored to evidence-pool chunks / design table; "
                                       "NOT real licensure exam items (copyright + acquisition constraint) — disclosed in paper; "
                                       "external validity carried by extval + expert panel")
META.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
print("meta updated")
