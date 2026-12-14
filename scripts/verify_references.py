# -*- coding: utf-8 -*-
"""Verify every bibliography entry against Crossref/arXiv and doi.org, live.

For each entry in reference_meta.json: resolve the DOI through the doi.org Handle
API, re-fetch the record from Crossref (or the arXiv API), and compare title,
authors, year, container, volume and pages with what the manuscript prints.
Also prints the citation context from manuscript.en.md so a human can judge
whether the cited work actually supports the sentence.

Writes outputs/paper/reference_verification.json and prints a table.
Run from the project root with the venv python.
"""
from __future__ import annotations

import io
import json
import re
import ssl
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import certifi

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
ROOT = Path(".").resolve()
P = ROOT / "outputs/paper"
MAILTO = "yixianglong1010@163.com"
CTX = ssl.create_default_context(cafile=certifi.where())


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": f"mingmu-ref-verify/1.0 (mailto:{MAILTO})"})
    with urllib.request.urlopen(req, timeout=60, context=CTX) as r:
        return r.read()


def norm(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def crossref(doi: str) -> dict:
    m = json.loads(get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/")))["message"]
    return {
        "title": (m.get("title") or [""])[0],
        "authors": [(a.get("family") or a.get("name") or "").strip() for a in m.get("author", [])],
        "year": str((m.get("published-print", {}).get("date-parts")
                     or m.get("issued", {}).get("date-parts") or [[""]])[0][0]),
        "years_all": sorted({str(dp[0]) for k in ("published-print", "published-online", "issued")
                             for dp in [m.get(k, {}).get("date-parts", [[""]])[0]] if dp and dp[0]}),
        "container": (m.get("container-title") or [""])[0],
        "volume": m.get("volume") or "",
        "page": m.get("page") or "",
        "article_number": m.get("article-number") or "",
        "abstract": m.get("abstract") or "",
        "type": m.get("type") or "",
    }


def arxiv(doi: str) -> dict:
    aid = doi.split("arXiv.", 1)[1]
    xml = get("http://export.arxiv.org/api/query?id_list=" + aid)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    e = ET.fromstring(xml).find("a:entry", ns)
    names = []
    for a in e.findall("a:author", ns):
        n = (a.find("a:name", ns).text or "").strip()
        if n and n != ":":
            names.append(n.split()[-1])
    return {
        "title": re.sub(r"\s+", " ", e.find("a:title", ns).text or "").strip(),
        "authors": names,
        "years_all": [(e.find("a:published", ns).text or "")[:4]],
        "year": (e.find("a:published", ns).text or "")[:4],
        "container": "arXiv",
        "volume": "", "page": "", "article_number": "",
        "abstract": re.sub(r"\s+", " ", e.find("a:summary", ns).text or "").strip(),
        "type": "arxiv",
    }


def resolve(doi: str) -> bool:
    try:
        j = json.loads(get("https://doi.org/api/handles/" + urllib.parse.quote(doi, safe="/")))
        return j.get("responseCode") == 1
    except Exception:
        return False


def citation_contexts() -> dict[int, list[str]]:
    t = (P / "manuscript.en.md").read_text(encoding="utf-8")
    body = t.split("## References", 1)[0]
    out: dict[int, list[str]] = {}
    for m in re.finditer(r"\^\[([0-9,]+)\]", body):
        for n in m.group(1).split(","):
            start = max(0, m.start() - 160)
            out.setdefault(int(n), []).append(body[start:m.end() + 60].replace("\n", " "))
    return out


def main() -> int:
    meta = json.loads((P / "reference_meta.json").read_text(encoding="utf-8"))
    style = json.loads((P / "reference_style.json").read_text(encoding="utf-8"))
    ctx = citation_contexts()
    num_by_doi = {}
    for line in (P / "manuscript.en.md").read_text(encoding="utf-8").split("## References", 1)[1].splitlines():
        mnum = re.match(r"^(\d+)\s", line.strip())
        mdoi = re.search(r"(10\.\d{4,9}/\S+)", line)
        if mnum and mdoi:
            num_by_doi[mdoi.group(1).rstrip(".")] = int(mnum.group(1))
    rows, ok = [], 0
    for pid in sorted(meta):
        m, st = meta[pid], style[pid]
        doi = m["doi"]
        live = arxiv(doi) if doi.startswith("10.48550/") else crossref(doi)
        res = resolve(doi)
        def surnames(names):
            out = []
            for n in names:
                n = (n or "").strip()
                if n:
                    out.append(norm(n.split()[-1] if " " in n else n))
            return out
        live_auth = surnames(live["authors"])
        meta_auth = surnames([a.get("family", "") for a in m["authors"]])
        same_auth = live_auth == meta_auth or (len(live_auth) >= 6 and live_auth[:6] == meta_auth[:6])
        year_ok = str(st.get("year") or m.get("year")) in live.get("years_all", [live["year"]])
        vol_ok = (live["volume"] or "") == (str(m.get("volume") or ""))
        page = (live["page"] or live["article_number"] or "")
        printed_page = str(m.get("page") or m.get("article_number") or "")
        page_ok = (not page and not printed_page) or page.replace("-", "–") == printed_page.replace("-", "–")

        def nt(x):
            x = norm(x).replace("preprint", " ").strip()
            return re.sub(r"\s+", " ", x)
        same_title = (
            nt(live["title"]) == nt(st["title"])
            or nt(st["title"]) in nt(live["title"])
            or nt(live["title"]) in nt(st["title"])
        )
        status = all([res, same_title, same_auth, year_ok])
        ok += status
        rows.append({
            "pool_id": pid, "doi": doi,
            "doi_resolves": res, "source": "arXiv" if live["type"] == "arxiv" else "Crossref",
            "title_match": same_title, "authors_match": same_auth,
            "year_match": year_ok, "volume_match": vol_ok, "page_match": page_ok,
            "live": {k: live[k] for k in ("title", "authors", "year", "container", "volume", "page", "article_number")},
            "printed_title": st["title"], "printed_year": st.get("year") or m.get("year"),
            "printed_volume": m.get("volume"), "printed_page": m.get("page"),
            "abstract_chars": len(live["abstract"]),
            "contexts": ctx.get(num_by_doi.get(doi, -1), []),
            "status": "PASS" if status else "CHECK",
        })
        flag = "PASS" if status else "CHECK"
        print(f"{flag} | {len(rows):2d} | {doi} | title={same_title} auth={same_auth} "
              f"year={year_ok} vol={vol_ok} page={page_ok} resolve={res}")
        if not same_title:
            print(f"       live: {live['title'][:100]}")
            print(f"       print:{st['title'][:100]}")
    (P / "reference_verification.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n{ok}/{len(rows)} fully verified (title+authors+year+DOI resolution)")
    return 0 if ok == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
