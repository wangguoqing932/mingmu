# -*- coding: utf-8 -*-
"""Chinese-language and broader case-report search for additional independent external items.

Why: Reviewer 3 (Major 1) asked for a larger independently curated dataset. The published-case
yield of the English-language search is 7. This script probes what is reachable by API:
PubMed (including its Chinese-language records) and Europe PMC. CNKI, Wanfang and VIP need a
subscription; their search strings are written out in the protocol document for the authors.

Every query, its hit count and (for small yields) its records are saved verbatim to
docs/review_2026_12/data_collection/C4_search_raw.json. Nothing is judged here: the script
reports what exists; inclusion decisions are the authors'.

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/search_chinese_case_reports.py
"""
from __future__ import annotations

import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
ROOT = Path(".").resolve()
OUT = ROOT / "docs/review_2026_12/data_collection/C4_search_raw.json"
TOOL, MAILTO = "mingmu_case_search", "yixianglong1010@163.com"

GLAU = '(timolol OR dorzolamide OR brinzolamide OR brimonidine OR acetazolamide OR methazolamide)'
FOOD = ('(herb* OR "traditional Chinese medicine" OR "dietary supplement*" OR "herbal" OR "food-drug" '
        'OR "herb-drug" OR ginkgo OR garlic OR ginger OR turmeric OR curcumin OR licorice OR glycyrrhiz* '
        'OR caffeine OR alcohol OR grapefruit OR "St John\'s wort" OR goji OR "Lycium barbarum" '
        'OR danshen OR "Salvia miltiorrhiza" OR pepper OR piperine OR spinach OR kale OR celery OR onion)')
CASE = '("case reports"[Publication Type] OR "case report"[Title] OR "case report"[tiab])'
SYSTEMIC = ('(warfarin OR tacrolimus OR cyclosporine OR "calcineurin inhibitor" OR rivaroxaban OR dabigatran '
            'OR aspirin OR clopidogrel)')

PUBMED = {
    "PM1 glaucoma drug x food/herb, any language, case report": f"{GLAU} AND {FOOD} AND {CASE}",
    "PM2 same, Chinese-language records": f"{GLAU} AND {FOOD} AND {CASE} AND chinese[la]",
    "PM3 glaucoma drug x food/herb, any design": f'{GLAU} AND {FOOD} AND (interaction* OR "adverse effect*" OR "adverse event*"[tiab])',
    "PM4 systemic registry drug x herb, Chinese-language case reports": f"{SYSTEMIC} AND {FOOD} AND {CASE} AND chinese[la]",
    "PM5 glaucoma / intraocular pressure x herb or supplement, Chinese-language": f'("intraocular pressure" OR glaucoma) AND {FOOD} AND chinese[la] AND (interaction* OR "adverse effect*" OR "case report*" OR "herb-drug" OR "food-drug")',
    "PM6 glaucoma drug x named herb (no alcohol/caffeine), title/abstract, any language":
        f'{GLAU} AND (ginkgo[tiab] OR garlic[tiab] OR ginger[tiab] OR turmeric[tiab] OR curcumin[tiab] OR licorice[tiab] '
        'OR glycyrrhizin*[tiab] OR grapefruit[tiab] OR "St John\'s wort"[tiab] OR goji[tiab] OR "Lycium"[tiab] '
        'OR danshen[tiab] OR "Salvia miltiorrhiza"[tiab] OR "herbal medicine"[tiab] OR "traditional Chinese medicine"[tiab] '
        'OR "herb-drug"[tiab] OR "food-drug"[tiab] OR "dietary supplement*"[tiab])',
}
EUROPE_PMC = {
    "EP1 Chinese-language, interaction + warfarin/tacrolimus/glaucoma, case": '(LANG:"chi") AND (ABSTRACT:"相互作用" OR TITLE:"相互作用") AND (ABSTRACT:"华法林" OR ABSTRACT:"他克莫司" OR ABSTRACT:"环孢素" OR ABSTRACT:"青光眼" OR TITLE:"青光眼") AND (ABSTRACT:"病例" OR TITLE:"病例" OR TITLE:"不良反应")',
    "EP2 Chinese-language, herbal/food + glaucoma drug names": '(LANG:"chi") AND (ABSTRACT:"噻吗洛尔" OR ABSTRACT:"多佐胺" OR ABSTRACT:"布林佐胺" OR ABSTRACT:"溴莫尼定" OR ABSTRACT:"乙酰唑胺" OR ABSTRACT:"甘露醇") AND (ABSTRACT:"中药" OR ABSTRACT:"草药" OR ABSTRACT:"食物" OR ABSTRACT:"相互作用")',
    "EP3 Chinese-language, herb-drug interaction case reports (broad)": '(LANG:"chi") AND (TITLE:"草药" OR TITLE:"中药" OR TITLE:"中草药" OR TITLE:"食物") AND TITLE:"相互作用" AND (ABSTRACT:"病例" OR TITLE:"病例")',
}


def key() -> str:
    env = ROOT / ".env"
    m = re.search(r"^NCBI_API_KEY=(.*)$", env.read_text(encoding="utf-8"), flags=re.M) if env.exists() else None
    return m.group(1).strip().strip('"') if m else ""


def get(url: str, params: dict) -> bytes:
    import certifi
    import ssl
    ctx = ssl.create_default_context(cafile=certifi.where())
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params),
                                 headers={"User-Agent": f"{TOOL}/1.0 (mailto:{MAILTO})"})
    with urllib.request.urlopen(req, timeout=90, context=ctx) as r:
        return r.read()


def pubmed(term: str) -> dict:
    common = {"tool": TOOL, "email": MAILTO, **({"api_key": key()} if key() else {})}
    es = json.loads(get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
                        {**common, "db": "pubmed", "term": term, "retmode": "json", "retmax": 50}))
    res = es["esearchresult"]
    ids = res.get("idlist", [])
    time.sleep(0.4)
    recs = []
    if ids:
        txt = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
                  {**common, "db": "pubmed", "id": ",".join(ids), "rettype": "abstract", "retmode": "xml"}).decode("utf-8", errors="replace")
        for art in re.findall(r"<PubmedArticle>.*?</PubmedArticle>", txt, flags=re.S):
            pmid = re.search(r"<PMID[^>]*>(\d+)</PMID>", art)
            title = re.search(r"<ArticleTitle>(.*?)</ArticleTitle>", art, flags=re.S)
            lang = re.search(r"<Language>([^<]+)</Language>", art)
            year = re.search(r"<PubDate>.*?<Year>(\d{4})</Year>", art, flags=re.S)
            recs.append({"pmid": pmid.group(1) if pmid else "",
                         "title": re.sub(r"<[^>]+>", "", title.group(1)).strip() if title else "",
                         "language": lang.group(1) if lang else "", "year": year.group(1) if year else ""})
    time.sleep(0.4)
    return {"count": int(res.get("count", 0)), "query_translation": re.sub(r"\s+", " ", res.get("querytranslation", ""))[:400], "records": recs}


def europe_pmc(query: str) -> dict:
    page = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
               {"query": query, "format": "json", "pageSize": 50, "resultType": "lite"})
    js = json.loads(page)
    return {"count": int(js.get("hitCount", 0)),
            "records": [{"id": r.get("pmid") or r.get("id", ""), "source": r.get("source", ""),
                         "title": r.get("title", ""), "year": r.get("pubYear", ""), "lang": r.get("language", "")}
                        for r in js.get("resultList", {}).get("result", [])]}


def main() -> int:
    out = {"executed": "2026-12-08", "pubmed": {}, "europe_pmc": {}}
    for name, term in PUBMED.items():
        try:
            out["pubmed"][name] = {"term": term, **pubmed(term)}
        except Exception as exc:
            out["pubmed"][name] = {"term": term, "error": repr(exc)[:200], "count": None, "records": []}
        time.sleep(0.5)
    for name, q in EUROPE_PMC.items():
        try:
            out["europe_pmc"][name] = {"query": q, **europe_pmc(q)}
        except Exception as exc:
            out["europe_pmc"][name] = {"query": q, "error": repr(exc)[:200], "count": None, "records": []}
        time.sleep(0.5)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for src in ("pubmed", "europe_pmc"):
        print(f"===== {src} =====")
        for name, r in out[src].items():
            print(f"  [{r.get('count')}] {name}" + (f"  ERROR {r['error']}" if r.get("error") else ""))
            for rec in r.get("records", [])[:14]:
                print(f"        {rec.get('pmid') or rec.get('id')} ({rec.get('year')}, {rec.get('language') or rec.get('lang') or rec.get('source')}) {rec.get('title', '')[:120]}")
    print(f"[saved] {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
