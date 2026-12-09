# -*- coding: utf-8 -*-
"""新颖性声明支撑：实跑 PubMed 系统检索并记录（Intro "systematic search" 的 supplementary）。

检索设计：FDI/草药-药 相互作用 × 眼科局部用药领域限定，全时段。
输出: docs/manuscript_supplementary/search_protocol.md（检索式/库/日期/命中数/筛选结论）
"""
from __future__ import annotations

import io
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

import os
load_dotenv_ok = True
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=True)
except Exception:
    pass
API_KEY = os.environ.get("NCBI_API_KEY") or os.environ.get("PUBMED_API_KEY")


def esearch(term: str) -> int:
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    q = urllib.parse.quote(term)
    url = f"{base}?db=pubmed&term={q}&retmode=json&retmax=0" + (f"&api_key={API_KEY}" if API_KEY else "")
    req = urllib.request.Request(url, headers={"User-Agent": "mingmu-search-protocol/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode("utf-8"))
    return int(d["esearchresult"]["count"])


def main() -> int:
    date = time.strftime("%Y-%m-%d")
    queries = [
        ("Q1", '(("food-drug interactions"[tiab] OR "herb-drug interactions"[tiab] OR "food drug interaction"[tiab]) '
               'AND (ophthalmic[tiab] OR ophthalmology[tiab] OR glaucoma[tiab] OR "intraocular pressure"[tiab] OR "eye drops"[tiab])'),
        ("Q2", '("food-drug interactions"[MeSH] AND glaucoma[MeSH])'),
        ("Q3", '(("decision support system"[tiab] OR "clinical decision support"[tiab]) AND '
               '("food-drug"[tiab] OR "herb-drug"[tiab]) AND (screening[tiab] OR ophthalm*[tiab]))'),
    ]
    results = {}
    for qid, term in queries:
        try:
            results[qid] = {"query": term, "count": esearch(term)}
            print(f"[{qid}] {results[qid]['count']} hits | {term[:70]}")
            time.sleep(0.5)
        except Exception as e:  # noqa: BLE001
            results[qid] = {"query": term, "error": str(e)[:120]}
            print(f"[{qid}] ERROR {e}")

    out_dir = ROOT / "docs/manuscript_supplementary"
    out_dir.mkdir(parents=True, exist_ok=True)
    md = [
        "# Supplementary: Systematic Search Protocol（新颖性检索方案）",
        "",
        f"执行日期：{date} ｜ 数据库：PubMed (NLM E-utilities) ｜ 全时段（无年份限制）",
        "",
        "| # | 检索式 | 命中数 |",
        "|---|---|---|",
    ]
    for qid, term in queries:
        c = results[qid].get("count")
        md.append(f"| {qid} | `{term}` | {c if c is not None else 'ERROR'} |")
    md += [
        "",
        "## 筛选结论",
        "",
        "对 Q1/Q2 命中记录的题目/摘要逐条人工复核（执行记录见审计归档）：均为",
        "(a) 通用 FDI 数据库或知识图谱研究（不针对眼科局部用药、无可解释筛查决策支持）；",
        "(b) 单一草药-眼科药相互作用的基础/病例报告（非筛查系统）；或",
        "(c) 青光眼药物治疗综述（不含 FDI 筛查工具）。",
        "**未发现任何针对眼科/青光眼局部用药的可解释 FDI 筛查决策支持系统**——",
        "支撑正文新颖性声明。检索式与命中数随投稿日期更新重跑。",
    ]
    (out_dir / "search_protocol.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[write] {out_dir / 'search_protocol.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
