# -*- coding: utf-8 -*-
"""Rebuild Supplementary S2 (rule–evidence map) from the existing cards plus the verified source
extraction.

Why: the Dose column read "not reported" for all 16 rules and several cards misdescribed their
sources. outputs/s2_evidence/extraction.json holds, per cited source, what the retrieved text
states (verbatim quotes verified against the saved source files); this script writes those facts
into the map without touching the extrapolation grades, which are the authors' to assign.

Fields not listed under OVERRIDES are carried over word for word from the current file.
Run from the project root:  .venv\\Scripts\\python.exe -X utf8 scripts/rebuild_s2_evidence_map.py
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
R = Path(".").resolve()
S2 = R / "docs/manuscript_supplementary/table_S2_rule_evidence_map.md"
EXTRACTION = R / "outputs/s2_evidence/extraction.json"
SHIP = R / "outputs/submission/supplementary/table_S2_rule_evidence_map.md"
METHOD = {"pubmed efetch abstract": "PubMed abstract", "pmc efetch fulltext": "PMC full text",
          "dailymed v2 xml": "DailyMed label", "none": "not retrieved"}

# ---------------------------------------------------------------- card fields
# "dose": summary-table Dose cell; "card_dose": the card's Dose row; others replace the row named.
OVERRIDES: dict[str, dict[str, str]] = {
    "caffeine_iop_monitoring": {
        "dose": "About 4 mg/kg/day habitual intake (≈3 cups of coffee for 70 kg); transient IOP rises after >180 mg (Yan 2024). Not modelled",
        "card_dose": "Yan 2024 gives habitual intake as about 4 mg/kg body weight per day (roughly three cups of coffee for a 70-kg adult) and reports transient IOP elevations after more than 180 mg of caffeine, judged unlikely to affect glaucoma progression; routine caffeine cessation is not recommended. Yoon 2019 and Perez 2019 state no amount; the AAO PPP page is not machine-retrievable. **No dose threshold is modelled**",
        "Species / route": "Human; **dietary oral** intake (coffee, strong tea); one trial cited by Yan 2024 used topical 1% caffeine eye drops. Not an ophthalmic-route interaction",
        "check": "Yan 2024 calls the IOP rise statistically significant but clinically insignificant, and Perez 2019 reports moderate intake of tea and coffee as *possibly protective* against glaucoma. The cited sources support a monitoring recommendation; none reports a clinically significant IOP rise from habitual intake.",
    },
    "alcohol_iop_fluctuation": {
        "dose": "By grams of alcohol: <10 g no significant change; 10–30 g lowers IOP by 1–4 mmHg; about 40 g by up to 6 mmHg (Stuart 2022). Not modelled",
        "card_dose": "Stuart 2022 reports acute effects by dose: a non-significant IOP reduction below 10 g, reductions of 1 to 4 mmHg at 10 to 30 g and up to 6 mmHg approaching 40 g; no dose–response meta-analysis was performed. The AAO PPP page is not machine-retrievable. **No dose threshold is modelled**",
    },
    "water_loading_iop_transient": {
        "dose": "AAO PPP only; text not machine-retrievable, so no volume was extracted. Not modelled",
        "card_dose": "The only citations are four AAO PPP passages, whose text could not be retrieved by machine for this map; no volume is extracted here. The water-loading provocation uses a defined volume in the literature; **the system models no volume**",
    },
    "glycyrrhizin_hypokalemia_cai": {
        "dose": "Drug side: acetazolamide 250 mg–1 g per 24 h; methazolamide 50–100 mg two or three times daily (labels). Liquorice dose not stated. Not modelled",
        "card_dose": "The labels give the drug doses (acetazolamide 250 mg to 1 g per 24 hours for glaucoma; methazolamide 50 to 100 mg two or three times daily) and no glycyrrhizin or liquorice amount. **No dose threshold is modelled**",
    },
    "oxalate_stone_risk_cai": {
        "dose": "Acetazolamide label 250 mg–1 g per 24 h; in Au 2016 daily dose was unrelated to stone formation (OR 0.95, 95% CI 0.86–1.05). Not modelled",
        "Direct evidence": "Au 2016 *J Neuro-Ophthalmol*: a registry-based **case–control study** of acetazolamide-treated idiopathic intracranial hypertension (19 stone cases, 40 controls); acetazolamide SPL, which lists renal stones among adverse reactions",
        "Species and route": "Human; case–control study of acetazolamide-treated IIH patients; the abstract states no route, the label covers oral tablets",
        "card_dose": "Mean daily acetazolamide dose was analysed as a continuous variable and was **not** related to stone formation (OR 0.95, 95% CI 0.86–1.05); the abstract states no route. The label gives 250 mg to 1 g per 24 hours for glaucoma. **No dose threshold is modelled**",
        "check": "An earlier description called Au 2016 a case series that reported doses; it is a case–control study and found no dose relationship. The additive-risk claim therefore rests on the label warning, not on a dose–response.",
    },
    "vitamin_k_warfarin_surgery": {
        "dose": "Warfarin dose individualised to INR (target 2.5; range 2.0–3.0); increased vitamin K intake lowers INR response; no dietary threshold (label). Not modelled",
        "card_dose": "The label individualises the warfarin dose to INR (target 2.5, range 2.0–3.0 for venous thromboembolism), lists increased vitamin K intake as a factor that lowers INR response and states no dietary threshold. **No dose threshold is modelled**",
        "check": "The advice to keep vitamin K intake consistent, quoted in an earlier version of this card, is not in the retrieved label sections; the label's statement is that increased vitamin K intake lowers INR response.",
    },
    "antiplatelet_herb_bleeding": {
        "dose": "Goji juice for 4 days before admission, quantity not stated (case report); no dose in the review. Not modelled",
        "card_dose": "The case report gives duration only (goji juice for four days before admission; quantity not stated) and the systematic review states no dose. **No dose threshold is modelled**",
    },
    "hypotensive_food_additive": {
        "dose": "Aged garlic extract 240, 480 or 960 mg/day for 12 weeks; 480 mg/day lowered systolic BP by 11.8 mmHg vs placebo (RCT). Not modelled",
        "card_dose": "Ried 2012: 240, 480 or 960 mg aged garlic extract daily for 12 weeks (0.6, 1.2 or 2.4 mg S-allylcysteine); 480 mg per day was the lowest dose with a significant effect (systolic BP −11.8 ± 5.4 mmHg versus placebo). Ried 2016 gives no dose in its abstract. **No dose threshold is modelled**",
    },
    "grapefruit_cyp3a4_oral_bb": {
        "dose": "No numerical amount in any cited source; effect depends on furanocoumarin content and volume of juice. Not modelled",
        "card_dose": "None of the three cited sources gives a numerical amount; the effect is described as depending on furanocoumarin and flavonoid concentrations and on the volume of juice consumed. **No dose threshold is modelled**",
        "Gap": "**Oral-to-topical extrapolation would be a genuine error here, and the system does not perform it.** The mechanism is intestinal, the rule requires an oral β-blocker, none is registered, and the rule reaches 0 pairs",
    },
    "green_tea_juice_pgp_oatp": {
        "dose": "Mice: tacrolimus 1 mg/kg IP, extract 100 mg/kg SC; cells: FK506 50 µM, extract 6.25–25 µg/ml. No human dose",
        "Mechanism claimed": "P-gp/OATP-modulating foods alter the exposure of narrow-therapeutic-index immunosuppressants. The rule's food flag `pgp_oatp_modulating_food` is carried by three registry entries — grapefruit, strong tea and green tea; the two citations and the grade shown describe the green-tea arm only",
        "Species and route": "Mouse (n = 20): extract 100 mg/kg by **subcutaneous** injection; LLC-PK1 cell culture. No oral human exposure studied",
        "card_dose": "Animal: tacrolimus 1 mg/kg IP, green tea extract 100 mg/kg SC. Cell culture: FK506 50 µM (41.1 µg/ml) with extract 6.25, 12.5 and 25 µg/ml. **No human dose or route**",
        "Gap": "**The rule's claim is not supported by its citations.** Neither study addresses P-gp or OATP, both report a *protective* direction (green tea reduces tacrolimus nephrotoxicity or cytotoxicity), and the animal dose was not oral. The severity basis is restated as general transporter modulation in a narrow-therapeutic-index immunosuppressant context; the rule reaches 6 in-registry pairs and fired on one of the 31 external items (grapefruit–tacrolimus, PMID 31231823, in all five runs, at its design severity MEDIUM), which the arbiter raised to HIGH",
    },
    "turmeric_cyp3a4_immunosuppressant": {
        "dose": "No dose stated in the cited review's abstract. Not modelled",
        "Evidence directness": "direct (human pharmacokinetic review; label retained, see card Evidence check)",
        "card_dose": "The cited review states no dose in its abstract. **No dose threshold is modelled**",
        "check": "The review's abstract names cardiovascular drugs, antidepressants, anticoagulants, antibiotics, chemotherapeutic agents and antihistamines as the concomitant drugs studied — immunosuppressants are not among them — and states that only one clinical trial proved a significant alteration, indicating the need for further human studies. **The grade-A label assigned to this rule in this revision is not supported by this source; the grade is retained as a catalogue attribute and the limitation is stated here.**",
    },
    "tyramine_maoi_context": {
        "dose": "No numerical dose; recommendations rest on the amine content of foods. Two of three records have no abstract. Not modelled",
        "card_dose": "Brown 1989 gives no numerical dose (recommendations rest on the amine content of foods); the PubMed records for Gillman 2017 and Horwitz 1964 carry no abstract. **No dose threshold is modelled**",
    },
    "tannin_chelation_oral": {
        "dose": "Drug side: acetazolamide 250 mg–1 g per 24 h (label). Tea or tannin dose not stated. Not modelled",
        "card_dose": "The acetazolamide label gives 250 mg to 1 g per 24 hours and documents one gastrointestinal-absorption interaction, with primidone; it says nothing about tea, tannins or polyphenols. Teng 2019 states no dose. **No dose threshold is modelled**",
        "check": "Teng 2019 reviews the low oral bioavailability of polyphenols themselves; its abstract does not address chelation of co-administered drugs. The chelation mechanism is therefore not evidenced by the retrieved text of either citation.",
    },
    "sjw_cyp3a4_pgp_induction": {
        "dose": "No clinically relevant interaction up to 1 mg hyperforin per day in transplant patients (Nicolussi 2020). Not modelled",
        "card_dose": "Nicolussi 2020 states a threshold: no clinically relevant pharmacokinetic interactions with low-hyperforin extracts at up to 1 mg hyperforin per day; Soleymani 2017 gives no dose. **No dose threshold is modelled**",
    },
    "ginkgo_anticoag_bleeding": {
        "dose": "No dose reported in either source. Not modelled",
        "card_dose": "Neither Mai 2025 (prescription records) nor Bone 2008 reports a ginkgo dose. **No dose threshold is modelled**",
        "check": "Bone 2008's abstract states that controlled studies consistently indicate no significant effect on haemostasis; Mai 2025 is a retrospective prescription study (2,647 prescriptions) with a bleeding odds ratio close to the null (1.08, 95% CI 1.04–1.11).",
    },
    "piperine_pgp_cyp3a4_inhibition": {
        "dose": "PBPK simulation: piperine 20 mg/day for 7 days; in-vitro IC50 15.5 µM and 74.1 µM. Not modelled",
        "card_dose": "Lin 2024 simulates oral piperine 20 mg per day for 7 days; Bhardwaj 2002 gives in-vitro values only (IC50 15.5 µM for digoxin transport and 74.1 µM for cyclosporine transport). **No dose threshold is modelled**",
    },
}
COLS = ["rule_id", "Interaction class", "Mechanism claimed", "Direct evidence", "Species and route",
        "Dose", "Ophthalmic applicability", "Evidence directness", "Extrapolation grade", "Gap"]

# Card-row-only replacements: applied to the per-rule card table but never to the summary map row
# (whose short cells for the same field name must stay as they are).
CARD_OVERRIDES: dict[str, dict[str, str]] = {
    "oxalate_stone_risk_cai": {
        "Species / route": "Human; a case–control study of acetazolamide-treated IIH patients; the abstract states no route, the label covers oral tablets",
    },
    "green_tea_juice_pgp_oatp": {
        "Extrapolation grade": "**D for the green-tea arm — mechanistic inference only**; the grade is not a statement about the grapefruit–tacrolimus arm, which has case-level human evidence outside the rule's citations",
    },
}


def cell(s: str) -> str:
    return s.replace("|", "/").strip()


def main() -> int:
    text = S2.read_text(encoding="utf-8")
    lines = text.splitlines()

    # ---- summary-of-grades table (kept as is)
    a = lines.index("## 1. Summary of grades")
    b = lines.index("## 2. Per-rule map")
    grades_block = "\n".join(l for l in lines[a:b] if l.strip()).rstrip()
    grades_block = re.sub(r"^\| Grade \| Rules \| Count \|.*?(\n\|.*?)+", "", grades_block, flags=re.S).strip()
    grades_table = "| Grade | Rules | Count |\n|---|---|---|\n" + "\n".join(
        l for l in lines[a:b] if re.match(r"^\| [ABCD] \|", l)).rstrip()

    # ---- main table rows
    rows: dict[str, list[str]] = {}
    order: list[str] = []
    for l in lines:
        if l.startswith("| `") and l.count("|") == len(COLS) + 1:
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            rid = c[0].strip("`")
            c[0] = f"``{rid}``"
            rows[rid] = c
            order.append(rid)
    assert sorted(rows) == sorted(OVERRIDES), "overrides must cover exactly the 16 rules"

    # ---- cards: one block per "### `rule`" heading; take the first table in each block
    cards: dict[str, tuple[str, list[tuple[str, str]]]] = {}
    blocks = re.split(r"(?m)^(?=### `)", text)
    for blk in blocks:
        first = blk.splitlines()[0]
        m = re.match(r"### `([a-z0-9_]+)` — (.*)$", first)
        if not m:
            continue
        fields = []
        for l in blk.splitlines():
            if l.startswith("| ") and not l.startswith("| Field |") and not l.startswith("|---"):
                k, _, v = l.strip().strip("|").partition("|")
                k = k.strip()
                if k.startswith("Evidence check"):
                    continue  # re-appended once from OVERRIDES below
                if k not in {"Mechanism claimed", "Direct evidence", "Species / route", "Dose",
                             "Ophthalmic applicability", "Extrapolation grade", "Gap", "Pairs covered"}:
                    break  # first table only; later sections start with a different first column
                fields.append((k, v.strip()))
            elif fields:
                break
        cards[m.group(1)] = [first, fields]
    assert len(cards) == 16 and all(len(v[1]) >= 7 for v in cards.values()), {k: len(v[1]) for k, v in cards.items()}

    out: list[str] = [
        "# Supplementary S2. Rule–evidence map", "",
        "> **Purpose.** For each of the 16 rules this map gives the mechanism claimed, the direct "
        "evidence, the species and administration route of the supporting studies, the dose where a "
        "source reports one, ophthalmic applicability, an extrapolation grade and the gap that remains.", "",
        "> **How the values were obtained (2026-12-08).** Of the 38 cited records, 32 were retrieved "
        "and read: 19 as PubMed abstracts, 8 as PubMed Central full texts and 5 as DailyMed label "
        "sections. The six passages of the AAO Preferred Practice Pattern are not openly retrievable "
        "by machine and are marked *not retrieved*. Section 3 lists, record by record, what each "
        "source states; where a source is silent the entry says *not stated*. Nothing is inferred, "
        "converted or supplied from memory.", "",
        "> **Extrapolation grades**",
        "> - **A** — direct clinical evidence in the same route context (ophthalmic or the exact co-medication class)",
        "> - **B** — direct clinical evidence in a different but adjacent route/context",
        "> - **C** — indirect evidence: animal or in-vitro mechanism, or human evidence for a related substrate",
        "> - **D** — mechanistic inference only; no study establishes the claimed interaction in humans", "",
        "---", "",
    ]

    out += ["## 1. Summary of grades", "", grades_table, "",
            "**Eight rules carry extrapolation grade C or D; by the per-rule *Evidence directness* "
            "entries in the map below, eleven rest wholly or partly on indirect or mechanistic "
            "evidence** — the seven grade-C–D rules other than `tyramine_maoi_context` plus four "
            "rules graded A or B (`glycyrrhizin_hypokalemia_cai`, `oxalate_stone_risk_cai`, "
            "`antiplatelet_herb_bleeding`, `piperine_pgp_cyp3a4_inhibition`), whose evidence is "
            "indirect for the combination, for the other herbs of the class, or mechanistic only; "
            "`tyramine_maoi_context` is graded D for reachability, not evidence quality.",
            "The A–D scale is introduced in this revision as a documentation label; it is not a field "
            "of the shipped rule file, whose severity values are unchanged. Where re-reading a cited "
            "source showed that the source supports less than the card first stated, this is recorded "
            "under *Evidence check* on the card; the re-read did not alter any grade assigned in "
            "Table 2 of the paper.", "",
            "---", "", "## 2. Per-rule map", ""]

    out.append("| " + " | ".join(COLS) + " |")
    out.append("|" + "---|" * len(COLS))
    for rid in order:
        c = list(rows[rid])
        ov = OVERRIDES[rid]
        c[COLS.index("Dose")] = ov["dose"]
        for k, v in ov.items():
            if k in COLS:
                c[COLS.index(k)] = v
        out.append("| " + " | ".join(c[0] if i == 0 else cell(x) for i, x in enumerate(c)) + " |")
    out += ["", "Column 6 is a summary; the verbatim statement of each source is in Section 3.", ""]

    for rid in order:
        heading, fields = cards[rid]
        ov = OVERRIDES[rid]
        out += [heading, "", "| Field | Content |", "|---|---|"]
        seen = set()
        card_ov = CARD_OVERRIDES.get(rid, {})
        for k, v in fields:
            if k == "Dose":
                v = ov["card_dose"]
            elif k in card_ov:
                v = card_ov[k]
            elif k in ov:
                v = ov[k]
            out.append(f"| {k} | {cell(v)} |")
            seen.add(k)
        if "Dose" not in seen:
            out.append(f"| Dose | {cell(ov['card_dose'])} |")
        if ov.get("check"):
            out.append(f"| Evidence check (source re-read 2026-12-08) | {cell(ov['check'])} |")
        out.append("")

    # ---- section 3: what each cited source states
    objs = json.loads(EXTRACTION.read_text(encoding="utf-8"))
    out += ["---", "", "## 3. What each cited source states", "",
            "One row per cited record, in the order of Appendix A of the main text. Entries are "
            "transcribed from the retrieved text; *not stated* means the retrieved text is silent and "
            "*not retrieved* that no text could be obtained.", "",
            "| Rule | Record | Retrieved as | Design | Population | Route as stated | Dose as stated |",
            "|---|---|---|---|---|---|---|"]
    for i, o in enumerate(objs, 1):
        rec = ("PMID " + str(o["pmid"])) if o.get("pmid") else (o.get("doi_or_url") or "")
        g = lambda k: str(o.get(k) or "not stated")
        out.append("| `%s` | %s | %s | %s | %s | %s | %s |" % (
            cell(o["rule_id"]), cell(rec), METHOD.get(o.get("method") or "none", o.get("method")),
            cell(g("design")), cell(g("species_or_population")), cell(g("intervention_and_route_as_stated")),
            cell(g("dose_as_stated"))))
    n_ret = sum(1 for o in objs if (o.get("method") or "none") != "none")
    out += ["", f"Retrieved: {n_ret} of {len(objs)} records.", ""]

    out += ["---", "",
            "## 4. What this map does not fix", "",
            "Three limits remain, and they are stated rather than resolved:", "",
            "1. **Dose–exposure–outcome relationships.** Doses are now recorded where a source reports "
            "one, but they are the doses of the source studies, mostly of the drug rather than of the "
            "food, and the system models no dose: culinary and supplement exposures share a grade. "
            "For four rules (water loading; the liquorice arm of the hypokalaemia rule; the tea arm of "
            "the tannin rule; grapefruit) no amount is stated in any retrieved source.",
            "2. **Per-herb evidence inside class-flag rules.** `antiplatelet_herb_bleeding` covers goji, "
            "danshen, ginger, turmeric and saffron under one flag, but case-level evidence exists for "
            "goji only; `green_tea_juice_pgp_oatp` covers grapefruit, strong tea and green tea under "
            "one food flag, and its two citations describe the green-tea arm only. These are "
            "class-level extrapolations.",
            "3. **Probability of the outcome.** No rule carries an incidence estimate, so a HIGH with a "
            "rare outcome and a HIGH with a common one are indistinguishable in the output.", "",
            "Two further points came out of re-reading the sources and are recorded on the cards: for "
            "the green-tea rule the cited studies do not test the claimed transporter mechanism, and "
            "for the turmeric rule the cited review does not name immunosuppressants among the drugs "
            "studied.", ""]
    new = "\n".join(out)
    assert new.count("### `") == 16 and len(order) == 16
    assert "murine" in new.lower() and "food–disease" in new
    S2.write_text(new, encoding="utf-8")
    shutil.copy2(S2, SHIP)
    print(f"[S2] rebuilt: {len(order)} rules, {len(objs)} source records ({n_ret} retrieved), {len(new.split())} words")
    left = [rid for rid in order if OVERRIDES[rid]["dose"].lower().startswith("not reported")]
    print("[S2] Dose cells still 'not reported':", left or "none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
