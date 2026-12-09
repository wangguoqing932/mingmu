# -*- coding: utf-8 -*-
"""Phase 2 第二轮：数据集可及性验证 + 竞品识别（直连）"""
import json, time, urllib.parse, urllib.request, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

key = ""
with open(r"E:/medical agent/.env", encoding="utf-8") as f:
    for ln in f:
        m = re.match(r"NCBI_API_KEY\s*=\s*(\S+)", ln)
        if m:
            key = m.group(1).strip()

opener = urllib.request.build_opener()
HDRS = {"User-Agent": "medical-agent-planner/3.0 (research scan; contact: local)"}
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

def esearch(term, mindate=None, retmax=0):
    params = {"db": "pubmed", "term": term, "retmode": "json", "rettype": "count"}
    if mindate:
        params.update({"mindate": mindate, "maxdate": "2026", "datetype": "pdat"})
    if key:
        params["api_key"] = key
    url = BASE + "esearch.fcgi?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HDRS)
            with opener.open(req, timeout=30) as r:
                d = json.loads(r.read().decode("utf-8"))
            return d["esearchresult"]
        except Exception:
            if attempt == 2:
                return None
            time.sleep(2 * (attempt + 1))

def esummary_title(pmids):
    if not pmids:
        return []
    params = {"db": "pubmed", "id": ",".join(pmids[:5]), "retmode": "json"}
    if key:
        params["api_key"] = key
    url = BASE + "esummary.fcgi?" + urllib.parse.urlencode(params)
    try:
        req = urllib.request.Request(url, headers=HDRS)
        with opener.open(req, timeout=30) as r:
            d = json.loads(r.read().decode("utf-8"))
        out = []
        for uid in d.get("result", {}).get("uids", []):
            doc = d["result"][uid]
            out.append(f"PMID {uid}: {doc.get('title','')[:120]} ({doc.get('source','')}, {doc.get('pubdate','')[:4]})")
        return out
    except Exception:
        return ["<esummary failed>"]

QUERIES = [
    ("[外部验证池1] 青光眼/眼压 × 病例报告 × 不良事件/交互 (近10年)",
     '((glaucoma[Title/Abstract] OR "intraocular pressure"[Title/Abstract]) AND ("case report"[Publication Type]) AND (adverse[Title/Abstract] OR interaction[Title/Abstract] OR "drug-induced"[Title/Abstract]))',
     "2016"),
    ("[外部验证池2] 食物×药物相互作用 × 病例报告 (近10年)",
     '("food-drug interaction*"[Title/Abstract] OR "drug-food interaction*"[Title/Abstract] OR ("drug interactions"[MeSH] AND (food[Title/Abstract] OR diet[Title/Abstract] OR herbal[Title/Abstract]))) AND ("case report"[Publication Type])',
     "2016"),
    ("[外部验证池3] 中药/草药×西药 × 病例报告 (近10年)",
     '(herb*[Title/Abstract] OR "traditional chinese"[Title/Abstract]) AND ("drug interactions"[MeSH] OR interaction*[Title/Abstract]) AND ("case report"[Publication Type])',
     "2016"),
    ("[规则文献池] 青光眼 × 药物相互作用/禁忌 (近10年)",
     '(glaucoma[MeSH]) AND ("drug interactions"[MeSH] OR contraindications[MeSH] OR "drug-related side effects and adverse reactions"[MeSH])',
     "2016"),
    ("[竞品识别] FDI×眼科/青光眼系统 (全时段, 取标题)",
     '("food-drug interaction*" OR "drug-food interaction*") AND (ophthalmolog*[Title/Abstract] OR glaucoma*[Title/Abstract] OR "intraocular pressure"[Title/Abstract])',
     None),
]

print(f"NCBI key: {'yes' if key else 'NO'} | mode: DIRECT")
print("=" * 90)
all_res = {}
for label, term, y0 in QUERIES:
    r = esearch(term, mindate=y0)
    if r is None:
        print(f"   FAIL  {label}")
        continue
    n = int(r["count"])
    print(f"{n:>8}  {label}")
    if label.startswith("[竞品识别]") and n > 0:
        print("  --- 竞品标题 ---")
        for t in esummary_title(r.get("idlist", [])):
            print("   ", t)
    all_res[label] = {"count": n, "pmids": r.get("idlist", [])}
    time.sleep(0.4)
print("=" * 90)
with open(r"D:/Desktop/medical agent搭建/phase2_dataset_scan_result.json", "w", encoding="utf-8") as f:
    json.dump(all_res, f, ensure_ascii=False, indent=2)
print("saved -> phase2_dataset_scan_result.json")
