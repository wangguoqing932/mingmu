# -*- coding: utf-8 -*-
"""Build the expert-adjudication kit for the 31 external in-registry items.

Why: Reviewers 2-(2), 3-M2 and 3-M13 asked for an independent, criteria-based adjudication
of the reference severity grades before agreement can be read as clinical accuracy. The
earlier 146-item sheet included the 115 out-of-scope rejection cases, whose expected answer
is UNKNOWN by definition and which therefore carry nothing to adjudicate; this kit keeps the
31 graded items (7 published case reports + 24 registry-scope pairs).

Blinding: the per-rater sheets carry no current reference level, no system output and no
flag identifying the remediation case. Those stay in adjudication_key.csv, which the authors
keep and do not circulate.

Outputs (docs/review_2026_12/adjudication/):
    adjudication_key.csv     author-held: current reference levels + provenance
    rater_1.csv … rater_3.csv  one blinded sheet per rater
    case_abstracts.md        the 7 case-report abstracts, fetched verbatim from PubMed

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/build_adjudication_kit.py
"""
from __future__ import annotations

import csv
import io
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
ROOT = Path(".").resolve()
SRC = ROOT / "docs/review_2026_12/data_collection/C1_reference_adjudication_sheet.csv"
OUT = ROOT / "docs/review_2026_12/adjudication"
N_RATERS = 3
TOOL, MAILTO = "mingmu_adjudication", "yixianglong1010@163.com"

FOOD_EN = {"咖啡": "caffeine", "银杏叶": "ginkgo leaf", "姜": "ginger", "枸杞子": "goji (Lycium barbarum)",
           "菠菜": "spinach", "当归": "angelica root (Danggui)", "丹参": "danshen (Salvia miltiorrhiza)",
           "大蒜": "garlic", "红茶": "black tea", "姜黄": "turmeric", "绿茶": "green tea", "芹菜": "celery",
           "西红花": "saffron", "洋葱": "onion", "羽衣甘蓝": "kale", "grapefruit": "grapefruit",
           "ginger": "ginger", "turmeric": "turmeric"}
DRUG_EN = {"多佐胺": "dorzolamide eye drops", "华法林": "warfarin", "利伐沙班": "rivaroxaban",
           "他克莫司": "tacrolimus", "可乐定(眼部)": "clonidine eye drops", "甘露醇": "mannitol",
           "阿司匹林": "aspirin", "异山梨醇": "isosorbide", "tacrolimus": "tacrolimus", "warfarin": "warfarin"}


def name(zh: str, table: dict[str, str]) -> str:
    zh = zh.strip()
    en = table.get(zh, zh)
    return zh if zh == en or zh.isascii() else f"{zh} / {en}"


def efetch_abstracts(pmids: list[str]) -> str:
    """Verbatim PubMed abstracts (rettype=abstract). Never paraphrased, never from memory."""
    key = ""
    env = ROOT / ".env"
    if env.exists():
        m = re.search(r"^NCBI_API_KEY=(.*)$", env.read_text(encoding="utf-8"), flags=re.M)
        key = m.group(1).strip().strip('"') if m else ""
    q = {"db": "pubmed", "id": ",".join(pmids), "rettype": "abstract", "retmode": "text",
         "tool": TOOL, "email": MAILTO}
    if key:
        q["api_key"] = key
    import certifi
    import ssl
    ctx = ssl.create_default_context(cafile=certifi.where())
    req = urllib.request.Request("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
                                 + urllib.parse.urlencode(q))
    with urllib.request.urlopen(req, timeout=90, context=ctx) as r:
        return r.read().decode("utf-8", errors="replace")


def main() -> int:
    rows = [r for r in csv.DictReader(SRC.open(encoding="utf-8-sig")) if r["arm"] != "outside_registry"]
    assert len(rows) == 31, f"expected 31 in-scope rows, got {len(rows)}"
    lit = [r for r in rows if r["arm"] == "literature_case"]
    assert len(lit) == 7 and all(r["pmid"] for r in lit), "the 7 literature items must carry PMIDs"
    OUT.mkdir(parents=True, exist_ok=True)

    # ---- key (author-held)
    with (OUT / "adjudication_key.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "evidence_type", "food", "drug", "drug_route", "patient_factors",
                    "pmid", "source_title", "current_reference_level", "remediation_case",
                    "adjudicated_consensus", "adjudication_note"])
        for r in rows:
            w.writerow([r["item_id"], r["arm"], name(r["food_or_herb"], FOOD_EN),
                        name(r["drug"], DRUG_EN), r["drug_route"], r["patient_factors"],
                        r["pmid"], r["source_title"], r["current_reference_level"], r["remediation_case"],
                        "", ""])

    # ---- blinded per-rater sheets
    for k in range(1, N_RATERS + 1):
        with (OUT / f"rater_{k}.csv").open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["item_id", "evidence_type", "food", "drug", "patient_factors", "pmid",
                        "grade", "confidence", "rationale"])
            for r in rows:
                w.writerow([r["item_id"],
                            "published case report (abstract in case_abstracts.md)"
                            if r["arm"] == "literature_case"
                            else "no published case report (judge from pharmacology and clinical experience)",
                            name(r["food_or_herb"], FOOD_EN), name(r["drug"], DRUG_EN),
                            r["patient_factors"], r["pmid"], "", "", ""])

    # ---- the seven abstracts, verbatim
    text = efetch_abstracts([r["pmid"] for r in lit])
    got = len(re.findall(r"^PMID:\s*(\d+)", text, flags=re.M))
    assert got == 7, f"expected 7 abstracts, PubMed returned {got}"
    (OUT / "case_abstracts.md").write_text(
        "# Case-report abstracts for the seven published items\n\n"
        "> Reproduced verbatim from PubMed (efetch, rettype=abstract) on the build date shown in\n"
        "> `README.md`. They are the only case material the reference grades for these seven items\n"
        "> were derived from. Order follows the rater sheets.\n\n" + text.strip() + "\n",
        encoding="utf-8")

    # nothing in the rater sheets may reveal a reference level or the remediation flag
    for k in range(1, N_RATERS + 1):
        t = (OUT / f"rater_{k}.csv").read_text(encoding="utf-8-sig").lower()
        for banned in ("remediation", "current_reference", "yes,no", "turmeric × tacrolimus is"):
            assert banned not in t, f"rater_{k}.csv leaks: {banned}"
    print(f"[kit] 31 items: 7 published case reports + 24 registry-scope pairs; {N_RATERS} rater sheets")
    print(f"[kit] abstracts fetched: {got}/7 -> {OUT / 'case_abstracts.md'}")
    print(f"[kit] author-held key: {OUT / 'adjudication_key.csv'} (do not circulate)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
