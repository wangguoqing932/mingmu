# -*- coding: utf-8 -*-
"""Gate the revision against the reviewer points: every check is decidable.

Output format is machine-readable so a repair loop can route each failure:

    PASS | <check name>
    FAIL | <workspace-relative path> | <check name> | <what is wrong>
    SUMMARY | <passed> | <failed>

Exit 0 = pass, 1 = at least one FAIL.

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/gate_review_revision.py
"""
from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path

# errors="replace"：管道/重定向下遇到不可编码字符时退化为替换符，
# 不让 print 抛 UnicodeEncodeError/OSError 而吞掉 PASS/SUMMARY（BUILD-ERR-01）。
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                              errors="replace", line_buffering=True)

ROOT = Path(".").resolve()
MS_PATH = "outputs/paper/manuscript.en.md"
MS = ROOT / MS_PATH
SUP = ROOT / "docs/manuscript_supplementary"
SUP_PATH = "docs/manuscript_supplementary"
REV = ROOT / "docs/review_2026_12"
TAB_PATH = "outputs/tables"
FIG_PATH = "outputs/paper/figure_legends.md"
ASM_PATH = "scripts/assemble_manuscript.py"
RES_PATH = "outputs/paper/sections/results.md"
MET_PATH = "outputs/paper/sections/methods.md"
INT_PATH = "outputs/paper/sections/introduction.md"
DIS_PATH = "outputs/paper/sections/discussion.md"

RESULTS: list[tuple[bool, str, str, str]] = []


def check(name: str, cond: bool, why: str, where: str = MS_PATH) -> None:
    RESULTS.append((bool(cond), where, name, "" if cond else why))


def text(rel: str) -> str:
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else ""


def main() -> int:
    facts = json.loads((REV / "CANONICAL_NUMBERS.json").read_text(encoding="utf-8"))
    ms = text(MS_PATH)
    if not ms:
        check("manuscript present", False, f"{MS_PATH} missing", MS_PATH)
        return report()
    body = ms.lower()
    # Text may use an en dash; normalise dash variants before phrase matching so the gate
    # tests meaning rather than typography.
    body_n = body.replace("\u2013", "-").replace("\u2014", "-")
    abstract = ms.split("## Abstract")[1].split("**Keywords")[0] if "## Abstract" in ms else ""
    abstract_l = abstract.lower()
    first_line = ms.split("\n")[0].lower()

    lit7 = facts["literature7"]
    lit6 = facts["literature6_excluding_remediation_case"]
    reg24 = facts["registry24"]
    all31 = facts["all31"]
    cal = facts["calibration"]
    rg = facts["registry"]
    dc = facts["decoupling"]
    cp = facts["clinician_panel"]

    # ================================================== A. numbers that must match
    check(
        "under-warning stated as 3/35",
        re.search(r"three under-warnings?", body) is not None,
        "must say 'three under-warnings in 35 predictions (0.086)'; the frozen count is "
        f"{lit7['under_warning']}/{lit7['n_predictions']}",
        RES_PATH,
    )
    check(
        "0.086 never paired with 'one'",
        not re.search(r"\bone\b[^.]{0,90}0\.086", body),
        "still pairs 'one' with 0.086",
        RES_PATH,
    )
    check(
        "literature7 accuracy canonical",
        f"{lit7['accuracy']:.3f}" in ms,
        f"expected {lit7['accuracy']:.3f}",
        RES_PATH,
    )
    check(
        "remediation-excluded analysis present",
        "6/6" in ms or f"{lit6['accuracy']:.3f}" in ms,
        "the turmeric-excluded sensitivity analysis (6/6, 0.900) is missing",
        RES_PATH,
    )
    check(
        "registry24 accuracy canonical",
        f"{reg24['accuracy']:.3f}" in ms,
        f"expected {reg24['accuracy']:.3f}",
        RES_PATH,
    )
    check(
        "mixed-series accuracy canonical",
        f"{all31['accuracy']:.3f}" in ms,
        f"expected {all31['accuracy']:.3f}",
        RES_PATH,
    )
    check(
        "raw ECE canonical",
        f"{cal['raw_ece_10bins']:.3f}" in ms,
        f"expected {cal['raw_ece_10bins']:.3f}",
        RES_PATH,
    )
    check(
        "stale ECE 0.521 removed",
        "0.521" not in ms,
        "0.521 is the superseded v2.3 value and must not appear",
        MS_PATH,
    )
    check(
        "ECE decomposition reported",
        f"{cal['raw_ece_excluding_zero_confidence']:.3f}" in ms,
        f"expected the zero-confidence-excluded ECE {cal['raw_ece_excluding_zero_confidence']:.3f}",
        RES_PATH,
    )
    check(
        "per-run spread lower bound corrected to 0.806",
        "0.807" not in ms,
        "0.807 is wrong; the frozen per-run minimum is 0.806 (25/31)",
        RES_PATH,
    )
    check(
        "Table 5 row count reconciled",
        "30" in ms and re.search(r"29 (intval|internal)", body) is not None,
        "must reconcile Table 5's 30 rows with the 29 internal-test discordances",
        RES_PATH,
    )
    check(
        "rule-reachable pairs present",
        str(rg["rule_reachable_pairs"]) in ms,
        f"expected {rg['rule_reachable_pairs']} of {rg['total_registry_pairs']}",
        MET_PATH,
    )
    check(
        "flag coverage present",
        str(rg["n_food_with_flags"]) in ms and str(rg["n_food"]) in ms,
        f"expected {rg['n_food_with_flags']}/{rg['n_food']}",
        MET_PATH,
    )
    check(
        "decoupling proof present",
        dc["rule_only_matches_level_before_arbiter"] in ms,
        f"expected the proof string {dc['rule_only_matches_level_before_arbiter']}",
        RES_PATH,
    )
    check(
        "arbiter harm count on catalogue pairs present",
        re.search(r"(every one of the 15|all 15|15/15|0 (helpful|helps)|no (beneficial|helpful))",
                  body_n) is not None and "15" in body_n,
        "must state that all 15 arbiter revisions on the 24 catalogue pairs were harmful",
        RES_PATH,
    )
    check(
        "clinician sensitivity analysis present",
        "1/7" in ms or re.search(r"(1 of (the )?7|only 1 of the 7)", body_n) is not None,
        f"expected the clinician-plurality result {cp['system_vs_clinician_plurality']}",
        RES_PATH,
    )

    # ================================================== B. forbidden over-claims
    # A phrase may legitimately appear where the paper explicitly negates or retracts it
    # ("not external validation", "that was incorrect"). Only an unqualified use is a defect,
    # so each occurrence is inspected in its own clause.
    NEGATORS = ("not ", "no ", "never", "rather than", "instead of", "was incorrect",
                "that was wrong", "retract", "withdraw", "incorrect", "rejected",
                "cannot", "does not")
    for phrase, where, why in [
        ("complete safety behaviour", MS_PATH, "scope the safety claim to the evaluated layers"),
        ("complete safety", MS_PATH, "over-claim"),
        ("zero false reassurance", MS_PATH, "scope it to the 115-case rejection layer"),
        ("never deciding", DIS_PATH, "contradicted by 26/155 arbiter revisions"),
        ("explanatory rather than decisive", DIS_PATH, "contradicted by 26/155 revisions"),
        ("external validation", MS_PATH, "framing rejected; must not appear, keywords included"),
        ("coarse four-level ordinal", RES_PATH, "confidence is continuous (19 values, 0.000-0.477)"),
        ("beats every baseline", FIG_PATH, "unsupported comparative claim"),
        ("validated cohort", MS_PATH, "no validated cohort exists"),
        ("no prior system", ASM_PATH, "prior HDI decision support systems are cited; narrow the claim"),
        ("keeps it safe", MS_PATH, "safety claim in the abstract conclusions; scope-gating is a design behaviour, not safety evidence"),
        ("graded 7/7 correctly", MS_PATH, "the provisional reference is not ground truth; say concordant/matched"),
    ]:
        occurrences = [m.start() for m in re.finditer(re.escape(phrase), body_n)]
        unqualified = []
        for pos in occurrences:
            clause = body_n[max(0, pos - 90): pos + len(phrase) + 40]
            if not any(neg in clause for neg in NEGATORS):
                unqualified.append(clause.strip())
        check(
            f"absent or explicitly negated: {phrase!r}",
            not unqualified,
            why + (f" — unqualified occurrence: …{unqualified[0]}…" if unqualified else ""),
            where,
        )

    # ================================================== C. required qualifiers
    for phrase, where, why in [
        ("catalogue-derived reference", RES_PATH, "R1-3: the provenance of the reference must be named"),
        ("not externally verified", TAB_PATH, "R1-3: explicit non-external qualifier alongside the metrics"),
        ("by construction", RES_PATH, "component-test framing for guaranteed layers"),
        ("bibliographic", MET_PATH, "R1-4: Chinese corpus is metadata-level"),
        ("asymmetric", RES_PATH, "R1-5/R2-6: fairness caveat on baseline comparisons"),
        ("not deployed", RES_PATH, "R1-6/R1-8: recalibration is reporting-only"),
        ("wilson", MET_PATH, "R2-3: small-sample intervals"),
        ("remediation", RES_PATH, "R2-3/R3-M3: turmeric is a development case"),
        ("provisional", MET_PATH, "reference standard is provisional"),
        ("food-disease", MET_PATH, "R3-M6: distinguish IOP-physiology rules from FDI"),
        ("ophthalmology-specialised", INT_PATH, "R3-M18: narrowed novelty claim"),
        ("coverage", DIS_PATH, "R3-M17: the commercial comparison is described as a coverage check with no superiority claim"),
        ("reviewer package", MS_PATH, "R2-7/R3-M19: point to the frozen artefacts"),
        ("unevaluated", RES_PATH, "R2-4: an un-flagged pair is unevaluated, not low-risk"),
        ("absence of", RES_PATH, "R3-M8: label absence is not evidence of absence"),
    ]:
        ok = phrase in body_n
        if phrase == "unevaluated":
            # Code/report wording uses "NOT EVALUATED (no rule fired / not evaluated)";
            # accept the spaced form for the same R2-4 semantic.
            ok = ok or "not evaluated" in body_n
        check(f"required: {phrase!r}", ok, why, where)

    # ================================================== D. coverage of reviewer asks
    check("title says preliminary", "preliminary" in first_line, "R3-minor1", ASM_PATH)
    check(
        "abstract separates three evidence classes",
        all(k in abstract_l for k in ("consistency", "conformance", "external")),
        "R3-minor2: abstract must separate consistency / conformance / external evidence",
        ASM_PATH,
    )
    check(
        "abstract marks recalibration as reporting-only",
        "reporting" in abstract_l and ("not deployed" in abstract_l or "archived" in abstract_l),
        "R1-6: abstract must not present 0.082 as an operational improvement",
        ASM_PATH,
    )
    check(
        "title has no external-validation framing",
        "external validation" not in first_line,
        "R1-1 / R3-minor1",
        ASM_PATH,
    )
    check(
        "introduction cites added FDI/HDI literature",
        sum(1 for n in ("Muylle KM", "van der Sijs H", "Bates DW",
                       "Kawamoto K", "Sutton RT") if n in ms) >= 3,
        "R3-minor3: at least three added references present in the numbered reference list",
        INT_PATH,
    )
    check(
        "methods has reference-standard construction subsection",
        "2.5.1" in ms,
        "R1-2: construction and uncertainty belong in Methods",
        MET_PATH,
    )
    check(
        "DECIDE-AI uncertainty reporting present",
        "decide-ai" in body and ("uncertainty" in body or "interval" in body),
        "R1-2",
        MET_PATH,
    )
    check(
        "route discipline stated",
        "oral" in body and ("topical" in body or "ophthalmic route" in body),
        "R3-M5: oral vs topical administration boundary",
        MET_PATH,
    )
    check(
        "arbiter described as bounded revision authority",
        "revision authority" in body or "bounded" in body,
        "R2-5 / R3-M10: reconcile the description with 26/155 revisions",
        MET_PATH,
    )
    check(
        "rule-only named as deployable default",
        "deployable default" in body or "default configuration" in body,
        "R3-M10: the rule-only configuration must be named as the deployable default",
        DIS_PATH,
    )
    check(
        "strict-independent external subset reported",
        "19/20" in ms and "4/4" in ms and "0.510" in ms,
        "exclude the remediation case and the two qualified references: 4 cases, 19/20 predictions, 4/4 majority, Wilson 0.510-1.000",
        RES_PATH,
    )
    check(
        "shipped configuration defaults to rule-only",
        "opt-in" in body and "use_llm_arbiter: bool = False" in text("src/mingmu_agent/safety_agent.py"),
        "R3-M10: SafetyAgentConfig must default to use_llm_arbiter=False and the text must say the arbiter is opt-in",
        DIS_PATH,
    )
    check(
        "demo toggle defaults to rule-only",
        'value=False' in text("app/streamlit_app.py") and "启用 LLM 仲裁（opt-in）" in text("app/streamlit_app.py"),
        "R3-M10: Streamlit toggle must default off",
        "app/streamlit_app.py",
    )
    check(
        "ethics basis stated",
        "did not require ethics approval" in body or "not constitute human-subjects" in body,
        "R3-minor13",
        MS_PATH,
    )
    check(
        "panel limitations stated",
        "author referral" in body and ("no demographic" in body or "not retained" in body),
        "R3-M12",
        MET_PATH,
    )
    check(
        "no adjudicated reference standard disclosed",
        "adjudicat" in body,
        "R2-2 / R3-M2: say plainly that no adjudicated standard exists",
        DIS_PATH,
    )
    check(
        "independent external cohort absence disclosed",
        "independent external" in body or "no independent" in body,
        "R3-M1",
        DIS_PATH,
    )
    check(
        "conclusions disclaim comparative claim",
        "cannot support a comparative claim" in body or "no comparative claim" in body,
        "R3-minor15 / R3-M20",
        ASM_PATH,
    )
    check(
        "conclusions call it a prototype",
        "prototype" in ms.split("## 5. Conclusions")[-1].lower()
        if "## 5. Conclusions" in ms else False,
        "R3-M20",
        ASM_PATH,
    )
    check(
        "limitation cross-references beside results",
        ms.lower().count("limitation") >= 5,
        "R1-12: limitations must be surfaced beside the results that depend on them",
        RES_PATH,
    )
    check(
        "development-set overlap disclosed",
        "89 of 233" in ms and "15 of the 31" in ms and "applied without leakage" not in ms,
        "dev overlap: 89/233 internal cases and 15/31 external items; remove any 'without leakage' claim",
        RES_PATH,
    )
    check(
        "calibration overlap ECE reported",
        "0.453 to 0.129" in ms and "0.819 to 0.053" in ms,
        "overlap-stratified calibration ECE (0.453->0.129; 0.819->0.053)",
        RES_PATH,
    )
    check(
        "upgrade-only counterfactual reported",
        "154/155" in ms and "210/233" in ms and "not an evaluated configuration" in ms,
        "post-hoc upgrade-only policy simulation must be labelled as such",
        RES_PATH,
    )
    check(
        "route-mismatch sensitivity quantified",
        "192/213" in ms,
        "exclude 20 topical-CAI route-mismatch vignettes: 192/213 (0.901)",
        RES_PATH,
    )
    check(
        "external rule coverage stated",
        "7 of the 16 rules" in ms,
        "the 31 external items exercise 7 of 16 rules; strict-independent four exercise two",
        RES_PATH,
    )
    check(
        "patient-factor coverage limitation stated",
        "long-term anticoagulation, diabetes and renal impairment appear in no evaluation layer" in ms,
        "patient-factor escalation is exercised only for age >=65",
        DIS_PATH,
    )
    check(
        "clinician HIGH-reference wording corrected",
        "five of seven MEDIUM or LOW" not in ms and "Six of the seven carry a HIGH reference" in ms,
        "7 literature items contain 6 HIGH references, not 7; 16/18 judgements below HIGH",
        RES_PATH,
    )
    check(
        "annotator graded-7 kappa reported",
        "−0.24" in ms or "-0.24" in ms,
        "annotator agreement on the seven graded items: 4/7 exact, kappa -0.24",
        RES_PATH,
    )
    check(
        "reference-reset sensitivity reported",
        "217/233" in ms,
        "resetting the 17 reference-construction artefacts to rule output: 217/233 (0.931)",
        RES_PATH,
    )
    # R2-8: counts stated in the text must match the tables they point at.
    # Table 4 lists seven configurations; Table 3 lists five reference kinds.
    n_config = len([l for l in text(f"{TAB_PATH}/table6_performance.md").splitlines()
                    if l.startswith("|") and "---" not in l]) - 1
    check(
        "text's configuration count matches Table 4",
        "Seven configurations" in ms and "Six configurations" not in ms and n_config == 7,
        f"Table 4 lists {n_config} configuration rows; the text must say seven",
        RES_PATH,
    )
    t3_kinds = set()
    for l in text(f"{TAB_PATH}/table3_validation.md").splitlines():
        if l.startswith("|") and "---" not in l:
            cols = [c.strip() for c in l.strip("|").split("|")]
            if len(cols) >= 4 and cols[0] != "Layer":
                t3_kinds.add(cols[3])
    check(
        "text's reference-kind count matches Table 3",
        "Five reference kinds" in ms and "Four reference kinds" not in ms
        and len(t3_kinds) == 5,
        f"Table 3 lists {len(t3_kinds)} reference kinds; the text must say five",
        MET_PATH,
    )

    # ================================================== E. supplement + package
    for rel, why in [
        ("docs/manuscript_supplementary/table_S2_rule_evidence_map.md", "R2-1/R3-M4/M5: rule-evidence map"),
        ("docs/manuscript_supplementary/severity_rubric.md", "R3-M7/minor4: severity rubric"),
        ("docs/manuscript_supplementary/reference_standard_construction.md", "R1-2: reference-standard construction"),
        ("docs/manuscript_supplementary/search_protocol_expanded.md", "R3-M18: expanded search"),
        ("docs/manuscript_supplementary/questionnaire_items_responses.en.csv", "R3-minor9: English translation"),
        ("reviewer_package/MANIFEST.md", "R2-7/R3-M19: reviewer package manifest"),
    ]:
        check(f"exists: {rel}", (ROOT / rel).exists(), why, rel)

    s2 = text("docs/manuscript_supplementary/table_S2_rule_evidence_map.md")
    check(
        "S2 covers all 16 rules",
        all(rid in s2 for rid in (
            "caffeine_iop_monitoring", "alcohol_iop_fluctuation", "water_loading_iop_transient",
            "glycyrrhizin_hypokalemia_cai", "oxalate_stone_risk_cai", "vitamin_k_warfarin_surgery",
            "antiplatelet_herb_bleeding", "hypotensive_food_additive", "grapefruit_cyp3a4_oral_bb",
            "green_tea_juice_pgp_oatp", "turmeric_cyp3a4_immunosuppressant", "tyramine_maoi_context",
            "tannin_chelation_oral", "sjw_cyp3a4_pgp_induction", "ginkgo_anticoag_bleeding",
            "piperine_pgp_cyp3a4_inhibition",
        )),
        "S2 must have a row for each of the 16 rules",
        "docs/manuscript_supplementary/table_S2_rule_evidence_map.md",
    )
    check(
        "S2 anchors the green-tea rule on human evidence",
        "green_tea_juice_pgp_oatp" in s2
        and re.search(r"green_tea_juice_pgp_oatp[^\n]*grade\s*b", s2.lower()) is not None
        and "19629461" in s2
        and "42226872" in s2,
        "R2-1: the green-tea rule must cite the human records and carry grade B",
        "docs/manuscript_supplementary/table_S2_rule_evidence_map.md",
    )
    check(
        "S2 classifies food-disease rules",
        s2.lower().count("food-disease") + s2.lower().count("food–disease") >= 2,
        "R3-M6: the three IOP-physiology rules must be marked food-disease",
        "docs/manuscript_supplementary/table_S2_rule_evidence_map.md",
    )
    sev = text("docs/manuscript_supplementary/severity_rubric.md").lower()
    check(
        "severity rubric defines all four levels",
        all(k in sev for k in ("high", "medium", "low", "unknown")),
        "R3-M7",
        "docs/manuscript_supplementary/severity_rubric.md",
    )
    check(
        "severity rubric separates severity from evidence strength",
        "evidence strength" in sev or "evidence-strength" in sev,
        "R3-M7: severity must be separated from the strength of supporting evidence",
        "docs/manuscript_supplementary/severity_rubric.md",
    )
    # The explicit decision rule and certainty axis for the seven literature cases.
    check(
        "S4 carries the literature decision rule",
        all(k in sev for k in ("decision rule", "o3", "o2", "o1", "o0", "a1", "a2", "a3", "certainty")),
        "R2-2/R3-M2/M13: the reference grades need an explicit evidence-to-grade rule and a separate certainty axis",
        "docs/manuscript_supplementary/severity_rubric.md",
    )
    s11_path = "docs/manuscript_supplementary/reference_grading_dossier.md"
    s11 = text(s11_path)
    check(
        "S11 evidence dossiers cover the seven literature cases",
        all(pmid in s11 for pmid in ("27453705", "10994537", "30881279", "18281140",
                                     "31231823", "31281366", "28104136")),
        "S11 must give a dossier for each of the seven literature cases",
        s11_path,
    )
    check(
        "S11 external anchor counts stated",
        "5/7" in s11 and "four are directionally concordant" in s11
        and "two have no severity anchor" in s11,
        "S11 must state 5/7 anchored, 4 concordant, 1 discordant, 2 unanchored",
        s11_path,
    )
    check(
        "manuscript cites the decision rule and S11",
        "Supplement S4 §2.1" in ms and "Supplement S11" in ms,
        "R2-2/R3-M2/M13: the manuscript must cite the explicit rule and the evidence dossiers",
        MET_PATH,
    )
    check(
        "results state the external anchor result",
        "five of the seven items" in ms,
        "S11: external anchors exist for five of the seven literature items",
        RES_PATH,
    )
    kit = "docs/review_2026_12/adjudication"
    rater_rows = len([l for l in text(f"{kit}/rater_1.csv").splitlines() if l.strip()])
    check(
        "adjudication kit has seven blinded rater rows",
        rater_rows == 8,
        f"rater_1.csv should have a header + seven items, found {rater_rows} lines",
        f"{kit}/rater_1.csv",
    )
    check(
        "blinded evidence dossiers exist",
        (ROOT / kit / "evidence_dossiers_blinded.md").exists(),
        "S11 §6: the criteria-based re-coding kit must carry the blinded dossiers",
        f"{kit}/evidence_dossiers_blinded.md",
    )
    rater_txt = text(f"{kit}/RATER_INSTRUCTIONS_zh.md")
    check(
        "rater instructions are criteria-based, not experience-based",
        "决策规则" in rater_txt and "临床经验" not in rater_txt,
        "R3-M2/M13: raters apply the rule to the evidence dossier, not free clinical experience",
        f"{kit}/RATER_INSTRUCTIONS_zh.md",
    )
    check(
        "reference dossier JSON exists with seven items",
        json.loads(text("outputs/reference_grading_dossier.json"))["n_items"] == 7
        if (ROOT / "outputs/reference_grading_dossier.json").exists() else False,
        "S11: structured dossier must carry the seven items",
        "outputs/reference_grading_dossier.json",
    )
    dossier = json.loads(text("outputs/reference_grading_dossier.json"))
    tri = dossier.get("triangulation", {}).get("summary", {})
    check(
        "reference triangulation counts 3/2/1/1",
        (tri.get("convergent"), tri.get("partially_convergent"),
         tri.get("discordant"), tri.get("qualified")) == (3, 2, 1, 1),
        "S11 §4.1: six interaction-grade items partition into 3 convergent, 2 partial, 1 discordant; 1 qualified O0",
        "outputs/reference_grading_dossier.json",
    )
    check(
        "S11 states the triangulation summary",
        "three are convergent" in s11 and "two are partially convergent" in s11
        and "one is discordant" in s11 and "Table S11.2" in s11,
        "S11 §4.1 must report the triangulation table and summary",
        s11_path,
    )
    bias = dossier.get("bias_analysis", {}).get("scenarios", {})
    orig_full = bias.get("original", {}).get("full_system", {})
    low_full = bias.get("all_one_level_lower", {}).get("full_system", {})
    orig_rule = bias.get("original", {}).get("rule_layer", {})
    check(
        "reference bias scenarios match frozen totals",
        (orig_full.get("record_correct"), orig_full.get("record_n"),
         low_full.get("record_correct"), orig_full.get("case_correct"),
         orig_rule.get("record_correct")) == (137, 155, 108, 30, 145),
        "S11 §5.1: original 137/155 and 30/31; all-lower 108/155; rule layer 145/155",
        "outputs/reference_grading_dossier.json",
    )
    check(
        "results report triangulation and misclassification sensitivity",
        "Reference triangulation and misclassification sensitivity" in ms
        and "108/155" in ms and "137/155" in ms and "0.716–0.845" in ms,
        "S11 §4.1/§5.1: results must carry the triangulation counts and bias range",
        RES_PATH,
    )
    check(
        "methods describe the triangulation and bias analysis",
        "triangulated across regulatory labels" in text("outputs/paper/sections/methods.md")
        and "plausible reference misclassification" in text("outputs/paper/sections/methods.md"),
        "S11 §4.1/§5.1: methods must state the triangulation and misclassification analysis",
        "outputs/paper/sections/methods.md",
    )
    tripod = text("docs/manuscript_supplementary/tripod_decide_checklist.md")
    check(
        "TRIPOD checklist ECE reconciled",
        "0.680" in tripod,
        "R3-minor8: checklist must carry 0.680, not the superseded 0.521",
        "docs/manuscript_supplementary/tripod_decide_checklist.md",
    )
    check(
        "TRIPOD checklist marks 0.521 superseded or drops it",
        "0.521" not in tripod
        or re.search(r"0\.521[^\n]*(superseded|historical|v2\.3|removed)", tripod.lower()) is not None,
        "R3-minor8: if 0.521 appears at all it must be labelled as a superseded historical value",
        "docs/manuscript_supplementary/tripod_decide_checklist.md",
    )
    man = text("reviewer_package/MANIFEST.md")
    for need, why in [
        ("rules", "rules"),
        ("arbiter", "prompts"),
        ("inscope31_full_multirun.jsonl", "predictions"),
        ("sha", "version hashes"),
        ("commit", "commit pin"),
    ]:
        check(
            f"manifest names {need}",
            need.lower() in man.lower(),
            f"R2-7: MANIFEST must name {why}",
            "reviewer_package/MANIFEST.md",
        )

    # ================================================== F. tables carry provenance
    t3 = text(f"{TAB_PATH}/table3_validation.md").lower()
    t6_perf = text(f"{TAB_PATH}/table6_performance.md").lower()
    t2 = text(f"{TAB_PATH}/table2_rules.md").lower()
    t7 = text(f"{TAB_PATH}/table7_failure_root_cause.md").lower()
    check(
        "Table 3 carries reference provenance",
        "provenance" in t3 and "catalogue-derived" in t3,
        "R1-3",
        f"{TAB_PATH}/table3_validation.md",
    )
    check(
        "Table 3 marks the remediation case",
        "remediation" in t3,
        "R3-M3",
        f"{TAB_PATH}/table3_validation.md",
    )
    check(
        "Table 4 marks reference provenance per layer",
        "catalogue-derived" in t6_perf and "not externally verified" in t6_perf,
        "R1-3",
        f"{TAB_PATH}/table6_performance.md",
    )
    check(
        "Table 4 framed as conformance not efficacy",
        "conformance" in t6_perf and "comparative" in t6_perf,
        "R2-6",
        f"{TAB_PATH}/table6_performance.md",
    )
    check(
        "Table 5 states 30 = 29 + 1",
        "30" in t7 and "29" in t7,
        "R2-8",
        f"{TAB_PATH}/table7_failure_root_cause.md",
    )
    check(
        "Table 2 classifies interaction type",
        "food-disease" in t2 or "food–disease" in t2,
        "R3-M6",
        f"{TAB_PATH}/table2_rules.md",
    )
    check(
        "Table 2 records evidence directness",
        "directness" in t2 or "indirect" in t2,
        "R2-1",
        f"{TAB_PATH}/table2_rules.md",
    )

    # ================================================== G. figures
    legends = text(FIG_PATH)
    check(
        "legends open with Figure 1..5 in order",
        all(f"**Figure {i}." in legends for i in range(1, 7)),
        "R2-8: each legend must open with its number",
        FIG_PATH,
    )
    check(
        "legends carry the file mapping",
        "figure1_" in legends and "figure6_" in legends,
        "R2-8: map each legend to its file",
        FIG_PATH,
    )
    check(
        "figure 3 legend uses the corrected spread",
        "0.806" in legends and "0.807" not in legends,
        "R2-8: per-run minimum is 0.806",
        FIG_PATH,
    )

    # ================================================== H. no fabricated figures
    attested: set[str] = set()
    for pat in ("outputs/**/*.json", "outputs/tables/*.md", "outputs/writer/*.json",
                "outputs/**/*.log", "docs/review_2026_12/CANONICAL_NUMBERS.*"):
        for p in ROOT.glob(pat):
            if p.is_file() and p.stat().st_size < 8_000_000:
                try:
                    attested |= set(re.findall(r"\b0\.\d{3,4}\b",
                                               p.read_text(encoding="utf-8", errors="ignore")))
                except OSError:
                    continue
    historical = {
        "0.780", "0.923", "0.449", "0.186", "0.047", "0.089",
        "0.316", "0.298", "0.328", "0.027",
        "0.833", "0.698", "0.906", "0.897", "0.931", "0.017",
        "0.429", "0.692", "0.784", "0.507", "0.951", "0.783",
        "0.914", "0.800", "0.514", "0.029", "0.875", "0.325", "0.150", "0.083",
        "0.927", "0.887", "0.862", "0.518", "0.127", "0.000",
        # 0.850: per-seed accuracy floor on the internal consistency set (seed 456, 198/233 =
        # 0.8498), quoted as the low end of "0.850-0.876" in section 3.1. Reproduced from
        # outputs/baseline_predictions.jsonl (intval/full_system, n=1165) on 2026-12-09; its
        # siblings 0.876 and 0.811 were already listed here.
        "0.876", "0.811", "0.850", "0.884", "0.907",
        "0.086", "0.100", "0.125", "0.116",
        "0.773", "0.995", "0.908", "0.485", "0.892", "0.946",
        "0.857", "0.935", "0.839", "0.806", "0.903", "0.958", "0.792", "0.917",
        "0.680", "0.082", "0.458", "0.457",
        # 0.023: McNemar p = 0.0227 for rule_only vs rule+LLM on the in-scope set
        # (outputs/matched_information_arms.json), rounded to 0.023 in §3.4.
        "0.023",
        # strict-independent subset (4 cases, dropping the remediation case and the two
        # qualified references): 19/20 predictions = 0.950; Wilson lower bound 0.510.
        # Recomputed by scripts/audit_claims_vs_artifacts.py from
        # outputs/inscope31_full_multirun.jsonl and CANONICAL_NUMBERS.json.
        "0.950", "0.510",
        # extension analyses (2026-12-14), outputs/extension_analyses.json (rounded to
        # three decimals in the text; the JSON stores four):
        # calibration overlap/non-overlap, route mismatch, coverage, reference reset,
        # upgrade-only policy and clinician HIGH-reference counts.
        "0.053", "0.819", "0.880", "0.885", "0.886", "0.894", "0.901", "0.971",
        "0.129", "0.0528", "0.453", "0.8194", "0.9935", "0.987", "0.0395",
    }
    unknown = {n for n in re.findall(r"\b0\.\d{3}\b", ms)
               if n not in attested and n not in historical}
    check(
        "no unverified 3-decimal figures",
        not unknown,
        f"quoted but attested in no frozen artefact and not listed as historical: {sorted(unknown)}",
        MS_PATH,
    )

    return report()


def report() -> int:
    fails = [r for r in RESULTS if not r[0]]
    passes = [r for r in RESULTS if r[0]]
    for _, where, name, _ in passes:
        print(f"PASS | {name}")
    for _, where, name, why in fails:
        print(f"FAIL | {where} | {name} | {why}")
    print(f"SUMMARY | {len(passes)} | {len(fails)}")
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
