# -*- coding: utf-8 -*-
"""Phase 2 方向对比：三个眼科方向 × FDI 的 PubMed 文献计量（一次性脚本）"""
import json, time, urllib.parse, urllib.request, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 读取 NCBI key（不打印）
key = ""
with open(r"E:/medical agent/.env", encoding="utf-8") as f:
    for ln in f:
        m = re.match(r"NCBI_API_KEY\s*=\s*(\S+)", ln)
        if m:
            key = m.group(1).strip()

# 直连模式（用户指示：代理能不用就不用，需要时先请批）
opener = urllib.request.build_opener()  # 不挂任何代理，也不读系统代理
import socket
socket.setdefaulttimeout(30)
HDRS = {"User-Agent": "medical-agent-planner/3.0 (research scan; contact: local)"}

def esearch_count(term, mindate=None, maxdate=None):
    params = {
        "db": "pubmed", "term": term, "retmode": "json",
        "rettype": "count",
    }
    if mindate:
        params["mindate"] = mindate
        params["maxdate"] = maxdate
        params["datetype"] = "pdat"
    if key:
        params["api_key"] = key
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HDRS)
            with opener.open(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
            return int(data["esearchresult"]["count"])
        except Exception as e:
            if attempt == 2:
                print(f"DIRECT_FAIL: {e}", file=sys.stderr)
                return -2  # 直连失败标记
            time.sleep(2 * (attempt + 1))

QUERIES = [
    # (标签, 检索式, 年窗 or None=全时段)
    ("[方向对比] 青光眼×食物/营养相互作用 (近5年)",
     '(glaucoma[Title/Abstract]) AND ("drug-food interactions"[MeSH] OR "food-drug interaction*"[Title/Abstract] OR (food[Title/Abstract] AND (interaction*[Title/Abstract] OR contraindication*[Title/Abstract])))',
     "2021"),
    ("[方向对比] AMD×营养/补充剂相互作用 (近5年)",
     '(macular degeneration[Title/Abstract]) AND ("drug-food interactions"[MeSH] OR supplement*[Title/Abstract] OR nutr*[Title/Abstract]) AND (interaction*[Title/Abstract] OR contraindication*[Title/Abstract])',
     "2021"),
    ("[方向对比] 糖网×食物/营养相互作用 (近5年)",
     '(diabetic retinopathy[Title/Abstract]) AND ("drug-food interactions"[MeSH] OR (food[Title/Abstract] OR nutr*[Title/Abstract] OR supplement*[Title/Abstract]) AND (interaction*[Title/Abstract] OR contraindication*[Title/Abstract]))',
     "2021"),
    ("[领域活跃度] 青光眼×药物治疗 (近5年)",
     "(glaucoma[MeSH]) AND (drug therapy[MeSH] OR pharmacotherapy[Title/Abstract] OR intraocular pressure[Title/Abstract])",
     "2021"),
    ("[领域活跃度] AMD×药物治疗 (近5年)",
     "(macular degeneration[MeSH]) AND (drug therapy[MeSH] OR pharmacotherapy[Title/Abstract])",
     "2021"),
    ("[领域活跃度] 糖网×药物治疗 (近5年)",
     "(diabetic retinopathy[MeSH]) AND (drug therapy[MeSH] OR pharmacotherapy[Title/Abstract])",
     "2021"),
    ("[机制热点] 咖啡因×青光眼×眼压 (近5年)",
     "(caffeine[Title/Abstract] OR coffee[Title/Abstract]) AND (glaucoma[Title/Abstract] OR intraocular pressure[Title/Abstract])",
     "2021"),
    ("[机制热点] 甘草×眼压/青光眼 (全时段)",
     "(glycyrrhizin[Title/Abstract] OR licorice[Title/Abstract]) AND (intraocular pressure[Title/Abstract] OR glaucoma[Title/Abstract] OR hypokalemia[Title/Abstract])",
     None),
    ("[同类工作] FDI筛查系统/决策支持 (近5年)",
     '("food-drug interaction*" OR "drug-food interaction*") AND (screening OR "decision support" OR "knowledge graph" OR "rule engine")',
     "2021"),
    ("[差异化证明] FDI×眼科/青光眼系统 (全时段)",
     '("food-drug interaction*" OR "drug-food interaction*") AND (ophthalmolog*[Title/Abstract] OR glaucoma*[Title/Abstract] OR "intraocular pressure"[Title/Abstract])',
     None),
    ("[前作边界] 睛明式围手术期眼科禁忌 (全时段)",
     '(ophthalmolog*[Title/Abstract] OR cataract[Title/Abstract]) AND (perioperative[Title/Abstract] OR "drug interaction*"[Title/Abstract]) AND (contraindication*[Title/Abstract] OR screen*[Title/Abstract])',
     None),
]

results = []
fail_direct = 0
print(f"NCBI key loaded: {'yes' if key else 'NO'} | mode: DIRECT (no proxy)")
print("=" * 88)
for label, term, y0 in QUERIES:
    n = esearch_count(term, mindate=y0, maxdate="2026" if y0 else None)
    if n == -2:
        fail_direct += 1
        print(f"   FAIL  {label}  <- 直连失败")
    else:
        print(f"{n:>8}  {label}")
    results.append((label, n))
    time.sleep(0.4)

print("=" * 88)
if fail_direct:
    print(f"⚠️ {fail_direct} 条查询直连失败——按您的指示未自动启用代理。如需继续，请批准使用 Clash 代理(127.0.0.1:7897)。")
with open(r"D:/Desktop/medical agent搭建/phase2_direction_scan_result.json", "w", encoding="utf-8") as f:
    json.dump([{"label": l, "count": n} for l, n in results], f, ensure_ascii=False, indent=2)
print("saved -> phase2_direction_scan_result.json")
