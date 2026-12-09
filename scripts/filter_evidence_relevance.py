# -*- coding: utf-8 -*-
"""Phase 2 证据相关性强制过滤（域锚双词组）。

对 evidence_chunks.jsonl 按 _build.block 应用“必备词组交集”过滤：
每块定义若干词组，chunk 的 title+text 必须对**每个词组至少命中一词**才保留。
这是对宽 OR 检索召回噪音的确定性防线（无 LLM、可复现）。

用法: python scripts/filter_evidence_relevance.py [--dry]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "seed" / "evidence_chunks.jsonl"

# 每块: 词组列表（AND 关系）；词组内任一词命中即可（OR）
ANCHORS: dict[str, list[list[str]]] = {
    "caffeine_iop": [["caffeine", "coffee", "caffeinated"], ["intraocular pressure", "ocular hypertension", "glaucoma"]],
    "licorice_hypokalemia": [["licorice", "glycyrrhizin", "glycyrrhizic"], ["hypokalemia", "pseudoaldosteronism", "potassium", "mineralocorticoid"]],
    "cai_hypokalemia": [["carbonic anhydrase", "acetazolamide", "methazolamide"], ["hypokalemia", "acidosis", "potassium", "electrolyte"]],
    "alcohol_iop": [["alcohol", "ethanol", "wine", "beer", "drinking"], ["intraocular pressure", "ocular hypertension", "glaucoma"]],
    "water_loading": [["water drinking", "water-drinking", "water loading", "water ingestion"], ["intraocular pressure", "glaucoma", "aqueous humor"]],
    "cai_stones": [["carbonic anhydrase", "acetazolamide", "methazolamide"], ["stone", "calculi", "lithiasis", "crystalluria"]],
    "vitk_warfarin": [["vitamin k", "phylloquinone", "menaquinone"], ["warfarin", "anticoagulan", "inr"]],
    "herb_anticoag_general": [["herbal", "herb ", "phytotherap", "botanical", "traditional chinese"], ["warfarin", "antiplatelet", "anticoagulan", "bleeding", "hemorrhag"]],
    "danggui_warfarin": [["angelica", "danggui", "dong quai"], ["warfarin", "anticoagulan", "bleeding", "inr", "hemorrhag"]],
    "garlic_bp": [["garlic", "allicin", "allium"], ["blood pressure", "hypotens", "antihypertens"]],
    "tannin_absorption": [["tannin", "tea ", "polyphenol", "catechin", "egcg"], ["absorption", "bioavailability", "interaction", "chelat"]],
    "grapefruit_cyp3a4": [["grapefruit"], ["cyp3a4", "interaction", "bioavailability", "pharmacokinet", "furano"] ,],
    "steroid_iop": [["corticosteroid", "dexamethasone", "prednisolone", "fluorometholone", "loteprednol", "steroid"], ["intraocular pressure", "ocular hypertension", "steroid-induced", "responder"]],
    "mydriatics_angle_closure": [["mydriat", "tropicamide", "atropine", "cyclopentolate", "anticholinergic", "phenylephrine", "cycloplegic"], ["angle closure", "angle-closure", "acute"]],
    "topical_bb_systemic": [["timolol", "betaxolol", "levobunolol", "carteolol", "metipranolol"], ["systemic", "bradycardia", "hypotension", "cardiovascular", "asthma", "beta-blocker"]],
}


def _passes(text_lower: str, block: str) -> tuple[bool, str]:
    groups = ANCHORS.get(block)
    if not groups:  # 未定义锚的块不过滤
        return True, "no-anchor"
    for gi, group in enumerate(groups):
        if not any(term in text_lower for term in group):
            return False, f"miss-group{gi + 1}"
    return True, "ok"


def main() -> None:
    dry = "--dry" in sys.argv
    rows, kept, dropped = [], [], []
    for line in OUT.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        block = (r.get("_build") or {}).get("block", "")
        ok, why = _passes((r.get("title", "") + " " + r.get("text", "")).lower(), block)
        (kept if ok else dropped).append((r, why))
        if ok:
            rows.append(r)

    if dry:
        print(f"[dry] keep={len(kept)} drop={len(dropped)}")
        for r, why in dropped[:10]:
            print(f"  [DROP {why}] ({r['_build']['block']}) {r['title'][:70]}")
        return

    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"[filter] kept={len(kept)} dropped={len(dropped)} -> {OUT}")
    for r, why in dropped:
        print(f"  [DROP {why}] ({r['_build']['block']}) {r['title'][:70]}")


if __name__ == "__main__":
    main()
