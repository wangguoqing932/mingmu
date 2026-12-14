# -*- coding: utf-8 -*-
"""Fetch bibliographic metadata for every reference cited in the English manuscript.

Crossref for the 16 Crossref-registered DOIs, the arXiv API for the three arXiv
preprints (their DOIs are DataCite-registered, so Crossref returns 404).

Writes outputs/paper/reference_meta.json. The assembler formats the reference
list from that file; nothing here is typed from memory.

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/fetch_reference_meta.py
"""
from __future__ import annotations

import io
import json
import time
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

ROOT = Path(".").resolve()
P = ROOT / "outputs/paper"
MAILTO = "yixianglong1010@163.com"


def get(url: str, data: bytes | None = None) -> bytes:
    import certifi
    import ssl
    ctx = ssl.create_default_context(cafile=certifi.where())
    req = urllib.request.Request(
        url,
        data=data,
        headers={"User-Agent": f"mingmu-reference-meta/1.0 (mailto:{MAILTO})"},
    )
    with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
        return r.read()


def crossref(doi: str) -> dict:
    m = get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))
    return json.loads(m)["message"]


def arxiv(doi: str) -> dict:
    arxiv_id = doi.split("arXiv.", 1)[1]
    xml = get("http://export.arxiv.org/api/query?id_list=" + arxiv_id)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    e = ET.fromstring(xml).find("a:entry", ns)
    year = ""
    for tag in ("published", "updated"):
        el = e.find(f"a:{tag}", ns)
        if el is not None and el.text:
            year = el.text[:4]
            break
    authors = []
    for a in e.findall("a:author", ns):
        name = (a.find("a:name", ns).text or "").strip()
        if not name or name == ":":
            continue
        authors.append({"family": name, "given": ""})
    return {"title": [re.sub(r"\s+", " ", e.find("a:title", ns).text or "").strip()],
            "author": authors, "year": year, "type": "arxiv"}


def main() -> int:
    order = json.loads((P / "citation_order.json").read_text(encoding="utf-8"))
    pool = {e["pool_id"]: e for e in
            json.loads((P / "citation_pool.json").read_text(encoding="utf-8"))["entries"]}
    out, failed = {}, []
    for pid in order:
        doi = pool[pid]["doi"]
        m, err = None, None
        for attempt in range(3):
            try:
                m = arxiv(doi) if doi.startswith("10.48550/") else crossref(doi)
                break
            except Exception as exc:  # 429/5xx: back off; otherwise report
                err = exc
                time.sleep(2 + 2 * attempt)
        if m is None:
            failed.append((pid, doi, repr(err)[:120]))
            continue
        time.sleep(0.6)
        authors = [{"family": a.get("family", ""), "given": a.get("given", "")}
                   for a in m.get("author", [])]
        issued = (m.get("issued") or {}).get("date-parts", [[None]])[0]
        out[pid] = {
            "doi": doi, "type": m.get("type", "arxiv"),
            "authors": authors,
            "year": m.get("year") or issued[0],
            "title": (m.get("title") or [""])[0],
            "container": (m.get("container-title") or [""])[0],
            "short_container": (m.get("short-container-title") or [""])[0],
            "volume": m.get("volume", ""), "issue": m.get("issue", ""),
            "page": m.get("page", ""), "article_number": m.get("article-number", ""),
            "event": (m.get("event") or {}).get("name", ""),
            "publisher": m.get("publisher", ""),
        }
    (P / "reference_meta.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[refs] fetched {len(out)}/{len(order)}; failed {len(failed)}")
    for f in failed:
        print("   FAILED", *f)
    for pid, m in out.items():
        a = m["authors"]
        who = ", ".join((x["family"] + " " + "".join(w[0] for w in x["given"].replace("-", " ").split())).strip() for x in a[:7])
        if len(a) > 7:
            who += f" … (+{len(a) - 7})"
        print(f"  {pid:26s} {m['year']} | {m['container'][:44]:44s} | vol={m['volume']} iss={m['issue']} "
              f"p={m['page']} art={m['article_number']} | short={m['short_container'][:26]} | {who[:120]}")
        print(f"       title: {m['title'][:150]}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
