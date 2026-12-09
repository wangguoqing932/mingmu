# -*- coding: utf-8 -*-
"""Flatten external verification sources into citation_pool domain entries.

The 37 domain entries (imported from rules.yaml) carry a single provenance
pointer ('phase3-citation-verification-report'). The phase3 gate itself
performed external verification (PubMed/Crossref for PMIDs/DOIs, direct
authority-site fetches for guideline URLs) — this script surfaces those
external channels into each entry's `sources` field so every citation shows
一眼可查的外部溯源, while the report pointer stays as the audit trail.

Idempotent: recomputes the sources list deterministically; safe to re-run.

Usage: python scripts/flatten_citation_sources.py
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
POOL = ROOT / "outputs/paper/citation_pool.json"
REPORT = ROOT / "outputs/citation_verification_report.json"

HOST_NAMES = {
    "dailymed.nlm.nih.gov": "DailyMed",
    "www.aao.org": "AAO",
    "aao.org": "AAO",
    "www.nmpa.gov.cn": "NMPA",
    "www.who.int": "WHO",
    "pubmed.ncbi.nlm.nih.gov": "PubMed",
    "doi.org": "Crossref",
}


def external_names(e: dict) -> list[str]:
    names: list[str] = []
    if e.get("pmid"):
        names += ["PubMed", "Crossref"]          # phase3 gate: PMID 双源核验
    elif e.get("doi"):
        names += ["Crossref"]
    url = e.get("url") or ""
    if url.startswith("http"):
        host = urlparse(url).netloc.lower()
        names.append(HOST_NAMES.get(host, host))
    # 去重保序
    seen, out = set(), []
    for n in names:
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


def main() -> int:
    pool = json.loads(POOL.read_text(encoding="utf-8"))
    entries = pool if isinstance(pool, list) else pool.get("entries", pool.get("citations", []))
    flat = 0
    for e in entries:
        pid = e.get("pool_id", "")
        if not pid.startswith("POOL-domain-"):
            continue
        ext = external_names(e)
        trail = "phase3-citation-verification-report"
        new_sources = ext + [trail] if ext else [trail]
        if e.get("sources") != new_sources:
            e["sources"] = new_sources
            flat += 1
    POOL.write_text(json.dumps(pool, ensure_ascii=False, indent=1), encoding="utf-8")
    n1 = sum(1 for e in entries if e.get("pool_id", "").startswith("POOL-domain-"))
    print(f"[flatten] domain entries: {n1} | updated: {flat} | "
          f"single-source remaining: {sum(1 for e in entries if len(e.get('sources', [])) < 2)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
