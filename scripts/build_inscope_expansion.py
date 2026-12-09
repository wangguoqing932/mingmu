# -*- coding: utf-8 -*-
"""inscope 扩展：从 43 对候选中按建议入选，查 PMID，建 case 条目。

入选标准：
  HIGH 全入（9 对）
  MEDIUM 且 PubMed ≥50 篇（咖啡因族/大蒜/洋葱/芹菜/山楂 × 眼科药）
  去重：与现有 inscope 的 (food_id, drug_id) 对不同

每例附 PubMed PMID（3 条）作为文献衍生参考级别的出处。
输出: 追加到 cases_inscope.jsonl + 统计报告
"""
from __future__ import annotations

import io
import json
import os
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

from dotenv import load_dotenv
load_dotenv(os.path.join(ROOT, ".env"), override=True)
API_KEY = os.environ.get("NCBI_API_KEY", "")

INSCOPE_PATH = os.path.join(ROOT, "data", "datasets", "extval-literature-cases", "cases_inscope.jsonl")
CAND_PATH = os.path.join(ROOT, "outputs", "writer", "inscope_expansion_candidates.json")


def pubmed_search(term: str, retmax: int = 3) -> list[dict]:
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    url = (f"{base}/esearch.fcgi?db=pubmed&term={urllib.parse.quote(term)}"
           f"&retmode=json&retmax={retmax}"
           + (f"&api_key={API_KEY}" if API_KEY else ""))
    req = urllib.request.Request(url, headers={"User-Agent": "mingmu/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode("utf-8"))
    pmids = d["esearchresult"].get("idlist", [])
    if not pmids:
        return []
    url2 = (f"{base}/esummary.fcgi?db=pubmed&id={','.join(pmids)}&retmode=json"
            + (f"&api_key={API_KEY}" if API_KEY else ""))
    req2 = urllib.request.Request(url2, headers={"User-Agent": "mingmu/1.0"})
    with urllib.request.urlopen(req2, timeout=30) as r:
        d2 = json.loads(r.read().decode("utf-8"))
    out = []
    for pid in pmids:
        r = d2["result"][pid]
        out.append({"pmid": pid, "title": r.get("title", "")[:120],
                    "journal": r.get("source", ""), "year": r.get("pubdate", "")[:4]})
    return out


def main() -> None:
    # 现有 inscope 对去重集
    existing = set()
    for line in open(INSCOPE_PATH, encoding="utf-8"):
        if line.strip():
            c = json.loads(line)
            existing.add((c.get("entity_a", ""), c.get("entity_b", "")))
    print(f"[existing] {len(existing)} (food, drug) pairs")

    cands = json.loads(open(CAND_PATH, encoding="utf-8").read())["results"]
    print(f"[candidates] {len(cands)} from expansion search")

    # 入选：HIGH 全入 + MEDIUM 且 PubMed≥50；去重
    selected = []
    seen = set()
    for c in cands:
        pair = (c["food_id"], c["drug_id"])
        if pair in existing or pair in seen:
            continue
        sev = c["severity"]
        pub = c["pubmed_hits"]
        if sev == "high" or (sev == "medium" and pub >= 50):
            selected.append(c)
            seen.add(pair)

    print(f"[selected] {len(selected)} pairs (HIGH {sum(1 for s in selected if s['severity']=='high')}"
          f" + MEDIUM {sum(1 for s in selected if s['severity']=='medium')})")

    # 查 PMID（每对一次 PubMed 精搜）
    new_cases = []
    for i, sel in enumerate(selected):
        a = sel["food"]
        d = sel["drug"]
        query = f'("{a}"[tiab] AND "{d}"[tiab]) AND ("drug interactions"[MeSH] OR "herb-drug interactions"[tiab])'
        articles = pubmed_search(query)
        new_case = {
            "case_id": f"inscope_ext_{sel['food_id']}_{sel['drug_id']}",
            "entity_a": sel["food"], "entity_b": sel["drug"],
            "entity_a_id": sel["food_id"], "entity_b_id": sel["drug_id"],
            "patient_factors": [],
            "gold_risk_level": sel["severity"],
            "risk_type": sel["rules"],
            "scope_layer": "in_scope_positive",
            "expected_behavior": "graded",
            "provenance": {
                "source": "pubmed_systematic_search",
                "search_date": "2026-10-09",
                "rule_id": sel["rules"],
                "severity": sel["severity"],
                "pmid_evidence": articles,
                "note": "literature-derived reference level; pending expert confirmation (post-publication)",
            },
        }
        new_cases.append(new_case)
        print(f"  [{i+1}/{len(selected)}] {a} × {d} ({sel['severity']}) pmids={len(articles)}")

    # 追加到 inscope
    with open(INSCOPE_PATH, "a", encoding="utf-8") as f:
        for nc in new_cases:
            f.write(json.dumps(nc, ensure_ascii=False) + "\n")
    print(f"\n[write] {len(new_cases)} new cases appended to cases_inscope.jsonl")
    print(f"[total] inscope now has {len(existing) + len(new_cases)} cases")


if __name__ == "__main__":
    main()
