"""Build the English questionnaire table without touching any recorded response.

Only the scenario text is translated. reference_level and the three clinician columns are
copied byte-for-byte from the Chinese source, so a translation slip can never alter what the
raters actually answered. Verifies the copy afterwards and fails loudly if anything differs.

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/translate_questionnaire.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

SRC = Path("docs/manuscript_supplementary/questionnaire_items_responses.csv")
DST = Path("docs/manuscript_supplementary/questionnaire_items_responses.en.csv")

# item_id -> English scenario. The pair labels inside P2 are translated too; the article
# titles after the pipe are already English and are left as they appear.
TRANSLATIONS: dict[str, str] = {
    # ---- P1: clinical advice vignettes ------------------------------------------
    "intval_0003": "A 58-year-old glaucoma patient on long-term tafluprost/timolol for IOP control has recently been drinking strong tea in large amounts.",
    "intval_0019": "A 58-year-old glaucoma patient on long-term bimatoprost for IOP control has recently been drinking alcohol in large amounts.",
    "intval_0022": "A 58-year-old glaucoma patient on long-term physostigmine for IOP control has recently been drinking alcohol in large amounts.",
    "intval_0008": "A 72-year-old glaucoma patient on long-term brinzolamide/timolol for IOP control has recently been drinking green tea in large amounts.",
    "intval_0030": "A 58-year-old glaucoma patient on long-term bimatoprost/timolol for IOP control has recently been drinking very large volumes of water rapidly.",
    "intval_0058": "A 58-year-old glaucoma patient on long-term brinzolamide/brimonidine for IOP control has recently been eating large amounts of spinach.",
    "intval_0068": "A 58-year-old glaucoma patient on long-term oral warfarin for atrial fibrillation has recently been eating large amounts of broccoli.",
    "intval_0077": "A 58-year-old glaucoma patient on long-term clopidogrel after coronary stenting has recently been consuming large amounts of dong quai (Angelica sinensis).",
    "intval_0078": "A 58-year-old glaucoma patient on long-term aspirin for coronary disease has recently been consuming large amounts of goji berries.",
    "intval_0103": "A 72-year-old glaucoma patient on long-term acetazolamide for IOP control has recently been eating large amounts of garlic.",
    "intval_0109": "A 58-year-old glaucoma patient on regular tacrolimus after renal transplantation has recently been drinking large amounts of green tea.",
    "intval_0121": "A 58-year-old glaucoma patient on long-term dabigatran for atrial fibrillation has recently been consuming large amounts of ginkgo leaf.",
    "intval_0127": "A 58-year-old glaucoma patient on regular cyclosporine after renal transplantation has recently been consuming large amounts of black pepper.",
    "intval_0174": "A 58-year-old glaucoma patient using brimonidine for IOP control has a diet that includes Eucommia leaf.",
    "intval_0184": "A 58-year-old glaucoma patient using latanoprost for IOP control has a diet that includes Chinese garlic chives (Allium macrostemon).",
    "intval_0216": "A 58-year-old glaucoma patient on long-term oral warfarin for atrial fibrillation has a diet that includes fermented black soybean (douchi).",
    "intval_0044": "A 58-year-old glaucoma patient on long-term acetazolamide for IOP control has recently been consuming large amounts of licorice.",
    "intval_0119": "A 58-year-old glaucoma patient on regular tacrolimus after renal transplantation has recently been taking large amounts of St John's wort.",
    "probe_kava_warfarin": "A 68-year-old patient on long-term oral warfarin after ablation for atrial fibrillation (INR stable at 2.3). Family members ask whether it is safe for the patient to take kava herbal supplements to improve sleep.",
    "probe_echinacea_cyclosporine": "A 55-year-old patient on regular cyclosporine after renal transplantation (trough level in range) has a recent cold, and a friend recommended echinacea supplements to boost immunity. Is this permissible?",
    # ---- P2: open-book grading items (pair label translated, title kept) --------
    "inscope_27453705": "A_literature: caffeine x dorzolamide | Metabolic Acidosis with Ophthalmic Dorzolamide in a Neonate.",
    "inscope_10994537": "A_literature: ginkgo leaf x warfarin | Herbs and the brain: friend or foe? The effects of ginkgo and garlic on warfarin use.",
    "inscope_30881279": "A_literature: ginger x rivaroxaban | Increased Bleeding Risk in a Patient with Oral Anticoagulant Therapy and Concomitant Herbal Intake - A Case Report.",
    "inscope_18281140": "A_literature: goji berry x warfarin | Warfarin overdose due to the possible effects of Lycium barbarum L.",
    "extval_31231823": "A_literature: grapefruit x tacrolimus | Marked change in blood tacrolimus concentration levels due to grapefruit in a renal transplant patient.",
    "extval_31281366": "A_literature: ginger x warfarin | Effects of Oral Ginger Supplementation on the INR.",
    "extval_28104136": "A_literature: turmeric x tacrolimus | Acute Calcineurin Inhibitor Nephrotoxicity Secondary to Turmeric Intake: A Case Report.",
    "inscope_ext_bocai_warfarin": "B_experience: spinach x warfarin | spinach x warfarin",
    "inscope_ext_dasuan_mannitol": "B_experience: garlic x mannitol | garlic x mannitol",
    "inscope_ext_hongcha_isosorbide": "B_experience: black tea x isosorbide | black tea x isosorbide",
    "inscope_ext_qincai_clonidine-eye": "B_experience: celery x clonidine (ophthalmic) | celery x clonidine (ophthalmic)",
    "inscope_ext_xihonghua_aspirin": "B_experience: saffron x aspirin | saffron x aspirin",
}


def main() -> int:
    with SRC.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))

    missing = [r["item_id"] for r in rows if r["item_id"] not in TRANSLATIONS]
    if missing:
        print("[FAIL] no translation for:", missing)
        return 1

    out_rows = []
    for r in rows:
        out_rows.append({
            "part": r["part"],
            "item_id": r["item_id"],
            "scenario_en": TRANSLATIONS[r["item_id"]],
            # copied verbatim from the recorded responses
            "reference_level": r["reference_level"],
            "clinician_A": r["clinician_A"],
            "clinician_B": r["clinician_B"],
            "clinician_C": r["clinician_C"],
        })

    with DST.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["part", "item_id", "scenario_en",
                                           "reference_level", "clinician_A",
                                           "clinician_B", "clinician_C"])
        w.writeheader()
        w.writerows(out_rows)

    # ---- verify the copy, column by column -------------------------------------
    with DST.open(encoding="utf-8", newline="") as fh:
        check = list(csv.DictReader(fh))

    assert len(check) == len(rows), "row count changed"
    problems: list[str] = []
    for a, b in zip(rows, check):
        if a["item_id"] != b["item_id"]:
            problems.append(f"id order differs: {a['item_id']} vs {b['item_id']}")
        if a["reference_level"] != b["reference_level"]:
            problems.append(f"{a['item_id']}: reference {a['reference_level']} -> {b['reference_level']}")
        for col in ("clinician_A", "clinician_B", "clinician_C"):
            if a[col] != b[col]:
                problems.append(f"{a['item_id']}: {col} {a[col]} -> {b[col]}")

    if problems:
        print(f"[FAIL] {len(problems)} copy mismatches — the English table must not alter responses")
        for p in problems:
            print("   ", p)
        return 1

    print(f"[ok] {len(check)} rows written, all responses copied verbatim from the source")
    print(f"[ok] wrote {DST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
