# -*- coding: utf-8 -*-
"""Two-source verification + retraction screen for every cited reference.

Implements the writer skill's citation_workflow.md: Crossref + OpenAlex must agree on
title/year, PubMed is screened for retraction notices, and the pool entry is stamped
`cross_verified` / `retraction_flag` / `abstract_retrieved` / `url`.

Run from the project root with the venv python.
"""
from __future__ import annotations

import io
import json
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import certifi

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
P = Path("outputs/paper")
CTX = ssl.create_default_context(cafile=certifi.where())
UA = {"User-Agent": "mingmu-two-source/1.0 (mailto:yixianglong1010@163.com)"}


def get(url: str, js: bool = True):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=45, context=CTX) as r:
        raw = r.read()
    return json.loads(raw) if js else raw.decode("utf-8", "ignore")


def norm(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def crossref(doi: str) -> dict:
    m = get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))["message"]
    return {
        "title": (m.get("title") or [""])[0],
        "year": str((m.get("published-print", {}).get("date-parts")
                     or m.get("issued", {}).get("date-parts") or [[""]])[0][0]),
        "abstract": m.get("abstract") or "",
        "type": m.get("type") or "",
    }


def openalex(doi: str) -> dict:
    j = get("https://api.openalex.org/works/https://doi.org/" + doi)
    return {"title": j.get("title") or "", "year": str(j.get("publication_year") or ""),
            "is_retracted": bool(j.get("is_retracted"))}


def datacite(doi: str) -> dict:
    j = get("https://api.datacite.org/dois/" + doi)["data"]["attributes"]
    titles = j.get("titles") or [{}]
    year = str((j.get("publicationYear") or ""))
    return {"title": titles[0].get("title") or "", "year": year, "abstract": ""}


def pubmed(doi: str) -> dict:
    q = urllib.parse.quote(f'"{doi}"[DOI]')
    r = get(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&term={q}")
    ids = (r.get("esearchresult") or {}).get("idlist") or []
    if not ids:
        return {"pmid": None, "retracted": False, "abstract": ""}
    pmid = ids[0]
    s = get(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id={pmid}",
            js=False)
    x = ET.fromstring(s)
    pubtypes = " ".join(t.text or "" for t in x.iter("PublicationType"))
    abstract = " ".join("".join(a.itertext()) for a in x.iter("Abstract"))
    retracted = ("Retracted Publication" in pubtypes) or ("Retraction of Publication" in pubtypes)
    return {"pmid": pmid, "retracted": retracted, "abstract": abstract.strip()}


def main() -> int:
    pool = json.loads((P / "citation_pool.json").read_text(encoding="utf-8"))
    entries = {e["pool_id"]: e for e in pool["entries"]}
    text = (P / "manuscript.en.md").read_text(encoding="utf-8")
    refs = text.split("## References", 1)[1].split("## Appendix", 1)[0]
    cited = {}
    for line in refs.splitlines():
        m = re.match(r"^(\d+)\s", line.strip())
        d = re.search(r"(10\.\d{4,9}/\S+)", line)
        if m and d:
            cited[d.group(1).rstrip(".")] = int(m.group(1))
    print(f"cited references: {len(cited)}")
    ok = bad = 0
    for pid, e in entries.items():
        doi = e.get("doi")
        if doi not in cited:
            continue
        try:
            if doi.startswith("10.48550/"):
                cr = datacite(doi)
                time.sleep(0.4)
                oa = openalex(doi)
                time.sleep(0.3)
                pm = {"pmid": None, "retracted": False, "abstract": ""}
            else:
                cr = crossref(doi)
                time.sleep(0.4)
                oa = openalex(doi)
                time.sleep(0.3)
                pm = pubmed(doi)
                time.sleep(0.4)
        except Exception as exc:
            e["verification_status"] = "not_found"
            print(f"  FAIL {cited[doi]:2d} {doi} {exc!r}")
            bad += 1
            continue
        same_title = (norm(cr["title"]) == norm(oa["title"])
                      or norm(cr["title"]) in norm(oa["title"])
                      or norm(oa["title"]) in norm(cr["title"]))
        same_year = cr["year"] == oa["year"] or (cr["year"] and oa["year"] and abs(int(cr["year"]) - int(oa["year"])) <= 1)
        retracted = bool(oa["is_retracted"] or pm["retracted"])
        e["verification_status"] = "cross_verified" if (same_title and same_year and not retracted) else "single_source"
        src1 = "datacite" if doi.startswith("10.48550/") else "crossref"
        e["verified_in"] = [src1, "openalex"] + (["pubmed"] if pm["pmid"] else [])
        e["retraction_flag"] = retracted
        e["is_retracted"] = retracted
        e["abstract_retrieved"] = bool(cr["abstract"] or pm["abstract"])
        e["url"] = f"https://doi.org/{doi}"
        e["pmid"] = pm["pmid"] or e.get("pmid")
        if e["verification_status"] == "cross_verified" and not retracted:
            ok += 1
        else:
            bad += 1
            print(f"  CHECK {cited[doi]:2d} {doi} title={same_title} year={same_year} retracted={retracted}")
    (P / "citation_pool.json").write_text(json.dumps(pool, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"cross_verified & non-retracted: {ok}/{len(cited)}; flagged: {bad}")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
