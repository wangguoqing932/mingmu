# -*- coding: utf-8 -*-
"""Phase 2 证据构建（batch 1）：PubMed 机制文献池 → data/seed/evidence_chunks.jsonl。

检索设计：每条规则 × 核心机制命题 = 一个 PubMed 查询块，取 top-N 摘要，
按出版类型自动分级（A 指南 / B Meta-SR / C 原创研究含病例 / D 动物体外 / E 综述机制），
写 JSONL（幂等：按 PMID 去重追加）。

直连（无代理）+ NCBI api_key + 限速。Phase 2 后续批次：FDA DailyMed 说明书
food 章节（Level A）与 AAO PPP 指南（Level A），见 PLAN §3。
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "seed" / "evidence_chunks.jsonl"

# ── NCBI key ──
API_KEY = ""
for ln in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if ln.startswith("NCBI_API_KEY="):
        API_KEY = ln.split("=", 1)[1].strip()

opener = urllib.request.build_opener()
HDRS = {"User-Agent": "mingmu-phase2/1.0 (evidence build)"}
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

# ── 查询块：(块名, 查询式, 实体A ids, 实体B ids, 规则 risk_type, top_n) ──
BLOCKS = [
    ("caffeine_iop", "(caffeine OR coffee) AND (intraocular pressure) AND (glaucoma OR ocular hypertension)",
     ["kafei", "nongcha", "lvcha", "hongcha"], [], "pharmacodynamic_iop", 10),
    ("licorice_hypokalemia", "(licorice OR glycyrrhizin) AND (hypokalemia OR pseudoaldosteronism)",
     ["gancao"], ["acetazolamide", "methazolamide"], "pharmacodynamic_electrolyte", 10),
    ("cai_hypokalemia", "(acetazolamide OR carbonic anhydrase inhibitors) AND (hypokalemia OR metabolic acidosis)",
     ["gancao"], ["acetazolamide", "methazolamide", "dichlorphenamide"], "pharmacodynamic_electrolyte", 6),
    ("alcohol_iop", "(alcohol OR ethanol) AND (intraocular pressure) AND glaucoma",
     ["jiu", "hongjiu"], [], "pharmacodynamic_iop", 8),
    ("water_loading", "(water drinking test) AND (intraocular pressure)",
     ["shuifuhuo", "gaotangyinliao"], [], "physiological_iop", 6),
    ("cai_stones", "(acetazolamide OR carbonic anhydrase inhibitors) AND (nephrolithiasis OR kidney calculi)",
     ["bocai", "xiancai", "tiancaigen"], ["acetazolamide", "methazolamide"], "physiological_nephrolithiasis", 8),
    ("vitk_warfarin", "(vitamin K) AND (warfarin) AND (diet OR food) AND (INR OR anticoagulation)",
     ["bocai", "yuyigalan", "xilanhua", "nadou"], ["warfarin"], "pharmacodynamic_anticoagulant", 10),
    ("herb_anticoag_general", "(herbal medicine OR phytotherapy) AND (warfarin OR antiplatelet) AND (interaction) AND bleeding",
     ["danggui"], ["warfarin", "aspirin", "clopidogrel"], "pharmacodynamic_bleeding", 10),
    ("danggui_warfarin", "(Angelica sinensis OR danggui OR dong quai) AND (warfarin OR anticoagulant)",
     ["danggui"], ["warfarin"], "pharmacodynamic_bleeding", 6),
    ("garlic_bp", "(garlic OR allicin) AND (blood pressure) AND (hypotension OR systematic review OR meta-analysis)",
     ["dasuan"], ["timolol", "acetazolamide", "brimonidine"], "pharmacodynamic_hypotension", 6),
    ("tannin_absorption", "(tannin OR tea) AND (drug absorption OR bioavailability) AND (interaction)",
     ["nongcha", "lvcha", "hongcha"], ["acetazolamide"], "physicochemical_chelation", 8),
    ("grapefruit_cyp3a4", "(grapefruit juice) AND (drug interactions) AND (CYP3A4 OR bioavailability)",
     ["xigrapefruit"], [], "pharmacokinetic_cyp3a4", 8),
    ("steroid_iop", "(corticosteroids OR dexamethasone) AND (intraocular pressure) AND (steroid-induced OR responder)",
     [], ["dexamethasone-eye", "prednisolone-eye"], "steroid_iop_response", 6),
    ("mydriatics_angle_closure", "(mydriatics OR anticholinergics OR tropicamide OR atropine) AND (angle closure)",
     [], ["atropine-eye", "tropicamide", "cyclopentolate"], "angle_closure_risk", 6),
    ("topical_bb_systemic", "(timolol OR betaxolol) AND (ophthalmic) AND (systemic effects OR bradycardia OR hypotension)",
     ["dasuan", "qincai", "yangcong"], ["timolol", "betaxolol"], "pharmacodynamic_hypotension", 6),
]

# 出版类型 → 证据等级
LEVEL_BY_PUBTYPE = [
    (("meta-analysis", "systematic review"), "B"),
    (("guideline", "practice guideline"), "A"),
    (("randomized controlled trial", "clinical trial, phase iii"), "C"),
    (("case report", "case reports"), "C"),
    (("observational study", "clinical trial"), "C"),
    (("review", "journal review"), "E"),
]


def _get(url: str) -> bytes | None:
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HDRS)
            with opener.open(req, timeout=30) as r:
                return r.read()
        except Exception as e:
            if attempt == 2:
                print(f"  [WARN] fail: {url[:100]} :: {e}")
                return None
            time.sleep(2 * (attempt + 1))
    return None


def esearch_pmids(term: str, retmax: int) -> list[str]:
    params = {"db": "pubmed", "term": term, "retmode": "json", "retmax": str(retmax),
              "sort": "relevance", "mindate": "2010", "maxdate": "2026", "datetype": "pdat"}
    if API_KEY:
        params["api_key"] = API_KEY
    raw = _get(BASE + "esearch.fcgi?" + urllib.parse.urlencode(params))
    if not raw:
        return []
    return json.loads(raw.decode("utf-8"))["esearchresult"].get("idlist", [])


def efetch_articles(pmids: list[str]) -> list[dict]:
    if not pmids:
        return []
    params = {"db": "pubmed", "id": ",".join(pmids), "retmode": "xml"}
    if API_KEY:
        params["api_key"] = API_KEY
    raw = _get(BASE + "efetch.fcgi?" + urllib.parse.urlencode(params))
    if not raw:
        return []
    arts = []
    root = ET.fromstring(raw)
    for art in root.findall(".//PubmedArticle"):
        try:
            pmid = art.findtext(".//PMID", "")
            title = (art.findtext(".//ArticleTitle", "") or "").strip()
            journal = art.findtext(".//Journal/Title", "") or ""
            year = (art.findtext(".//JournalIssue/PubDate/Year", "")
                    or art.findtext(".//JournalIssue/PubDate/MedlineDate", "") or "")[:4]
            abstract_parts = art.findall(".//Abstract/AbstractText")
            abstract = " ".join((a.text or "") for a in abstract_parts).strip()
            if not abstract:
                abstract = (art.findtext(".//VernacularTitle", "") or "").strip()
            pubtypes = [pt.text.lower() for pt in art.findall(".//PublicationType")]
            doi = ""
            for aid in art.findall(".//ArticleIdList/ArticleId"):
                if aid.get("IdType") == "doi":
                    doi = aid.text or ""
            arts.append({"pmid": pmid, "title": title, "journal": journal,
                         "year": year, "abstract": abstract, "pubtypes": pubtypes, "doi": doi})
        except Exception:
            continue
    return arts


def classify_level(pubtypes: list[str]) -> tuple[str, str]:
    """(等级, 等级依据)。D 级留给动物/体外研究（按标题关键词兜底判断）。"""
    t = " ".join(pubtypes)
    for keys, level in LEVEL_BY_PUBTYPE:
        if any(k in t for k in keys):
            basis = "pubtype:" + next(k for k in keys if k in t)
            return level, basis
    joined = " ".join(pubtypes)
    if not joined or "journal article" in joined:
        return "C", "pubtype:journal article"
    return "E", "pubtype:other"


def main() -> None:
    existing = set()
    if OUT.exists():
        for line in OUT.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    existing.add(json.loads(line).get("pmid", ""))
                except Exception:
                    pass
    existing.discard("")

    total_new = 0
    fh = OUT.open("a", encoding="utf-8")
    try:
        for block, term, ents_a, ents_b, risk_type, topn in BLOCKS:
            pmids = [p for p in esearch_pmids(term, topn) if p not in existing]
            print(f"[{block}] hits={len(pmids)} (deduped)")
            time.sleep(0.35)
            arts = efetch_articles(pmids)
            time.sleep(0.35)
            for art in arts:
                if not art["pmid"] or not art["title"]:
                    continue
                level, basis = classify_level(art["pubtypes"])
                text = f"{art['abstract'][:1800]}" if art["abstract"] else art["title"]
                chunk = {
                    "evidence_id": f"pmid_{art['pmid']}",
                    "title": art["title"][:300],
                    "source": art["journal"][:120],
                    "source_type": "literature",
                    "evidence_level": level,
                    "evidence_relation": "primary" if level in ("B", "C") else "supporting",
                    "source_locator": f"PubMed; {art['year']}",
                    "citation_hint": f"PMID:{art['pmid']}",
                    "pmid": art["pmid"],
                    "doi": art["doi"],
                    "verification_status": "pending_gate",
                    "source_quality_rank": "",
                    "entities_a": ents_a,
                    "entities_b": ents_b,
                    "risk_types": [risk_type],
                    "text": text,
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{art['pmid']}/",
                    "weight": 1,
                    "_build": {"batch": "pubmed_1", "block": block, "level_basis": basis},
                }
                fh.write(json.dumps(chunk, ensure_ascii=False) + "\n")
                existing.add(art["pmid"])
                total_new += 1
    finally:
        fh.close()

    # 统计
    counts = {"A": 0, "B": 0, "C": 0, "D": 0, "E": 0}
    n = 0
    for line in OUT.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                counts[json.loads(line)["evidence_level"]] += 1
                n += 1
            except Exception:
                pass
    print(f"\n[done] new={total_new} total={n} levels={counts}")


if __name__ == "__main__":
    main()
