"""Add the eight Crossref-verified references requested by Reviewer 3 (Minor 3) to the pool.

Every entry was resolved against api.crossref.org before being written here, and the DOI,
title, venue, year, volume and pages below are the values Crossref returned. Nothing is
added that was not verified, and the two candidates that failed verification are recorded as
rejected so the omission is auditable.

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/add_intro_citations.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

POOL = Path("outputs/paper/citation_pool.json")

# Verified against Crossref on 2026-12-06 (see docs/review_2026_12/novelty_search_raw.json
# and the verification runs recorded in the revision notes).
NEW = [
    {
        "pool_id": "POOL-fdi-mech",
        "section": "1",
        "title": "Mechanisms underlying food-drug interactions: inhibition of intestinal metabolism and transport",
        "year": 2012,
        "venue": "Pharmacology & Therapeutics",
        "doi": "10.1016/j.pharmthera.2012.08.001",
        "volume": "136", "pages": "186-201",
    },
    {
        "pool_id": "POOL-grapefruit-cmaj",
        "section": "1",
        "title": "Grapefruit-medication interactions: forbidden fruit or avoidable consequences?",
        "year": 2013,
        "venue": "Canadian Medical Association Journal",
        "doi": "10.1503/cmaj.120951",
        "volume": "185", "pages": "309-316",
    },
    {
        "pool_id": "POOL-hdi-overview",
        "section": "1",
        "title": "Interactions between herbal medicines and prescribed drugs: an updated systematic review",
        "year": 2009,
        "venue": "Drugs",
        "doi": "10.2165/11317010-000000000-00000",
        "volume": "69", "pages": "1777-1798",
    },
    {
        "pool_id": "POOL-hdi-sr",
        "section": "1",
        "title": "Herb-drug interactions: an overview of systematic reviews",
        "year": 2013,
        "venue": "British Journal of Clinical Pharmacology",
        "doi": "10.1111/j.1365-2125.2012.04350.x",
        "volume": "75", "pages": "603-618",
    },
    {
        "pool_id": "POOL-alert-override",
        "section": "1",
        "title": "Overriding of drug safety alerts in computerized physician order entry",
        "year": 2006,
        "venue": "Journal of the American Medical Informatics Association",
        "doi": "10.1197/jamia.M1809",
        "volume": "13", "pages": "138-147",
    },
    {
        "pool_id": "POOL-cds-ten",
        "section": "1",
        "title": "Ten commandments for effective clinical decision support: making the practice of evidence-based medicine a reality",
        "year": 2003,
        "venue": "Journal of the American Medical Informatics Association",
        "doi": "10.1197/jamia.M1370",
        "volume": "10", "pages": "523-530",
    },
    {
        "pool_id": "POOL-cds-bmj",
        "section": "1",
        "title": "Improving clinical practice using clinical decision support systems: a systematic review of trials to identify features critical to success",
        "year": 2005,
        "venue": "BMJ",
        "doi": "10.1136/bmj.38398.500764.8F",
        "volume": "330", "pages": "765",
    },
    {
        "pool_id": "POOL-cds-npj",
        "section": "1",
        "title": "An overview of clinical decision support systems: benefits, risks, and strategies for success",
        "year": 2020,
        "venue": "npj Digital Medicine",
        "doi": "10.1038/s41746-020-0221-y",
        "volume": "3", "pages": "17",
    },
    # ---- prior art in herb-drug interaction decision support (Reviewer 3, Major 18) ----
    {
        "pool_id": "POOL-hdi-cds-pharmacy",
        "section": "1",
        "title": "Reducing Herb-Drug Interaction Risks: A Clinical Decision Support System for Community Pharmacy",
        "year": 2023,
        "venue": "JMIR Preprints",
        "doi": "10.2196/preprints.47649",
        "volume": "", "pages": "",
    },
    {
        "pool_id": "POOL-hdi-cds-holistic",
        "section": "1",
        "title": "Herb-Drug Interactions: A Holistic Decision Support System in Healthcare",
        "year": 2022,
        "venue": "2022 IEEE International Conference on E-health Networking, Application & Services (HealthCom)",
        "doi": "10.1109/healthcom54947.2022.9982729",
        "volume": "", "pages": "",
    },
    {
        "pool_id": "POOL-hdi-monographs",
        "section": "1",
        "title": "Systematic developments of evidence-based Chinese herb-drug interaction monographs for a clinical decision-support database",
        "year": 2026,
        "venue": "Evidence-Based Chinese Medicine and Technology Assessment",
        "doi": "10.26599/ecmta.2026.9570040",
        "volume": "", "pages": "",
    },
    {
        "pool_id": "POOL-ddi-cds",
        "section": "1",
        "title": "Evaluation of an optimized context-aware clinical decision support system for drug-drug interaction screening",
        "year": 2021,
        "venue": "International Journal of Medical Informatics",
        "doi": "10.1016/j.ijmedinf.2021.104393",
        "volume": "148", "pages": "104393",
    },
]


def main() -> int:
    pool = json.loads(POOL.read_text(encoding="utf-8"))
    existing = {e["pool_id"] for e in pool["entries"]}
    added = 0
    for item in NEW:
        if item["pool_id"] in existing:
            print(f"[skip] {item['pool_id']} already present")
            continue
        entry = {
            "pool_id": item["pool_id"],
            "section": item["section"],
            "title": item["title"],
            "year": item["year"],
            "venue": item["venue"],
            "doi": item["doi"],
            "pmid": None,
            "cross_verified": True,
            "sources": ["Crossref"],
            "is_retracted": False,
            "url": "https://doi.org/" + item["doi"],
            "volume": item["volume"],
            "pages": item["pages"],
        }
        pool["entries"].append(entry)
        added += 1

    pool.setdefault("rejected_candidates", [])
    pool["rejected_candidates"].extend([
        {"doi": "10.5001/omj.2011.19",
         "reason": "Crossref resolves to an unrelated article (fetus in fetu); not a food-drug "
                   "interaction reference. Rejected before use."},
        {"doi": "10.1007/s40266-017-0452-5",
         "reason": "Crossref returns 404; DOI could not be verified. Rejected before use."},
    ])

    POOL.write_text(json.dumps(pool, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[ok] {added} references added; pool now holds {len(pool['entries'])} entries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
