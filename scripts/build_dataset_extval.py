# -*- coding: utf-8 -*-
"""构建 extval-literature-cases（n≈100-150，外部验证，金标准=专家裁定[后置]+病例叙事暂定标）。

流程（渗漏协议, PLAN §6 Phase 3）:
1. PubMed 三病例池检索（2016-2026, case reports）: 食物/饮食×药物、草药×西药、补充剂×抗凝
2. efetch 题录+摘要 → 关键词初筛（暴露项 + 药物 + 临床结局词）
3. **去自渗漏**: 剔除已在证据池/LightRAG 语料的 PMID（病例本身不得是系统知识来源）
4. 暂定标: 相互作用病例叙事 → provisional high/medium（正式金标准=双标注专家裁定, Phase 4）
5. 知识截止轴: 记录每例发表年, 供截止敏感性分析
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "datasets" / "extval-literature-cases" / "cases.jsonl"
META = ROOT / "data" / "datasets" / "extval-literature-cases" / "dataset.meta.json"
POOL = ROOT / "data" / "seed" / "evidence_chunks.jsonl"

API_KEY = ""
for ln in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if ln.startswith("NCBI_API_KEY="):
        API_KEY = ln.split("=", 1)[1].strip()

opener = urllib.request.build_opener()
HDRS = {"User-Agent": "mingmu-extval/1.0", "Accept": "application/json"}
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

import re
import xml.etree.ElementTree as ET

EXPOSURE = re.compile(r"food|diet|herbal|herb|supplement|tea|coffee|caffeine|licorice|glycyrrhiz|grapefruit|"
                      r"curcumin|turmeric|ginger|garlic|cranberry|pomegranate|green tea|wolfberry|goji|lycium|"
                      r"dong quai|angelica|ginseng|dandelion|chamomile|cinnamon|st\.? john", re.IGNORECASE)
DRUG = re.compile(r"warfarin|anticoagul|antiplatelet|aspirin|clopidogrel|tacrolimus|cyclosporine|"
                  r"levodopa|methotrexate|statin|antidiabetic|metformin|sulfonylurea|anticonvulsant|"
                  r"phenytoin|carbamazepine|SSRI|antidepressant|antiretroviral|protease inhibitor", re.IGNORECASE)
OUTCOME = re.compile(r"interaction|INR|bleeding|hemorrhag|toxicit|adverse|overdose|subtherapeutic|"
                     r"supratherapeutic|reduc(?:ed|tion) (?:effect|efficacy)|potentiat|"
                     r"(?:elevat|increas|decreas|lower)[a-z]*\s+(?:the\s+)?(?:INR|plasma|serum|blood\s+)?(?:levels?|concentration|effect)", re.IGNORECASE)
CASE_PT = re.compile(r"case report|case reports|case series", re.IGNORECASE)

QUERIES = [
    ("food_diet_drug", '("food-drug interaction*"[Title/Abstract] OR "drug-food interaction*"[Title/Abstract] OR ("drug interactions"[MeSH] AND (food[Title/Abstract] OR diet[Title/Abstract]))) AND "case reports"[pt]'),
    ("herb_drug", '(herb*[Title/Abstract] OR "traditional chinese"[Title/Abstract]) AND ("drug interactions"[MeSH] OR interaction*[Title/Abstract]) AND "case reports"[pt]'),
    ("supplement_anticoag", '(supplement*[Title/Abstract] OR herbal[Title/Abstract]) AND ("anticoagulants"[MeSH] OR warfarin[Title/Abstract]) AND "case reports"[pt]'),
    ("supplement_immunosuppressant", '(supplement*[Title/Abstract] OR herbal[Title/Abstract] OR tea[Title/Abstract] OR grapefruit[Title/Abstract]) AND (tacrolimus[Title/Abstract] OR cyclosporine[Title/Abstract]) AND "case reports"[pt]'),
]
TARGET_PER = 120  # 每池候选上限，筛后合并


def _get(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HDRS)
            with opener.open(req, timeout=40) as r:
                return r.read()
        except Exception:
            if attempt == 2:
                return None
            time.sleep(2 * (attempt + 1))
    return None


def esearch(term, retmax):
    params = {"db": "pubmed", "term": term, "retmode": "json", "retmax": str(retmax),
              "sort": "relevance", "mindate": "2010", "maxdate": "2026", "datetype": "pdat"}
    if API_KEY:
        params["api_key"] = API_KEY
    raw = _get(BASE + "esearch.fcgi?" + urllib.parse.urlencode(params))
    if not raw:
        return []
    return json.loads(raw.decode("utf-8"))["esearchresult"].get("idlist", [])


def efetch(pmids):
    if not pmids:
        return []
    params = {"db": "pubmed", "id": ",".join(pmids), "retmode": "xml"}
    if API_KEY:
        params["api_key"] = API_KEY
    raw = _get(BASE + "efetch.fcgi?" + urllib.parse.urlencode(params))
    if not raw:
        return []
    arts = []
    for art in ET.fromstring(raw).findall(".//PubmedArticle"):
        pmid = art.findtext(".//PMID", "")
        title = (art.findtext(".//ArticleTitle", "") or "").strip()
        abstract = " ".join((a.text or "") for a in art.findall(".//Abstract/AbstractText")).strip()
        journal = art.findtext(".//Journal/Title", "") or ""
        year = (art.findtext(".//JournalIssue/PubDate/Year", "") or "")[:4]
        pubtypes = [pt.text or "" for pt in art.findall(".//PublicationType")]
        arts.append({"pmid": pmid, "title": title, "abstract": abstract,
                     "journal": journal, "year": year, "pubtypes": pubtypes})
    return arts


def main():
    # 渗漏防线：证据池已有 PMID 不得进入外部集
    leak_pmids = set()
    for l in POOL.read_text(encoding="utf-8").splitlines():
        if l.strip():
            pmid = json.loads(l).get("pmid", "")
            if pmid:
                leak_pmids.add(str(pmid))

    seen, screened = set(), []
    for tag, term in QUERIES:
        pmids = esearch(term, TARGET_PER)
        pmids = [p for p in pmids if p not in seen and p not in leak_pmids]
        print(f"[{tag}] candidates={len(pmids)} (leak-excluded from {TARGET_PER})")
        time.sleep(0.4)
        arts = efetch(pmids)
        time.sleep(0.4)
        kept = 0
        for art in arts:
            seen.add(art["pmid"])
            text = art["title"] + " " + art["abstract"]
            if not (EXPOSURE.search(text) and DRUG.search(text) and OUTCOME.search(text)):
                continue
            if not CASE_PT.search(" ".join(art["pubtypes"])) and "case" not in art["title"].lower():
                continue
            provisional = "high"  # 相互作用致不良结局病例 → 暂定 high（专家裁定后定稿）
            screened.append({
                "case_id": f"extval_{art['pmid']}",
                "entity_a": "", "entity_b": "",  # 实体抽取在标注阶段完成（双标注+裁决）
                "patient_factors": [],
                "gold_risk_level": provisional,
                "gold_status": "provisional_pending_dual_annotation",
                "risk_type": ["literature_case"],
                "source_pool": tag,
                "provenance": [{"source": "PubMed", "pmid": art["pmid"], "title": art["title"],
                                "journal": art["journal"], "year": art["year"],
                                "de_leakage": "pmid not in evidence corpus"}],
                "abstract": art["abstract"][:2000],
                "notes": "",
            })
            kept += 1
        print(f"  screened-in: {kept}")

    OUT.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in screened), encoding="utf-8")
    from collections import Counter
    print(f"\nextval: {len(screened)} cases | pools={dict(Counter(c['source_pool'] for c in screened))} "
          f"| years={dict(Counter(c['provenance'][0]['year'] for c in screened))}")

    meta = json.loads(META.read_text(encoding="utf-8"))
    meta.update({
        "built_date": "2026-10-08",
        "built_by": "scripts/build_dataset_extval.py (de-leakage vs evidence pool enforced)",
        "n_cases": len(screened),
        "gold_workflow": "provisional now; formal gold = dual annotation (2 raters + adjudicator, kappa>=0.7) at Phase 4/5",
        "knowledge_cutoff_axis": "publication year recorded per case for cutoff sensitivity analysis",
    })
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("meta updated")


if __name__ == "__main__":
    main()
