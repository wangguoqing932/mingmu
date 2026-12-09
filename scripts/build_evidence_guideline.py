# -*- coding: utf-8 -*-
"""Phase 2 batch3：AAO PPP 指南 PDF → Level A 证据块。

输入: data/processed/guidelines/POAG_PPP_2026.pdf（build_guidelines_download.py 可复现下载）
方法: pymupdf 按页提块 → 关键词块筛选（饮食/咖啡因/补充剂/运动等与规则相关面）
输出: Level A chunk（source_type=guideline, citation AAO PPP + 页码）
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data" / "processed" / "guidelines" / "POAG_PPP_2026.pdf"
OUT = ROOT / "data" / "seed" / "evidence_chunks.jsonl"

CITATION = "AAO PPP Primary Open-Angle Glaucoma 2026 <https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp>"

# 关键词面：(block 键, 正则, 实体A关联, 规则risk_type)
TOPICS = [
    ("caffeine", r"caffeine|coffee", ["kafei", "nongcha", "lvcha", "hongcha"], "pharmacodynamic_iop"),
    ("diet_nutrition", r"\bdiet|nutrition|omega-?3|fish", [], "physiological_iop"),
    ("supplements", r"supplement|vitamin|herbal", ["xihonghua", "jianghuang", "jiang", "gouqizi"], "pharmacodynamic_bleeding"),
    ("exercise", r"exercise|yoga|physical activity", ["shuifuhuo"], "physiological_iop"),
    ("alcohol", r"alcohol|wine", ["jiu", "hongjiu"], "pharmacodynamic_iop"),
    ("body_position", r"intraocular pressure|body position|sleep", ["shuifuhuo"], "physiological_iop"),
]


def main() -> None:
    doc = fitz.open(PDF)
    # 幂等：剔除旧 guideline 行
    rows = [r for r in (json.loads(l) for l in OUT.read_text(encoding="utf-8").splitlines() if l.strip())
            if not r["evidence_id"].startswith("guideline_")]

    added = 0
    seen_texts = set()
    for topic, pattern, ents_a, risk_type in TOPICS:
        rx = re.compile(pattern, re.IGNORECASE)
        n_topic = 0
        for pno in range(len(doc)):
            blocks = doc[pno].get_text("blocks")  # (x0,y0,x1,y1,text,...)
            for b in blocks:
                text = re.sub(r"\s+", " ", b[4]).strip()
                if not (100 <= len(text) <= 1800) or text in seen_texts:
                    continue
                if not rx.search(text):
                    continue
                # 排除目录/引用列表形态（大量 DOI/编号开头）
                if text.count("doi") + text.count("PMID") > 3:
                    continue
                # 语境闸：主题词必须伴随临床论述语境词，滤掉鉴别诊断列表撞词
                if not re.search(r"iop|intraocular|glaucoma|treatment|therapy|evidence|risk factor|care process|recommend", text, re.IGNORECASE):
                    continue
                seen_texts.add(text)
                rows.append({
                    "evidence_id": f"guideline_poag2026_{topic}_{pno + 1}_{n_topic + 1}",
                    "title": f"AAO POAG PPP 2026 — {topic} 相关论述 (p.{pno + 1})",
                    "source": "AAO Preferred Practice Pattern (2026)",
                    "source_type": "guideline",
                    "evidence_level": "A",
                    "evidence_relation": "primary",
                    "source_locator": f"p.{pno + 1}; block-match {pattern[:20]}",
                    "citation_hint": CITATION,
                    "pmid": "", "doi": "",
                    "verification_status": "verified_downloaded",
                    "source_quality_rank": "",
                    "entities_a": ents_a,
                    "entities_b": [],
                    "risk_types": [risk_type],
                    "text": text,
                    "url": "https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp",
                    "weight": 1,
                    "_build": {"batch": "guideline_3", "block": f"guideline_{topic}"},
                })
                added += 1
                n_topic += 1
                if n_topic >= 10:  # 每主题封顶 10 块
                    break
            if n_topic >= 10:
                break

    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    levels = {}
    for r in rows:
        levels[r["evidence_level"]] = levels.get(r["evidence_level"], 0) + 1
    print(f"[done] guideline new={added} pool={len(rows)} levels={levels}")


if __name__ == "__main__":
    main()
