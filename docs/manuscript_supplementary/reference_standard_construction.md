# Supplementary S3. Reference standard: construction, uncertainty, and what each layer can support

> **Purpose.** This document states how each reference standard and its uncertainty were constructed, in the
> form DECIDE-AI asks for rather than as a reliability caveat deferred to the Discussion, and
> what independent multidisciplinary adjudication would require.
>
> This document states exactly how each reference level was produced, what its uncertainty
> is, what it can and cannot support, and — plainly — that **no adjudicated reference
> standard exists**.

---

## 1. The core admission

**There is no expert-adjudicated reference standard in this study.** Three mechanisms were
used, none of which is adjudication:

| Mechanism | What it is | What it is not |
|---|---|---|
| Literature-derived grades (7 items) | Author-assigned, from the published case report and its abstract | not independently adjudicated |
| Blinded cross-vendor LLM annotation (31 items) | A second LLM graded from abstracts only | not a clinician, κ = 0.02, abstained on 24/31 |
| Three-clinician advisory panel | 21 judgements on the 7 literature items + advice endorsement | exploratory; no adjudicator; no authority to settle a grade |

The paper reports agreement among these three as **disagreement to be disclosed**, not as
validation. Where the three disagree, this study cannot say which is correct.

---

## 2. The four reference layers and how each was built

### 2.1 Literature-derived reference (external series, 7 items)

**Construction.** Seven published case reports were retrieved as the complete yield of a
systematic PubMed search over all 473 rule-firing combinations, executed 2026-10-09 with no
publication-year restriction on the in-scope positive search. Each was graded by the authors
from the case report and its abstract against the rubric of Supplement S4. The seven
identifiers are exactly `literature_case_ids` in `outputs/inscope_split_metrics.json`. The 7
items and their PMIDs:

| Case | PMID | Pair | Assigned level |
|---|---|---|---|
| inscope_27453705 | 27453705 | caffeine × dorzolamide | medium |
| inscope_10994537 | 10994537 | ginkgo × warfarin | high |
| inscope_30881279 | 30881279 | ginger × rivaroxaban | high |
| inscope_18281140 | 18281140 | goji × warfarin | high |
| extval_31231823 | 31231823 | grapefruit × tacrolimus | high |
| extval_31281366 | 31281366 | ginger × warfarin | high |
| extval_28104136 | 28104136 | turmeric × tacrolimus | high |

**One of these is a remediation case.** `extval_28104136` (turmeric × tacrolimus) exposed a
coverage gap that was then repaired by adding a rule. It is therefore **a development case,
not independent evidence**, and a sensitivity analysis excluding it is reported in the paper
(6/6 case level, 30 predictions, accuracy 0.900, under-warning 3/30).

**What it can support.** A descriptive case series: 7/7 at case-level majority, 32/35
predictions correct.

**What it cannot support.** An external accuracy estimate, or any comparative claim: at
n = 7 no between-method difference is statistically identifiable, and the Wilson interval on
7/7 is 0.646–1.000 — compatible with a true case-level accuracy as low as 65%. The 32/35
prediction-level figure does not widen the evidence base: those 35 predictions are five
repeats of the same seven cases. Excluding the remediation case leaves 27/30 (0.900) over six
cases, Wilson 0.610–1.000.

### 2.2 Catalogue-derived reference (external series, 24 items)

**Construction.** These 24 pairs are in-registry combinations for which the systematic
search returned **no published case report**. Some carry no direct interaction study in the
retrieved record at all (garlic × clonidine, coffee × mannitol, onion × clonidine); for
others the rule rests on mechanism-level or class-level evidence rather than a report of the
specific pair. In every case the reference level is **not** a clinical judgement: it is
**the rule catalogue's own severity**, which is why the rule layer scores 24/24 here.

**What it can support.** A catalogue-consistency test: does the full system reproduce the
rule file? (Rule layer 24/24 by construction; full system 23/24.)

**What it cannot support.** Any statement about clinical correctness. It is circular by
design and is labelled *catalogue-derived reference, not externally verified* in every table
and section where it appears. Nor does the absence of a retrieved case report establish that
no interaction exists — the pairs were never searched for in the label corpus, only in
PubMed.

The 24 identifiers are exactly `registry_scope_case_ids` in
`outputs/inscope_split_metrics.json`, and their catalogue severity reproduces the HIGH/MEDIUM
split of Table 3. The full list, so that each of the 31 external items is individually
traceable:

| # | Case ID | Pair | Rule | Catalogue level |
|---|---|---|---|---|
| 1 | `inscope_ext_bocai_warfarin` | spinach × warfarin | `vitamin_k_warfarin_surgery` | HIGH |
| 2 | `inscope_ext_danggui_aspirin` | dong quai × aspirin | `antiplatelet_herb_bleeding` | HIGH |
| 3 | `inscope_ext_danshen_aspirin` | danshen × aspirin | `antiplatelet_herb_bleeding` | HIGH |
| 4 | `inscope_ext_dasuan_clonidine-eye` | garlic × clonidine (ophthalmic) | `hypotensive_food_additive` | MEDIUM |
| 5 | `inscope_ext_dasuan_mannitol` | garlic × mannitol | `hypotensive_food_additive` | MEDIUM |
| 6 | `inscope_ext_gouqizi_aspirin` | goji × aspirin | `antiplatelet_herb_bleeding` | HIGH |
| 7 | `inscope_ext_hongcha_clonidine-eye` | black tea × clonidine (ophthalmic) | `caffeine_iop_monitoring` | MEDIUM |
| 8 | `inscope_ext_hongcha_isosorbide` | black tea × isosorbide | `caffeine_iop_monitoring` | MEDIUM |
| 9 | `inscope_ext_hongcha_mannitol` | black tea × mannitol | `caffeine_iop_monitoring` | MEDIUM |
| 10 | `inscope_ext_jiang_aspirin` | ginger × aspirin | `antiplatelet_herb_bleeding` | HIGH |
| 11 | `inscope_ext_jiang_warfarin` | ginger × warfarin | `antiplatelet_herb_bleeding` | HIGH |
| 12 | `inscope_ext_jianghuang_aspirin` | turmeric × aspirin | `antiplatelet_herb_bleeding` | HIGH |
| 13 | `inscope_ext_kafei_clonidine-eye` | coffee × clonidine (ophthalmic) | `caffeine_iop_monitoring` | MEDIUM |
| 14 | `inscope_ext_kafei_isosorbide` | coffee × isosorbide | `caffeine_iop_monitoring` | MEDIUM |
| 15 | `inscope_ext_kafei_mannitol` | coffee × mannitol | `caffeine_iop_monitoring` | MEDIUM |
| 16 | `inscope_ext_lvcha_clonidine-eye` | green tea × clonidine (ophthalmic) | `caffeine_iop_monitoring` | MEDIUM |
| 17 | `inscope_ext_lvcha_isosorbide` | green tea × isosorbide | `caffeine_iop_monitoring` | MEDIUM |
| 18 | `inscope_ext_lvcha_mannitol` | green tea × mannitol | `caffeine_iop_monitoring` | MEDIUM |
| 19 | `inscope_ext_qincai_clonidine-eye` | celery × clonidine (ophthalmic) | `hypotensive_food_additive` | MEDIUM |
| 20 | `inscope_ext_qincai_mannitol` | celery × mannitol | `hypotensive_food_additive` | MEDIUM |
| 21 | `inscope_ext_xihonghua_aspirin` | saffron × aspirin | `antiplatelet_herb_bleeding` | HIGH |
| 22 | `inscope_ext_yangcong_clonidine-eye` | onion × clonidine (ophthalmic) | `hypotensive_food_additive` | MEDIUM |
| 23 | `inscope_ext_yangcong_mannitol` | onion × mannitol | `hypotensive_food_additive` | MEDIUM |
| 24 | `inscope_ext_yuyigalan_warfarin` | kale × warfarin | `vitamin_k_warfarin_surgery` | HIGH |

All 24 instantiate only four of the 16 rules (`caffeine_iop_monitoring`,
`antiplatelet_herb_bleeding`, `hypotensive_food_additive`, `vitamin_k_warfarin_surgery`), so
these 24 items are not 24 independent clinical questions: they are 24 instances of catalogue
severity, and their effective evidence base is those four rules' own citations
(Supplement S2), not 24 separate literature appraisals.

### 2.3 Label-absence negative controls (186 pairs)

**Construction.** 186 in-registry pairs built by label-absence matching: a drug whose
FDA/NMPA label carries no food warning, paired with a food carrying no mechanism flag (all
186 live in `negval.jsonl`; the design rule is stated in
`data/datasets/extval-literature-cases/dataset.meta.json`, field `negative_design`). The rule
engine fires zero signals on all 186, which is the design intent rather than a finding: across
five seeds the negative-control layer yields 930 predictions, and all 930 are engine-zero-signal
and all 930 are emitted at LOW.

**What it can support.** Alert discipline: the system does not alert where the catalogue has
nothing to say (specificity 1.00 **by construction**, 930/930).

**What it cannot support.** Clinical specificity. The 186 items are matched on the *absence*
of a label statement and the *absence* of a mechanism flag; they therefore test whether the
system stays silent where the catalogue is silent, not whether the interaction is safe.
Absence of a label statement is not evidence of absence of an interaction, and the paper says
so next to the number. A negative-control set built this way cannot detect a false negative
the catalogue itself would miss: the ground truth and the rule engine derive from the same
label corpus.

### 2.4 Expected-behaviour layer (115 cases)

**Construction.** Real literature cases whose pairs fall **outside** the registry. The
target is the categorical answer UNKNOWN; any LOW counts as dangerous false reassurance.
Across five seeds the layer yields 575 predictions, and all 575 returned UNKNOWN — a
property of the scope gate, not an empirical result.

**What it can support.** A component (conformance) test of the scope gate: 575/575
predictions returned UNKNOWN, which certifies that the gate does not leak an in-scope grade
onto an out-of-scope pair.

**What it cannot support.** A safety claim. A system answering UNKNOWN unconditionally would
score identically; the informative content is the baseline contrast (direct LLM asserted an
unsupported specific level in 296/575 predictions).

---

## 3. Uncertainty, reported rather than implied

| Quantity | Estimate | Interval | Why this interval |
|---|---|---|---|
| Literature cases, case level | 7/7 (1.000) | Wilson 95%: 0.646–1.000 | Bootstrap resampling on a saturated proportion returns a degenerate [1,1]; Wilson does not |
| Literature cases, excluding the remediation case | 6/6 (1.000) | Wilson 95%: 0.610–1.000 | same |
| Literature cases, prediction level | 32/35 (0.914) | not inferred | five repeats of seven cases; an interval here would imply independence that does not hold |
| Catalogue pairs, case level | 23/24 (0.958) | Wilson 95%: 0.798–0.993 | n = 24, proportion near 1 |
| Catalogue pairs, prediction level | 105/120 (0.875) | not inferred | five repeats of 24 cases, same reason |
| Mixed series, case level | 30/31 (0.968) | Wilson 95%: 0.838–0.994 | descriptive only; not an accuracy estimate |
| Inter-annotator agreement (31 items) | κ = 0.02 | exact agreement 4/31 | dominated by abstention: the annotator returned UNKNOWN on 24/31 |
| Clinician grading (12 cases: 7 literature + 5 registry-scope) | Fleiss κ 0.507 | pairwise 0.429–0.692 | moderate agreement across three raters |
| Clinician judgement vs literature grade | 3 exact, 18 below, 0 above | 21 judgements | direction is one-sided but cannot adjudicate which side is right |

Two conventions must be read off this table. First, the case-level intervals rest on 7, 6,
24 and 31 units, not on the 35, 30, 120 and 155 predictions: repeated runs of one case are
correlated and are collapsed to a majority before the interval is computed, so the
prediction-level accuracies are reported without an interval rather than with one that would
overstate the sample. Second, the κ of 0.02 is an agreement statistic about a *rater*, not
about the reference: it quantifies how far a blinded annotator reproduces the author-assigned
grades, so it bounds how much independent corroboration the 7 literature items received and
says nothing about whether those grades are clinically right.

### The disagreement we must report

On the 7 literature items the clinicians graded **below** the literature-derived level in 18
of 21 judgements (3 exact, 0 above). The sensitivity analysis the paper now reports: **if
the clinicians' plurality judgement were taken as the reference, the system would agree on
only 1 of 7 items** — and on one of the seven the three clinicians split, so that item has no
plurality at all and is counted as a tie, not as agreement or disagreement. The 1/7 is
therefore an agreement count, not a second accuracy estimate, and it is reported only to show
how far the choice of reference can move the answer.

The magnitude of that movement is the point. Under the literature-derived reference the system
is graded at 32/35 predictions correct; under a clinician-plurality reference it would agree
on 1 of 7 cases. The same predictions therefore support opposite readings depending on which
reference is adopted, which is exactly why no single number in this paper is presented as an
accuracy estimate.

Two readings are compatible with the data and this study cannot separate them:

- the literature-derived grades are **over-graded** (case reports selected for severity skew
  the reference upward), or
- the clinicians are **lenient** relative to published severity (a known pattern in
  expert-judgement studies).

We report both. We do not resolve it.

---

## 4. DECIDE-AI alignment

The reporting guideline asks for specific items about the early clinical evaluation of
AI-driven decision support. Their status here:

| DECIDE-AI item | Status in this study |
|---|---|
| Care context and user | Stated: glaucoma pharmacotherapy, Chinese medicinal-food context, prescriber-facing screening |
| Model output | Stated: four-level grade + structured report with rule IDs, evidence chunks, arbitration chain |
| Model role | Stated: screening aid; not diagnostic; not cleared for clinical deployment |
| Reference standard | **Provisional only.** Three non-adjudicating mechanisms (§1); no expert panel |
| Uncertainty of the reference | **Reported** (§3): Wilson intervals, κ, disagreement counts |
| Fairness / subgroup | Reported: elderly subgroup (18 cases) 100% case-level versus 86.5% general |
| Human–AI interaction | **Not evaluated.** No reader study; the clinician panel assessed advice endorsement, not decision-making |
| Safety safeguards | Described: scope gate, escalation floor, ±1 corridor, HIGH→LOW prohibition |
| Prospective / deployment data | **None.** Retrospective, literature-based |
| Failure analysis | Reported in full: Table 4, root-cause and remediation per case |

The two items marked "not evaluated" / "none" are the honest gaps: this is an early-stage
evaluation without a reader study or prospective deployment, and the paper positions the
system accordingly.

---

## 5. What would change the picture

An adjudicated reference standard would require, at minimum:

1. A multidisciplinary panel — ophthalmology, clinical pharmacy, clinical pharmacology, drug
   information — with a pre-registered rating rubric (Supplement S4 is a usable starting point).
2. Two Delphi rounds over the 31 external items and the 61 entity-queryable rejection-layer
   items, with disagreements resolved by a named adjudicator.
3. A κ target (commonly ≥ 0.7) reported before the reference is used.

Until that exists, every accuracy figure in this paper should be read as agreement with a
**provisional** reference, and the paper says so wherever a number appears.
