"""Recover (food, drug) pairs for intval items from deterministic stem phrase maps.

build_dataset_intval.py generated stems from registry entities via FOOD_ACT
phrases and literal drug names, so the pair is recoverable by phrase matching.
Recovered fields are written back into cases.jsonl (entity_a/entity_b/
gold_risk_level/recovery_note), which unblocks run_phase5_eval.py's intval
scoring path (it reads these exact fields).

Validates each recovery against the item's knowledge_point.rule_id flags.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

DATASET = ROOT / "data/datasets/intval-exam-bank/cases.jsonl"


def main() -> int:
    import build_dataset_intval as gen  # deterministic maps: FOOD_ACT etc.

    reg_a = {r["primary_name"]: r for r in __import__("csv").DictReader(
        (ROOT / "data/seed/entities_a.csv").read_text(encoding="utf-8").splitlines())}
    reg_b = {r["generic_name"]: r for r in __import__("csv").DictReader(
        (ROOT / "data/seed/entities_b.csv").read_text(encoding="utf-8").splitlines())}
    id2name_a = {r["food_id"]: r["primary_name"] for r in reg_a.values()}
    id2name_b = {r["entity_b_id"]: r["generic_name"] for r in reg_b.values()}

    # phrase -> entity_id (FOOD_ACT phrase or fallback 大量摄入{id}/id itself)
    phrase_food = {}
    for eid, phrase in gen.FOOD_ACT.items():
        phrase_food[phrase] = eid
        phrase_food[id2name_a.get(eid, eid)] = eid
        phrase_food[eid] = eid
    # registry-wide coverage (entities not in FOOD_ACT appear via Chinese-name fallback)
    for name, r in reg_a.items():
        phrase_food.setdefault(name, name)
        phrase_food.setdefault(r["food_id"], r["food_id"])
    phrase_drug = {}
    for name in reg_b:
        phrase_drug[name] = name
    for did, name in id2name_b.items():
        phrase_drug.setdefault(did, did)

    items = [json.loads(l) for l in DATASET.read_text(encoding="utf-8").splitlines() if l.strip()]
    fixed, ambiguous = 0, []
    for it in items:
        stem = it["stem"]
        # drug: 「使用<name>控制眼压」 / 共病用药措辞（口服..抗凝/抗血小板/抗排异，
        # 2026-10-19 题干订正后） or first registry drug name in stem
        b = None
        m = re.search(r"使用(.+?)控制眼压", stem)
        if m and m.group(1) in phrase_drug:
            b = m.group(1)
        if b is None:
            m = re.search(r"(?:口服|服用)(.+?)(?:抗凝|抗血小板|抗排异)", stem)
            if m and m.group(1) in phrase_drug:
                b = m.group(1)
        if b is None:
            for name in sorted(phrase_drug, key=len, reverse=True):
                if name in stem:
                    b = name
                    break
        # food: longest FOOD_ACT phrase present; else 「包含<name>」; else bare id/name
        a = None
        for phrase in sorted(phrase_food, key=len, reverse=True):
            if phrase in stem:
                a = phrase_food[phrase]
                break
        if a is None:
            m2 = re.search(r"日常饮食包含(.+?)。", stem)
            if m2:
                a = m2.group(1)
        if a is None:
            m3 = re.search(r"(?:近期|长期)?大量摄入(.+?)。", stem)
            if m3:
                raw = m3.group(1)
                a = raw if raw in gen.food_flags else next(
                    (k for k in gen.food_flags if id2name_a.get(k) == raw or k == raw), raw)
        # validate against rule flags
        rid = (it.get("knowledge_point") or {}).get("rule_id")
        ok = True
        if rid and rid in gen.ACTIVE and a and b:
            fa = {fl for fl in __import__("itertools").chain.from_iterable(
                [fls] for eid2, fls in [(k, v) for k, v in gen.food_flags.items()] if eid2 == a or id2name_a.get(a) == k or k == a) for fl in fls} if False else None
            # simpler: flags via food_flags keyed by id or name
            fa_key = a if a in gen.food_flags else next((k for k in gen.food_flags if id2name_a.get(a) == k or k == a), None)
            fb_key = b if b in gen.drug_flags else next((k for k in gen.drug_flags if id2name_b.get(b) == k or k == b), None)
            ra = gen.ACTIVE[rid]
            ok = bool(fa_key and fb_key
                      and (set(ra["entity_a_flags"]) & gen.food_flags.get(fa_key, set()))
                      and (set(ra["entity_b_flags"]) & gen.drug_flags.get(fb_key, set())))
        if a and b:
            it["entity_a"], it["entity_b"] = a, b
            it["gold_risk_level"] = it["answer_level"]
            it["recovery_note"] = f"stem-phrase-match; rule_flag_check={'PASS' if ok else 'MISMATCH'}"
            if not ok:
                ambiguous.append((it["item_id"], rid, a, b))
            fixed += 1
        else:
            ambiguous.append((it["item_id"], rid, a, b))

    DATASET.write_text("\n".join(json.dumps(it, ensure_ascii=False) for it in items) + "\n", encoding="utf-8")
    print(f"recovered {fixed}/{len(items)} pairs; flag-check mismatches/misses: {len(ambiguous)}")
    for row in ambiguous[:10]:
        print("  ", row)
    return 0 if not ambiguous else 2


if __name__ == "__main__":
    raise SystemExit(main())
