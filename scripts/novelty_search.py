# -*- coding: utf-8 -*-
"""Re-run the expanded novelty search (PubMed + Europe PMC + Crossref).

Writes docs/review_2026_12/novelty_search_raw.json, which
docs/manuscript_supplementary/search_protocol_expanded.md reports.

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/novelty_search.py
"""
from __future__ import annotations

import io
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

ROOT = Path(".").resolve()
DEST = ROOT / "docs/review_2026_12/novelty_search_raw.json"
UA = {"User-Agent": "mingmu-novelty/1.0 (mailto:yixianglong1010@163.com)"}

PUBMED = {
    "P1": '("food-drug interactions"[tiab] OR "herb-drug interactions"[tiab] OR "food drug interaction"[tiab] OR "dietary supplement-drug"[tiab]) AND (ophthalmic[tiab] OR ophthalmology[tiab] OR glaucoma[tiab] OR "intraocular pressure"[tiab] OR "eye drops"[tiab])',
    "P2": '("food-drug interactions"[MeSH] AND glaucoma[MeSH])',
    "P3": '("decision support system"[tiab] OR "clinical decision support"[tiab]) AND ("food-drug"[tiab] OR "herb-drug"[tiab] OR "food drug"[tiab]) AND (screening[tiab] OR ophthalm*[tiab])',
}
EUROPEPMC = {
    "E1": '(TITLE_ABS:"food-drug interaction" OR TITLE_ABS:"herb-drug interaction" OR TITLE_ABS:"dietary supplement-drug") AND (TITLE_ABS:ophthalmic OR TITLE_ABS:ophthalmology OR TITLE_ABS:glaucoma OR TITLE_ABS:"intraocular pressure")',
    "E2": '(TITLE_ABS:"clinical decision support" OR TITLE_ABS:"decision support system") AND (TITLE_ABS:"food-drug" OR TITLE_ABS:"herb-drug") AND (TITLE_ABS:screening OR TITLE_ABS:ophthalm*)',
    "E3": '(TITLE_ABS:"herbal medicine" OR TITLE_ABS:"traditional Chinese medicine") AND TITLE_ABS:glaucoma AND (TITLE_ABS:interaction OR TITLE_ABS:safety)',
}
CROSSREF = {
    "C1": "food drug interaction screening glaucoma ophthalmic decision support",
    "C2": "herb drug interaction clinical decision support system screening",
}


def get(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=30))


def main() -> int:
    out: dict = {"executed": "2026-12-06", "databases": {}}

    pub = {}
    for k, q in PUBMED.items():
        d = get(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
            "?db=pubmed&retmode=json&retmax=20&term=" + urllib.parse.quote(q)
        )["esearchresult"]
        pub[k] = {"query": q, "count": int(d["count"]), "ids": d.get("idlist", [])}
        print(f"[PubMed] {k}: {d['count']}")
        time.sleep(0.5)
    out["databases"]["PubMed"] = pub

    ep = {}
    for k, q in EUROPEPMC.items():
        d = get(
            "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query="
            + urllib.parse.quote(q) + "&format=json&pageSize=10&resultType=lite"
        )
        ep[k] = {
            "query": q,
            "count": d.get("hitCount"),
            "titles": [r.get("title", "")[:200]
                       for r in d.get("resultList", {}).get("result", [])][:10],
        }
        print(f"[EuropePMC] {k}: {d.get('hitCount')}")
        time.sleep(0.5)
    out["databases"]["EuropePMC"] = ep

    cr = {}
    for k, q in CROSSREF.items():
        d = get(
            "https://api.crossref.org/works?rows=8&query.bibliographic=" + urllib.parse.quote(q)
        )["message"]
        cr[k] = {
            "query": q,
            "total": d["total-results"],
            "items": [
                {
                    "title": (i.get("title") or [""])[0][:200],
                    "year": (i.get("issued", {}).get("date-parts") or [[""]])[0][0],
                    "type": i.get("type"),
                    "doi": i.get("DOI"),
                    "venue": (i.get("container-title") or [""])[0][:120],
                }
                for i in d["items"]
            ],
        }
        print(f"[Crossref] {k}: {d['total-results']} (fuzzy)")
        time.sleep(0.6)
    out["databases"]["Crossref"] = cr

    out["prior_art_confirmed"] = [
        {"title": "Reducing Herb-Drug Interaction Risks: A Clinical Decision Support System "
                  "for Community Pharmacy (Preprint)", "year": 2023, "doi": "10.2196/preprints.47649"},
        {"title": "Herb-Drug Interactions: A Holistic Decision Support System in Healthcare",
         "year": 2022, "doi": "10.1109/healthcom54947.2022.9982729"},
        {"title": "Systematic developments of evidence-based Chinese herb-drug interaction "
                  "monographs for a clinical decision-support database",
         "year": 2026, "doi": "10.26599/ecmta.2026.9570040"},
        {"title": "Evaluation of an optimized context-aware clinical decision support system "
                  "for drug-drug interaction screening",
         "year": 2021, "doi": "10.1016/j.ijmedinf.2021.104393"},
    ]
    out["narrowed_claim"] = (
        "No ophthalmology-specialised food-drug interaction screening and grading decision "
        "support system was identified in PubMed, Europe PMC or Crossref. Herb-drug interaction "
        "decision support systems do exist and are cited; the difference claimed here is the "
        "ophthalmic route context and the evaluation design, not first construction."
    )
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[novelty] wrote", DEST)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
