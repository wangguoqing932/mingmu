# -*- coding: utf-8 -*-
"""R3-M4: per-rule dose-exposure-outcome literature search (PubMed).

For each of the 16 rules, run one title/abstract query combining the food/herb
terms, the drug/context terms and a dose/exposure/outcome suffix; keep the top
five records by relevance and record the hit count. The output is a search log,
not an evidence claim: it lets S2 state, rule by rule, whether a human record
reporting dose, exposure and outcome exists.

Usage:
  .venv/Scripts/python.exe -X utf8 scripts/run_rule_dose_search.py
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", override=True)
API_KEY = os.getenv("NCBI_API_KEY", "").strip()
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
OUT_JSONL = ROOT / "docs/review_2026_12/data_collection/rule_dose_search_2026-12-11.jsonl"
OUT_CSV = ROOT / "docs/review_2026_12/data_collection/rule_dose_search_2026-12-11.csv"


def get(url: str) -> bytes:
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))
    raise RuntimeError("unreachable")


def esearch(term: str, retmax: int = 20) -> tuple[int, list[str]]:
    q = {"db": "pubmed", "retmode": "json", "retmax": str(retmax),
         "sort": "relevance", "term": term}
    if API_KEY:
        q["api_key"] = API_KEY
    data = json.loads(get(f"{BASE}/esearch.fcgi?{urllib.parse.urlencode(q)}"))
    res = data.get("esearchresult", {})
    return int(res.get("count", 0)), list(res.get("idlist", []))


def efetch(pmids: list[str]) -> dict[str, dict]:
    if not pmids:
        return {}
    q = {"db": "pubmed", "retmode": "xml", "id": ",".join(pmids)}
    if API_KEY:
        q["api_key"] = API_KEY
    root = ET.fromstring(get(f"{BASE}/efetch.fcgi?{urllib.parse.urlencode(q)}"))
    out: dict[str, dict] = {}
    for art in root.findall(".//PubmedArticle"):
        pmid = art.findtext(".//PMID") or ""
        title = "".join(art.find(".//ArticleTitle").itertext()) if art.find(".//ArticleTitle") is not None else ""
        abst = " ".join("".join(x.itertext()) for x in art.findall(".//AbstractText"))
        journal = art.findtext(".//Journal/Title") or ""
        year = art.findtext(".//PubDate/Year") or art.findtext(".//PubDate/MedlineDate") or ""
        ptypes = [p.text or "" for p in art.findall(".//PublicationType")]
        out[pmid] = {"pmid": pmid, "title": title, "abstract": abst,
                     "journal": journal, "year": year, "publication_types": ptypes}
    return out


HUMAN_PAT = re.compile(r"\b(patient|patients|subject|subjects|volunteer|volunteers|recipient|recipients|woman|women|man|men|male|female|child|children|adult|adults)\b", re.I)
ANIMAL_PAT = re.compile(r"\b(mice|mouse|rats?|rabbits?|dogs?|pigs?|porcine|in vitro|cell culture|cell line|monolayers?)\b", re.I)
DOSE_PAT = re.compile(r"\b\d+(?:\.\d+)?\s*(?:mg|g|µg|ug|mcg|ml|mL|ng|IU)\b")
OUTCOME_PAT = re.compile(r"(bleed|rejection|toxicity|adverse|INR|concentration|AUC|Cmax|trough|level)", re.I)


def flags(rec: dict) -> dict:
    text = f"{rec.get('title','')} {rec.get('abstract','')}"
    human = bool(HUMAN_PAT.search(text)) and not bool(ANIMAL_PAT.search(text))
    return {"human": human, "animal_or_invitro": bool(ANIMAL_PAT.search(text)),
            "dose_number": bool(DOSE_PAT.search(text)),
            "outcome_term": bool(OUTCOME_PAT.search(text))}


def main() -> int:
    cfg = json.loads((ROOT / "docs/review_2026_12/data_collection/rule_dose_queries.json").read_text(encoding="utf-8"))
    suffix = cfg["query_suffix"]
    rows = []
    with OUT_JSONL.open("w", encoding="utf-8") as fh:
        for item in cfg["rules"]:
            term = f"({item['food_terms']}) AND ({item['context_terms']}) {suffix}"
            count, ids = esearch(term)
            recs = efetch(ids)
            flags_list = []
            for pmid in ids:
                rec = recs.get(pmid, {"pmid": pmid, "title": "", "abstract": ""})
                f = flags(rec)
                f["pmid"] = pmid
                flags_list.append(f)
                fh.write(json.dumps({"rule_id": item["rule_id"], "query": term, "hit_count": count, **rec, **f},
                                    ensure_ascii=False) + "\n")
            human_dose = any(f["human"] and f["dose_number"] for f in flags_list)
            human_outcome = any(f["human"] and f["outcome_term"] for f in flags_list)
            rows.append({"rule_id": item["rule_id"], "hit_count": count, "screened": len(ids),
                         "top_pmids": ";".join(ids),
                         "human_record_screened": any(f["human"] for f in flags_list),
                         "human_dose_number": human_dose,
                         "human_outcome_term": human_outcome})
            print(f"{item['rule_id']:38s} hits={count:5d} screened={len(ids)} human_dose={human_dose}")
            time.sleep(0.4)
    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"[write] {OUT_JSONL}")
    print(f"[write] {OUT_CSV}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
