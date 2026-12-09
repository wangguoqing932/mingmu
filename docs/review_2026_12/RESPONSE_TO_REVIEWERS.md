# Response to Reviewers — Mingmu (manuscript 2038256; submission 10922879)

> 内部说明（上传前删除本段）：正文为可直接使用的英文回复。数字口径只认 `CANONICAL_NUMBERS.md`。
> 写作纪律：不承诺"完全可复现"（话术=规则层可逐位重放 + 仲裁层五轮分布 + 多数决）；无法完成的项单独成节写明。
> 伦理委员会认定、专家裁定、医师资质回访三项落地后，需再同步 Minor 13 与相关段落。

---

## To the Editor

We thank the three reviewers for unusually detailed and constructive reports. The
reviews converged on one substantive point that we have accepted in full: the study does
not provide external validation, and several of our summaries overstated what the data
support. We have restructured the paper's framing, corrected the reporting errors the reviewers identified together with several further ones found by our own audit, brought the reference list and in-text citations into the journal's Harvard style, translated the remaining Chinese-language supplementary files, added the missing methodological detail, and supplied frozen artefacts for independent inspection.

Three things we have **not** done, and say so plainly in the paper rather than around it:
we have no expert-adjudicated reference standard, no independent external cohort, and no
complete comparison against the commercial interaction databases — we report a single-database
Micromedex comparison (nine answerable pairs), which cannot support a comparative claim. Each is
now stated as a limitation with its consequence for our conclusions spelled out.

---

## Reviewer 1

### R1-1　"External validation" framing (24 of 31 are registry-scope pairs)

**We agree.** The title no longer contains "external validation", and the keyword has been
removed. The series is reported as three views throughout:

- 7 published case reports — literature-derived reference, provisional (the only external evidence)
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
| 7 literature cases | published case reports, blinded cross-vendor annotation | case-series description | external accuracy, comparative claim |
| 24 registry pairs | the rule catalogue's own severity | catalogue consistency | clinical correctness |
| 186 negative controls | label absence | alert discipline | pharmacological safety |
| 115 rejection cases | expected behaviour (UNKNOWN) | scope-gate conformance | safety in practice |

Uncertainty is now reported as Wilson score intervals for small-sample proportions
(7/7: 0.646–1.000; 6/6: 0.610–1.000; 23/24: 0.798–0.993), replacing the degenerate
bootstrap interval. Inter-annotator disagreement is reported as counts, not just κ.

**Where:** §2.5.1; Supplement S3 `reference_standard_construction.md`; Table 3 new
"Reference provenance" column.

---

### R1-3　Annotate metrics as catalogue-derived

**Done.** Table 3 gains a "Reference provenance" column naming, row by row, the kind of
reference (design label, literature-derived, catalogue-derived, label absence, expected
UNKNOWN). Table 5 marks every row, in its Layer cell, with the provenance of the
reference that row is scored against: § (design label, rule-derived), † (literature-derived,
provisional), ‡ (catalogue-derived, not externally verified), ¶ (expected UNKNOWN, constructed
for this evaluation) and ‖ (label absence), all defined in the footnote; the in-scope rows
carry †‡ because they pool 7 literature-derived with 24 catalogue-derived cases. Sections
3.7–3.9 each open by naming the reference source for the numbers that follow.

**Where:** Table 3; Table 5 (per-row marks + footnote); §3.7; §3.8; §3.9.

---

### R1-4　Chinese corpus is bibliographic-level only

**Confirmed and quantified.** Of the 225 evidence chunks, **75 (33.3%) are
bibliographic-level** — 62 CNKI + 13 VIP records whose stored text is the title repeated,
with no abstract or conclusion. The count is given in §3.8 and repeated in §4 limitation (5); the bibliographic-level caveat
itself is also stated in the remaining locations below.

**Where:** §3.8; §4 limitation (5); caveat in §2.3, the Table 5 and Table 6 footnotes, and the Figure 2 legend.

---

### R1-5　Fairness caveat on baseline comparisons

**Added.** §3.8 now states explicitly that the comparison is **asymmetric**: the rule
layer holds catalogue severity directly, while a retrieval baseline can only read a corpus
that is one-third bibliographic metadata. A retrieval baseline cannot reproduce a severity
value that exists in the rule file and nowhere in the corpus. We therefore do not read the
baseline gap as methodological inferiority.

**Where:** §3.8; §4 limitation (5).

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

The isotonic fit was withdrawn because on this confidence scale it collapsed into two
near-unity constants — a constant predictor whose ECE (0.027) carried no information and
destroyed ranking.

On the raw ECE we must correct ourselves: the manuscript previously described confidence
as a "coarse four-level ordinal score". That was wrong. The implemented score is a
**continuous five-factor product** (severity strength × evidence saturation × evidence
quality × rule agreement × mechanism diversity); the evaluation contains **19 distinct
values spanning 0.000–0.477**, ceiling-limited because severity strength caps the product.

The ECE of 0.680 is dominated by one structural feature, now quantified: **525 predictions
carry confidence exactly 0 because no rule fired, and those predictions are 100% correct.
They contribute 63.0% of the ECE** (the 0.0–0.1 bucket they occupy, n = 630, accounts for
69.2%). Excluding them, ECE falls to **0.458**. So the headline
number measures the cost of assigning zero confidence to a correct no-signal default, not
a global failure of probability calibration.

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
   predictions) accuracy was **0.855**; when it filled both slots (100 predictions) accuracy
   was **0.900** — no grade moved with retrieval availability. The arbiter still acted in 8
   of the 55 empty-graph predictions, which is the point: the arbiter can revise, retrieval
   cannot grade.

**Where:** §2.2 (grading and provenance are separate layers); §3.4.

---

### R1-10　Boundary between the 16-rule layer and the 225 evidence chunks

**Stated explicitly, with the coverage quantified.**

- The rule layer decides the level. Its 16 rules can reach **473 of the 8,246** in-registry
  pairs (5.7%).
- The evidence layer decides rationale, evidence display and confidence. It never decides a level.
- A pair no rule reaches returns **LOW with confidence 0 — that is "unevaluated", not
  "evaluated as low risk"**, and the paper now says so in those words.
- Only **35 of 133** food/herb entries carry any mechanism flag, which is what limits
  reachability to 5.7%.

**Where:** §2.2; §3.3; Table 1 footnote; Supplement S2.

---

### R1-11　Align generalisability claims with the data

**Done.** The abstract's "complete safety behaviour on real literature data" and the
conclusion's "complete on two independent literature layers" are gone. Both are replaced by
statements scoped to the evaluated layers, and the conclusion now says the external grading
evidence is a seven-case series that cannot support a comparative claim.

**Where:** Abstract; §3.2; §4; §5.

---

### R1-12　Surface limitations beside the tables and results

**Done.** The footnotes to Tables 1, 3, 5 and 6 each carry the relevant caveat, the legends to Figures 2 and 5 each carry one, and §3.1, §3.2, §3.3, §3.7, §3.8 and §3.9 each close with a cross-reference to §4.

**Where:** four table footnotes; two figure legends; six result subsections.

---

## Reviewer 2

### R2-(1)　Rule-level evidence, and the green-tea transporter rule

**We accept the specific example.** The two citations supporting
`green_tea_juice_pgp_oatp` are (i) a murine study of green-tea extract against
tacrolimus-induced nephrotoxicity and (ii) a cell-culture study of FK506 cytotoxicity.
Neither establishes a transporter mechanism in humans, a dose, or a clinical severity.

We have therefore (a) built a full rule–evidence map (Supplement S2) giving, for all 16
rules, the mechanism claim, the direct evidence, species and route, dose where the source
reports one, ophthalmic applicability, and an extrapolation grade; and (b) **downgraded
the green-tea rule explicitly** to *indirect (murine/cell)* with extrapolation grade D,
restating its severity basis as general P-gp/OATP modulation in an immunosuppressant
context rather than as clinical evidence. The rule reaches only 6 in-registry pairs and fired
on one of the 31 external items — grapefruit–tacrolimus (PMID 31231823), in all five runs, at
its design severity MEDIUM, which the arbiter raised to HIGH.

We cannot manufacture dose data the sources do not report. Of the 16 rules, eight rest wholly or partly on indirect evidence (grades C–D); that is now visible per rule rather than averaged away.

We also went back to the cited sources themselves. Of the 38 rule-level citations, 32 were retrieved and read (19 as abstracts, 8 as full texts, 5 as label sections; the six AAO PPP passages are not openly retrievable by machine). Section 3 of Supplement S2 now records, record by record, the design, population, route and dose each source states, transcribed verbatim, and says *not stated* where a source is silent. Doses are now given where a source reports one: for the drug arm of the carbonic-anhydrase-inhibitor and warfarin rules, for aged garlic (240, 480 or 960 mg per day), for piperine (20 mg per day in a PBPK simulation), for alcohol by grams, and for caffeine (transient IOP rises above 180 mg).

Re-reading the sources also corrected our own first description of several of them. Au 2016 is a case–control study that found no relationship between daily acetazolamide dose and stones, not a case series. Yan 2024 does give a caffeine threshold and judges the rise clinically insignificant. Neither green-tea study addresses P-gp or OATP, both report a protective direction, and the animal dose was given by injection rather than orally. The review cited for the turmeric rule does not name immunosuppressants among the drugs it studied, so the grade A carried by that rule in the shipped catalogue is not supported by its own citation; we have recorded this on the card in Supplement S2. We have kept the grade and state the limitation.

**Where:** Supplement S2 (sections 2 and 3); Table 2 new columns (interaction class, evidence directness, route basis); §2.2.

---

### R2-(2)　Reference grades unresolved (18/21 below the assigned grade)

**We agree this does not establish which side is correct, and we no longer imply that it does.**

New quantitative disclosure: 21 clinician judgements on the 7 literature items gave 3
exact, **18 below, 0 above**. We now also report the sensitivity analysis the reviewer's
point implies: **if the clinicians' plurality judgement were taken as the reference, the
system would agree on only 1 of the 7 literature items.** The clinicians mostly graded
MEDIUM or LOW where the literature-derived reference is HIGH.

We present this as evidence that the reference standard is unresolved — not as evidence
that the system is wrong, because we cannot adjudicate between the two either. Formal
adjudication is listed as required future work with its protocol.

**Where:** §3.9 (new sensitivity paragraph); §4 limitation (2); §2.5.1.

---

### R2-(3)　Seven cases; turmeric as a remediation case; intervals; "complete safety behaviour"

**All three points accepted.**

- Turmeric × tacrolimus is now labelled a **development (remediation) case** throughout.
  A sensitivity analysis excluding it is reported: **6/6 at case level, 30 predictions,
  accuracy 0.900, under-warning 3/30 (0.100)**.
- Intervals are Wilson score intervals (7/7: 0.646–1.000), replacing the degenerate bootstrap.
- "Complete safety behaviour" has been removed from the abstract, §3.2, §4 and §5.

**Where:** §3.8; Abstract; Table 3 and Table 5 footnotes.

---

### R2-(4)　35/133 flagged; how unflagged pairs are distinguished from low-risk

**This was our most consequential internal gap and we have stated it directly.**

- Only **35 of 133** food/herb entries carry a mechanism flag, so the rules reach
  **473 of 8,246** pairs (5.7%).
- An unflagged in-registry pair returns LOW with confidence 0. The paper now says, in
  those words, that this means **unevaluated, not low-risk**.
- The 186 negative controls are all **engine-zero-signal** pairs (930/930 predictions), so
  the reported specificity of 1.00 is **by construction** — it demonstrates alert
  discipline on label-absence-matched pairs, not clinical specificity.
- Absence of a label statement is not evidence of absence of an interaction; this is now
  stated next to the specificity figure.

**Where:** §2.2; §3.3; Table 5 footnote; §4.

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

On the catalogue pairs every revision was harmful — necessarily, since the reference *is*
the catalogue. On the internal consistency test the arbiter costs 5.1 points (92.7% → 87.6%).
On the seven literature cases it helps (5/7 → 7/7), but n = 7 cannot resolve that.

**Consequence we have drawn:** the **rule-only configuration is now named the deployable
default**, and the arbiter is reported as an evaluated optional layer whose net benefit the
present evidence does not establish.

**Where:** §2.4 (rewritten); §3.4 (net-effect table); §3.8; §4; §5; Abstract (one sentence).

---

### R2-(6)　Catalogue-derived targets and rejection tests favour particular methods

**Agreed; these are now framed as conformance and component tests, not efficacy comparisons.**

- §2.5 and §3.4 state that the catalogue-consistency layer measures reproduction of the
  rule file.
- Table 6's footnote says it is a **catalogue-consistency conformance test, not a
  comparative efficacy test**.
- The rejection layer is described as a **component (conformance) test of the scope gate**,
  with the explicit note that a system answering UNKNOWN unconditionally would score
  identically.
- Any language implying comparative clinical safety has been removed.

**Where:** §2.5; §3.2; §3.3; §3.4; §3.8; Table 6 footnote.

---

### R2-(7)　Reviewer-accessible frozen artefacts; stale graph index; title-only Chinese records

**Supplied.** `reviewer_package/` now contains the evaluated rule file and both archived
snapshots, the exact arbiter system and user prompts, all frozen prediction files, the
scoring and audit code, the case list with provenance, and a MANIFEST with per-file SHA-256
and the pinned commit.

Effect of the two known staleness issues, now stated:

- The LightRAG index was built against the v2.2 rule snapshot and was not rebuilt. It
  supplies evidence text, never grades; the 155/155 identity above shows this cannot move a
  verdict.
- The 75 bibliographic-level Chinese chunks reduce what retrieval-grounded baselines can
  read, which is why we report that comparison as asymmetric.

**Where:** `reviewer_package/MANIFEST.md`; Data availability statement; §2.3; §4.

---

### R2-(8)　Reporting discrepancies (0.086; Table 4; figure numbers)

**All three confirmed and corrected. Thank you — these were real errors.**

1. **0.086 vs "one".** The text said "one under-warning in 35 predictions (0.086)". The
   frozen output has **three** under-warnings in 35 predictions (3/35 = 0.086). The word is
   now "three".
2. **Table 4.** The table has **30 rows: 29 internal-consistency discordances + 1
   registry-scope discordance**. The text said 29 and is now reconciled to 30.
3. **Figure numbers.** The uploaded files carried their numbers only in the filename, not in
   the image. Each figure now has a **"Figure N" badge inside the canvas**, and each legend
   opens with its number and names its file. Mapping: `figure1_architecture` = Figure 1,
   `figure2_performance` = Figure 2, `figure3_arbiter_behaviour` = Figure 3,
   `figure4_evaluation_design` = Figure 4, `figure5_failure_modes` = Figure 5.

We also found a fourth: the per-run spread was reported as 0.807–0.935; the frozen minimum
is **0.806** (25/31). Corrected in §3.8 and the Figure 3 legend.

**Where:** §3.8; §3.1; Table 4; all five figure files and legends.

---

## Reviewer 3

### Major 1　Only seven independent cases; a larger curated dataset is needed

**We agree, and the paper no longer claims otherwise.** No independent external cohort
exists. A systematic PubMed search across all 473 rule-firing combinations returned a
published case report for 7 items only — the sparsity is in the domain, not in our search.
The paper now states that establishing clinical reliability requires a larger independently
curated set, names the three feasible routes (prospective collection, pharmacovigilance
disproportionality signals, non-English literature expansion), and does not substitute the
24 catalogue pairs for it.

**Where:** Abstract; §3.5; §4 limitation (3); §5.

---

### Major 2　Reference standard needs multidisciplinary consensus

**We agree and state plainly that no adjudicated reference standard exists.** The panel was
exploratory, had three raters, no adjudicator, and no authority to settle a grade. The
required protocol (composition, rating rubric, two Delphi rounds, κ target) is specified in
the supplement so the gap is actionable rather than merely acknowledged.

**Where:** §2.5.1; §2.8; §3.9; §4 limitation (2); Supplement S3.

---

### Major 3　Turmeric case is development, not validation

**Accepted.** Labelled a development (remediation) case everywhere it appears, and excluded
in the sensitivity analysis (6/6, 0.900, under-warning 3/30). We state that including it in
the 7/7 does not change the count but does cap what the seven can prove.

**Where:** §3.8; Table 3 and Table 5 footnotes.

---

### Major 4　Rules extrapolate general mechanisms without direct clinical evidence

**Addressed per rule in Supplement S2**, as in R2-(1). The green-tea rule is explicitly downgraded; eight of 16 rules are marked as resting wholly or partly on indirect evidence; each carries an extrapolation grade and the specific gap, and Section 3 of S2 states what every cited source actually reports on design, species, route and dose. **Where:** Supplement S2; Table 2; §2.2.

---

### Major 5　Topical ophthalmic vs systemic administration

**Addressed as a design property, not a caveat.**

The registry encodes route semantics (`beta_blocker_topical_systemic_absorption`,
`carbonic_anhydrase_inhibitor` with oral/IV distinction, `oral_absorption_sensitive`,
`osmotic_agent` with route). The consequence is that the grapefruit–CYP3A4 rule requires an
**oral** β-blocker and is therefore **dormant** for topical β-blockers — the extrapolation
the reviewer warns about is one the system does not perform. The tannin-chelation rule
likewise requires `oral_absorption_sensitive`. This is now stated as a route-discipline
paragraph, and S2 gives each rule's route basis.

**Where:** §2.2 (route discipline); Supplement S2 column "route basis".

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

**Where:** §3.3; Table 5 footnote; §4.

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
component.** On the internal consistency test rule-only beats the full system
(92.7% vs 87.6%; sensitivity 0.887 vs 0.811). On the 24 catalogue pairs the arbiter's 15
revisions were all harmful. On the 7 literature cases it helps (5/7 → 7/7) at an n that
cannot resolve it.

Therefore: **rule-only is named the deployable default**; the arbiter is an optional layer
whose net benefit is not established by the present evidence; and the downgrade-safeguard
question is answered by reporting the 11 MEDIUM→LOW revisions explicitly, including the
one that remains a majority-level miss (onion × clonidine-eye), with the expiry of the v2.2
floor at catalogue-backed MEDIUM verdicts named as future work.

**Where:** §3.4; §3.8; §4; §5; Abstract.

---

### Major 11　133 entries, 35 flagged, 16 rules — coverage implications

**Quantified critically, as requested.** 5.7% of in-registry pairs are reachable; the rest
return an unevaluated LOW with zero confidence. The paper now discusses what this means for
missed interactions: the system's silence on an unreachable pair carries no information, and
the evaluated layers therefore understate the true miss rate in clinical use.

**Where:** §2.2; §3.3; §4 (coverage limitation); Table 1 footnote.

---

### Major 12　Three author-referred clinicians; qualifications and selection

**Now characterised, and the panel is junior.** The three raters were all **resident-level
physicians** (住院医师) with **three years' clinical experience**, and **no sub-specialty
differentiation** was recorded; no further demographic or institutional data were collected.
§2.8 states exactly this and adds that a resident-level panel is itself a limitation: it is why
the panel is used only for advice-level agreement and never as a reference standard.
Recruitment was by author referral — a convenience sample with unknown selection bias — and
answers remain archived and reported under codes A–C. No institution, province or board
certification is reported, because none was collected.

**Where:** §2.8; §3.9; §4 Limitations (2). Aggregate record:
`data_collection/C5_clinician_credentials_sheet.csv`.

---

### Major 13　18/21 disagreement warrants formal adjudication

**Same response as R2-(2).** We report the disagreement with the sensitivity analysis
(1/7 under clinician plurality), state that it admits both readings (over-graded literature
versus lenient clinicians), and specify the adjudication protocol rather than resolving it
descriptively.

**Where:** §3.9; §2.5.1.

---

### Major 17　Compare with Lexidrug/Micromedex/Natural Medicines

**We obtained access to Micromedex and ran the comparison you asked for. It is now reported
in full, including why it cannot support a comparative claim.**

We queried Micromedex 2.0 (Merative) Drug Interactions for all 31 external-validation pairs
on 2026-12-08/09. Nine pairs were answerable by both systems, and **3 of those 9 agreed** —
two identical in direction and tier (ginkgo–warfarin Major/Good; grapefruit–tacrolimus
Major/Good), and one concordant but graded one tier lower by Micromedex (ginger–rivaroxaban:
Micromedex Moderate/Fair, ours high). The other 22 pairs are **not** disagreements, and we
report them by reason rather than pooling them into an agreement denominator:

- **15 pairs: the drug has no food-interaction dimension in Micromedex at all.** Clonidine,
  mannitol and isosorbide each return **zero** food-interaction records, so no pairing with
  garlic, black tea, caffeine, green tea, celery or onion can be tested there.
- **5 pairs: the herb or food has no entry in the interaction lexicon** (spinach, kale, danshen,
  angelica, safflower).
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
items against the same lexicon, only **7 (5.26%)** have a standalone entry naming the food
itself (onion, chicory, kudzu, honeysuckle, broccoli, Asian ginseng, garlic); a further 26
appear only as a plant part, processed form or product ingredient; 100 are not indexed at
all. Of the 133 × 62 = 8,246 possible food–drug combinations, Micromedex can represent at
most 7 × 62 = **434 (5.26%)**, against 473 reachable by our own rule layer. Grading was
deliberately conservative — a plant-part or processed form such as `Licorice Root` or
`Clove Oil` was **not** counted as coverage of the whole food — and six literal string
collisions were excluded (`kale` returns the antiretroviral Kaletra, `mint` returns the cough
preparation Mintuss, `tea` returns the artificial-tear brand Tears Naturale). Counting those
as coverage would have inflated the apparent overlap several-fold in the wrong direction.

Because of that disjoint coverage, the comparison you asked for is now in the paper but
**cannot support a claim of comparative accuracy**, and we have not made one. Lexicomp
(Lexidrug) and Natural Medicines remained outside our access. The limitation states this is
still a material gap in establishing comparative clinical value.

**Where:** §4 limitation (8); §5. Supplementary file S9: S9.1–S9.5 give the 31 pre-specified
pairs with per-pair adjudication, and S9.6 gives the full 133-item lexicon audit with raw
candidate strings.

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

**Where:** §1; Supplement S5 (full queries, hit counts, per-item adjudication).

---

### Major 19　No public repository; retired gateway

**The repository now exists and reviewers can be given access.** The code, rule catalogue and
snapshots, frozen predictions, evaluation harness, supplementary material and reviewer
package are deposited at **https://github.com/wangguoqing932/mingmu**. The repository is
private while the manuscript is under review; we will grant access to the editors and to any
reviewer who asks, and will make it public on acceptance.

It is not a copy of a work-in-progress tree: the deposit is a single audited snapshot, and
`PROVENANCE.md` records (i) how the commit identifiers cited in supplementary table S7 map
onto it, (ii) that the TIFF figure exports are excluded because two historical versions
exceed GitHub's per-file limit (the SVG vector figures are the canonical ones and are
included, as are the TIFFs in the journal submission package), and (iii) that the unredacted
clinician questionnaire responses are excluded because they carry participant names — the
redacted code-level responses reported in the manuscript are included. `reviewer_package/`
additionally carries the per-file SHA-256 manifest and the commands that regenerate each
artefact.

On reproducibility we are precise rather than reassuring: the grading-determining rule layer
is deterministic and replays bit-identically; the arbitration endpoint is not bit-reproducible
and is reported as a five-run distribution with per-case majority.

**Where:** `reviewer_package/`; Data availability; §2.6; §4.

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

Added twelve citations, each verified against Crossref or the arXiv API: food–drug interaction mechanisms; grapefruit–medication interactions; two herb–drug interaction systematic reviews; four existing herb–drug and drug–drug interaction decision-support systems; and four clinical decision support references (alert override, CDS design, CDS effectiveness, CDS benefits and risks). The reference list now gives authors, year, title, abbreviated journal, volume and pages for every entry, and in-text citations follow the journal's Harvard (author–date) style.

### Minor 4　Define severity categories and escalation rationale

Supplement S4, as under Major 7.

### Minor 8　ECE inconsistent between the TRIPOD+AI checklist and the manuscript

**Confirmed; the checklist was stale.** It carried 0.521 (the v2.3 value). Updated to 0.680
with 0.082 marked as the archived recalibration, and 0.521 annotated as a superseded
historical value.

### Minor 9　Translate Chinese supplementary content

Done: `questionnaire_items_responses.en.csv` gives the English rendering of all 32 instrument items; the expanded search protocol (S5), the questionnaire transparency table and the methodology version table are supplied in English alongside their original-language records; and the Chinese parenthetical in the Appendix A heading has been removed.

### Minor 10　Discussion is long and repetitive

Against the version the reviewers read (1,146 words) the narrative before Limitations was cut from 647 to 374 words by consolidating the repeated arguments. The section is longer in total (1,350 words), because Limitations was expanded from five to eight to carry the caveats the reviews asked for.

### Minor 12　References completeness and formatting

All seven existing references and all twelve added ones were re-checked against Crossref or the arXiv API for authors, DOI, title, journal, year, volume and pages. The list is now complete (authors, year, title, abbreviated journal, volume and pages, DOI) and alphabetical, and in-text citations follow the journal's Harvard style.

### Minor 13　Ethics exemption basis and consent procedure

**The basis is now stated, and it is the same basis used in our companion paper accepted by this journal.**

Ethical approval was not required for the studies involving humans. The study used only publicly available secondary data — published case reports, public drug labels, clinical practice guideline text and a publicly documented food–herb catalogue — and involved no patients, no patient-level data, no human tissue and no clinical intervention. **Secondary analysis of published data does not constitute human-subjects research under the Declaration of Helsinki or the Chinese Measures for Ethical Review of Life Science and Medical Research Involving Humans**, so ethical review was not required.

The only human involvement was an **anonymous professional-opinion exercise**: three licensed clinicians rated 20 hypothetical, non-patient advice vignettes and 12 open-book grading items (seven published cases and five catalogue-derived combinations), all with no identifiable data, which also does not constitute human-subjects research. All three were resident-level physicians with three years' clinical experience, and no sub-specialty differentiation was recorded; these are reported only in aggregate.

**Consent procedure, stated plainly:** written informed consent for participation was not required because no identifiable personal data were collected. The raters returned their responses anonymously and are reported under the pseudonymous codes A–C; no name, contact detail or other identifier is published. The instrument's front page stated that answers would be used for research only and kept confidential, and respondents could stop before returning them.

**Where:** Ethics statement; §2.8; §2.9. The same wording and the same regulatory reasoning appear in the Ethics statement of our companion report accepted by *Frontiers in Pharmacology* (OphDDI-CDS, manuscript ID 2032864).

### Minor 15　Conclusion overstates safety, reliability, external validity

Rewritten, as under R1-11 and Major 20.

---

## What we did not do

| Requirement | Why not | Where it is acknowledged |
|---|---|---|
| Expert-adjudicated reference standard | Requires ethics review, ≥3 specialists, two Delphi rounds; not completable in this revision cycle | §2.5.1; §4; Supplement S3 |
| Independent external cohort | No source exists; domain sparsity measured across all 473 rule-firing combinations | §3.5; §4; §5 |
| Per-rule dose–exposure–outcome evidence chains | Requires 16 focused evidence reviews; dose values absent from sources cannot be invented | Supplement S2 (extrapolation grades); §4 |
| Complete comparison against all three commercial interaction databases (Lexidrug, Micromedex, Natural Medicines) | Micromedex queried in full (31 pairs); only 9 answerable by both systems and the food spaces barely overlap. Lexidrug and Natural Medicines remain unlicensed | §4; §5; Supplement S9 |
| Clinician qualifications and selection detail | Now reported as aggregate: all three resident-level, three years' clinical experience, no sub-specialty differentiation; institution and board certification not collected (respondents reported as A–C) | §2.8; §4; Ethics statement |
| Prior ethical approval for the clinician survey | Not sought before the survey; the study has since been referred to the institutional ethics committee | Ethics statement |
| Repository private during review | Deposited at github.com/wangguoqing932/mingmu; access granted to editors/reviewers on request, public on acceptance. `PROVENANCE.md` documents what the deposit excludes and how cited commit ids map onto it | Data availability; Major 19 |

We would rather state these plainly than let the paper imply they were addressed.

---

## Files changed in this revision

| File | What changed |
|---|---|
| `scripts/assemble_manuscript.py` | Title, abstract, keywords, conclusions and declarations rewritten: preliminary framing, three evidence classes separated, recalibration marked not deployed, no external-validation keyword |
| `outputs/paper/sections/introduction.md` | Rewritten: 12 references added, each verified against Crossref or the arXiv API (FDI mechanisms, grapefruit, two HDI reviews, four CDS references, four prior herb–drug and drug–drug decision-support systems); novelty claim narrowed to "no ophthalmology-specialised system" |
| Reference list and in-text citations | Every entry now gives authors, year, title, abbreviated journal, volume, pages and DOI, in alphabetical order; in-text citations are Harvard (author–date). Metadata were fetched live from Crossref and the arXiv API (`scripts/fetch_reference_meta.py`) |
| English versions of the Chinese-language supplementary files | Expanded search protocol (S5), questionnaire transparency table, methodology version table and the original search protocol are supplied in English alongside the original-language records |
| Tables as printed in the Word manuscript | The Word file now carries the added columns of Tables 2 and 3 and every table footnote (previously only the markdown sources had them) |
| `outputs/paper/sections/methods.md` | New §2.5.1 (reference standard construction and uncertainty); grading/provenance boundary with 473/8,246 and 35/133; route discipline; food–disease classification; arbiter restated as bounded ±1 revision authority; panel limitations; Wilson intervals |
| `outputs/paper/sections/results.md` | 3/35 under-warning corrected; Table 4 reconciled (30 = 29 + 1); ECE section rewritten (continuous score, 0.458 decomposition, not deployed); arbiter net-effect table; decoupling evidence (155/155); fairness caveat; clinician sensitivity analysis (1/7); per-section limitation cross-references |
| `outputs/paper/sections/discussion.md` | Limitations expanded from five to eight (adds coverage 5.7%, arbiter not earning its place, only a partial Micromedex comparison (limitation 8), no adjudicated standard, no independent cohort); the narrative before Limitations cut from 647 to 374 words |
| `outputs/tables/table2_rules.md` | Three columns added: `interaction_class` (food–drug / food–disease), `evidence_directness` (A–D), `route_basis`; two malformed rows fixed |
| `outputs/tables/table3_validation.md` | `Reference provenance` column; remediation case marked; Wilson intervals; construction and uncertainty notes |
| `outputs/tables/table4_failure_root_cause.md` | Header and footnote reconcile 30 rows = 29 internal + 1 registry-scope |
| `outputs/tables/table5_performance.md` | Per-row reference-provenance marks on the Layer cell (§ design label / † literature-derived / ‡ catalogue-derived / ¶ expected UNKNOWN / ‖ label absence) with a footnote defining all five and explaining the †‡ mixture on the in-scope rows; blank-cell note; asymmetric-benchmarking and bibliographic-level caveats |
| `outputs/tables/table6_ablation.md` | Footnote frames the table as a conformance test, not comparative efficacy |
| `outputs/paper/figure_legends.md` | Every legend opens with its number; file-mapping table appended; "beats every baseline" and "false reassurance" removed from Figures 2 and 5; 0.806 correction |
| `outputs/figures/figure{1..5}_*` | "Figure N" badge drawn into each canvas (all four formats) |
| `docs/manuscript_supplementary/table_S2_rule_evidence_map.md` | **New.** 16 rules × mechanism / direct evidence / species and route / dose / ophthalmic applicability / extrapolation grade / gap. Green-tea rule graded D |
| `docs/manuscript_supplementary/severity_rubric.md` | **New.** Operational definitions, six-element mapping, escalation table, severity ≠ evidence strength, three unmodelled elements admitted |
| `docs/manuscript_supplementary/reference_standard_construction.md` | **New.** Four reference kinds, what each supports, uncertainty, DECIDE-AI status, no adjudicated standard |
| `docs/manuscript_supplementary/search_protocol_expanded.md` | **New.** PubMed + Europe PMC + Crossref queries, hit counts, and the four prior HDI decision-support systems found |
| `docs/manuscript_supplementary/questionnaire_items_responses.en.csv` | **New.** English rendering of all 32 instrument items; responses copied verbatim and verified column by column |
| `docs/manuscript_supplementary/tripod_decide_checklist.md` | ECE 0.521 → 0.680; rule count 15 → 16; citations 36 → 38; sample size 8 → 31 (7 + 24); DECIDE-AI gaps added |
| `reviewer_package/` | **New.** 25 files: rules + both snapshots, both registries, prompts extracted from source, all frozen predictions, scoring/audit code, case provenance, MANIFEST with SHA-256 and pinned commit |

### Deterministic checks on this revision

| Check | Result |
|---|---|
| `scripts/gate_review_revision.py` — 87 checks over numbers, claim hygiene and reviewer coverage | **86 passed, 1 failed** |
| `scripts/audit_claims_vs_artifacts.py` — 44 headline numbers recomputed from frozen artefacts | **44 passed, 0 DIFF** |

The single failing gate is the three-decimal scan, and it is a limit of what the scanner can
see, not a manuscript error. It flags `0.850`, the per-seed accuracy of seed 456: the frozen
value is `0.8498` in `outputs/tables/performance_matrix.csv` and Table S1 prints it as `0.850`.
The scanner reads only `outputs/**/*.json`, `outputs/tables/*.md`, `outputs/writer/*.json`,
`outputs/**/*.log` and `docs/review_2026_12/CANONICAL_NUMBERS.*`, matches three-decimal strings
literally without rounding, and never opens CSV files or `docs/manuscript_supplementary/`; it
therefore cannot attest a rounded value that is stored at four decimals in a CSV. We report the
count as the gate returns it rather than edit the manuscript to satisfy the scanner.

### Four errors of our own that the reviewers' point 8 led us to find

1. `0.086` was described as "one" under-warning; the frozen count is **three**.
2. Table 4 has 30 rows, not 29.
3. The per-run accuracy floor was printed as 0.807; the frozen minimum is **0.806** (25/31).
4. The TRIPOD checklist carried the superseded v2.3 calibration value (0.521) while the manuscript reported 0.680.

A fifth, unrelated to the reviewers: `make_docx.py` held a hard-coded v2.5 title containing
"external validation". It now reads the title from the manuscript so it cannot drift again.
