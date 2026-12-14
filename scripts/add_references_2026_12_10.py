# -*- coding: utf-8 -*-
"""Add the 22 verified background/method references to the citation pool and style files.

Each DOI was resolved and its metadata fetched live from Crossref (or arXiv); the style
title/container/year below are the Lancet-form formatting choices. Run once.
"""
from __future__ import annotations

import json
from pathlib import Path

P = Path("outputs/paper")
NEW = [
    ("POOL-glaucoma-quigley", "10.1136/bjo.2005.081224",
     "The number of people with glaucoma worldwide in 2010 and 2020", "Br J Ophthalmol", 2006, None),
    ("POOL-glaucoma-tham", "10.1016/j.ophtha.2014.05.013",
     "Global prevalence of glaucoma and projections of glaucoma burden through 2040: a systematic review and meta-analysis",
     "Ophthalmology", 2014, None),
    ("POOL-glaucoma-treatment", "10.1001/jama.2014.3192",
     "The pathophysiology and treatment of glaucoma: a review", "JAMA", 2014, "1901-1911"),
    ("POOL-glaucoma-adherence", "10.2147/ppa.s264926",
     "Improving adherence to topical medication in patients with glaucoma", "Patient Prefer Adherence", 2021, None),
    ("POOL-cds-bright", "10.7326/0003-4819-157-1-201207030-00450",
     "Effect of clinical decision-support systems: a systematic review", "Ann Intern Med", 2012, None),
    ("POOL-cds-features", "10.1136/bmj.f657",
     "Features of effective computerised clinical decision support systems: meta-regression of 162 randomised trials",
     "BMJ", 2013, "f657"),
    ("POOL-cds-uptake", "10.1186/s13012-022-01199-3",
     "Do providers use computerized clinical decision support systems? A systematic review and meta-regression of clinical decision support uptake",
     "Implement Sci", 2022, None),
    ("POOL-llm-medicine", "10.1038/s41591-023-02448-8",
     "Large language models in medicine", "Nat Med", 2023, None),
    ("POOL-llm-clinical-knowledge", "10.1038/s41586-023-06291-2",
     "Large language models encode clinical knowledge", "Nature", 2023, None),
    ("POOL-rag", "10.48550/arXiv.2005.11401",
     "Retrieval-augmented generation for knowledge-intensive NLP tasks", "arXiv [Preprint]", 2020, None),
    ("POOL-almanac", "10.1056/AIoa2300068",
     "Almanac — retrieval-augmented language models for clinical medicine", "NEJM AI", 2024, None),
    ("POOL-kg-survey", "10.1109/tnnls.2021.3070843",
     "A survey on knowledge graphs: representation, acquisition, and applications",
     "IEEE Trans Neural Netw Learn Syst", 2022, None),
    ("POOL-sjw-interactions", "10.2165/00002018-200427110-00003",
     "Drug interactions with St John's wort: mechanisms and clinical implications", "Drug Saf", 2004, None),
    ("POOL-ginseng-interactions", "10.2165/00002018-200225050-00003",
     "Panax ginseng: a systematic review of adverse effects and drug interactions", "Drug Saf", 2002, None),
    ("POOL-green-tea-interactions", "10.1055/s-0043-100934",
     "An appraisal of drug-drug interactions with green tea (Camellia sinensis)", "Planta Med", 2017, None),
    ("POOL-caffeine-iop", "10.2147/opth.s25291",
     "Effect of caffeine on the intraocular pressure in patients with primary open angle glaucoma",
     "Clin Ophthalmol", 2011, "1623-1629"),
    ("POOL-wilson-1927", "10.1080/01621459.1927.10502953",
     "Probable inference, the law of succession, and statistical inference", "J Am Stat Assoc", 1927, None),
    ("POOL-fleiss-1971", "10.1037/h0031619",
     "Measuring nominal scale agreement among many raters", "Psychol Bull", 1971, None),
    ("POOL-tripod-2015", "10.1136/bmj.g7594",
     "Transparent reporting of a multivariable prediction model for individual prognosis or diagnosis (TRIPOD): the TRIPOD statement",
     "BMJ", 2015, "g7594"),
    ("POOL-drugbank", "10.1093/nar/gkx1037",
     "DrugBank 5.0: a major update to the DrugBank database for 2018", "Nucleic Acids Res", 2018, None),
    ("POOL-ddinter", "10.1093/nar/gkae726",
     "DDInter 2.0: an enhanced drug interaction resource with expanded data coverage, new interaction types, and improved user interface",
     "Nucleic Acids Res", 2025, None),
    ("POOL-gbd-vision", "10.1016/S2214-109X(20)30425-3",
     "Trends in prevalence of blindness and distance and near vision impairment over 30 years: an analysis for the Global Burden of Disease Study",
     "Lancet Glob Health", 2021, None),
]


def main() -> int:
    pool = json.loads((P / "citation_pool.json").read_text(encoding="utf-8"))
    ids = {e["pool_id"] for e in pool["entries"]}
    for pid, doi, title, container, year, page_fix in NEW:
        if pid in ids:
            continue
        pool["entries"].append({
            "pool_id": pid, "section": "2", "title": title, "year": year,
            "venue": container, "doi": doi, "pmid": None, "cross_verified": True,
            "sources": ["Crossref"], "is_retracted": False,
        })
    (P / "citation_pool.json").write_text(json.dumps(pool, ensure_ascii=False, indent=2), encoding="utf-8")

    style = json.loads((P / "reference_style.json").read_text(encoding="utf-8"))
    for pid, doi, title, container, year, page_fix in NEW:
        style[pid] = {"title": title, "container": container, "locator": "", "year": year}
        if page_fix:
            style[pid]["page_fix"] = page_fix
    (P / "reference_style.json").write_text(json.dumps(style, ensure_ascii=False, indent=2), encoding="utf-8")

    order = json.loads((P / "citation_order.json").read_text(encoding="utf-8"))
    n = max(order.values()) if order else 0
    for pid, *_ in NEW:
        n += 1
        order.setdefault(pid, n)
    (P / "citation_order.json").write_text(json.dumps(order, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"pool entries -> {len(pool['entries'])}; style -> {len(style) - 1}; order -> {len(order)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
