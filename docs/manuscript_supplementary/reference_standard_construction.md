# Supplementary S3. Reference standard: construction, uncertainty, and what each layer can support

> **Purpose.** How each reference level was produced, what it can and cannot support, and its uncertainty. **No adjudicated reference standard exists** in this study.

---

## 1. Reference status

Three non-adjudicating mechanisms were used. Their disagreement is reported below; where they disagree, this study cannot say which is correct.

| Mechanism | What it is | What it is not |
|---|---|---|
| Literature-derived grades (7 items) | Author-assigned, from the published case report and its abstract | not independently adjudicated |
| Blinded second-LLM annotation (31 items) | A second LLM annotated from abstracts only; annotator–arbiter model independence is not established: the arbiter endpoint is unrecorded (paper §2.7; Supplement S7) | not a clinician; annotated all 31 but returned UNKNOWN for the 24 abstractless registry-scope items; 4/31 exact and κ = 0.02 computed over all 31 including abstentions, with 4/7 exact among the seven graded items |
| Three-clinician advisory panel | 21 judgements on the 7 literature items + advice endorsement | exploratory; no adjudicator; no authority to settle a grade |

---

## 2. The reference layers and how each was built

### 2.1 Design-label layer (internal consistency test, 233 vignettes; development set, 321 cases)

**Construction.** The 233 internal test items are self-authored, exam-style vignettes, and each reference level is the rule engine's own output (rule severity plus patient-factor escalation). In 17 of the 233 items (9 diabetes/renal escalations the stem never states, 2 elderly escalations the water-loading rule does not define, 6 tannin-only items where the caffeine rule co-fires at a higher level) the reference departs from what the catalogue yields on the vignette as supplied, a reference-construction artefact (paper §2.5). 128 items are anchored to an evidence-pool chunk; the other 105 are anchored to the design table only and fire no rule. The evidence-anchored subset scores 77.3% and the design-table-only subset 100%.

The development set (321 cases; 191 positive and 130 negative) was built alongside the rule catalogue from FDA DailyMed glaucoma-label food/dietary sections, the AAO Primary Open-Angle Glaucoma PPP, Chinese glaucoma guidelines and a mechanism literature pool. Its labels are likewise design-table labels, and it is used for calibration fitting only. It shares 79 food–drug pairs with the 233-vignette internal test (89 cases, 445 predictions) and 15 of the 31 external items; overlap-stratified calibration and external-series results are reported in the paper (§3.7, §3.8): raw ECE falls from 0.453 to 0.129 on the 445 overlapping predictions and from 0.819 to 0.053 on the 720 predictions from the 144 non-overlapping cases.

**Supports.** Design conformance: whether the assembled system reproduces the rule catalogue's own grading.
**Does not support.** Clinical correctness or external validity: the labels and the rule engine share one origin.

### 2.2 Literature-derived reference (external series, 7 items)

**Construction.** The seven PubMed records were collected on 2026-10-06–08 from earlier PubMed case-report pools for the pairs concerned (three moved in from the out-of-scope rejection layer); the sweep of the rule-firing combinations on 2026-10-09 added no further case report. Each was graded by the authors from the case report and its abstract against the decision rule of Supplement S4 §2.1; the per-item source facts, rule coding, certainty and qualification are recorded in the evidence dossiers of Supplement S11. The series is a non-exhaustive selection, not a systematic census.

| Case | PMID | Pair | Assigned level |
|---|---|---|---|
| inscope_27453705 | 27453705 | caffeine × dorzolamide | medium |
| inscope_10994537 | 10994537 | ginkgo × warfarin | high |
| inscope_30881279 | 30881279 | ginger × rivaroxaban | high |
| inscope_18281140 | 18281140 | goji × warfarin | high |
| extval_31231823 | 31231823 | grapefruit × tacrolimus | high |
| extval_31281366 | 31281366 | ginger × warfarin | high |
| extval_28104136 | 28104136 | turmeric × tacrolimus | high |

**Qualifications of the seven.**
- PMID 27453705 (caffeine × dorzolamide) reports dorzolamide-associated metabolic acidosis in a premature neonate in whom caffeine was concomitant therapy; no caffeine–dorzolamide interaction is reported in it.
- PMID 10994537 (ginkgo × warfarin) is indexed as a case report, but its abstract carries no case detail and the full text is not openly retrievable, so its HIGH level cannot be verified from the material supplied.
- `extval_28104136` (turmeric × tacrolimus) is a remediation case: a coverage gap repaired by adding a rule, and therefore a development case. It remains in the seven-case series (7/7) and in the 30/31 pooled result; only the sensitivity analysis excludes it (6/6 at case level, Wilson 0.610–1.000; 27/30 at record level, accuracy 0.900; under-warning 3/30).

Applying the decision rule to the seven evidence dossiers (Supplement S11 §2–3) reproduces the provisional grade for the six items that report or anchor an interaction (all HIGH; certainty moderate for three, low for three) and identifies the seventh, caffeine × dorzolamide, as an O0 non-interaction report whose MEDIUM is the design severity of the food–disease IOP rule `caffeine_iop_monitoring` (certainty very low; qualified). External anchors (Supplement S11 §4): five of the seven items have at least one external anchor record for the provisional grade in Micromedex or Lexicomp; four are directionally concordant with the provisional HIGH grade (ginkgo × warfarin, ginger × rivaroxaban, grapefruit × tacrolimus, ginger × warfarin), one is discordant (turmeric × tacrolimus: Lexicomp lists no interaction of Risk Level A or greater), and two have no severity anchor (caffeine × dorzolamide, whose O0 reference is a food–disease design severity and whose negative Lexicomp return is consistent with the qualification, and goji × warfarin). A six-stream triangulation independent of the rule output (Supplement S11 §4.1) classifies three of the six interaction-grade items as convergent, two as partially convergent (goji × warfarin, ginger × warfarin) and one as discordant (turmeric × tacrolimus); sensitivity of the external estimates to reference misclassification is quantified in Supplement S11 §5.1 (full-system record agreement 0.697–0.884 across the scenarios; rule layer 0.839–0.935).

**Further published reports that meet the inclusion criteria and are not included.**

| PMID | Pair | What the report states | Status |
|---|---|---|---|
| 10417036 | dong quai × warfarin | Page & Lawrence, *Pharmacotherapy* 1999;19(7):870-6: prothrombin time and INR rose more than two-fold in a 46-year-old woman after four weeks of concurrent dong quai | Both entities in the registry; fires `antiplatelet_herb_bleeding` at HIGH; not retrieved by the 2026-10-09 sweep |
| 43058486 | danshen × aspirin (item 3 of the 24 catalogue pairs) | Liu et al., *BMC Gastroenterol* 2026;26(1):786: large duodenal-bulb ulcer with an adherent clot in a 68-year-old man on aspirin 100 mg/day taking a danshen extract, 20 ml once daily | Indexed 2026-11-19/20, after the sweep; route of administration not stated; concordant with the catalogue level; not used as a reference |
| 11684566 | St John's wort × cyclosporine | Kidney transplant recipient with loss of cyclosporine activity (Am J Kidney Dis 2001;38:1105-1107); post-freeze Embase case | In the registry; identified after the freeze; no five-run prediction exists, so reported only as a rule-layer post hoc check; not used as a reference |

None of the three can be added retrospectively without changing the denominator and every derived external estimate (paper §4, limitation 3).

**Supports.** A descriptive case series: 7/7 at case-level majority, 32/35 predictions correct.
**Does not support.** An external accuracy estimate or a comparative claim: with n = 7 no difference against graph retrieval or direct LLM answering is identifiable (exact McNemar, Holm-adjusted p = 1.0 and 0.5), the difference against keyword retrieval (Holm-adjusted p = 0.047) reflects asymmetric benchmarking (paper §3.8), and the Wilson interval on 7/7 is 0.646–1.000. The 35 predictions are five repeats of the same seven cases.

### 2.3 Catalogue-derived reference (external series, 24 items)

**Construction.** These 24 pairs are in-registry combinations selected by the sweep of the rule-firing combinations on 2026-10-09 (471 pairs under the 15 rules then in force), which retrieved no eligible case report beyond the seven literature items. The reference level is **the rule catalogue's own severity**, not a clinical judgement, which is why the rule layer scores 24/24. Ginger × warfarin (`inscope_ext_jiang_warfarin`) is also the pair of literature item `extval_31281366`, so the 31 items cover 30 distinct pairs. The 24 items instantiate four of the 16 rules (`caffeine_iop_monitoring`, `antiplatelet_herb_bleeding`, `hypotensive_food_additive`, `vitamin_k_warfarin_surgery`), so they are 24 instances of catalogue severity, not 24 independent clinical questions; their evidence base is those four rules' citations (Supplement S2).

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
| 11 | `inscope_ext_jiang_warfarin` | ginger × warfarin (same pair as literature item `extval_31281366`; see §2.2) | `antiplatelet_herb_bleeding` | HIGH |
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

**Supports.** A catalogue-consistency test: does the full system reproduce the rule file? (Rule layer 24/24 by construction; full system 23/24.)
**Does not support.** Any statement about clinical correctness; the layer is labelled *catalogue-derived reference, not externally verified* wherever it appears. The absence of a retrieved case report does not establish that no interaction exists (see the danshen × aspirin report in §2.2).

### 2.4 Label-absence negative controls (186 pairs)

**Construction.** 186 in-registry pairs built by label-absence matching: a drug whose FDA/NMPA label carries no food warning, paired with a food carrying no mechanism flag. The rule engine fires zero signals on all 186; across five seeds the layer yields 930 predictions, all emitted at LOW.

**Supports.** Alert discipline: the system does not alert where the catalogue has nothing to say (specificity 1.00 **by construction**, 930/930).
**Does not support.** Clinical specificity. Absence of a label statement is not evidence of absence of an interaction, and a set built this way cannot detect a false negative the catalogue itself would miss.

### 2.5 Expected-behaviour layer (115 cases)

**Construction.** Real literature cases whose pairs fall **outside** the registry; the target answer is UNKNOWN, and any LOW counts as dangerous false reassurance. Across five seeds the layer yields 575 predictions, and all 575 returned UNKNOWN.

**Supports.** A component (conformance) test of the scope gate: 575/575 predictions returned UNKNOWN.
**Does not support.** A safety claim. A system answering UNKNOWN unconditionally would score identically; the informative content is the baseline contrast (direct LLM asserted an unsupported specific level in 296/575 predictions).

---

## 3. Uncertainty

| Quantity | Estimate | Interval | Why this interval |
|---|---|---|---|
| Internal consistency test, case level (233 vignettes) | 204/233 (0.876) | reported with §3.1 of the paper | design conformance; labels share the rule engine's origin (§2.1) |
| Literature cases, case level | 7/7 (1.000) | Wilson 95%: 0.646–1.000 | Bootstrap resampling on a saturated proportion returns a degenerate [1,1]; Wilson does not |
| Literature cases, excluding the remediation case | 6/6 (1.000) | Wilson 95%: 0.610–1.000 | same |
| Literature cases, prediction level | 32/35 (0.914) | not inferred | five repeats of seven cases; an interval here would imply independence that does not hold |
| Catalogue pairs, case level | 23/24 (0.958) | Wilson 95%: 0.798–0.993 | n = 24, proportion near 1 |
| Catalogue pairs, prediction level | 105/120 (0.875) | not inferred | five repeats of 24 cases, same reason |
| Mixed series, case level | 30/31 (0.968) | Wilson 95%: 0.838–0.994 | descriptive only; not an accuracy estimate |
| Inter-annotator agreement (31 items) | κ = 0.02 | exact agreement 4/31 | dominated by abstention: the annotator returned UNKNOWN on 24/31 |
| Clinician grading (12 cases: 7 literature + 5 registry-scope) | Fleiss κ 0.507 | pairwise 0.429–0.692 | moderate agreement across three raters |
| Clinician judgement vs literature grade | 3 exact, 16 below, 0 above, 2 insufficient evidence | 21 judgements | direction is one-sided but cannot adjudicate which side is right |

Two conventions apply. Case-level intervals rest on 7, 6, 24 and 31 units, not on the 35, 30, 120 and 155 predictions: repeated runs of one case are collapsed to a majority before the interval is computed, and prediction-level accuracies are reported without an interval. The κ of 0.02 is an agreement statistic about a rater, not about the reference: it bounds how much independent corroboration the 7 literature items received and says nothing about whether those grades are clinically right.

### The disagreement between references

On the 7 literature items the clinicians graded **below** the literature-derived level in 16 of 21 judgements (3 exact, 0 above, 2 recorded as insufficient evidence). **If the clinicians' plurality judgement were taken as the reference, the system would agree on only 1 of 7 items**; on one of the seven the three clinicians split, so that item has no plurality and is counted as a tie. The sensitivity analysis of Supplement S11 §5.1 retains the tied item at its provisional HIGH; under that convention the system agrees on 2 of 7 literature items (25/31 with the 24 registry pairs). The 1/7 is an agreement count, not a second accuracy estimate. Two readings are compatible with the data, over-graded literature references or lenient clinicians, and the present data do not distinguish between them.

---

## 4. DECIDE-AI alignment

| DECIDE-AI item | Status in this study |
|---|---|
| Care context and user | Stated: glaucoma pharmacotherapy, Chinese medicinal-food context, prescriber-facing screening |
| Model output | Stated: four-level grade + structured report with rule IDs, evidence chunks, arbitration chain |
| Model role | Stated: screening aid; not diagnostic; not cleared for clinical deployment |
| Reference standard | **Provisional only.** Three non-adjudicating mechanisms (§1); the seven literature grades are documented by an explicit decision rule and evidence dossiers (Supplements S4 §2.1, S11), triangulated across six independent streams (S11 §4.1), with external anchors where available and reference-misclassification sensitivity (S11 §5.1); no expert panel or adjudicated standard |
| Uncertainty of the reference | **Reported** (§3): Wilson intervals, κ, disagreement counts |
| Fairness / subgroup | Reported: elderly subgroup (18 cases) 100% case-level versus 86.5% general. This is configuration-dependent: under the rule-only evaluation configuration the elderly subgroup is 16/18 (88.9%) versus 200/215 (93.0%) in the general subgroup; the patient-factor-escalated HIGHs — not the subgroup as a whole — are the stable graded part |
| Human–AI interaction | **Not evaluated.** No reader study; the clinician panel assessed advice endorsement, not decision-making |
| Safety safeguards | Described: scope gate, escalation floor, ±1 corridor, HIGH→LOW prohibition |
| Prospective / deployment data | **None.** Retrospective, literature-based |
| Failure analysis | Reported in full: Table 5, root-cause and remediation per case |

---

## 5. What would change the picture

An adjudicated reference standard would require, at minimum:

1. A multidisciplinary panel — ophthalmology, clinical pharmacy, clinical pharmacology, drug information — with a pre-registered rating rubric (Supplement S4 is a usable starting point).
2. Two Delphi rounds over the 31 external items and the 61 entity-queryable rejection-layer items, with disagreements resolved by a named adjudicator.
3. A κ target (commonly ≥ 0.7) reported before the reference is used.

The protocol for an independent criteria-based re-coding of the seven dossiers is specified in Supplement S11 §6 and the blinded kit is in `docs/review_2026_12/adjudication/`: three independent raters apply the decision rule to the evidence dossiers without seeing the system output or the current reference, recording outcome domain, attribution, severity and certainty separately; pairwise and Fleiss κ and a pre-specified consensus rule will be reported once the three sheets are returned; the ratings have not yet been collected and no re-coding result is presented here. Any result will be reported as an independent criteria-based review, not as an adjudicated gold standard. A Delphi panel remains future work: because the reference is constructed from the same published literature, a panel would add independence rather than an external criterion (Supplement S11 §7).

Until that exists, each figure in the paper is reported as agreement with a **provisional** reference.
