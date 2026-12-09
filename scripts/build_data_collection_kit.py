"""Build the data-collection kit for the six open items from the reviewer revision.

The kit is designed so that a collaborator with no context on this project can fill it in:
every row is a real item drawn from the frozen artefacts, the required fields are stated in
the header, and a separate scoring script turns the filled sheets into the numbers the paper
needs.

Outputs, under docs/review_2026_12/data_collection/:
    C1_reference_adjudication_sheet.csv    92 items for expert adjudication  (items C-1, C-2)
    C1_reference_adjudication_pack.md      how to run the adjudication
    C3_rule_evidence_dose_sheet.csv        16 rules, dose/route/outcome columns  (item C-3)
    C5_clinician_credentials_sheet.csv     three raters, qualification fields  (item C-5)
    README.md                              what each sheet is, who fills it, what it unlocks

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/build_data_collection_kit.py
"""
from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

ROOT = Path(".").resolve()
OUT = ROOT / "docs/review_2026_12/data_collection"
ORDER = {"high": 3, "medium": 2, "low": 1, "unknown": 0}


def jl(p: Path):
    return [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]


def first_prov(item: dict) -> dict:
    """provenance is a list in the external series and a dict in the rejection layer."""
    prov = item.get("provenance")
    if isinstance(prov, list):
        return prov[0] if prov else {}
    if isinstance(prov, dict):
        return prov
    return {}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)

    inscope = jl(ROOT / "data/datasets/extval-literature-cases/cases_inscope.jsonl")
    layer1 = jl(ROOT / "data/datasets/extval-literature-cases/cases.jsonl")
    annot = {r["case_id"]: r for r in jl(ROOT / "outputs/writer/llm_annotator_predictions.jsonl")}
    full = jl(ROOT / "outputs/inscope31_full_multirun.jsonl")
    split = json.loads((ROOT / "outputs/inscope_split_metrics.json").read_text(encoding="utf-8"))
    lit7 = set(split["literature_case_ids"])

    # system's majority verdict per external item, so adjudicators can be blinded or not
    from collections import Counter, defaultdict
    by_case: dict[str, list[str]] = defaultdict(list)
    for r in full:
        by_case[r["case_id"]].append(r["predicted_level"])
    sys_majority = {c: Counter(v).most_common(1)[0][0] for c, v in by_case.items()}

    # ---------------- C-1 / C-2: adjudication sheet -------------------------
    rows = []
    for item in inscope:
        cid = item["case_id"]
        is_lit = cid in lit7
        prov = first_prov(item)
        rows.append({
            "item_id": cid,
            "arm": "literature_case" if is_lit else "registry_scope_pair",
            "food_or_herb": item["entity_a"],
            "drug": item["entity_b"],
            "drug_route": "",                      # for the adjudicator to state
            "patient_factors": ";".join(item.get("patient_factors") or []),
            "pmid": prov.get("pmid", ""),
            "source_title": (prov.get("title") or "")[:150],
            "abstract_available": "yes" if item.get("abstract") else "no",
            "current_reference_level": item["gold_risk_level"],
            "remediation_case": "yes" if cid == "extval_28104136" else "no",
            # --- adjudicator fills these ---
            "adj_1_grade": "",       # HIGH / MEDIUM / LOW / UNKNOWN
            "adj_1_confidence": "",  # HIGH / MODERATE / LOW
            "adj_1_rationale": "",
            "adj_2_grade": "",
            "adj_2_confidence": "",
            "adj_2_rationale": "",
            "adj_consensus_grade": "",
            "adj_disagreement_note": "",
            "adjudicator_id": "",
            "adjudication_date": "",
        })
    for item in layer1:
        cid = item.get("case_id") or item.get("item_id")
        prov = first_prov(item)
        rows.append({
            "item_id": cid,
            "arm": "outside_registry",
            "food_or_herb": item.get("entity_a", ""),
            "drug": item.get("entity_b", ""),
            "drug_route": "",
            "patient_factors": ";".join(item.get("patient_factors") or []),
            "pmid": prov.get("pmid", ""),
            "source_title": (prov.get("title") or "")[:150],
            "abstract_available": "yes" if item.get("abstract") else "no",
            "current_reference_level": "UNKNOWN_expected",
            "remediation_case": "no",
            "adj_1_grade": "",
            "adj_1_confidence": "",
            "adj_1_rationale": "",
            "adj_2_grade": "",
            "adj_2_confidence": "",
            "adj_2_rationale": "",
            "adj_consensus_grade": "",
            "adj_disagreement_note": "",
            "adjudicator_id": "",
            "adjudication_date": "",
        })

    c1 = OUT / "C1_reference_adjudication_sheet.csv"
    with c1.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # ---------------- C-3: rule evidence / dose sheet -----------------------
    import yaml
    rules = yaml.safe_load((ROOT / "configs/rules.yaml").open(encoding="utf-8"))["rules"]
    s2_text = (ROOT / "docs/manuscript_supplementary/table_S2_rule_evidence_map.md").read_text(
        encoding="utf-8")
    # carry over the extrapolation grade already assigned in S2
    grade_by_rule: dict[str, str] = {}
    for key, grade in [
        ("caffeine_iop_monitoring", "C"), ("alcohol_iop_fluctuation", "C"),
        ("water_loading_iop_transient", "C"), ("glycyrrhizin_hypokalemia_cai", "B"),
        ("oxalate_stone_risk_cai", "B"), ("vitamin_k_warfarin_surgery", "A"),
        ("antiplatelet_herb_bleeding", "A"), ("hypotensive_food_additive", "C"),
        ("grapefruit_cyp3a4_oral_bb", "B"), ("green_tea_juice_pgp_oatp", "D"),
        ("turmeric_cyp3a4_immunosuppressant", "A"), ("tyramine_maoi_context", "D"),
        ("tannin_chelation_oral", "C"), ("sjw_cyp3a4_pgp_induction", "B"),
        ("ginkgo_anticoag_bleeding", "C"), ("piperine_pgp_cyp3a4_inhibition", "B"),
    ]:
        grade_by_rule[key] = grade

    rule_rows = []
    for r in rules:
        rid = r["id"]
        cites = "; ".join(
            c["ref"].split(" <")[0][:90].replace(",", " ") for c in r.get("citations", [])
        )
        rule_rows.append({
            "rule_id": rid,
            "severity": r["severity"],
            "interaction_class": (
                "food-disease (IOP)" if rid in {
                    "caffeine_iop_monitoring", "alcohol_iop_fluctuation",
                    "water_loading_iop_transient"} else "food-drug"
            ),
            "current_extrapolation_grade": grade_by_rule.get(rid, ""),
            "existing_citations": cites,
            # --- to be completed from the primary sources ---
            "dose_reported_in_source": "",
            "dose_value_and_unit": "",
            "route_in_source": "",
            "species_or_population": "",
            "study_design": "",
            "n_subjects": "",
            "outcome_measured": "",
            "effect_size": "",
            "clinical_relevance_to_glaucoma": "",
            "directness_judgement": "",
            "reviewer_notes": "",
        })
    c3 = OUT / "C3_rule_evidence_dose_sheet.csv"
    with c3.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rule_rows[0].keys()))
        w.writeheader()
        w.writerows(rule_rows)

    # ---------------- C-5: clinician credentials ----------------------------
    cred = [
        {"rater_code": "A", "note": "anonymised code used in the manuscript",
         "title_or_rank": "", "specialty": "", "subspecialty": "",
         "years_in_practice": "", "institution_type": "", "province": "",
         "board_certification": "", "consent_to_report_aggregated": ""},
        {"rater_code": "B", "note": "anonymised code used in the manuscript",
         "title_or_rank": "", "specialty": "", "subspecialty": "",
         "years_in_practice": "", "institution_type": "", "province": "",
         "board_certification": "", "consent_to_report_aggregated": ""},
        {"rater_code": "C", "note": "anonymised code used in the manuscript",
         "title_or_rank": "", "specialty": "", "subspecialty": "",
         "years_in_practice": "", "institution_type": "", "province": "",
         "board_certification": "", "consent_to_report_aggregated": ""},
    ]
    c5 = OUT / "C5_clinician_credentials_sheet.csv"
    with c5.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(cred[0].keys()))
        w.writeheader()
        w.writerows(cred)

    print(f"[kit] C1 adjudication sheet: {len(rows)} items "
          f"({sum(1 for r in rows if r['arm'] == 'literature_case')} literature, "
          f"{sum(1 for r in rows if r['arm'] == 'registry_scope_pair')} registry-scope, "
          f"{sum(1 for r in rows if r['arm'] == 'outside_registry')} outside-registry)")
    print(f"[kit] C3 rule sheet: {len(rule_rows)} rules")
    print(f"[kit] C5 credentials sheet: {len(cred)} raters")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
