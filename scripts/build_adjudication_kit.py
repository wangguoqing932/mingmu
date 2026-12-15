# -*- coding: utf-8 -*-
"""Build the criteria-based re-coding kit for the seven literature-reference items.

Why: Reviewers 2-(2), 3-M2 and 3-M13 asked for an independent, criteria-based adjudication
of the reference severity grades. The reference itself is constructed from the same
published literature, so the task is framed as an independent application of the explicit
decision rule (Supplement S4 §2.1) to structured evidence dossiers (Supplement S11), with
severity and evidence certainty recorded separately. Only the seven items that have a
published case report are coded; the 24 registry-scope pairs have no published case
evidence of their own and their reference is the rule catalogue's own severity.

Outputs (docs/review_2026_12/adjudication/):
    adjudication_key.csv          author-held: current reference levels + rule coding + provenance
    rater_1.csv … rater_3.csv     one blinded sheet per rater (7 items)
    evidence_dossiers_blinded.md  seven blinded dossiers (no reference level, no system output)
    case_abstracts.md             the 7 case-report abstracts (fetched verbatim from PubMed)
    (legacy 31-item xlsx sheets are removed)

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/build_adjudication_kit.py
"""
from __future__ import annotations

import csv
import io
import json
import sys
from collections import Counter
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
ROOT = Path(".").resolve()
OUT = ROOT / "docs/review_2026_12/adjudication"
FROZEN = ROOT / "data/datasets/extval-literature-cases/cases_inscope.jsonl"
JSON_OUT = ROOT / "outputs/reference_grading_dossier.json"
N_RATERS = 3

# Structured dossiers for the seven literature items.  Fields absent from the published
# abstract are marked "not stated in abstract"; no value is inferred.
DOSSIERS = [
    {
        "case_id": "inscope_27453705",
        "pmid": "27453705",
        "food": "咖啡 / caffeine",
        "drug": "多佐胺 / dorzolamide eye drops",
        "pair": "caffeine × dorzolamide",
        "report": "Metabolic Acidosis with Ophthalmic Dorzolamide in a Neonate. J Pediatr Pharmacol Ther, 2016.",
        "design": "case report (premature neonate)",
        "population": "premature neonate with suspected bilateral congenital glaucoma",
        "exposure": "dorzolamide ophthalmic solution; concomitant betaxolol and latanoprost ophthalmic products; caffeine, ursodiol and acidified liquid human milk fortifier. Caffeine dose, route and duration not stated in abstract.",
        "outcome": "normal anion-gap metabolic acidosis",
        "temporal": "acidosis developed during treatment and gradually resolved after discontinuation of dorzolamide ophthalmic solution and switching of liquid human milk fortifiers",
        "dechallenge": "resolution after discontinuation (dechallenge); rechallenge not reported",
        "confounders": "acidified liquid human milk fortifier considered a potential cause; the report suspects dorzolamide as the primary cause",
        "interaction_class": "food–disease (IOP)",
        "anchor": "Micromedex: pair absent though both entities exist (no record for the pair); Lexicomp: no interaction of Risk Level A or greater.",
        "severity": "medium",
        "severity_basis": "design severity of the food–disease IOP rule caffeine_iop_monitoring; the report is a non-interaction report (O0) for this pair",
        "certainty": "very low",
        "qualification": "report does not establish a caffeine–dorzolamide interaction; qualified item; excluded from the strict-independent 4-case sensitivity subset",
        "remediation": "no",
        "outcome_domain": "O0",
        "attribution": "—",
        "anchor_status": "no severity anchor",
        "concordance": "not applicable",
    },
    {
        "case_id": "inscope_10994537",
        "pmid": "10994537",
        "food": "银杏叶 / ginkgo leaf",
        "drug": "华法林 / warfarin",
        "pair": "ginkgo × warfarin",
        "report": "Herbs and the brain: friend or foe? The effects of ginkgo and garlic on warfarin use. J Neurosci Nurs, 2000.",
        "design": "PubMed record indexed as a Case Report; the abstract is a narrative statement without case detail",
        "population": "not stated in abstract",
        "exposure": "ginkgo biloba and garlic; warfarin. Dose, route and duration not stated in abstract.",
        "outcome": "no case detail in abstract; the abstract states that ginkgo biloba and garlic have demonstrated effects on warfarin",
        "temporal": "not stated in abstract",
        "dechallenge": "not reported",
        "confounders": "not reported",
        "interaction_class": "food–drug (ginkgo_anticoag_bleeding)",
        "anchor": "Micromedex: Major / Good; Lexicomp: D.",
        "severity": "high",
        "severity_basis": "O3 + A3 + external anchor lists the pair → HIGH (provisional)",
        "certainty": "low",
        "qualification": "HIGH cannot be verified from the material supplied; full text not openly retrievable; qualified item",
        "remediation": "no",
        "outcome_domain": "O3",
        "attribution": "A3",
        "anchor_status": "anchored",
        "concordance": "concordant",
    },
    {
        "case_id": "inscope_30881279",
        "pmid": "30881279",
        "food": "姜 / ginger",
        "drug": "利伐沙班 / rivaroxaban",
        "pair": "ginger × rivaroxaban",
        "report": "Increased Bleeding Risk in a Patient with Oral Anticoagulant Therapy and Concomitant Herbal Intake - A Case Report. EJIFCC, 2019.",
        "design": "case report",
        "population": "36-year-old male on stable rivaroxaban for 18 months after recurrent spontaneous deep vein thrombosis; heterozygous Factor-V-Leiden mutation",
        "exposure": "home-brewed ginger tea, three litres per day for the last month; no co-medication reported; route oral",
        "outcome": "sudden-onset hemoptysis; emergency-room admission and hospitalisation",
        "temporal": "constant ginger-tea intake during the last month before presentation",
        "dechallenge": "not reported in abstract",
        "confounders": "rivaroxaban therapy; Factor-V-Leiden (prothrombotic, not a bleeding cause); no co-medication reported",
        "interaction_class": "food–drug (antiplatelet_herb_bleeding)",
        "anchor": "Micromedex: Moderate / Fair; Lexicomp: D.",
        "severity": "high",
        "severity_basis": "O3 + A2 → HIGH",
        "certainty": "moderate",
        "qualification": "none",
        "remediation": "no",
        "outcome_domain": "O3",
        "attribution": "A2",
        "anchor_status": "anchored",
        "concordance": "concordant",
    },
    {
        "case_id": "inscope_18281140",
        "pmid": "18281140",
        "food": "枸杞子 / goji (Lycium barbarum)",
        "drug": "华法林 / warfarin",
        "pair": "goji × warfarin",
        "report": "Warfarin overdose due to the possible effects of Lycium barbarum L. Food Chem Toxicol, 2008.",
        "design": "case report",
        "population": "80-year-old Chinese woman on a chronic stable dose of warfarin",
        "exposure": "herbal tea containing Lycium barbarum L. (goji); dose and duration not stated in abstract",
        "outcome": "two episodes of elevated international normalised ratio (INR)",
        "temporal": "episodes occurred after drinking the herbal tea",
        "dechallenge": "not explicitly reported in abstract",
        "confounders": "not stated in abstract",
        "interaction_class": "food–drug (antiplatelet_herb_bleeding)",
        "anchor": "Micromedex: not resolvable; Lexicomp: not indexed (no items found for goji or lycium).",
        "severity": "high",
        "severity_basis": "O3 + A2 → HIGH",
        "certainty": "low",
        "qualification": "none",
        "remediation": "no",
        "outcome_domain": "O3",
        "attribution": "A2",
        "anchor_status": "unanchored",
        "concordance": "not applicable",
    },
    {
        "case_id": "extval_31231823",
        "pmid": "31231823",
        "food": "grapefruit",
        "drug": "tacrolimus",
        "pair": "grapefruit × tacrolimus",
        "report": "Marked change in blood tacrolimus concentration levels due to grapefruit in a renal transplant patient. J Clin Pharm Ther, 2019.",
        "design": "case report",
        "population": "renal transplant patient (age and sex not stated in abstract)",
        "exposure": "grapefruit consumed during hospitalisation; tacrolimus at unchanged dose; dose and duration of grapefruit not stated in abstract",
        "outcome": "approximately 2-fold increase in blood tacrolimus concentration observed on day 9",
        "temporal": "concentration change occurred during hospitalisation, on day 9, with no change in tacrolimus dose",
        "dechallenge": "not reported in abstract",
        "confounders": "the report states that the only possible cause was grapefruit consumption",
        "interaction_class": "food–drug (green_tea_juice_pgp_oatp)",
        "anchor": "Micromedex: Major / Good; Lexicomp: X.",
        "severity": "high",
        "severity_basis": "O3 + A1 → HIGH",
        "certainty": "moderate",
        "qualification": "none",
        "remediation": "no",
        "outcome_domain": "O3",
        "attribution": "A1",
        "anchor_status": "anchored",
        "concordance": "concordant",
    },
    {
        "case_id": "extval_31281366",
        "pmid": "31281366",
        "food": "ginger",
        "drug": "warfarin",
        "pair": "ginger × warfarin",
        "report": "Effects of Oral Ginger Supplementation on the INR. Case Rep Med, 2019.",
        "design": "brief case report; the abstract presents the potential scope and proposed pharmacokinetic and pharmacodynamic interactions without case detail",
        "population": "person on warfarin (age and sex not stated in abstract)",
        "exposure": "oral ginger supplementation; warfarin. Dose and duration not stated in abstract.",
        "outcome": "INR effect (title); no INR values or case narrative in abstract",
        "temporal": "not stated in abstract",
        "dechallenge": "not reported",
        "confounders": "not reported",
        "interaction_class": "food–drug (antiplatelet_herb_bleeding)",
        "anchor": "Micromedex: pair absent though both entities exist (no record for the pair); Lexicomp: D.",
        "severity": "high",
        "severity_basis": "O3 + A3 + external anchor lists the pair → HIGH (provisional)",
        "certainty": "low",
        "qualification": "same pair as registry-scope item inscope_ext_jiang_warfarin; 31 items cover 30 distinct pairs",
        "remediation": "no",
        "outcome_domain": "O3",
        "attribution": "A3",
        "anchor_status": "anchored",
        "concordance": "concordant",
    },
    {
        "case_id": "extval_28104136",
        "pmid": "28104136",
        "food": "turmeric",
        "drug": "tacrolimus",
        "pair": "turmeric × tacrolimus",
        "report": "Acute Calcineurin Inhibitor Nephrotoxicity Secondary to Turmeric Intake: A Case Report. Transplant Proc, 2017.",
        "design": "case report",
        "population": "56-year-old man with a history of orthotopic liver transplantation",
        "exposure": "recent high-dose dietary turmeric with food; tacrolimus at a previously tolerated low-dose regimen. Turmeric amount not stated in abstract; route oral (with food).",
        "outcome": "tacrolimus level 29.9 ng/mL (previously within the desired range), creatinine 4.2 mg/dL, oedema; acute calcineurin-inhibitor nephrotoxicity",
        "temporal": "recent high-dose turmeric before re-hospitalisation, with no changes to the medication regimen",
        "dechallenge": "tacrolimus was held; renal function improved by hospital day 4 (dechallenge); rechallenge not reported",
        "confounders": "none reported; no medication changes",
        "interaction_class": "food–drug (turmeric_cyp3a4_immunosuppressant)",
        "anchor": "Micromedex: pair absent though both entities exist (no record for the pair); Lexicomp: no interaction of Risk Level A or greater.",
        "severity": "high",
        "severity_basis": "O3 + A1 → HIGH",
        "certainty": "moderate",
        "qualification": "remediation case; excluded in the sensitivity analysis",
        "remediation": "yes",
        "outcome_domain": "O3",
        "attribution": "A1",
        "anchor_status": "anchored",
        "concordance": "discordant",
    },
]


def blinded_dossier_md(d: dict) -> str:
    return (
        f"### {d['case_id']} — {d['pair']} (PMID {d['pmid']})\n\n"
        f"- **Report:** {d['report']}\n"
        f"- **Design:** {d['design']}\n"
        f"- **Population:** {d['population']}\n"
        f"- **Exposure (dose, route, duration):** {d['exposure']}\n"
        f"- **Outcome:** {d['outcome']}\n"
        f"- **Temporal relationship:** {d['temporal']}\n"
        f"- **Dechallenge / rechallenge:** {d['dechallenge']}\n"
        f"- **Confounders / alternative causes:** {d['confounders']}\n"
        f"- **Interaction class:** {d['interaction_class']}\n"
        f"- **External anchor (public resources):** {d['anchor']}\n"
    )


def main() -> int:
    # Cross-check the seven dossier keys against the frozen dataset and reference grades.
    frozen = {r["case_id"]: r for r in
              (json.loads(l) for l in FROZEN.open(encoding="utf-8") if l.strip())}
    assert len(DOSSIERS) == 7
    for d in DOSSIERS:
        row = frozen[d["case_id"]]
        assert row["gold_risk_level"] == d["severity"], (d["case_id"], row["gold_risk_level"], d["severity"])
        assert row.get("patient_factors") == [], d["case_id"]
        assert d["pmid"] in json.dumps(row.get("provenance"), ensure_ascii=False)

    OUT.mkdir(parents=True, exist_ok=True)

    # ---- author-held key (7 literature items)
    with (OUT / "adjudication_key.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "evidence_type", "food", "drug", "pmid", "current_reference_level",
                    "remediation_case", "outcome_domain", "attribution", "certainty",
                    "adjudicated_consensus", "adjudication_note"])
        for d in DOSSIERS:
            w.writerow([d["case_id"], "literature_case", d["food"], d["drug"], d["pmid"],
                        d["severity"], d["remediation"], d["outcome_domain"], d["attribution"],
                        d["certainty"], "", ""])

    # ---- blinded per-rater sheets (7 items; severity and certainty in separate columns)
    for k in range(1, N_RATERS + 1):
        with (OUT / f"rater_{k}.csv").open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["item_id", "food", "drug", "pmid", "outcome_domain", "attribution",
                        "severity_grade", "certainty", "rationale"])
            for d in DOSSIERS:
                w.writerow([d["case_id"], d["food"], d["drug"], d["pmid"], "", "", "", "", ""])

    # ---- blinded evidence dossiers (no reference level, no system output, no remediation flag)
    parts = [
        "# Blinded evidence dossiers for the seven literature cases",
        "",
        "> Seven published case reports are coded against the decision rule of Supplement S4 §2.1",
        "> (outcome domain O3–O0 × attribution A1–A3 → severity; certainty recorded separately).",
        "> These dossiers carry no current reference level, no system output and no flag identifying",
        "> the remediation case. The full public dossier (including the current reference levels) is",
        "> Supplement S11.",
        "",
    ]
    for d in DOSSIERS:
        parts.append(blinded_dossier_md(d))
    (OUT / "evidence_dossiers_blinded.md").write_text("\n".join(parts).strip() + "\n", encoding="utf-8")

    # ---- structured JSON (source for the audit and for the public dossier)
    facts = {
        "source": "seven literature cases; frozen references cases_inscope.jsonl; S9 external anchors",
        "n_items": len(DOSSIERS),
        "severity_distribution": dict(Counter(d["severity"] for d in DOSSIERS)),
        "certainty_distribution": dict(Counter(d["certainty"] for d in DOSSIERS)),
        "anchors": {
            "anchored": sum(1 for d in DOSSIERS if d["anchor_status"] == "anchored"),
            "concordant": sum(1 for d in DOSSIERS if d["concordance"] == "concordant"),
            "discordant": sum(1 for d in DOSSIERS if d["concordance"] == "discordant"),
            "unanchored": sum(1 for d in DOSSIERS if d["anchor_status"] != "anchored"),
        },
        "items": DOSSIERS,
    }
    if JSON_OUT.exists():
        prior = json.loads(JSON_OUT.read_text(encoding="utf-8"))
        for key in ("triangulation", "bias_analysis"):
            if key in prior:
                facts[key] = prior[key]
    JSON_OUT.write_text(json.dumps(facts, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # ---- remove legacy 31-item xlsx sheets so the kit has one consistent format
    for k in range(1, N_RATERS + 1):
        p = OUT / f"rater_{k}.xlsx"
        if p.exists():
            p.unlink()

    # ---- blind check: the rater sheets must be empty and must not name a reference level
    for k in range(1, N_RATERS + 1):
        rows = list(csv.DictReader((OUT / f"rater_{k}.csv").open(encoding="utf-8-sig")))
        assert len(rows) == 7
        assert all(r["severity_grade"] == "" and r["certainty"] == "" and r["rationale"] == "" for r in rows)

    print(f"[kit] {len(DOSSIERS)} literature items; {N_RATERS} rater sheets (7 rows each)")
    print(f"[kit] blinded dossiers -> {OUT / 'evidence_dossiers_blinded.md'}")
    print(f"[kit] author-held key -> {OUT / 'adjudication_key.csv'} (do not circulate)")
    print(f"[kit] structured dossier -> {JSON_OUT}")
    print(f"[kit] anchors: {facts['anchors']}; certainty: {facts['certainty_distribution']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
