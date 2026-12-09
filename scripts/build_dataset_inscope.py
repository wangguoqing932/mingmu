# -*- coding: utf-8 -*-
"""构建域内外部阳性层（D 路线 ①）：声明域内病例 → cases_inscope.jsonl。

采样框 = 系统声明域：注册表食物（药食同源+风险扩展）× 注册/抗栓药物 × 眼科语境。
- 检索式按食物×药物族绑定（食物侧由检索式保证，药物侧 LLM 抽取+注册表归一）；
- 去渗漏：PMID 与证据池 + 范围外集（cases.jsonl）零交集；
- 暂定标：抗栓出血族 → high；咖啡因×眼压族 → medium（专家裁定终稿）；
- 观察性研究仅咖啡因族纳入（提供暴露-结局对）。
"""
from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(".")
sys_path = ROOT / "src"
import sys
sys.path.insert(0, str(sys_path))
from mingmu_agent.llm_client import DualLLMClient  # noqa: E402
from mingmu_agent.normalize import resolve_entity_a, resolve_entity_b  # noqa: E402

POOL = ROOT / "data/seed/evidence_chunks.jsonl"
SCOPE3 = ROOT / "data/datasets/extval-literature-cases/cases.jsonl"
OUT = ROOT / "data/datasets/extval-literature-cases/cases_inscope.jsonl"

API_KEY = ""
for ln in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if ln.startswith("NCBI_API_KEY="):
        API_KEY = ln.split("=", 1)[1].strip()
HDRS = {"User-Agent": "mingmu-inscope/1.0"}
B = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

# 食物族 → 注册表 id + 暂定标级别
STRATA = [
    ("caffeine_iop", "(caffeine[tiab] OR coffee[tiab]) AND (intraocular pressure[tiab] OR glaucoma[tiab] OR ocular hypertension[tiab]) AND ('case reports'[pt] OR observational study[pt] OR cross-sectional studies[pt])", "kafei", "medium"),
    ("ginkgo_anticoag", '(ginkgo[tiab]) AND (warfarin[tiab] OR antiplatelet[tiab] OR anticoagulant*[tiab] OR bleeding[tiab]) AND "case reports"[pt]', "yinxingye", "high"),
    ("danshen_anticoag", '(danshen[tiab] OR "Salvia miltiorrhiza"[tiab]) AND (warfarin[tiab] OR anticoagulant*[tiab]) AND "case reports"[pt]', "danshen", "high"),
    ("licorice_anticoag", '(licorice[tiab] OR glycyrrhiz*[tiab]) AND (warfarin[tiab] OR anticoagulant*[tiab] OR INR[tiab]) AND "case reports"[pt]', "gancao", "high"),
    ("ginger_anticoag", '(ginger[tiab]) AND (warfarin[tiab] OR anticoagulant*[tiab] OR antiplatelet[tiab]) AND "case reports"[pt]', "jiang", "high"),
    ("garlic_anticoag", '(garlic[tiab] OR allicin[tiab]) AND (warfarin[tiab] OR anticoagulant*[tiab] OR antiplatelet[tiab]) AND "case reports"[pt]', "dasuan", "high"),
    ("goji_anticoag", '(goji[tiab] OR lycium[tiab]) AND (warfarin[tiab] OR anticoagulant*[tiab]) AND "case reports"[pt]', "gouqizi", "high"),
    ("turmeric_anticoag", '(turmeric[tiab] OR curcumin[tiab]) AND (warfarin[tiab] OR anticoagulant*[tiab] OR antiplatelet[tiab]) AND "case reports"[pt]', "jianghuang", "high"),
    ("saffron_anticoag", '(saffron[tiab] OR crocus[tiab]) AND (warfarin[tiab] OR anticoagulant*[tiab]) AND "case reports"[pt]', "xihonghua", "high"),
    ("grapefruit_iop", '(grapefruit[tiab]) AND (glaucoma[tiab] OR intraocular pressure[tiab] OR timolol[tiab]) AND "case reports"[pt]', "xigrapefruit", "medium"),
]

JSON_RE = re.compile(r"\{.*\}", re.DOTALL)
DRUG_SYS = ("从病例摘要中抽取所涉关键药物（通用名，单数）。只输出 JSON：{\"drug\":\"...\"}；"
            "无药物则 {\"drug\":\"\"}。不要其他文字。")


def esearch(term, retmax=30):
    params = {"db": "pubmed", "term": term, "retmode": "json", "retmax": str(retmax),
              "sort": "relevance", "mindate": "2000", "maxdate": "2026", "datetype": "pdat"}
    if API_KEY:
        params["api_key"] = API_KEY
    req = urllib.request.Request(B + "esearch.fcgi?" + urllib.parse.urlencode(params), headers=HDRS)
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())["esearchresult"]["idlist"]
        except Exception:
            if a == 2:
                return []
            time.sleep(2 * (a + 1))


def efetch(pmids):
    if not pmids:
        return []
    params = {"db": "pubmed", "id": ",".join(pmids), "retmode": "xml"}
    if API_KEY:
        params["api_key"] = API_KEY
    req = urllib.request.Request(B + "efetch.fcgi?" + urllib.parse.urlencode(params), headers=HDRS)
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                root = ET.fromstring(r.read())
            arts = []
            for art in root.findall(".//PubmedArticle"):
                pmid = art.findtext(".//PMID", "")
                title = (art.findtext(".//ArticleTitle", "") or "").strip()
                abstract = " ".join((a.text or "") for a in art.findall(".//Abstract/AbstractText")).strip()
                journal = art.findtext(".//Journal/Title", "") or ""
                year = (art.findtext(".//JournalIssue/PubDate/Year", "") or "")[:4]
                pt = " ".join((p.text or "") for p in art.findall(".//PublicationType"))
                arts.append({"pmid": pmid, "title": title, "abstract": abstract,
                             "journal": journal, "year": year, "pubtype": pt})
            return arts
        except Exception:
            if a == 2:
                return []
            time.sleep(2 * (a + 1))
    return []


def extract_drug(llm, text: str) -> str:
    prompt = f"【病例摘要】\n{text[:2200]}\n\n请抽取关键药物并输出 JSON。"
    for _ in range(2):
        resp = llm.complete(prompt, system=DRUG_SYS)
        m = JSON_RE.search(resp.text or "")
        if m:
            try:
                return str(json.loads(m.group(0)).get("drug", ""))[:80]
            except Exception:
                pass
        prompt = prompt + "\n\n注意：只输出一个 JSON 对象。"
    return ""


def main() -> None:
    # 渗漏防线：证据池 + 范围外集(③) 的 PMID 不得进入域内层
    leak = set()
    for l in POOL.read_text(encoding="utf-8").splitlines():
        if l.strip():
            pm = json.loads(l).get("pmid", "")
            if pm:
                leak.add(str(pm))
    for l in SCOPE3.read_text(encoding="utf-8").splitlines():
        if l.strip():
            for prov in json.loads(l).get("provenance", []):
                if prov.get("pmid"):
                    leak.add(str(prov["pmid"]))
    print(f"[de-leak] excluded corpus/scope3 PMIDs: {len(leak)}")

    llm = DualLLMClient.from_env()
    print(f"LLM: {llm.label} degraded={llm.degraded}")
    if llm.degraded:
        sys.exit(1)

    seen, cases = set(), []
    for tag, term, food_id, prov_gold in STRATA:
        pmids = [p for p in esearch(term) if p not in seen and p not in leak]
        print(f"[{tag}] candidates={len(pmids)}")
        time.sleep(0.4)
        arts = efetch(pmids)
        time.sleep(0.4)
        kept = 0
        for art in arts:
            if not art["pmid"] or not art["abstract"]:
                continue
            seen.add(art["pmid"])
            # 药物抽取 + 归一
            drug_raw = extract_drug(llm, art["title"] + " " + art["abstract"])
            fb = resolve_entity_b(drug_raw)
            if fb is None:
                continue  # 药物不在册 → 不属域内层（该病例归③的候选，此处弃）
            food_rec = resolve_entity_a(food_id)
            n = len(cases) + 1
            cases.append({
                "case_id": f"inscope_{art['pmid']}",
                "entity_a": food_rec.primary_name if food_rec else food_id,
                "entity_a_id": food_id,
                "entity_b": fb.generic_name,
                "entity_b_id": fb.entity_b_id,
                "entity_b_raw": drug_raw,
                "patient_factors": [],
                "gold_risk_level": prov_gold,
                "gold_status": "provisional_pending_dual_annotation",
                "risk_type": [],
                "scope_layer": "in_scope_positive",
                "source_pool": f"inscope_{tag}",
                "provenance": [{"source": "PubMed", "pmid": art["pmid"], "title": art["title"],
                                "journal": art["journal"], "year": art["year"],
                                "de_leakage": "pmid not in corpus/scope3",
                                "food_bound_by": "query stratum"}],
                "abstract": art["abstract"][:2000],
                "notes": "",
            })
            kept += 1
        print(f"  screened-in (drug in-registry): {kept}")

    OUT.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases), encoding="utf-8")
    from collections import Counter
    print(f"\n[done] inscope cases={len(cases)} | pools={dict(Counter(c['source_pool'] for c in cases))} "
          f"| gold={dict(Counter(c['gold_risk_level'] for c in cases))}")


if __name__ == "__main__":
    main()
