# -*- coding: utf-8 -*-
"""Phase 4 语料组配：evidence_chunks.jsonl → LightRAG 插入语料（一次性构建的质量保证）。

组配策略（薄文本是实体抽取的天敌）:
1. DailyMed 短段落按药物合并为浓缩标签块（≤1500 字符/块），51 块 → ~10 厚块；
2. PMID 薄块（<150 字符）回填 PubMed 摘要；
3. 中文题录块（CNKI/VIP）组合元数据前缀（来源/级别/规则域）后原样插入——
   标题含食物/药物实体名，抽取可用；题录级厚度如实披露；
4. 每个插入单元 = 元数据头 + 正文，保留 evidence_id 供溯源。

输出: data/processed/lightrag_corpus.jsonl（insert_id, text, meta）+ 组配报告。
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POOL = ROOT / "data" / "seed" / "evidence_chunks.jsonl"
OUT = ROOT / "data" / "processed" / "lightrag_corpus.jsonl"

API_KEY = ""
for ln in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if ln.startswith("NCBI_API_KEY="):
        API_KEY = ln.split("=", 1)[1].strip()

HDRS = {"User-Agent": "mingmu-p4/1.0"}


def fetch_abstracts(pmids: list[str]) -> dict[str, str]:
    out = {}
    if not pmids:
        return out
    params = {"db": "pubmed", "id": ",".join(pmids), "retmode": "xml"}
    if API_KEY:
        params["api_key"] = API_KEY
    try:
        req = urllib.request.Request(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?" + urllib.parse.urlencode(params),
            headers=HDRS)
        with urllib.request.urlopen(req, timeout=60) as r:
            root = ET.fromstring(r.read())
        for art in root.findall(".//PubmedArticle"):
            pmid = art.findtext(".//PMID", "")
            abstract = " ".join((a.text or "") for a in art.findall(".//Abstract/AbstractText")).strip()
            if pmid and abstract:
                out[pmid] = abstract[:1800]
    except Exception as e:
        print(f"[warn] abstract backfill failed: {e}")
    return out


def meta_head(r: dict) -> str:
    ent_a = "、".join(r.get("entities_a") or []) or "-"
    ent_b = "、".join(r.get("entities_b") or []) or "-"
    rt = "、".join(r.get("risk_types") or []) or "-"
    return (f"[来源:{r.get('source', '')} | 级别:{r.get('evidence_level', '?')} | "
            f"食物侧:{ent_a} | 药物侧:{ent_b} | 机制:{rt} | 引文:{r.get('citation_hint', '-')}]")


def main() -> None:
    rows = [json.loads(l) for l in POOL.read_text(encoding="utf-8").splitlines() if l.strip()]

    # 1) PMID 薄块回填摘要
    thin_pmids = [r["pmid"] for r in rows
                  if len(r["text"]) < 150 and r.get("pmid") and str(r["pmid"]).isdigit()]
    absmap = fetch_abstracts(sorted(set(thin_pmids)))
    backfilled = 0
    for r in rows:
        if len(r["text"]) < 150 and r.get("pmid") and str(r["pmid"]) in absmap:
            r["text"] = absmap[str(r["pmid"])]
            backfilled += 1
    print(f"[backfill] {backfilled}/{len(thin_pmids)} thin PMID chunks enriched")

    # 2) DailyMed 短段落按 (实体B, setid前缀) 合并
    label_rows = [r for r in rows if r["evidence_id"].startswith("dailymed_")]
    merged_by_key: dict[tuple, list[dict]] = {}
    other_label = []
    for r in label_rows:
        if len(r["text"]) < 400:  # 短段参与合并
            key = (tuple(r.get("entities_b") or []), r["evidence_id"][:22])
            merged_by_key.setdefault(key, []).append(r)
        else:
            other_label.append(r)
    merged_keys = set()
    merged_texts = {}
    for key, group in merged_by_key.items():
        if len(group) < 2:
            other_label.extend(group)
            continue
        group.sort(key=lambda r: r["evidence_id"])
        merged_keys.update(r["evidence_id"] for r in group)
        ent_b = group[0].get("entities_b") or []
        text = " ".join(re.sub(r"^.*?说明书节选[^)]*\)\s*", "", g["text"]) or g["text"] for g in group)
        text = re.sub(r"\s+", " ", text).strip()[:1500]
        merged_texts[key] = {
            "evidence_id": f"dailymed_merged_{'_'.join(ent_b) or 'x'}",
            "title": f"{'/'.join(ent_b)} FDA 说明书整合节选（food/dietary/warnings）",
            "source": group[0].get("source", "DailyMed (FDA SPL)"),
            "source_type": "regulatory_label",
            "evidence_level": "A",
            "evidence_relation": "primary",
            "source_locator": f"merged {len(group)} excerpts; setids {sorted({g['citation_hint'] for g in group})}",
            "citation_hint": group[0].get("citation_hint", ""),
            "pmid": "", "doi": "",
            "verification_status": "verified_downloaded",
            "source_quality_rank": "",
            "entities_a": [], "entities_b": ent_b,
            "risk_types": sorted({rt for g in group for rt in (g.get("risk_types") or [])}),
            "text": text,
            "url": group[0].get("url", ""),
            "weight": 2,
            "_build": {"batch": "dailymed_merged", "block": f"label_merged_{ent_b[0] if ent_b else 'x'}"},
        }
    kept_labels = [r for r in label_rows if r["evidence_id"] not in merged_keys]
    non_label = [r for r in rows if not r["evidence_id"].startswith("dailymed_")]
    final_rows = non_label + kept_labels + list(merged_texts.values())
    print(f"[dailymed-merge] {len(label_rows)} label chunks -> {len(kept_labels)} kept + {len(merged_texts)} merged")

    # 3) 组配插入单元
    units = []
    for r in final_rows:
        text = (r.get("text") or "").strip()
        if not text:
            continue
        insert_text = f"{meta_head(r)}\n{r['title']}\n{text}"
        units.append({
            "insert_id": r["evidence_id"],
            "text": insert_text,
            "meta": {"evidence_id": r["evidence_id"], "level": r.get("evidence_level", ""),
                     "source_type": r.get("source_type", ""), "entities_a": r.get("entities_a", []),
                     "entities_b": r.get("entities_b", []), "risk_types": r.get("risk_types", [])},
        })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(u, ensure_ascii=False) + "\n" for u in units), encoding="utf-8")

    lens = sorted(len(u["text"]) for u in units)
    thin = sum(1 for L in lens if L < 150)
    print(f"\n[corpus] {len(units)} units -> {OUT}")
    print(f"  text len: min={lens[0]} median={lens[len(lens)//2]} max={lens[-1]} | still-thin(<150)={thin}")
    print(f"  by batch: {dict(Counter(u['meta']['source_type'] for u in units))}")


if __name__ == "__main__":
    main()
