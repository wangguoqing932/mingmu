# -*- coding: utf-8 -*-
"""Apply the reproducibility fixes to the English sections (+ abstract in the assembler)."""
from pathlib import Path

P = Path("outputs/paper/sections")


def patch(name, pairs):
    p = P / name
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert old in t, f"{name}: not found -> {old[:70]!r}"
        t = t.replace(old, new, 1)
    p.write_text(t, encoding="utf-8")
    print("[ok]", name)


patch("results.md", [
    ("""Retrieval efficiency (mean evidence chunks: full 5.0, RAG 5.0, direct LLM 0) and context char counts are reported in
Figure 2d.""",
     """Run-to-run stability of exact four-level accuracy across the five seeds is shown in
Figure 2d (bars = mean ± SD)."""),
    ("accuracy versus 91.5% in the general subgroup.",
     "accuracy versus 92.6% in the general subgroup."),
    ("""seven over-warnings, every one of them the tannin-chelation rule firing at MEDIUM on
no-interaction pairs — a rule-severity alignment issue scheduled for the same review
as the alcohol finding of §3.9.""",
     """seven over-warnings: six from the tannin-chelation rule firing at MEDIUM on
no-interaction tea × carbonic-anhydrase-inhibitor pairs, and one arbiter upgrade
(grapefruit × cyclosporine) applied without a patient factor. All eighteen are listed
in Table 5 (rows 1–18), together with the single case-level majority miss on the
external series (row 19); both over-warning mechanisms are scheduled for the same
catalogue/arbiter review as the alcohol finding of §3.9."""),
    ("""unsupported specific risk level in 228/575 predictions (68 of them LOW — silent false
reassurance); graph-retrieval RAG reached 89.2% rejection with 57 unsupported
assertions; keyword-RAG reached 94.6% rejection (one false-LOW) but 30 unsupported
assertions.""",
     """unsupported specific risk level in 296/575 predictions (228 at HIGH/MEDIUM and 68 at
LOW, the latter being silent false reassurance); graph-retrieval RAG reached 89.2%
rejection with 62 unsupported assertions (57 HIGH/MEDIUM, 5 LOW); keyword-RAG reached
94.6% rejection with 31 unsupported assertions (30 HIGH/MEDIUM, 1 LOW)."""),
    ("""all 1,780 evaluation inputs resolve identically under the old and new logic (the frozen""",
     """all 1,780 evaluation inputs resolve identically under the old and new logic (the 930
negative-control predictions are registry pairs rather than free-text queries and are
excluded from this check; the frozen"""),
    ("""the full system outperformed all three (exact McNemar on
discordant pairs; all significant after Holm correction):""",
     """the full system outperformed all three (exact McNemar on discordant pairs; the
p-values below are unadjusted exact values, and Holm adjustment over the three
comparisons leaves all of them significant at 5.9×10⁻¹⁴, 4.0×10⁻²² and 1.8×10⁻³⁵
respectively):"""),
])

patch("methods.md", [
    ("""The evidence pool holds 223 curated chunks (source-type breakdown at build time:
68 PubMed, 60 DailyMed, 17 AAO PPP, 62 CNKI, 13 VIP, 5 curated; two chunks were
merged during quality control, so the historical breakdown sums to 225) graded A (regulatory) through E (mechanistic inference).""",
     """The evidence pool holds 225 curated chunks (source breakdown: 82 PubMed literature
records, 51 DailyMed label sections, 17 AAO PPP recommendations, and 62 CNKI plus 13
VIP bibliographic records) graded A (regulatory) through E (mechanistic inference)."""),
    ("""root-cause analysis of 43 false
negatives attributed 32 to arbiter downgrades of escalation-backed HIGH verdicts
(elderly-subgroup accuracy 0.089)""",
     """at case level the v2.1 run had 29 false
negatives (146 seed-level rows), 23 of them arbiter downgrades of escalation-backed
HIGH verdicts (elderly-subgroup accuracy 0.089)"""),
    ("would independently endorse, a three-part instrument (§3.9 reports the evaluation) was",
     "would independently endorse, a two-part instrument (§3.9 reports the evaluation) was"),
    ("""response vectors are published as a transparency supplement.""",
     """response vectors are published as a transparency supplement. The panel is reported as
exploratory: with three author-referred raters and no adjudication step it cannot serve
as a reference standard, and we do not treat it as one."""),
])

patch("discussion.md", [
    ("""reference standard is dual-extracted: published case reports plus a blinded
cross-vendor LLM annotator agreeing exactly on 6/8 with two conservative adjacent
gradings and zero reversals.""",
     """reference standard is dual-extracted: published case reports plus a blinded
cross-vendor LLM annotator agreeing exactly on 6/8 with two conservative adjacent
gradings and zero reversals. On the expanded 31-item series, however, the same
annotator agreed exactly on only 4/31 (κ = 0.02), so these reference grades are
provisional and the external accuracy is agreement with a literature-derived, not
expert-adjudicated, standard."""),
    ("""A three-clinician advisory panel has
since completed the two-part instrument (Fleiss κ 0.784 for clinical advice, 0.507
for case grading; 92% endorsement of revealed system advice; systematic below-reference
leniency on the case series, §3.9) — this measures advice reliability and acceptance,
not reference-standard agreement; the redesigned reference-adjudication panel""",
     """A three-clinician advisory panel (§3.9, exploratory) adds advice-level agreement and
acceptance observations only: with three author-referred raters and no adjudication it
cannot stand in for a reference standard, and we do not present it as one. The
redesigned reference-adjudication panel"""),
    ("integration of the expert panel's verdicts as they\ncomplete.",
     "integration of the advisory panel's observations as they\naccumulate."),
])

# ---- section 3.9 rewritten (weaker, split by item kind) ----
p = P / "results.md"
t = p.read_text(encoding="utf-8")
start = t.index("## 3.9 Clinician advisory panel")
end = t.index("\n\n\n---", start)
new_39 = """## 3.9 Clinician advisory panel (exploratory)

Three licensed clinicians (anonymized A/B/C; author-referred; demographic fields were not
retained) completed the two-part instrument of §2.8. We report this as exploratory
context, not as validation: the panel did not adjudicate the reference standard, and
three raters cannot support a population-level reliability estimate.

Agreement was moderate (Fleiss κ 0.784 across the 20 advice items; 0.507 across the 12
open-book grading items; pairwise κ 0.429–0.692). After committing their own advice,
clinicians could reveal the system's recommendation (37/60 item-level reveals), and
34/37 (91.9%) agreed or partially agreed (22 agree, 12 partial, 3 disagree).

Two observations are worth recording without over-reading them. First, all three
clinicians advised AVOID for both alcohol items that the catalogue grades LOW — a
unanimous challenge to that rule's design severity, registered for catalogue review.
Second, 18/21 literature-item judgments (86%) fell below the published grade (3 exact,
none above); the remaining 15/15 judgments concerned registry-scope pairs whose
reference level is itself rule-derived, so they carry no independent information and
are not counted as evidence. We do not adjudicate which side is right: with three
raters, no adjudication step and a fragmentary literature base, the disagreement is as
consistent with over-grading of published cases as with clinician leniency.

The complete item set and all three response vectors are published as a transparency
supplement."""
t = t[:start] + new_39 + t[end:]
p.write_text(t, encoding="utf-8")
print("[ok] results.md (3.9 rewritten)")
