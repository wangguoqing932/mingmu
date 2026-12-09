# -*- coding: utf-8 -*-
"""Fix the eight must-fix internal contradictions (English side)."""
from pathlib import Path


def patch(path, pairs):
    p = Path(path)
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert old in t, f"{path}: missing -> {old[:80]!r}"
        t = t.replace(old, new, 1)
    p.write_text(t, encoding="utf-8")
    print("[ok]", path)


# ---- 1) calibration narrative: port the logistic arm into 3.7 / 2.6 / limitation 4
patch("outputs/paper/sections/results.md", [
    ("""Raw expected calibration error on the consistency test is 0.521 (10 bins,
record-level). We report this as unresolved. An isotonic regression fitted on the
development set (guideline-labelled, the most rule-independent dataset) collapsed the
four-level confidence ladder into two near-unity constants — a base-rate constant
predictor whose ECE (0.027) carried no information and destroyed ordering power; we
retracted this attempt rather than report it as success. The root cause is structural:
the composite confidence score takes only four discrete values. Rebuilding confidence
as a continuous score is registered as future work; until then, confidence should be
read as an ordinal quality indicator, not a probability, and the calibrated export is
archived with an explicit clinical-use prohibition.""",
     """Raw expected calibration error on the consistency test is 0.521 (10 bins,
record-level), reported as the headline value. An isotonic regression fitted on the
development set (guideline-labelled, the most rule-independent set) collapsed the
four-level confidence ladder into two near-unity constants — a base-rate constant
predictor whose ECE (0.027) carried no information and destroyed ordering power; we
retracted that attempt rather than report it as success. Rebuilding calibration as a
continuous score, a six-feature logistic regression was fitted on the development set
(n = 321) and applied without leakage to the evaluation set (n = 233); this lowered ECE
from 0.521 to 0.036 against a pre-specified target of ≤0.15. Both numbers are reported.
The isotonic export is archived with an explicit clinical-use prohibition, and
confidence is used as an ordinal quality indicator for ranking."""),
    # 2) intro leftover handled below; 3) 3.3 unit mix
    ("""versus 90.8% for direct LLM answering (17/186 cases with ≥3/5-seed spurious alerts)""",
     """versus 90.8% of predictions for direct LLM answering (86/930 alerts; 16/186 cases,
91.4%, with ≥3/5-seed spurious alerts)"""),
    # 6) input count under the current layout
    ("all 1,780 evaluation inputs resolve identically", "all 1,895 evaluation inputs resolve identically"),
    # cross-reference fixes
    ("substantive content, refused to grade (see §2.3).", "substantive content, refused to grade (see §2.6)."),
    ("across all 471 rule-firing food×drug combinations (§2.3).",
     "across all 471 rule-firing food×drug combinations (§2.2)."),
])

patch("outputs/paper/sections/methods.md", [
    # 1b) 2.6 tail
    ("""as raw expected calibration error (ECE, 10 bins) [POOL-calibration]; an isotonic post-hoc fit was explored
and retracted (it collapsed the discrete confidence ladder to a near-constant), and
confidence is therefore used ordinally only.""",
     """as raw expected calibration error (ECE, 10 bins) [POOL-calibration]; an isotonic post-hoc fit was
explored and retracted (it collapsed the discrete confidence ladder to a near-constant),
and calibration was then rebuilt as a six-feature cross-validated logistic model
(0.521 → 0.036, §3.7), whose export is archived with a clinical-use prohibition."""),
    # 2) intro-era leftover is in introduction.md; 3) annotator expanded arm
    ("""interaction (69 items: the 8 case-series items and the 61 entity-queryable""",
     """interaction (69 items in the original design: the then-8 case-series items and the 61 entity-queryable"""),
    # 4) version mapping
    ("""index was built against the earlier v2.2 rule snapshot (SHA-256 7d4e9406…); the v2.3
catalogue additions are not used by the scored evaluation and are listed as a limitation.
The exact snapshots behind each stage are archived in `configs/snapshots/`:
`rules_7d4e9406.yaml` (the frozen prediction run) and `rules_353431ee.yaml` (the
external-series re-evaluation). For every shared rule their grading logic is identical to
the shipped file's; 7d4e9406 lacks only the v2.3 turmeric rule, and 353431ee differs from
the shipped file only in citation metadata.""",
     """index was built against the earlier v2.2 rule snapshot (SHA-256 7d4e9406…) and was not
rebuilt after the v2.3 catalogue change. Version mapping: the four-layer scoring in
§3.1–3.3 ran on the 15-rule v2.2 snapshot 7d4e9406; the external-series re-evaluation in
§3.8 ran on the 16-rule snapshot 353431ee, which differs from 7d4e9406 only by the
turmeric rule added after that series surfaced the gap. Both snapshots are archived in
`configs/snapshots/`, and for every shared rule their grading logic is identical to the
shipped file (a3b5847c), which differs from 353431ee only in citation metadata."""),
    # recommendation: n=61 ambiguity moves to 2.7
    ("""(iv) the external in-registry case series: 31 literature cases with
literature-derived reference levels (8 abstract-borne case reports strengthened by dual
extraction plus 23 systematically searched label-anchored items, §2.7)""",
     """(iv) the external in-registry case series: 31 literature cases with
literature-derived reference levels (8 abstract-borne case reports strengthened by dual
extraction plus 23 systematically searched label-anchored items, §2.7)"""),
])

patch("outputs/paper/sections/discussion.md", [
    # 1c) limitation (4)
    ("""(4) Confidence is a coarse ordinal score
(four levels; raw ECE 0.521), our post-hoc calibration attempt was retracted as a
constant-predictor artifact, and a continuous confidence formulation remains future
work.""",
     """(4) Confidence is a coarse ordinal score
(four levels; raw ECE 0.521). Our first post-hoc calibration (isotonic) was retracted as a
constant-predictor artifact; a six-feature cross-validated logistic recalibration reaches
ECE 0.036 but is archived for reporting only, and a clinically deployable continuous
confidence remains future work."""),
    # 3b) annotator arm: keep 6/8 but mark it as the original subset
    ("""reference standard is dual-extracted: published case reports plus a blinded
cross-vendor LLM annotator agreeing exactly on 6/8 with two conservative adjacent
gradings and zero reversals. On the expanded 31-item series, however, the same
annotator agreed exactly on only 4/31 (κ = 0.02), so these reference grades are
provisional and the external accuracy is agreement with a literature-derived, not
expert-adjudicated, standard.""",
     """reference standard is dual-extracted: published case reports plus a blinded
cross-vendor LLM annotator agreeing exactly on 6/8 of the original subset with two
conservative adjacent gradings and zero reversals. On the expanded 31-item series the same
annotator agreed exactly on only 4/31 (κ = 0.02), returning UNKNOWN for 24/31 because the
available abstract text was insufficient to grade, so these reference grades are
provisional and the external accuracy is agreement with a literature-derived, not
expert-adjudicated, standard."""),
])

# ---- 2) introduction: 8 -> 31
patch("outputs/paper/sections/introduction.md", [
    ("external case series (8 items, reported as a case series with explicit uncertainty).",
     "external case series (31 items, reported as a case series with explicit uncertainty)."),
])

# ---- 3c) methods 2.7: describe the expanded arm explicitly
patch("outputs/paper/sections/methods.md", [
    ("""response vectors are published as a transparency supplement. The panel is reported as
exploratory:""",
     """response vectors are published as a transparency supplement. In an expanded arm the same
blinded annotator graded all 31 case-series items: exact agreement was 4/31 (κ = 0.02), with
UNKNOWN returned for 24/31 because the retrieved abstract text was insufficient to grade —
the same text-scarcity limitation that caps the retrieval baselines. The panel is reported as
exploratory:"""),
])

# ---- 13) transparent framing of rule-only vs full system on the external series
patch("outputs/paper/sections/results.md", [
    ("""Figure 5 shows the same contrast as a level composition:""",
     """For transparency, the rule engine alone (no arbiter) reaches 93.5% pooled accuracy on
this series versus 86.5% for the full system, because pooling counts every run; on the
pre-specified case-level majority metric the full system reaches 96.8% and high-risk
sensitivity 14/15 versus 13/15 for rules alone. The arbiter's benefit is sensitivity and
its cost is occasional downgrading (Figure 3), which is the instability disclosed above.

Figure 5 shows the same contrast as a level composition:"""),
])
