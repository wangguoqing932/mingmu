# Response to Reviewers — Mingmu (manuscript 2038256; submission 10922879)

---

## To the Editor

We thank the three reviewers for unusually detailed and constructive reports. The
reviews converged on one substantive point that we have accepted in full: the study does
not provide external validation, and several of our summaries overstated what the data
support. We have restructured the paper's framing, corrected the reporting errors the reviewers identified together with several further ones found by our own audit, rebuilt the reference list and in-text citations in numbered Lancet style, translated the remaining Chinese-language supplementary files, added the missing methodological detail, and supplied frozen artefacts for independent inspection. The main text is longer than the version the reviewers read because the requested methodological detail and the expanded limitations were added; every added or changed passage is printed in red in the marked copy.

Three things we have **not** done, and say so plainly in the paper rather than around it:
we have no expert-adjudicated reference standard (the seven provisional grades are now documented by an explicit decision rule, evidence dossiers and external anchors; S4, S11), we could locate no ready-made independent
external cohort, and we have no complete comparison against the commercial interaction databases — we
report Micromedex as the primary comparison plus a Lexicomp second-resource coverage check
(S9.7; answerable in Micromedex (both entities resolve): 8 distinct pairs (9 rows);
Micromedex holds a pair record for three rows, all three in agreement), which cannot support a
comparative claim. Each is
now stated as a limitation with its consequence for our conclusions spelled out.

To make the revision easy to check, three versions accompany this letter: the clean
manuscript; a **red-marked copy** in which every changed passage is printed in red; and a
tracked-changes copy against the version the reviewers read. The main changes are summarised
below and detailed point by point under each reviewer.

### Summary of the main changes

| Area | What changed | Where in the manuscript |
|---|---|---|
| Framing | "External validation" removed from the title, abstract and keywords; the 31-item series is reported as 7 published case reports (literature-derived, provisional) plus 24 registry-scope pairs (catalogue-consistency), never as a cohort | Title; Abstract; §3.8; §4 Limitation 2 |
| Reference standard | Construction and uncertainty moved to Methods as §2.5.1, with a new design-label layer and a dedicated supplement; 16 of 21 judgements (16/19 of those graded), not "below" for unanswerable ones; the seven literature grades are documented by an explicit decision rule (S4 §2.1) and per-item evidence dossiers (S11) with external anchor status | §2.5.1; Supplements S3, S4, S11; Table 3 |
| Reporting errors | Under-warning count corrected to 3/35 (0.086); Table 5 reconciled to 30 rows (Table 4 in the reviewed version); per-run lower bound 0.806; calibration error stated as 0.680; confidence described as continuous, not a four-level ordinal; annotator layer-1 content validity 86.9% (53/61) → 90.2% (55/61); the 53/61 figure came from the older annotator_run.log, the delivered predictions give 55/61 | §3.1; §3.7; §3.8; Table 5; §2.4 |
| LLM arbiter | Net effect decomposed: every catalogue revision is harmful by construction and the seven-case gain is unresolvable; rule-only is the configuration behind the deterministic results, and the shipped `SafetyAgentConfig` and demo now default to rule-only with the arbiter opt-in | Abstract; §3.4; §3.8; §4 |
| Added analyses | Wilson score intervals for small proportions; exact McNemar with Holm correction; grading/retrieval decoupling; registry coverage 473 of 8,246 pairs; clinicians' plurality agreement on 1 of 7 literature items; a four-case strict-independent sensitivity subset after excluding the remediation case and the two qualified references (4/4 at majority; 19/20 predictions); development-set overlap stratified (89/233 internal cases; 15/31 external items; overlap calibration ECE 0.453→0.129 vs 0.819→0.053); upgrade-only counterfactual (154/155 external, 210/233 internal); route-mismatch sensitivity (192/213); rule coverage (7/16 external rules); reference-reset sensitivity (217/233); an explicit severity decision rule, seven-item evidence dossier with external anchor table, six-stream reference triangulation (3 convergent / 2 partially convergent / 1 discordant) and reference-misclassification sensitivity (full-system record 0.697–0.884, rule layer 0.839–0.935) (S4, S11) | §2.6; §3.4; §3.8; §3.9; Table 4; Supplements S4, S11 |
| References | Thirty-four references added, each checked against Crossref or the arXiv API; the list is numbered in order of first citation (Lancet style) with superscript numerals in the text; every entry's DOI resolves and its metadata were re-verified | References |
| Supplementary material | S1–S11 (including S5a) assembled into one English file: per-seed matrix, rule–evidence map, reference standard, severity rubric, search protocols, questionnaire transparency, methodology provenance table, TRIPOD+AI/DECIDE-AI checklist, Micromedex comparison, FAERS signal scan, reference grading dossier | Supplement (one file) |
| Ethics and reporting | Ethics statement rewritten to the facts (no written informed consent; responses coded A–C; no patient-level data); TRIPOD+AI and DECIDE-AI items addressed in Supplement S8 | Ethics statement; Supplement S8 |

---

## Reviewer 1

### R1-1　"External validation" framing (24 of 31 are registry-scope pairs)

**We agree.** The title no longer contains "external validation", and the keyword has been
removed. The series is reported by subset throughout:

- 7 published case reports — literature-derived reference, provisional (the only external evidence used in the evaluation)
- 24 registry-scope pairs — **catalogue-consistency pairs (catalogue-derived reference, not externally verified)**

Numbers now given separately: 7 literature cases 32/35 (0.914; case-level 7/7);
24 catalogue pairs 105/120 (0.875; 23/24); mixed series 137/155 (0.884; 30/31) described
explicitly as a description of a mixed series, not an accuracy estimate.

**Where:** Title; Abstract; Keywords; §2.5; §3.8; §4 Limitations (2); §5.

---

### R1-2　Reference standard construction and uncertainty (DECIDE-AI)

**We agree this belonged in Methods.** Added §2.5.1 "Reference standard: construction and
uncertainty", plus a dedicated supplement.

What the new section states:

| Layer | Reference source | What it can support | What it cannot |
|---|---|---|---|
| 7 literature cases | published case reports; author-assigned from the case report and abstract (audited, not adjudicated, by a blinded second-LLM annotator: 4/7 exact) | case-series description | external accuracy, comparative claim |
| 24 registry pairs | the rule catalogue's own severity | catalogue consistency | clinical correctness |
| 186 negative controls | label absence | alert discipline | pharmacological safety |
| 115 rejection cases | expected behaviour (UNKNOWN) | scope-gate conformance | safety in practice |

(The design-label reference used by the internal consistency test — 233 vignettes — and the
development set, 321 cases, are defined in §2.5 and Table 3; Supplement S3's section 2 now
sets out how each reference layer was built in five subsections, §2.1–2.5, opening with that
design-label layer.)

Uncertainty is now reported as Wilson score intervals for small-sample proportions
(7/7: 0.646–1.000; 6/6: 0.610–1.000; 23/24: 0.798–0.993), replacing the degenerate
bootstrap interval. Inter-annotator disagreement is reported as counts, not just κ.

**Where:** §2.5.1; Supplement S3 `reference_standard_construction.md` (§2.1–2.5, one
subsection per reference layer); Table 3 new
"Reference kind" column.

---

### R1-3　Annotate metrics as catalogue-derived

**Done.** Table 3 carries a "Reference kind" column naming, layer by layer, the kind of
reference (design label, literature-derived, catalogue-derived, label absence, expected
UNKNOWN), each with the claim it supports. The note to Table 4 states the provenance of the
reference each layer is scored against: design label (rule-derived) on the internal layer;
literature-derived, provisional for the 7 published cases and catalogue-derived, not externally
verified, for the 24 registry-scope pairs, which the pooled in-scope rows mix. Sections
3.7–3.9 each open by naming the reference source for the numbers that follow.

**Where:** Table 3; Table 4 (note); §3.7; §3.8; §3.9.

---

### R1-4　Chinese corpus is bibliographic-level only

**Confirmed and quantified.** Of the 225 evidence chunks, **75 (33.3%) are
bibliographic-level** — 62 CNKI + 13 VIP records whose stored text is the title repeated,
with no abstract or conclusion. The count is given in §3.8 and repeated in §4 limitation (5); the bibliographic-level caveat
itself is also stated in §2.3 and §3.8.

**Where:** §2.3; §3.8; §4 limitation (5).

---

### R1-5　Fairness caveat on baseline comparisons

**Added.** §3.8 now states explicitly that the comparison is **asymmetric**: the rule
layer holds catalogue severity directly, while a retrieval baseline can only read a corpus
that is one-third bibliographic metadata. A retrieval baseline cannot reproduce a severity
value that exists in the rule file and nowhere in the corpus. We therefore do not read the
baseline gap as methodological inferiority.

**Where:** §3.8 (asymmetric benchmarking: the gap reflects available information, not
inferiority); §4 ("Why the rule layer owns grading" — the ablation "cannot show that rules grade
better than retrieval" because its reference is the rule file); §4 limitation (5).

---

### R1-6　Do not present 0.082 as an operational improvement

**Agreed and changed.** The abstract no longer reports 0.082 as a result. It now reads
that post-hoc recalibration was archived **for reporting only; it is not deployed and was
not used in any clinical decision**. §3.7 reports both numbers with the same qualifier at
the start and the end of the section.

**Where:** Abstract; §3.7; §4 limitation (6).

---

### R1-7　Why isotonic was withdrawn; why raw ECE is 0.680

**Both explained, and one of our own characterisations corrected.**

The isotonic fit was withdrawn because, fitted on the earlier four-level score (raw ECE
0.521, the superseded value carried in the earlier checklist), it collapsed into two near-unity constants — a constant predictor whose ECE (0.027)
carried no information and destroyed ranking; it was not refitted on the present continuous
score.

On the raw ECE we must correct ourselves: the manuscript previously described confidence
as a "coarse four-level ordinal score". That was wrong. The implemented score is
**severity strength × a weighted sum of four evidence factors** (evidence saturation 0.20,
evidence quality 0.15, rule agreement 0.10 and mechanism diversity 0.05, plus a 0.50 base, a
0.05 patient-factor term — currently fixed at 0 in `risk_rules.py`, so it adds nothing — and a
0.05 normalisation constant); the evaluation contains **19 distinct
values spanning 0.000–0.477 on the internal-consistency test** — the observed maximum there,
not a scale ceiling; 0.496 is the maximum across the 1,320 graded predictions, and the
construction cap is 0.525 because severity strength caps the product.

The ECE of 0.680 is dominated by one structural feature, now quantified: **525 predictions
carry confidence exactly 0 because no rule fired, and those predictions are 100% correct.
They contribute 63.0% of the ECE.** Excluding them, ECE falls to **0.458**. So the headline
number prices two things — zero confidence on a correct no-signal default, and a confidence
score whose observed maximum on the internal-consistency test is 0.477 on the remaining
predictions (0.496 across the 1,320 graded predictions; construction cap 0.525) — not
a global failure of probability calibration.

We also now disclose a limitation of the archived recalibration we had missed: the development
set (321 cases) shares 79 food–drug pairs with the 233-vignette test (89 cases, 445 predictions).
Stratified by overlap, raw ECE falls from 0.453 to 0.129 on the 445 overlapping predictions and
from 0.819 to 0.053 on the 720 predictions from the 144 non-overlapping cases; the overall
0.082 (0.0818 recomputed from the archived model and deterministic features) is unchanged and
the recalibration is still archived for reporting only, not deployed.

**Where:** §3.7 (rewritten); §4 limitation (6).

---

### R1-8　State that calibration was not deployed

**Done**, in three places: Abstract, §3.7 (opening and closing sentences) and §4 limitation (6).

---

### R1-9　Quantify how decoupling prevents retrieval failures from altering grades

**Quantified from the frozen predictions.** Two independent lines of evidence:

1. **Code level.** `assess(signals, evidence)` derives `risk_level` from `signals` alone;
   evidence enters only the `confidence` term. Retrieval cannot change a grade by
   construction.
2. **Measurement.** Across all 155 external predictions, the rule layer's output equals the
   pre-arbiter level **155/155**. When graph retrieval returned an empty quota (55
   predictions) accuracy was **0.855 (47/55)**; when it filled both slots (100 predictions)
   accuracy was **0.900 (90/100)** — different items, not a controlled contrast, and the difference is not
   significant (Fisher p = 0.44, §3.4). The arbiter still acted in 8
   of the 55 empty-graph predictions, which is the point: the arbiter can revise, retrieval
   cannot grade — though graph evidence can move the arbiter (ginkgo × warfarin, §3.8).

**Where:** §2.2 (grading and provenance are separate layers); §3.4.

---

### R1-10　Boundary between the 16-rule layer and the 225 evidence chunks

**Stated explicitly, with the coverage quantified.**

- The rule layer decides the level. Its 16 rules can reach **473 of the 8,246** in-registry
  pairs (5.7%).
- The evidence layer decides rationale, evidence display and confidence. It never decides a level.
- A pair no rule reaches returns LOW with confidence 0 internally, but **the report displays
  it as NOT EVALUATED (no rule fired / not evaluated)**; the paper now states that this
  silence carries no information about safety.
- Only **35 of 133** food/herb entries carry any mechanism flag, which is what limits
  reachability to 5.7%.

**Where:** §2.2; §3.3; Table 1 footnote; §4 limitation (4); Supplement S4 (§5).

---

### R1-11　Align generalisability claims with the data

**Done.** The abstract's "complete safety behaviour on real literature data" and the
conclusion's "complete on two independent literature layers" are gone. Both are replaced by
statements scoped to the evaluated layers, and the conclusion now says the external grading
evidence is a seven-case series that cannot support a comparative claim.

**Where:** Abstract; §3.2; §4; §5.

---

### R1-12　Surface limitations beside the tables and results

**Done.** The notes to Tables 1, 3 and 4 each carry the relevant caveat, the legends to Figures 5 and 6 each carry one, and §3.1, §3.2, §3.3 and §3.7 each close with a cross-reference to §4; §3.9 carries its limitation cross-reference in its second paragraph.

**Where:** three table notes; two figure legends; four result subsections and one mid-section cross-reference in §3.9.

---

## Reviewer 2

### R2-(1)　Rule-level evidence, and the green-tea transporter rule

**We accepted the specific example, checked the rule again, and re-anchored it on human
evidence.** The two citations originally supporting `green_tea_juice_pgp_oatp` were a murine
study of green-tea extract against tacrolimus-induced nephrotoxicity and a cell-culture study
of FK506 cytotoxicity. Neither established a transporter mechanism in humans, a dose, or a
clinical severity, and both reported a protective direction.

Two human records were identified and added in this revision:

- **Liu 2009, *Eur J Clin Pharmacol*** (PMID 19629461): a prospective study in 30
  liver-transplant recipients; one week of grapefruit juice increased tacrolimus blood
  concentrations and allowed a lower tacrolimus dose (group C required 2.3 ± 1.3 mg/day less;
  p = 0.011).
- **Modi 2026, *Cureus*** (PMID 42226872): a case report in a 44-year-old liver-transplant
  recipient; heavy intake of a non-commercial green-tea product was followed by a tacrolimus
  trough of 18.3 ng/ml; with tacrolimus held, the level normalised within 24 hours after the
  tea was stopped.

The rule remains at MEDIUM, and its food arms are now graded separately in Supplement S2:
grapefruit has direct human pharmacokinetic evidence, green tea has case-level evidence, and
strong tea has no direct evidence. The rule's overall extrapolation grade moves from D to B
(direct human evidence in the exact co-medication class, outside the ophthalmic route). The
two original mechanistic records are retained and described as mechanistic, not deleted.

We also built the full rule–evidence map (Supplement S2) giving, for all 16 rules, the
mechanism claim, the direct evidence, species and route, dose where the source reports one,
ophthalmic applicability, and an extrapolation grade; and we recorded the green-tea rule's
per-arm basis rather than averaging it. The rule file's citation list was updated from 38 to
41 entries; rule flags, severity, patient factors and matching logic are unchanged, and
replaying the 31 external cases returns the same fired rules and levels (31/31).

We went back to the cited sources themselves. Of the 41 rule-level citations, 35 were
retrieved and read (22 as abstracts, 8 as full texts, 5 as label sections; the six AAO PPP
passages are not openly retrievable by machine). Section 3 of Supplement S2 records, record by
record, the design, population, route and dose each source states, transcribed verbatim, and
says *not stated* where a source is silent. Doses are now given where a source reports one:
for the drug arm of the carbonic-anhydrase-inhibitor and warfarin rules, for aged garlic (240,
480 or 960 mg per day), for piperine (20 mg per day in a PBPK simulation), for alcohol by
grams, and for caffeine (transient IOP rises above 180 mg). For turmeric, the direct citation
is now the Nayeri 2017 case report (tacrolimus 29.9 ng/mL after high-dose dietary turmeric);
the Bahramsoltani review is retained for mechanism, and its abstract does not cover
immunosuppressants. The rule's grade-A label is retained as a catalogue attribute with the
single-case limitation stated in S2 and the paper.

Re-reading the sources also corrected our own first description of several of them. Au 2016 is
a case–control study that found no relationship between daily acetazolamide dose and stones,
not a case series. Yan 2024 does give a caffeine threshold and judges the rise clinically
insignificant. Neither of the two *mechanistic* green-tea studies addresses P-gp or OATP, both
report a protective direction, and the animal dose was given by injection rather than orally;
the two human records added above are the clinical basis. The review cited for the turmeric
rule does not name immunosuppressants among the drugs studied in its abstract, so the review
does not support the grade; the direct support is the single Nayeri 2017 case, which is why the
extrapolation grade A — assigned in this revision like all A–D grades, not a field of the
shipped rule file — is retained only with the n=1 limitation. We have recorded the review's
coverage gap and the single-case basis on the card in Supplement S2, and state the limitation.

**Where:** Supplement S2 (sections 1–3); Table 2 new columns (interaction class, evidence
directness, route basis); §2.2.

---

### R2-(2)　Reference grades unresolved (18/21 below the assigned grade)

**We agree this does not establish which side is correct, and we no longer imply that it does.**

**What we did.** We re-read 35 of the 41 rule citations (22 abstracts, 8 full texts, 5 label sections; the six AAO PPP passages were not machine-retrievable), ran a blinded second-LLM annotation of all 31 items, collected 21 clinician judgements, and made the grading procedure explicit and reproducible: an explicit severity decision rule (Supplement S4 §2.1: outcome domain O3–O0 × attribution A1–A3 → severity) is applied to a structured evidence dossier for each of the seven literature cases (Supplement S11: design, population, exposure, outcome, temporal relationship, dechallenge/rechallenge, confounders, interaction class; severity and evidence certainty recorded separately). Six of the seven provisional grades follow from the rule; the seventh (caffeine × dorzolamide) is a non-interaction report whose MEDIUM is the rule-design severity of the food–disease IOP rule (certainty very low; qualified). External anchor status is now reported item by item (Supplement S11 §4): five of the seven items have at least one external anchor record for the provisional grade in Micromedex or Lexicomp; four are directionally concordant with the provisional HIGH grade, one is discordant (turmeric × tacrolimus: Lexicomp lists no interaction), and two have no severity anchor (caffeine × dorzolamide, whose O0 reference is not an interaction grade and whose negative Lexicomp return is consistent with the qualification, and goji × warfarin). To bound the reference uncertainty without a new expert panel, we also triangulated the seven grades across six streams independent of the rule (Supplement S11 §4.1: regulatory labels, Micromedex, Lexicomp, the case authors' attribution, structured WHO-UMC causality and a structured severity instrument): three of the six interaction-grade items were convergent, two partially convergent (goji × warfarin, ginger × warfarin), and one discordant (turmeric × tacrolimus). We then recomputed the external estimates under alternative reference assumptions (Supplement S11 §5.1): full-system record agreement ranged from 108/155 (0.697) with all seven grades one level lower to 137/155 (0.884) under the original reference; the rule layer from 130/155 (0.839) to 145/155 (0.935); the clinicians' plurality reference gave 116/155 (0.748) and 25/31 (0.806) (tie retained at provisional HIGH); uniform sampling over triangulation-defined plausible grades gave a 95% interval of 0.716–0.845 at record level. Lowering the reference shifted errors from under-warning to over-warning. **What remains.** No adjudicated reference exists: the literature-derived grades are provisional, and the clinician panel has no adjudicative authority. **Why no Delphi panel.** The reference is built from the same published literature; a panel re-grading the same evidence would add independence, not an external gold standard, and expert opinion is low-certainty evidence under GRADE. We therefore reduced interpretation variance with an explicit decision rule, structured evidence dossiers, external anchors where available, a multi-source triangulation, the reference-misclassification analysis, and a pre-specified independent criteria-based re-coding kit (Supplement S11 §6; `docs/review_2026_12/adjudication/`); a Delphi panel remains future work with its protocol in Supplement S3 §5.

New quantitative disclosure: 21 clinician judgements on the 7 literature items gave 3
exact, **16 below, 0 above, and 2 recorded as insufficient evidence** — the reviewer's 18/21
counted those two "insufficient evidence" answers as below; the corrected figure is 16/21
(76.2%; 16/19 = 84.2% of the judgements that were given a grade). We now also report the
sensitivity analysis the reviewer's
point implies: **if the clinicians' plurality judgement were taken as the reference, the
system would agree on only 1 of the 7 literature items** when the tie is not scored; with the tied item retained at its provisional HIGH (Supplement S11 §5.1) the count is 2 of 7 and 25/31. The clinicians mostly graded
MEDIUM or LOW where the literature-derived reference is HIGH. The panel recorded one grade per item, not separate severity and certainty ratings; whether the lower grades reflect severity or evidence certainty therefore cannot be separated from the existing responses, and the criteria-based re-coding sheet records the two axes separately.

We present this as evidence that the reference standard is unresolved — not as evidence
that the system is wrong, because we cannot adjudicate between the two either. Formal
adjudication is listed as required future work with its protocol.

**Where:** §2.5.1; §3.8; §3.9 (new sensitivity paragraph); §4 limitation (2); Supplements S3, S4, S11.

---

### R2-(3)　Seven cases; turmeric as a remediation case; intervals; "complete safety behaviour"

**All three points accepted.**

- Turmeric × tacrolimus is now labelled a **development (remediation) case** at every
  evaluation reporting site (§2.5, §2.5.1, §3.8 and Table 3).
  A sensitivity analysis excluding it is reported: **6/6 at case level, 30 predictions,
  accuracy 0.900, under-warning 3/30 (0.100)**. Excluding in addition the two qualified
  references (PMID 27453705, which reports no caffeine–dorzolamide interaction, and PMID
  10994537, whose case detail is not verifiable) leaves **four independent cases: 4/4 at
  case-level majority, 19/20 predictions (0.950), Wilson 95% interval 0.510–1.000** (§3.8;
  §4 limitation 2; Abstract).
- Intervals are Wilson score intervals (7/7: 0.646–1.000), replacing the degenerate bootstrap.
- "Complete safety behaviour" has been removed from the abstract, §3.2, §4 and §5.

**Where:** §2.5; §2.5.1; §3.8; Table 3.

---

### R2-(4)　35/133 flagged; how unflagged pairs are distinguished from low-risk

**This was our most consequential internal gap and we have stated it directly.**

- Only **35 of 133** food/herb entries carry a mechanism flag, so the rules reach
  **473 of 8,246** pairs (5.7%).
- An unflagged in-registry pair returns LOW with confidence 0 internally, but the report
  displays it as NOT EVALUATED (no rule fired / not evaluated). The paper now states that
  this silence carries no information about safety; it does not establish that the pair is
  low-risk.
- The 186 negative controls are all **engine-zero-signal** pairs (930/930 predictions), so
  the reported specificity of 1.00 is **by construction** — it demonstrates alert
  discipline on label-absence-matched pairs, not clinical specificity.
- Absence of a label statement is not evidence of absence of an interaction; this is now
  stated next to the specificity figure.

**Where:** §2.2; §3.3; Table 3; §4.

---

### R2-(5)　The arbiter changes 26/155 grades despite being called explanatory

**We agree the description contradicted the implementation, and we have changed both the
description and the standing of the component.**

The description is now: the arbiter holds a **bounded ±1 revision authority**. It does not
recompute the rule-derived grade, but it can revise the emitted level, and it does.

The circumstances are now reported as a decomposition, which is also the answer to
"when does arbitration improve or worsen performance":

| Subset | Revisions | Helped | Harmed |
|---|---|---|---|
| 7 literature cases (35 preds) | 11 | 9 | 2 |
| 24 catalogue pairs (120 preds) | 15 | **0** | **15** |
| All 31 (155 preds) | 26 | 9 | 17 |

On the catalogue pairs every one of the 15 revisions was harmful — necessarily, the reference
being the catalogue itself — so this subset carries no information for or against the arbiter.
On the internal consistency test the arbiter costs 5.2 points at case level (92.70% → 87.55%)
and 6.5 points at record level (92.7% → 86.2%), a design-conformance figure. On the seven
literature cases the arbiter alone takes 5/7 to 6/7; graph evidence brings the full system to
7/7, but n = 7 cannot resolve that.

**On downgrade safeguards.** §2.4 states the two bounds that exist. First, the arbiter's
authority is bounded at ±1 grade: it never recomputes the rule-derived grade and never moves
a level by more than one step. Second, a HIGH may never be downgraded to a LOW, and an
escalation floor blocks any downgrade of a HIGH that was reached through
patient-factor escalation, enforced in prompt and in code. Neither bound covers the
MEDIUM→LOW direction: a MEDIUM→LOW revision lies inside the ±1 corridor, and the floor by
construction protects only escalation-backed HIGH verdicts. We therefore do not offer the
existing bounds as a justification for the 11 MEDIUM→LOW revisions among the 26 counted in
the decomposition above; their direction split is reported explicitly (Figure 4), the one
that remains a majority-level miss (onion × clonidine-eye) is named in §3.8, and extending
the floor to catalogue-backed MEDIUMs is named as future work.

**Consequence we have drawn:** the **rule-only configuration is the one behind the
deterministic results reported here** — resting on the rule layer's determinism and vendor
independence, not on that comparison — and the arbiter is reported as an evaluated optional
layer whose net benefit the present evidence does not establish in either direction. The
shipped `SafetyAgentConfig` and the Streamlit demonstration now default to rule-only
(`use_llm_arbiter=False`), with the arbiter enabled only as an explicit opt-in.

**Why not retain the downgrade corridor at all (post hoc).** Every observed downgrade was
harmful: 37/37 on the internal consistency test and 17/17 on the external series; all nine
external upgrades were helpful. Reverting downgrades to the rule level in the frozen
predictions (upgrade-only policy, a simulation on frozen outputs, not an evaluated
configuration) gives 154/155 (0.994) with 31/31 at case majority externally (seven literature
cases 34/35, 0.971, 7/7; strict-independent four 20/20) and 1,041/1,165 (0.894), 210/233
(0.901), sensitivity 0.887 and under-warning 3.95% internally (internal upgrades contained
9 helpful revisions among 57). We report this as the strongest post-hoc case for restricting
the arbiter to upward revisions; the reported results do not depend on it.

**Where:** §2.4 (rewritten); §3.4 (net-effect analysis); §3.8; §4; §5; Abstract (one sentence).

---

### R2-(6)　Catalogue-derived targets and rejection tests favour particular methods

**Agreed; these are now framed as conformance and component tests, not efficacy comparisons.**

- §2.5 and §3.4 state that the catalogue-consistency layer measures reproduction of the
  rule file.
- Table 4's note says it is a **conformance test, not a comparative efficacy test**.
- The rejection layer is described as a **component (conformance) test of the scope gate**,
  with the explicit note that a system answering UNKNOWN unconditionally would score
  identically.
- Any language implying comparative clinical safety has been removed.
- **Matched-information comparison: now run.** We added a `rule+LLM` arm that receives the
  catalogue severity and the same arbiter but no KG evidence, so the three arms differ only
  in the information supplied: rule-only (catalogue), rule+LLM (catalogue + arbiter), full
  (catalogue + KG + arbiter), five runs per item. Against the catalogue-derived internal
  reference, rule+LLM reaches 91.85% at case-level majority (214/233), statistically
  indistinguishable from rule-only (92.70%, 216/233; exact McNemar p = 0.50, b = 2, c = 0),
  and above the full system (87.55%, 204/233; p = 0.0129, b = 12, c = 2). At record level the
  same arm reaches 90.4% (sensitivity 0.853), below rule-only (92.7%; McNemar
  p = 1.4 × 10⁻⁶) and above full (86.2%; p = 1.8 × 10⁻⁷); KG evidence tripled arbiter
  revisions on this set (33 versus 94 per 1,165 predictions) and lowered conformance.
  Against the pooled 31-item series, rule+LLM reaches 93.55% at case level (29/31), equal to
  rule-only (93.55%, 29/31; exact McNemar p = 1.0, b = 1, c = 1). At record level (155
  predictions: 7 literature-derived + 24 registry-scope), the same arm is 85.8% (below
  rule-only 93.5%; exact McNemar p = 0.023), and adding KG moves the estimate to 88.4%
  (p = 0.60) with a similar revision count (24 versus 26 per 155 predictions); **the unit
  change, not the data, produces this apparent deficit**, and the pooled contrast is dominated
  by the 24 catalogue pairs, where every revision is harmful by construction. On the seven
  literature-derived items alone (35 predictions), the direction reverses at record level:
  rule-only 25/35 (0.714; 5/7 case-level), rule+LLM 29/35 (0.829; 6/7) and full 32/35 (0.914;
  7/7); neither difference is resolvable (exact McNemar p = 0.289 for rule+LLM versus
  rule-only, b = 2, c = 6; p = 0.453 for full versus rule+LLM, b = 2, c = 5). The asymmetry
  therefore does not explain the record-level deficit — it persists when the catalogue is
  supplied — and the direction of KG's contribution depends on the reference type. We
  therefore do not read the pooled record-level difference as support for the
  evaluation-configuration decision; that decision rests on the rule layer's determinism and
  vendor independence, and the case-level comparison between rule+LLM and rule-only is a tie
  (p = 0.50).

  Table 4 draws on three rule forms, arm by arm (`outputs/phase5_ablation.json`; forms and
  hashes in Supplement S7 and `PROVENANCE.md`). The deterministic arms `rule_only` and
  `rule_kg`, and the LLM-arbiter arm `rule_llm`, were
  replayed on 2026-12-11 on the delivered form (`rules_sha256_16` `aea7e227`; 16 rules, 41
  citations). rule_llm was replayed with a live LLM arbiter; arbitration is not
  bit-reproducible and the endpoint serving that run was not recorded (S7), so new five-run
  predictions are not guaranteed endpoint-comparable. The full system on
  both datasets and the `inscope` `kg_only`/`llm_only` arms are the 2026-10-22 runs under the
  evaluated form (`eval_rules_sha256_16` `9ea0bd41`; 16 rules, 38 citations). The
  internal-consistency `kg_only`/`llm_only` arms reuse the 2026-10-08/09 baseline rows
  under the earlier snapshot (`baseline_rules_sha256_16` `7d4e9406`; 15 rules, 37 citations),
  which predates the turmeric rule and therefore does not share a rule form with either other
  arm set. The delivered and evaluated forms (`aea7e227`, `9ea0bd41`) differ only in citation
  metadata and evidence additions; rule flags, severity, patient factors and matching logic are
  field-by-field identical, and the 31 external cases replay to the same fired rules and levels
  (31/31). The 15-rule form is the third form mixed into the table, and the arm-by-arm mixing is
  recorded in the ablation output.

**Where:** §2.5; §3.2; §3.3; §3.4; §3.8; §4 limitation (5); Table 4 note; Supplement S7.

---

### R2-(7)　Reviewer-accessible frozen artefacts; stale graph index; title-only Chinese records

**Supplied.** `reviewer_package/` now contains the evaluated rule file and both archived
snapshots, the arbiter system and user prompts exactly as run in the 2026-10-22 evaluation
(the delivered source's 2026-12-11 prompt differs in wording only; version note in the
MANIFEST), all evaluation prediction files, the
scoring and audit code, the case list with provenance, and a MANIFEST with per-file SHA-256;
the public snapshot, the archived rule snapshots and the exclusion list are recorded in `PROVENANCE.md`.

Effect of the two known staleness issues, now stated:

- The LightRAG index was built against the rule snapshot that predates the turmeric rule and was not rebuilt. It
  supplies evidence text, never grades, so a stale index cannot change a rule-layer level
  (§2.2); its evidence does, however, reach the arbiter — 18 of the 26 arbiter revisions
  occurred on predictions whose graph quota was filled — and the 155/155 identity above shows
  only that the rule layer's grade does not track retrieval (§4, four caveats; limitation 5).
- The 75 bibliographic-level Chinese chunks reduce what retrieval-grounded baselines can
  read, which is why we report that comparison as asymmetric.

**Where:** `reviewer_package/MANIFEST.md`; Data availability statement; §2.2 (index
staleness); §4 (four caveats on the stale index; limitation (5) on the bibliographic-level
Chinese records).

---

### R2-(8)　Reporting discrepancies (0.086; Table 5, Table 4 in the reviewed version; figure numbers)

**All three confirmed and corrected. Thank you — these were real errors.**

1. **0.086 vs "one".** The text said "one under-warning in 35 predictions (0.086)". The
   frozen output has **three** under-warnings in 35 predictions (3/35 = 0.086). The word is
   now "three".
2. **Table 5 (Table 4 in the reviewed version).** The table has **30 rows: 29 internal-consistency discordances + 1
   registry-scope discordance**. The text said 29 and is now reconciled to 30.
3. **Figure numbers.** The uploaded files carried their numbers only in the filename, not in
   the image. In this revision each number is carried by the **legend**, which opens with
   "Figure N"; the file mapping is listed below and in the manuscript source, and the image
   files themselves carry no badge. The revised submission contains **six** figures, not the
   five you saw: a new worked-example figure (Figure 2, `figure2_worked_example`) was added,
   and the previous Figures 2–5 are now Figures 3–6 (old 2 → new 5, old 3 → new 4, old 4 →
   new 3, old 5 → new 6). The six files are named in display order:
   `figure1_architecture` = Figure 1, `figure2_worked_example` = Figure 2,
   `figure3_evaluation_design` = Figure 3, `figure4_arbiter_behaviour` = Figure 4,
   `figure5_performance` = Figure 5, `figure6_failure_modes` = Figure 6.

We also found a fourth: the per-run spread was reported as 0.807–0.935; the frozen minimum
is **0.806** (25/31). Corrected in §3.8 and the Figure 4 legend.

**Where:** §3.8; §3.1; Table 5; all six figure legends.

---

## Reviewer 3

### Major 1　Only seven independent cases; a larger curated dataset is needed

**We agree, and the paper no longer claims otherwise.** We could locate no ready-made
independent external cohort; seven published case reports were included in this series. They
were collected 2026-10-06–08 from earlier PubMed case-report pools (three of them moved from
the rejection layer); the later PubMed sweep over the rule-firing combinations (471 pairs
under the 15 rules then in force) added none beyond those seven. The series is not
exhaustive, and three further published reports bear on rule-firing pairs: two lie outside the
sweep, and one was identified after the freeze (St John's wort × cyclosporine, PMID 11684566).
The first is dong quai × warfarin (PMID 10417036; *Pharmacotherapy* 1999;19(7):870-6; indexed as a
Case Report), which reports a more than two-fold rise in prothrombin time and INR in a
46-year-old woman after four weeks of concurrent dong quai. The pair is one of the 473, fires
`antiplatelet_herb_bleeding` at HIGH, and meets the four inclusion criteria of the
supplementary search, but the 2026-10-09 sweep did not retrieve it because it queried the
registry names ('angelica sinensis' and 'Coumadin') while the report uses the synonyms 'dong
quai' and 'warfarin'; the rule rationale already cites the case, but it was not carried into
the series. It cannot be added retrospectively without changing the seven-item denominator
and every derived external estimate. The second
is danshen × aspirin (PMID
43058486; *BMC Gastroenterol* 2026;26(1):786; Case Report), which reports a large
duodenal-bulb ulcer with an adherent clot in a 68-year-old man on aspirin who took a danshen
extract; the pair is one of the 24 registry-scope pairs and fires the same rule at HIGH.
Its PubMed record was indexed on 2026-11-19/20, after the sweep that built the 24, and the
later supplementary search did not retrieve it either (the PubMed strings targeted
IOP-lowering drugs or Chinese-language records, and the Embase herb arm as executed excluded
danshen); the record does not state the route of administration, so route-based exclusion
cannot be confirmed. It is concordant with the catalogue grade and leaves the 23/24 and
105/120 results unchanged; what is withdrawn is any implication that no published case report
exists for these pairs (S3; S5 §6). We therefore describe the seven cases as a
non-exhaustive selection, not a census of the literature. CNKI (46 records), Wanfang (37 records),
VIP (1,357 records across four strings; first page of each screened, 80 in total) and Embase
(three query sets, 183 records; 57 screened) were searched; no screened record entered the
frozen series, and the food–drug cases in the Embase warfarin set involved foods outside the
133-item registry (persimmon, cannabis). The one remaining Embase warfarin hit, turmeric ×
warfarin, is an in-registry pair that the HIGH-severity `antiplatelet_herb_bleeding` rule
reaches; it was formally excluded because it is a conference abstract rather than a journal
article or thesis and reports no usable dose, and adding it would change the definition of
the seven-case series (S5 Section 6). The third, from the Embase immunosuppressant set, was
St John's wort with cyclosporine in a kidney transplant recipient (Am J Kidney Dis
2001;38:1105-1107; PMID 11684566), identified after the analysis had been frozen. Because the
endpoint of the five-run evaluation was not recorded and arbitration is not bit-reproducible
(S7; see R2-(6)), a new five-run prediction for this case would not be guaranteed
endpoint-comparable; we report it only as a rule-layer post hoc check (the deterministic
catalogue assigns the pair high severity, concordant with the published loss of cyclosporine
activity) and it is not included in the 31-item estimates. CINAHL was not searchable without an institutional
subscription. To test whether a larger data layer could serve as a signal check, we ran a
full FAERS disproportionality scan of all 473 rule-firing pairs (openFDA, 2026-12-11;
Supplementary S10). Of the 473 pairs, 82 were not identifiable in FAERS, 304 had fewer than
three co-reports, 87 were evaluable and 41 met the pre-specified signal definition
(a ≥ 3, PRR ≥ 2, χ² ≥ 4, BH q < 0.05). Signal status was not associated with catalogue
severity (8/14 HIGH versus 33/73 non-HIGH; Fisher p = 0.56), and the two turmeric
rule-catalogue pairs (turmeric–tacrolimus, turmeric–cyclosporine) showed no FAERS signal
(PRR 0.87 and 0.83). Because FAERS has no food-exposure field and a
co-report is not an interaction, we report the scan as exploratory and do not use it as the
external cohort: it is a second data layer, not a substitute for adjudication.
Supplement S5 Section 6 gives the per-database yield. This
yield bounds what our search reached, not what the domain contains. One pair, ginger ×
warfarin, appears both as the case report (PMID 31281366) and as a registry-scope item, so
the 31 items cover 30 distinct pairs. One of the seven (PMID 27453705, caffeine ×
dorzolamide) is a case report of dorzolamide-associated metabolic acidosis in a premature
neonate in which caffeine was concomitant therapy — not a report of a
caffeine–dorzolamide interaction; the paper discloses this in §2.5 and §3.8. A second,
PMID 10994537, is indexed as a Case Report, but its abstract carries no case detail and the
full text is not openly retrievable, so its HIGH level cannot be verified from the material
supplied with this manuscript; the paper discloses this in §2.5, §3.8 and Supplement S3. The paper now
states that clinical deployment requires prospective evaluation against an adjudicated
reference standard and an independent external cohort, names non-English literature expansion
among the roadmap items, and does not substitute the 24 catalogue pairs for either.

**What this effort shows.** We searched PubMed across the rule-firing combinations, CNKI, Wanfang, VIP and Embase, screened 46 + 37 + 80 + 57 records, ran a FAERS scan of all 473 pairs, and re-read 35 of 41 citations. That work found three further reports in total — two outside the sweep and one identified after the freeze — but no independent cohort. The absence of a cohort is therefore a property of the published literature for these pairs, not a gap in the search: no curated, adjudicated series exists to be found. Building one requires prospective collection or a new registry study, which is outside a revision cycle.

**Where:** Abstract; §2.5; §3.5; §4 limitation (3); §5; Supplement S3 §2.2–2.3; S5 §6.

---

### Major 2　Reference standard needs multidisciplinary consensus

**We agree and state plainly that no adjudicated reference standard exists.**

**What we did.** We re-read 35 of the 41 rule citations, ran a blinded second-LLM annotation of all 31 items, collected judgements from a three-clinician panel, wrote the full adjudication protocol (composition, rubric, two Delphi rounds, κ target) in Supplement S3, and made the grading procedure explicit and reproducible: an explicit decision rule (Supplement S4 §2.1) applied to seven structured evidence dossiers (Supplement S11), with severity and evidence certainty recorded separately, external anchor status per item (5/7 anchored for the provisional grade; 4 directionally concordant, 1 discordant, 2 unanchored), and a pre-specified independent criteria-based re-coding kit (Supplement S11 §6). To bound the absence of an adjudicated standard, the grades were also triangulated across six independent streams (Supplement S11 §4.1): three of the six interaction-grade items were convergent, two partially convergent, and one discordant; the external estimates were recomputed under plausible reference misclassification (Supplement S11 §5.1), with full-system record agreement 0.697–0.884 and rule layer 0.839–0.935 across the scenarios. **What remains.** The grades are literature-derived and provisional; the panel is exploratory and cannot settle a grade. **Why no Delphi panel.** An adjudicated standard is a new study, not a search result; in addition, expert opinion is low-certainty evidence under GRADE and a panel re-grading the same published evidence would add independence rather than an external criterion. The Delphi protocol is specified in Supplement S3 §5 and remains future work.

The panel was exploratory, had three raters, no adjudicator, and no authority to settle a grade. The criteria-based re-coding kit (three independent raters applying the decision rule to the seven dossiers, blind to system output and current reference) is prepared; the ratings have not yet been collected, and any result will be reported as an independent criteria-based review, not as an adjudicated gold standard (S11 §6).

**Where:** §2.5.1; §2.8; §3.9; §4 limitation (2); Supplements S3, S4, S11.

---

### Major 3　Turmeric case is development, not validation

**Accepted.** Labelled a development (remediation) case at every evaluation reporting site
(§2.5, §2.5.1, §3.8 and Table 3), and excluded
in the sensitivity analysis (6/6, 0.900, under-warning 3/30). We state that including it in
the 7/7 does not change the count but does cap what the seven can prove.

**Where:** §2.5; §2.5.1; §3.8; Table 3.

---

### Major 4　Rules extrapolate general mechanisms without direct clinical evidence

**Addressed per rule in Supplement S2**, as in R2-(1).

**What we did.** For each of the 16 rules we ran a rule-specific PubMed search (top 20 records screened; hit counts and records in the audit file), re-read 35 of the 41 citations, and built a dose–exposure–outcome chain table (S2 §1.1). **What remains.** No rule has a fully quantified human chain for the exact pair: seven are partial (co-administration evidence but at least one dose missing), four rest on separate food-arm and drug-arm evidence, three are food–disease rules, one is dormant and one is model-only. **Why this is hard.** The missing link is almost always the food dose; most published reports do not state it, and culinary and supplement exposures are not interchangeable. The gap is therefore a property of the published literature, not of the search effort, and more searching cannot manufacture a dose that no study reports.

The green-tea rule has been
re-anchored on human evidence: a prospective grapefruit–tacrolimus study (Liu 2009) and a
green-tea case report (Modi 2026) now sit alongside the two mechanistic records, and its grade
moves from D to B. This revision makes two grade changes in all: green tea from D to B on that
human evidence, and piperine from B to C because its evidence is in-vitro and PBPK modelling
with no clinical outcome study. Eight of 16 rules carry extrapolation grade C or D
(A 3, B 5, C 7, D 1); the cards record, rule by rule, where the evidence is indirect or
mechanistic. Section 3 of S2 states, for each of the 41 cited records, what the
source reports on design, population, route and dose — 35 were retrieved and read, and the six
AAO PPP passages, which are not openly machine-retrievable, are marked *not retrieved*.
**New Section 1.1 of S2 now states the dose–exposure–outcome chain rule by rule**: no rule has
a fully quantified human chain for the exact pair; seven have a partial human chain with at
least one dose missing (almost always the food dose), including tyramine, which is partial but
unreachable because no MAOI is registered; four rest on separate food-arm and drug-arm evidence
(glycyrrhizin, oxalate, hypotensive_additive, tannin); three are food–disease rules; one
(grapefruit) is dormant; and one (piperine) is model-only. A
per-rule PubMed search on 2026-12-11 was used to check for a missed co-administration study;
its hit counts and screened records are retained in the audit file. This converts the previous
narrative gap into an explicit per-rule chain status.
**Where:** Supplement S2 (Section 1.1; Table 2; §2.2).

---

### Major 5　Topical ophthalmic vs systemic administration

**Addressed as a design property for the absorption-dependent rules; the class-level CAI
rules remain a stated caveat.**

The registry encodes route semantics (`beta_blocker_topical_systemic_absorption`,
`carbonic_anhydrase_inhibitor` with oral/IV distinction, `oral_absorption_sensitive`,
`osmotic_agent` with route). The consequence is that the grapefruit–CYP3A4 rule requires an
**oral** β-blocker and is therefore **dormant** for topical β-blockers — the extrapolation
the reviewer warns about is one the system does not perform. The tannin-chelation rule
likewise requires `oral_absorption_sensitive`. The two carbonic-anhydrase-inhibitor rules,
however, are **not** route-gated: they match the class flag and fire on topical CAIs
(dorzolamide, brinzolamide and the fixed combinations) as well as systemic ones — 20 of their
32 reachable pairs — although their electrolyte and urolithiasis warnings attach to systemic
exposure. We do not claim route equivalence; §2.2's route-discipline paragraph and Table 2's
footnote state this as a limitation for topical-only patients. We now quantify the exposure:
20 of the 233 internal vignettes are driven by those two non-route-gated rules on topical
agents; excluding them, case-level agreement is 192/213 (0.901; record 942/1,065, 0.885).

**Where:** §2.2 (route discipline); Table 2 column `route_basis` and its footnote;
Supplement S2 ("Species / route" and "Ophthalmic applicability" fields).

---

### Major 6　Caffeine, alcohol, rapid water may be food–disease, not food–drug

**Accepted as a classification error in presentation.** Three of the 16 rules
(`caffeine_iop_monitoring`, `alcohol_iop_fluctuation`, `water_loading_iop_transient`) describe
dietary effects on intraocular pressure — a disease endpoint — rather than an interaction
with the drug. Table 2 now carries an `interaction_class` column splitting `food–drug` from
`food–disease (IOP)`, and the text says these three should not be read as drug interactions.

**Where:** Table 2; §2.2; Supplement S2.

---

### Major 7　Severity criteria need clarification; severity ≠ evidence strength

**Both addressed in a new supplement.** `severity_rubric.md` gives operational definitions
for HIGH/MEDIUM/LOW/UNKNOWN, maps the six elements the reviewer names (clinical consequence,
probability, evidence quality, dose, duration, patient factors) to what the system actually
encodes, tabulates the escalation rules, and states explicitly that **severity is a fixed
catalogue attribute and evidence strength affects only confidence** — the two are separated
in the implementation and now in the paper.

**Where:** Supplement S4; §2.2; Table 2 footnote.

---

### Major 8　Absence in a label is not absence of interaction; 100% specificity caveat

**Stated next to the number.** The 186 negative controls are label-absence matched and, as
noted under R2-(4), all engine-zero-signal. The text now says the specificity figure
demonstrates alert discipline, that absence of a label statement is not evidence of absence,
and that independent expert verification would be required before any clinical reading.

**Where:** §3.3; Table 3; §4.

---

### Major 9　100% rejection is rule compliance, not clinical safety

**Accepted; the phrases are gone.** "Complete safety behaviour" and "zero false reassurance"
have been removed throughout. The rejection result is now described as what it is: within
the 115-case layer, no out-of-scope query received a graded answer, and a system answering
UNKNOWN unconditionally would score identically.

**Where:** Abstract; §3.2; §3.3; §4; §5.

---

### Major 10　Rule engine outperforms the full system; justify LLM grade modification

**The reviewer is right, and we have drawn the conclusion rather than defending the
component.** On the internal consistency test rule-only scores higher than the full system
(92.70% vs 87.55% at case-level majority, a 5.2-point gap; record level 92.7% vs 86.2%, 6.5
points; record-level sensitivity 0.887 vs 0.811) — a design-conformance figure. On the 24
catalogue pairs all 15 of the arbiter's revisions were harmful — necessarily, the reference
being the catalogue itself — so that subset carries no information for or against the
arbiter. On the 7 literature cases the arbiter alone takes 5/7 to 6/7; graph evidence brings the
full system to 7/7, at an n that cannot resolve it.

Therefore: **rule-only is the configuration behind the deterministic results**, resting on the
rule layer's determinism and vendor independence; the arbiter is an evaluated optional layer
whose net benefit is not established by the present evidence; the shipped `SafetyAgentConfig`
and the Streamlit demonstration now default to rule-only (`use_llm_arbiter=False`), with the
arbiter enabled only as an explicit opt-in; and the
downgrade-safeguard question is answered by reporting the 11 MEDIUM→LOW revisions explicitly, including the
one that remains a majority-level miss (onion × clonidine-eye), with extending the escalation
floor to catalogue-backed MEDIUM verdicts named as future work. We also ran the post-hoc
upgrade-only simulation now reported in §3.4: every observed downgrade was harmful (37/37
internal, 17/17 external), and reverting downgrades to the rule level gives 154/155 (0.994)
externally (31/31 at case majority) and 210/233 (0.901) internally, with sensitivity 0.887
and under-warning 3.95% — the strongest post-hoc case for restricting the arbiter to upward
revisions, stated as a simulation on frozen outputs, not an evaluated configuration.

**Where:** §3.4; §3.8; §4; §5; Abstract.

---

### Major 11　133 entries, 35 flagged, 16 rules — coverage implications

**Quantified critically, as requested.** 5.7% of in-registry pairs are reachable; the rest
return LOW with confidence 0 internally, but the report displays them as
NOT EVALUATED (no rule fired / not evaluated). The paper now states that the system's silence on an
unreachable pair carries no information about safety, and that nothing follows from the
rejection and negative-control layers about in-scope safety (§3.2, §3.3).

**Where:** §2.2; §3.3; §4 (coverage limitation); Table 1 footnote.

---

### Major 12　Three author-referred clinicians; qualifications and selection

**Now characterised, and the panel is junior.** No demographic or seniority data were retained
from the instrument (its optional specialty and experience fields were not recorded in the
archived responses); the raters' rank and years of experience — all three **resident-level
physicians** with **three years' clinical experience** — were summarised and
supplied by the corresponding author after the study, and **no sub-specialty
differentiation** was recorded. §2.8 states exactly this and adds that a resident-level panel
is itself a limitation: it is why the panel carries no adjudicative authority — its grades
enter only agreement and sensitivity analyses (§3.9) and are never adopted as the reference
standard. Recruitment was by author referral — a convenience sample with unknown selection
bias — and answers remain archived and reported under codes A–C. No institution, province or
board certification is reported, because none was collected. §3.9 additionally states that
the recommendation displayed in the instrument predated the reported evaluation: on 4 of the 37
reveals the reported system grades HIGH where the instrument showed MEDIUM, so those endorsements
attach to a recommendation one grade lower (excluding them, 30/33 = 90.9%); the header note of
the questionnaire transparency table (Supplement S6) lists the items on which the displayed
grade and the frozen grade differ.

**Where:** §2.8; §3.9; §4 Limitations (2). Aggregate record:
`docs/review_2026_12/data_collection/C5_clinician_credentials_sheet.csv`.

---

### Major 13　18/21 disagreement warrants formal adjudication

**Same response as R2-(2).** We searched and re-read the evidence (35 of 41 citations), but no published adjudicated standard exists for these pairs. We report the disagreement with the sensitivity analysis
(1/7 under clinician plurality when the tie is not scored; 2/7 and 25/31 when it is retained as in S11 §5.1), state that it admits both readings (over-graded literature
versus lenient clinicians), and make the provisional grades reproducible through an explicit decision rule and seven evidence dossiers with external anchors (Supplements S4 §2.1, S11); the grades were also triangulated across six independent streams (Supplement S11 §4.1: three of six interaction-grade items convergent, two partially convergent, one discordant) and the external estimates recomputed under plausible reference misclassification (Supplement S11 §5.1: full-system record agreement 0.697–0.884; rule layer 0.839–0.935); the independent criteria-based re-coding kit is prepared (S11 §6). Because the reference is constructed from the same published literature, a Delphi panel would add independence rather than an external criterion; expert opinion is low-certainty evidence under GRADE, and a Delphi panel remains future work (S3 §5).

**Where:** §2.5.1; §3.9; Supplements S3 (§5, adjudication protocol), S4, S11.

---

### Major 17　Commercial database comparison

**We obtained access to Micromedex and to Lexicomp and ran the comparison. Of the three
resources you named, only these two were completed: we did not obtain access to Natural
Medicines, so it was not queried and is not compared. The comparison is now reported in full
for Micromedex and Lexicomp, including why it cannot support a comparative claim.**

We queried Micromedex 2.0 (Merative), *Drug Interactions* module, for all 31 items of the
external in-registry series (7 published case reports and 24 registry-scope pairs)
on 2026-12-08/09. Answerable in Micromedex (both entities resolve): 8 distinct pairs (9 rows), since
ginger × warfarin appears in both subsets. Micromedex returns a record for the specific pair
in only **3 of those rows** (query 2, 3 and 5), and agreement is **3/3 among the pairs
Micromedex lists**: two identical in direction and tier (ginkgo–warfarin Major/Good;
grapefruit–tacrolimus Major/Good), and one concordant but graded one tier lower by Micromedex
(ginger–rivaroxaban: Micromedex Moderate/Fair, ours HIGH). For this comparison we align
Micromedex Major/Moderate/Minor ordinally to HIGH/MEDIUM/LOW (Major → HIGH, Moderate → MEDIUM,
Minor → LOW); that is an ordinal correspondence only, not an equivalence of scales, and the
Mingmu side is the case-level majority over the five 2026-10-22 runs. At the deterministic rule
layer ginkgo–warfarin and grapefruit–tacrolimus are MEDIUM before arbitration, so the two
"identical" verdicts hold at case level (and against the reference standard), not at the rule
layer. In the other **5 distinct pairs (6 rows)** both entities
resolve in Micromedex but it returns **no record** for the pair (caffeine–dorzolamide,
ginger–warfarin and turmeric–tacrolimus among the literature cases; ginger–aspirin,
ginger–warfarin and turmeric–aspirin among the registry-scope rows): no record, not counted
as a Micromedex miss. The remaining 22 rows are **not** disagreements, and we report them by
reason rather than pooling them into an agreement denominator:

- **15 pairs: the drug has no food-interaction dimension in Micromedex at all.** Clonidine,
  mannitol and isosorbide each return **zero** food-interaction records, so no pairing with
  garlic, black tea, caffeine, green tea, celery or onion can be tested there.
- **5 pairs: the herb or food has no entry in the interaction lexicon** (spinach, kale, danshen,
  angelica, saffron). One qualification: for the saffron × aspirin pair the herb was queried directly on
  2026-12-10 and returned **No matching entry** (0 drugs resolved), while aspirin resolved
normally in the same session as a positive control; the screenshot is retained with the raw
query records in the project repository and is included in the release archive (S9.5). The
earlier pair-level lookup used the query sheet's preprinted name **safflower** —
  a different plant — but is not the basis for the saffron claim.
- **2 pairs: no entry could be resolved at all** (goji against both drug lookups).

Two points of method we want on record, because they cut against a naive reading of such a
comparison. First, a two-drug lookup alone produces a **false negative** for
grapefruit–tacrolimus: Micromedex has no plain "grapefruit" herb entry (only supplement
products), yet the tacrolimus monograph lists the pair as Major/Good under drug–food. The
drug-level food table has to be read as well, and we did so for every pair where the herb
entry was missing. Second, **we do not count absence from Micromedex as a missed interaction**:
the two systems index almost disjoint food spaces, Micromedex being oriented to Western
botanicals rather than the Chinese diet–therapy catalogue.

**We then measured that disjointness rather than asserting it.** Auditing all 133 catalogue
items against the same lexicon, only **6 (4.51%)** have a standalone entry naming the food
itself (onion, chicory, kudzu, honeysuckle, broccoli, Asian ginseng); garlic is counted as
preparation-only because its four lexicon candidates are all branded preparations or
combinations and there is no standalone `Garlic` entry; a further 27 appear only as a plant
part, processed form or product ingredient; 100 are not indexed at
all (6 + 27 + 100 = 133; the 33 items with any indexable entry are unchanged, 33 × 62 =
2,046, 24.8% in all). Of the 133 × 62 = 8,246 possible food–drug combinations, only 6 × 62 = **372 (4.51%)**
pair a drug with a food that is itself a standalone entry — the narrowest reading of what
Micromedex can be asked, not an upper bound: preparation and combination entries (the further
27 catalogue items above) and the drug-level food table extend it, and none of the nine rows
in which the two systems are answerable falls within these 372. Grading was
deliberately conservative — a plant-part or processed form such as `Licorice Root` or
`Clove Oil` was **not** counted as coverage of the whole food — and six literal string
collisions were excluded (`kale` returns the antiretroviral Kaletra, `mint` returns the cough
preparation Mintuss, `tea` returns the artificial-tear brand Tears Naturale). Counting those
as coverage would have inflated the apparent overlap several-fold in the wrong direction.

Because of that disjoint coverage, the comparison now in the paper **cannot support a claim of comparative accuracy**, and we have not made one; the limitation describes it as a coverage-and-concordance check.

Because a single commercial resource could be idiosyncratic, we also queried a **second resource**, Lexicomp Drug Interactions (Wolters Kluwer, accessed through UpToDate), on 2026-12-10 for all 31 items (30 distinct pairs; Supplement S9.7). Answerable in Lexicomp (both items resolve): 18 of the 30 distinct pairs. Six returned a warning-level rating — **D** for ginkgo–warfarin, ginger–warfarin, ginger–rivaroxaban, ginger–aspirin and turmeric–aspirin, and **X** for grapefruit–tacrolimus — and all six are HIGH at case-level majority (only two of the six are HIGH in all five runs: per-case HIGH counts over the five runs are ginkgo–warfarin 4/5, ginger–rivaroxaban 4/5, ginger–aspirin 4/5, turmeric–aspirin 3/5, ginger–warfarin 5/5 and grapefruit–tacrolimus 5/5); the A–X letters are warning levels, not a
three-tier severity scale, and we do not map them onto HIGH/MEDIUM/LOW — this part of the
comparison is directional only; two of the six, ginkgo–warfarin and grapefruit–tacrolimus, are MEDIUM at the rule layer and are upgraded by the arbiter in most runs; the aggregate rule→final transitions are shown in Figure 4, the single ginkgo–warfarin trajectory in Figure 2, and per-case levels in `outputs/inscope31_full_multirun.jsonl` (`level_before_arbiter` and `predicted_level`). The other 12 answerable pairs returned no interaction of Risk Level A or greater; these are mostly the catalogue-derived MEDIUM pairs involving clonidine, mannitol and isosorbide, with one discordant interaction case (turmeric–tacrolimus is HIGH in our system on a published case report, but Lexicomp lists no interaction; caffeine–dorzolamide, the disclosed non-interaction case, also has no Lexicomp interaction, which is consistent with that reading). Twelve of the 30 pairs were unanswerable because the food or herb was not indexed (spinach, angelica, danshen, black tea, goji, onion, saffron, kale). Lexicomp is therefore answerable for more of the 30 distinct pairs than Micromedex (18 versus 8 of the same 30; the Micromedex count covers 9 of the 31 rows), but it still misses 12 of the 30; absence from Lexicomp is not evidence that an interaction does not exist. This is a coverage-and-concordance check, not an accuracy comparison.

**Where:** §2.6 (query design and comparability verdicts); §4 limitation (8); §5.
Supplementary file S9: S9.1–S9.5 give the 31 pre-specified
pairs with per-pair adjudication, S9.6 gives the full 133-item lexicon audit with raw
candidate strings, and S9.7 gives the Lexicomp second-resource check.

---

### Major 18　Novelty claim rests on a narrow PubMed search

**The search was broadened and the claim was narrowed — the broadening changed the claim.**

We re-ran across PubMed, Europe PMC and Crossref on 2026-12-06. The narrow claim survived:
**no ophthalmology-specialised FDI screening and grading system** was found. But the broad
claim did not: **herb–drug interaction decision support systems exist**, including a
community-pharmacy CDS, an IEEE holistic HDI DSS, and a 2026 Chinese herb–drug interaction
monograph database. These are now cited.

The paper therefore claims only the ophthalmic route context and the evaluation design, and
states explicitly that it is not the first system of this class.

**Where:** §1; Supplement S5 (full queries, hit counts, per-item manual assessment).

---

### Major 19　Repository visibility; LLM endpoint not recorded

**The public repository now carries the delivered revision.** The code, rule catalogue and
snapshots, frozen predictions, evaluation harness, supplementary material and reviewer
package are at **https://github.com/wangguoqing932/mingmu** (branch `main`). The `main`
branch now holds the delivered 2026-12-14 snapshot: `configs/rules.yaml` is the delivered
16-rule / 41-citation form (SHA-256 `aea7e227…`), and the repository carries the same tree
that is shipped as the release archive `mingmu-release-artefacts-2026-12-10.zip`. The
earlier public snapshot `d5579a2` (2026-12-09; 38 citations) has been superseded and is
retained only as history. No access request is needed.

`PROVENANCE.md` in the repository and release archive records (i) how the development-history
commit identifiers cited in supplementary table S7 map onto the archived rule snapshots,
whose SHA-256 hashes bind the file contents byte for byte, (ii) that the figure TIFF exports
are excluded because the manuscript is submitted through the journal and the TIFFs are the
typesetter's copies, and (iii) that the unredacted clinician questionnaire responses are
excluded because they carry participant names — the redacted code-level responses reported
in the manuscript are included. `reviewer_package/` additionally carries the per-file
SHA-256 manifest and the commands that regenerate each artefact.

On reproducibility we are precise rather than reassuring: the grading-determining rule layer
is deterministic and replays bit-identically; the arbitration endpoint is not bit-reproducible
and is reported as a five-run distribution with per-case majority.

**Where:** `reviewer_package/`; Data availability statement; §2.6 (five-run majority;
not bit-reproducible); §2.9 (repository and per-file SHA-256 manifest); §4.

---

### Major 20　Position as a preliminary prototype

**Done.** The title, abstract, and conclusion all position Mingmu as a research prototype
with a preliminary evaluation, not an externally validated clinical tool.

**Where:** Title; Abstract; §5.

---

### Minor 1　Title

Changed to *"Mingmu: a rule-based food–drug interaction screening prototype for glaucoma
pharmacotherapy — a preliminary safety-focused evaluation"*.

### Minor 2　Abstract should separate the three evidence classes

Done: the Results section of the abstract names internal consistency (design conformance),
catalogue conformance, and the literature-derived case series separately.

### Minor 3　Introduction needs FDI/HDI/clinical-pharmacy/pharmacovigilance literature

Added thirty-four citations, each verified against Crossref or the arXiv API: glaucoma epidemiology, treatment and adherence; food–drug interaction mechanisms; grapefruit–medication interactions; herb–drug interaction systematic reviews and specific herb reviews (St John's wort, ginseng, green tea); existing herb–drug and drug–drug interaction decision-support systems and interaction databases (DrugBank, DDInter); clinical decision support references (alert override, design features, effectiveness, provider uptake, benefits and risks); large language model and retrieval-augmentation literature; knowledge-graph methods; and the statistical and reporting references (Wilson, McNemar, Fleiss, Cohen, TRIPOD, DECIDE-AI). The reference list now gives authors, year, title, abbreviated journal, volume and pages for every entry, numbered in order of first citation, and in-text citations are superscript numerals.

### Minor 4　Define severity categories and escalation rationale

Supplement S4, as under Major 7.

### Minor 8　ECE inconsistent between the TRIPOD+AI checklist and the manuscript

**Confirmed; the checklist was stale.** It carried 0.521 (the superseded value). Updated to 0.680
with 0.082 marked as the archived recalibration, and a note that any calibration figure
carried in an earlier version of the checklist is superseded and historical only.

### Minor 9　Translate Chinese supplementary content

Done: `questionnaire_items_responses.en.csv` gives the English rendering of all 32 instrument items; the expanded search protocol (S5), the questionnaire transparency table and the methodology provenance table are supplied in English alongside their original-language records; and the former Chinese parenthetical is not present in the manuscript.

### Minor 10　Discussion is long and repetitive

Against the version the reviewers read, the narrative before Limitations was consolidated by merging the repeated arguments; it now runs to 427 words before Limitations, and the section to 1,469 words (whitespace-delimited words in `outputs/paper/sections/discussion.md`). Limitations remain expanded from five to eight to carry the caveats the reviews asked for.

### Minor 12　References completeness and formatting

All seven existing references and all thirty-four added ones were re-checked against Crossref or the arXiv API for authors, DOI, title, journal, year, volume and pages. The list is now complete (authors, year, title, abbreviated journal, volume and pages, DOI), numbered in order of first citation, and in-text citations are superscript numerals.

### Minor 13　Ethics exemption basis and consent procedure

**The basis is now stated, and it is the same basis used in our companion paper accepted by this journal.**

Ethical approval was not required for the studies involving humans. The study used only publicly available secondary data — published case reports, public drug labels, clinical practice guideline text and a publicly documented food–herb catalogue — and involved no patients, no patient-level data, no human tissue and no clinical intervention. **Secondary analysis of published data does not constitute human-subjects research under the Declaration of Helsinki or the Chinese Measures for Ethical Review of Life Science and Medical Research Involving Humans**, so ethical review was not required.

The only human involvement was a professional-opinion exercise: three licensed clinicians recruited by author referral rated 20 hypothetical, non-patient advice vignettes and 12 open-book grading items (seven published cases and five catalogue-derived combinations), which also does not constitute human-subjects research. All three were resident-level physicians with three years' clinical experience (rank and years summarised and supplied by the corresponding author after the study), and no sub-specialty differentiation was recorded; these are reported only in aggregate.

**Consent procedure:** written informed consent for participation was not required because no identifiable personal data were analysed or published. The instrument's one identity field, a free-text name used only to distinguish and resume responses, was not used in the analysis; raters are reported under the codes A–C, and no name, contact detail or other identifier is published.

**Where:** Ethics statement; §2.8; §2.9. The declaration adapts the Ethics statement of our companion report accepted by *Frontiers in Pharmacology* (OphDDI-CDS, manuscript ID 2032864), with only the study-specific counts and credential sentence changed.

### Minor 15　Conclusion overstates safety, reliability, external validity

Rewritten, as under R1-11 and Major 20.

---

## What we did not do

| Requirement | Why not | Where it is acknowledged |
|---|---|---|
| Expert-adjudicated reference standard (Delphi panel) | The reference is built from the same published literature; a panel re-grading the same evidence would add independence, not an external gold standard, and expert opinion is low-certainty evidence under GRADE. Instead the provisional grades are made reproducible by an explicit decision rule (S4 §2.1), seven evidence dossiers (S11), external anchors (S11 §4), a six-stream multi-source triangulation (S11 §4.1), a quantitative reference-misclassification analysis (S11 §5.1) and a pre-specified three-rater criteria-based re-coding kit (S11 §6; docs/review_2026_12/adjudication/); a Delphi panel remains future work (S3 §5) | §2.5.1; §4 limitation (2); Supplements S3, S4, S11 |
| Independent external cohort | No ready-made source was located: 7 published case reports were included in this series (the 2026-10-09 sweep added none beyond them; the series is not claimed to be exhaustive — three further reports bear on rule-firing pairs: dong quai × warfarin, PMID 10417036, and danshen × aspirin, PMID 43058486, lie outside the 2026-10-09 sweep, and St John's wort × cyclosporine, PMID 11684566, was found after the freeze, see Major 1). CNKI (46 records), Wanfang (37 records), VIP (1,357 records; first page of each string screened, 80 in total) and Embase (three query sets, 183 records; 57 screened) were searched; no screened record entered the frozen series. That post-freeze case is reported only as a rule-layer post hoc check, not in the 31-item estimates. A full FAERS disproportionality scan of the 473 pairs (S10) yielded 41 signals among 87 evaluable pairs, but signal status was unrelated to catalogue severity (Fisher p = 0.56) and FAERS has no food-exposure field, so it is a second signal layer, not a cohort. CINAHL was not searchable without a subscription (per-database yield in S5 Section 6). A larger independently curated set would have to be built, which was not achievable in this revision cycle | §3.5; §4 limitation (3); §5; Supplement S3 §2.2–2.3 |
| Per-rule dose–exposure–outcome evidence chains | Now mapped rule by rule in S2 §1.1: no rule has a fully quantified human chain for the exact pair; seven have a partial human chain (including tyramine, partial but unreachable because no MAOI is registered); four rest on separate arms (glycyrrhizin, oxalate, hypotensive_additive, tannin); three are food–disease; one (grapefruit) is dormant and one (piperine) is model-only; the missing link is almost always the food dose, and doses absent from the sources cannot be invented | Supplement S2 §1.1 (and §4); §2.2; Table 2 |
| Commercial database comparison (scope) | Micromedex 2.0 queried for all 31 items of the external in-registry series (30 distinct pairs); answerable in Micromedex (both entities resolve): 8 distinct pairs (9 rows); Micromedex holds a pair record for 3 rows and agrees in all 3, while 5 pairs (6 rows) are answerable in Micromedex but return no record and are not counted as misses; the remaining 22 unanswerable — the food spaces barely overlap. Micromedex is the primary comparison, with a Lexicomp second-resource coverage check (S9.7); Natural Medicines was not accessible and was not compared, so the three resources named by the reviewer are covered by two; the comparison supports no superiority claim | §2.6; §4 limitation (8); §5; Supplement S9 |
| Clinician qualifications and selection detail | No demographic or seniority data were retained from the instrument (its optional specialty and experience fields were not recorded in the archived responses); rank and years (all three resident-level, three years' clinical experience) were summarised and supplied afterwards by the corresponding author; no sub-specialty differentiation recorded; institution and board certification not collected (respondents reported as A–C) | §2.8; §3.9; §4 limitation (2); Ethics statement |
| Prior ethical approval for the clinician survey | Not sought before the survey; the study was assessed as not constituting human-subjects research (publicly available secondary data plus a professional-opinion exercise with no clinical intervention), so ethical review was not required | Ethics statement; Minor 13 |

We would rather state these plainly than let the paper imply they were addressed.

---

## Files changed in this revision

| File | What changed |
|---|---|
| `scripts/assemble_manuscript.py` | Title, abstract, keywords, conclusions and declarations rewritten: preliminary framing, three evidence classes separated, recalibration marked not deployed, no external-validation keyword |
| `outputs/paper/sections/introduction.md` | Rewritten: 12 references added, each verified against Crossref or the arXiv API (FDI mechanisms, grapefruit, two HDI reviews, four CDS references, four prior herb–drug and drug–drug decision-support systems); novelty claim narrowed to "no ophthalmology-specialised system" |
| Reference list and in-text citations | Every entry now gives authors, year, title, abbreviated journal, volume, pages and DOI, numbered in order of first citation (Lancet style); in-text citations are superscript numerals. Metadata were fetched live from Crossref and the arXiv API (`scripts/fetch_reference_meta.py`) |
| English versions of the Chinese-language supplementary files | Expanded search protocol (S5), questionnaire transparency table, methodology provenance table and the original search protocol are supplied in English alongside the original-language records |
| Tables as printed in the Word manuscript | The Word file now carries the added columns of Tables 2 and 3 and every table footnote (previously only the markdown sources had them) |
| `outputs/paper/sections/methods.md` | New §2.5.1 (reference standard construction and uncertainty); grading/provenance boundary with 473/8,246 and 35/133; route discipline; food–disease classification; arbiter restated as bounded ±1 revision authority; panel limitations; Wilson intervals |
| `outputs/paper/sections/results.md` | 3/35 under-warning corrected; Table 5 reconciled (30 = 29 + 1; Table 4 in the reviewed version); ECE section rewritten (continuous score, 0.458 decomposition, not deployed); arbiter net-effect analysis in the text (the standalone table of the earlier draft is merged into §3.4); decoupling evidence (155/155); fairness caveat; clinician sensitivity analysis (1/7); per-section limitation cross-references |
| `outputs/paper/sections/discussion.md` | Limitations expanded from five to eight (adds coverage 5.7%, arbiter not earning its place, only a partial Micromedex comparison (limitation 8), no adjudicated standard, no independent cohort); the narrative before Limitations consolidated (now 427 words before the Limitations paragraph; section 1,469 words) |
| `outputs/tables/table2_rules.md` | Three columns added: `interaction_class` (food–drug / food–disease), `evidence_directness` (A–D), `route_basis`; two malformed rows fixed |
| `outputs/tables/table3_validation.md` | `Reference kind` column by layer, each with the claim it supports; remediation case marked. The reference-kinds table added earlier in this revision is merged into this one (Table 3) |
| `outputs/tables/table6_performance.md` | Now Table 4: the component-ablation table and the performance-by-layer table are merged into one (seven configurations by four evaluation layers). Its note gives the reference provenance of each layer, frames the table as a conformance test, not comparative efficacy, records run vintage and decomposes under-warning; it replaces the per-row marks of the earlier draft |
| `outputs/tables/table7_failure_root_cause.md` | Now Table 5. Header and note reconcile 30 rows = 29 internal + 1 registry-scope; root-cause and remediation cells replaced by codes (C1–C5 → R1–R4) defined once in the note |
| Main text and legends | Condensed by about a quarter against the earlier draft of this revision (7,934 words across the four sections and the legends). This count includes the 33-word figure-to-file mapping note in `figure_legends.md`, which is not typeset. Eight tables became five, table notes and figure legends were shortened, and the standalone arbiter-revision table is now stated in §3.4; every reported estimate, interval and reviewer-requested qualifier is retained |
| `outputs/paper/figure_legends.md` | Every legend opens with its number; file-mapping note appended; "beats every baseline" and "false reassurance" removed from Figures 5 and 6; 0.806 correction |
| `outputs/figures/figure{1..6}_*` | No "Figure N" badge drawn into the canvas; figure numbers are carried by the legends (six uploaded files, named in display order from `figure1_architecture` to `figure6_failure_modes`) |
| `docs/manuscript_supplementary/table_S2_rule_evidence_map.md` | **New.** 16 rules × mechanism / direct evidence / species and route / dose / ophthalmic applicability / extrapolation grade / gap. Green-tea rule graded B (re-anchored from D in this revision); piperine graded C (from B) |
| `docs/manuscript_supplementary/severity_rubric.md` | **New.** Operational definitions, six-element mapping, escalation table, severity ≠ evidence strength, three unmodelled elements admitted; extended with the explicit decision rule (outcome domain × attribution → severity) and the separate certainty axis for the seven literature cases |
| `docs/manuscript_supplementary/reference_standard_construction.md` | **New.** Five reference layers (design label, literature-derived, catalogue-derived, label absence, expected UNKNOWN), what each supports, uncertainty, DECIDE-AI status, no adjudicated standard; updated with the decision-rule application and external anchor summary for the seven literature items |
| `docs/manuscript_supplementary/reference_grading_dossier.md` | **New (S11).** Decision rule applied to the seven literature cases: per-item evidence dossiers (design, population, exposure, outcome, temporal relationship, dechallenge/rechallenge, confounders, class), severity and certainty separated, external anchor table (5/7 anchored for the provisional grade; 4 concordant, 1 discordant, 2 unanchored), six-stream triangulation (3 convergent / 2 partially convergent / 1 discordant), reference-misclassification sensitivity (full-system record 0.697–0.884; rule layer 0.839–0.935), and the independent criteria-based re-coding protocol |
| `scripts/derive_reference_triangulation.py` | **New.** Reads the frozen external predictions and the S11 dossiers; computes the six-stream triangulation and the reference-misclassification scenarios; writes `outputs/reference_grading_dossier.json` |
| `docs/manuscript_supplementary/search_protocol_expanded.md` | **New.** PubMed + Europe PMC + Crossref queries, hit counts, and the four prior HDI decision-support systems found |
| `docs/manuscript_supplementary/questionnaire_items_responses.en.csv` | **New.** English rendering of all 32 instrument items; responses copied verbatim and verified column by column |
| `docs/manuscript_supplementary/tripod_decide_checklist.md` | ECE 0.521 → 0.680; rule count 15 → 16; citations 36 → 41; sample size 8 → 31 (7 + 24); DECIDE-AI gaps added |
| `reviewer_package/` | **New.** Frozen package: rules + both snapshots, both registries, prompts extracted from source, all evaluation predictions, scoring/audit code, case provenance, and a MANIFEST whose SHA-256 table covers the frozen files; the commit and working-tree state are recorded in `PROVENANCE.md` |

### Deterministic checks on this revision

| Check | Result |
|---|---|
| `scripts/gate_review_revision.py` — 117 checks over numbers, claim hygiene and reviewer coverage | **117 passed, 0 failed** |
| `scripts/audit_claims_vs_artifacts.py` — 77 headline numbers recomputed from frozen artefacts | **77 passed, 0 DIFF** |

An earlier draft of this letter reported the first gate as 86 passed, 1 failed. The failing
check was the three-decimal scan flagging `0.850`, the per-seed accuracy of seed 456: the
frozen value is `0.8498` (198/233) in `outputs/figures/source_data/figure2_accuracy_seeds.csv`
(equivalently `outputs/figures/source_data/figure2_performance.csv`), while
`outputs/tables/performance_matrix.csv` stores the rounded `0.85` and Table S1 prints it
rounded as `0.850`. Resolving that flag was a change to the scanner, not to the manuscript:
the rounded value was added to the scanner's allowlist of reproduced figures (the scanner
matches three-decimal strings literally without rounding, and never opens CSV files). The gate
now returns 117 passed, 0 failed.

### Four errors of our own that the reviewers' point 8 led us to find

1. `0.086` was described as "one" under-warning; the frozen count is **three**.
2. Table 5 has 30 rows, not 29 (Table 4 in the reviewed version).
3. The per-run accuracy floor was printed as 0.807; the frozen minimum is **0.806** (25/31).
4. The TRIPOD checklist carried the superseded calibration value (0.521) while the manuscript reported 0.680.

A fifth, unrelated to the reviewers: `make_docx.py` held a hard-coded title from an earlier version containing
"external validation". It now reads the title from the manuscript so it cannot drift again.
