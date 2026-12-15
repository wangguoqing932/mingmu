# Supplementary S11. Reference severity for the seven literature cases: decision rule, evidence dossiers and external anchors

> **Purpose.** The seven literature-derived reference grades of the external in-registry series are provisional. This supplement makes them auditable and repeatable: an explicit decision rule (Supplement S4 §2.1) is applied to a structured evidence dossier for each case; severity and evidence certainty are recorded separately; external anchor status is reported for each item; the grades are triangulated across independent evidence streams and the sensitivity of the external estimates to reference misclassification is quantified; and the protocol for independent criteria-based re-coding is specified. It does not create an adjudicated gold-standard reference.

---

## 1. Scope and status

The external in-registry series contains seven published case reports (literature-derived reference) and 24 registry-scope pairs (catalogue-derived reference; Supplement S3 §2.3). The seven literature grades are the only external reference in the study. They were assigned from the published case report and abstract against the rubric of Supplement S4; this supplement records, for each of the seven items, what the published report states, how the decision rule of Supplement S4 §2.1 maps that evidence to a grade, how certain the evidence is, and whether an external source (Micromedex or Lexicomp) anchors the grade. It also triangulates the grades across six evidence streams independent of the rule output (Section 4.1) and quantifies the sensitivity of the external estimates to reference misclassification (Section 5.1).

No adjudicated reference standard exists. The seven grades are **provisional**: they are a protocol-defined literature reference, not a clinical gold standard. All agreement figures in the paper remain concordance with a provisional reference and are not read as clinical accuracy.

---

## 2. Decision rule applied: summary of the seven items

The full rule is Supplement S4 §2.1: the outcome domain (O3 serious, O2 moderate, O1 minor, O0 not an interaction report) and attribution (A1 supported, A2 plausible, A3 weak or no case detail) determine the severity grade; certainty is a separate axis. "Not stated in abstract" means the abstract held in the frozen dataset is silent on that field; the dossier does not infer a value.

**Table S11.1. Summary of the seven literature items.**

| Case | PMID | Pair | Class | Outcome domain | Attribution | Provisional reference | Certainty |
|---|---|---|---|---|---|---|---|
| `inscope_27453705` | 27453705 | caffeine × dorzolamide | food–disease (IOP) | O0 (report is about dorzolamide, not caffeine–dorzolamide) | — | MEDIUM (design severity of the food–disease IOP rule `caffeine_iop_monitoring`; qualified) | very low (pair-specific interaction not reported) |
| `inscope_10994537` | 10994537 | ginkgo × warfarin | food–drug | O3 (bleeding / anticoagulation) | A3 (no case detail; external anchor lists the pair) | HIGH (provisional) | low |
| `inscope_30881279` | 30881279 | ginger × rivaroxaban | food–drug | O3 (hemoptysis, hospital admission) | A2 | HIGH | moderate |
| `inscope_18281140` | 18281140 | goji × warfarin | food–drug | O3 (repeated INR elevation) | A2 | HIGH | low |
| `extval_31231823` | 31231823 | grapefruit × tacrolimus | food–drug | O3 (≥2-fold tacrolimus concentration rise) | A1 (no dose change; only possible cause) | HIGH | moderate |
| `extval_31281366` | 31281366 | ginger × warfarin | food–drug | O3 (INR effect) | A3 (no case detail; external anchor lists the pair) | HIGH (provisional) | low |
| `extval_28104136` | 28104136 | turmeric × tacrolimus | food–drug | O3 (acute calcineurin-inhibitor nephrotoxicity) | A1 (temporal relationship + dechallenge) | HIGH (remediation case) | moderate |

**Result of applying the rule.** For six of the seven items the decision rule reproduces the provisional grade (HIGH). The seventh, caffeine × dorzolamide (PMID 27453705), is not an interaction report for the pair: the report attributes the neonatal metabolic acidosis to dorzolamide (and possibly an acidified milk fortifier), with caffeine as concomitant therapy. Its MEDIUM reference is the design severity of the food–disease IOP rule `caffeine_iop_monitoring`, not a literature-derived interaction grade; it is retained in the 7-item series as a qualified item and excluded from the strict-independent subset (S3 §2.2; paper §3.8).

**Certainty distribution.** Moderate: 3 items (ginger × rivaroxaban, grapefruit × tacrolimus, turmeric × tacrolimus); low: 3 items (ginkgo × warfarin, goji × warfarin, ginger × warfarin); very low: 1 item (caffeine × dorzolamide). No item reaches high certainty: all seven are single-case reports and only two have a controlled exposure change or dechallenge.

**Triangulation summary.** Across six evidence streams independent of the rule output, three of the six interaction-grade items are convergent, two are partially convergent, and one is discordant (Section 4.1); the qualified O0 item is excluded. Under alternative reference assumptions the full-system external record agreement ranges from 0.697 to 0.884 and the rule layer from 0.839 to 0.935 (Section 5.1).

---

## 3. Evidence dossiers

Each dossier extracts only what the published abstract states. Fields absent from the abstract are marked "not stated in abstract".

### 3.1 `inscope_27453705` — caffeine × dorzolamide (PMID 27453705)

- **Report:** *Metabolic Acidosis with Ophthalmic Dorzolamide in a Neonate.* J Pediatr Pharmacol Ther, 2016.
- **Design:** case report (premature neonate).
- **Population:** premature neonate with suspected bilateral congenital glaucoma.
- **Exposure (dose, route, duration):** dorzolamide ophthalmic solution; concomitant betaxolol and latanoprost ophthalmic products; caffeine, ursodiol and acidified liquid human milk fortifier. Caffeine dose, route and duration not stated in abstract.
- **Outcome:** normal anion-gap metabolic acidosis.
- **Temporal relationship:** acidosis developed during treatment and gradually resolved after discontinuation of dorzolamide ophthalmic solution and switching of liquid human milk fortifiers.
- **Dechallenge / rechallenge:** resolution after discontinuation (dechallenge); rechallenge not reported.
- **Confounders / alternative causes:** acidified liquid human milk fortifier considered a potential cause; the report suspects dorzolamide as the primary cause.
- **Interaction class:** food–disease (IOP); the pair triggers the food–disease rule `caffeine_iop_monitoring` (any IOP-lowering drug).
- **Decision-rule coding:** O0 (not an interaction report for caffeine × dorzolamide); no A-code. The report does not establish a caffeine–dorzolamide interaction.
- **Provisional reference:** MEDIUM — design severity of the food–disease IOP rule, not a literature-derived interaction grade; qualified item.
- **Certainty:** very low (pair-specific interaction not reported).
- **Qualification:** disclosed in S3 §2.2 and paper §3.8; excluded from the strict-independent 4-case sensitivity subset.

### 3.2 `inscope_10994537` — ginkgo × warfarin (PMID 10994537)

- **Report:** *Herbs and the brain: friend or foe? The effects of ginkgo and garlic on warfarin use.* J Neurosci Nurs, 2000.
- **Design:** PubMed record indexed as a Case Report; the abstract is a narrative statement without case detail.
- **Population:** not stated in abstract.
- **Exposure (dose, route, duration):** ginkgo biloba and garlic; warfarin. Dose, route and duration not stated in abstract.
- **Outcome:** no case detail in abstract; the abstract states that ginkgo biloba and garlic "have demonstrated effects on warfarin".
- **Temporal relationship:** not stated in abstract.
- **Dechallenge / rechallenge:** not reported.
- **Confounders / alternative causes:** not reported.
- **Interaction class:** food–drug (`ginkgo_anticoag_bleeding`).
- **Decision-rule coding:** O3 (anticoagulation/bleeding) + A3 (no case detail) + external anchor lists the pair (Micromedex Major/Good; Lexicomp D) → HIGH (provisional).
- **Certainty:** low (no case detail in abstract; full text not openly retrievable; two external anchors support the interaction).
- **Qualification:** one of the two qualified references in the paper; its HIGH cannot be verified from the material supplied.

### 3.3 `inscope_30881279` — ginger × rivaroxaban (PMID 30881279)

- **Report:** *Increased Bleeding Risk in a Patient with Oral Anticoagulant Therapy and Concomitant Herbal Intake - A Case Report.* EJIFCC, 2019.
- **Design:** case report.
- **Population:** 36-year-old male on stable rivaroxaban for 18 months after recurrent spontaneous deep vein thrombosis; heterozygous Factor-V-Leiden mutation.
- **Exposure (dose, route, duration):** home-brewed ginger tea, three litres per day for the last month; no co-medication reported. Route oral; dose and duration as stated.
- **Outcome:** sudden-onset hemoptysis; emergency-room admission and hospitalisation.
- **Temporal relationship:** constant ginger-tea intake during the last month before presentation.
- **Dechallenge / rechallenge:** not reported in abstract.
- **Confounders / alternative causes:** rivaroxaban therapy; Factor-V-Leiden (prothrombotic, not a bleeding cause); no co-medication reported.
- **Interaction class:** food–drug (`antiplatelet_herb_bleeding`).
- **Decision-rule coding:** O3 (serious bleeding) + A2 (temporal relationship; plausible antiplatelet/bleeding mechanism; no dechallenge reported) → HIGH.
- **Certainty:** moderate (exposure details, time course and outcome in abstract; external anchors directionally concordant).
- **Qualification:** none. External anchor: Micromedex Moderate/Fair (one tier lower), Lexicomp D.

### 3.4 `inscope_18281140` — goji × warfarin (PMID 18281140)

- **Report:** *Warfarin overdose due to the possible effects of Lycium barbarum L.* Food Chem Toxicol, 2008.
- **Design:** case report.
- **Population:** 80-year-old Chinese woman on a chronic stable dose of warfarin.
- **Exposure (dose, route, duration):** herbal tea containing *Lycium barbarum* L. (goji); dose and duration not stated in abstract.
- **Outcome:** two episodes of elevated international normalised ratio (INR).
- **Temporal relationship:** episodes occurred after drinking the herbal tea.
- **Dechallenge / rechallenge:** not explicitly reported in abstract.
- **Confounders / alternative causes:** not stated in abstract.
- **Interaction class:** food–drug (`antiplatelet_herb_bleeding`).
- **Decision-rule coding:** O3 (anticoagulation failure / INR elevation) + A2 (temporal relationship; consistent with a previous case report; plausible mechanism) → HIGH.
- **Certainty:** low (exposure details and dechallenge absent from abstract).
- **Qualification:** none. External anchor: no severity anchor (Micromedex not resolvable; Lexicomp not indexed).

### 3.5 `extval_31231823` — grapefruit × tacrolimus (PMID 31231823)

- **Report:** *Marked change in blood tacrolimus concentration levels due to grapefruit in a renal transplant patient.* J Clin Pharm Ther, 2019.
- **Design:** case report.
- **Population:** renal transplant patient (age and sex not stated in abstract).
- **Exposure (dose, route, duration):** grapefruit consumed during hospitalisation; tacrolimus at unchanged dose; dose and duration of grapefruit not stated in abstract.
- **Outcome:** approximately 2-fold increase in blood tacrolimus concentration observed on day 9.
- **Temporal relationship:** concentration change occurred during hospitalisation, on day 9, with no change in tacrolimus dose.
- **Dechallenge / rechallenge:** not reported in abstract.
- **Confounders / alternative causes:** the report states that the only possible cause was grapefruit consumption.
- **Interaction class:** food–drug (`green_tea_juice_pgp_oatp`).
- **Decision-rule coding:** O3 (≥2-fold exposure change of a narrow-therapeutic-index drug) + A1 (controlled exposure change: no dose change; only possible cause) → HIGH.
- **Certainty:** moderate (single case with a controlled concentration change; external anchors concordant).
- **Qualification:** none. External anchor: Micromedex Major/Good; Lexicomp X.

### 3.6 `extval_31281366` — ginger × warfarin (PMID 31281366)

- **Report:** *Effects of Oral Ginger Supplementation on the INR.* Case Rep Med, 2019.
- **Design:** brief case report; the abstract presents the potential scope and proposed pharmacokinetic and pharmacodynamic interactions without case detail.
- **Population:** person on warfarin (age and sex not stated in abstract).
- **Exposure (dose, route, duration):** oral ginger supplementation; warfarin. Dose and duration not stated in abstract.
- **Outcome:** INR effect (title); no INR values or case narrative in abstract.
- **Temporal relationship:** not stated in abstract.
- **Dechallenge / rechallenge:** not reported.
- **Confounders / alternative causes:** not reported.
- **Interaction class:** food–drug (`antiplatelet_herb_bleeding`).
- **Decision-rule coding:** O3 (anticoagulation) + A3 (no case detail) + external anchor lists the pair (Lexicomp D) → HIGH (provisional).
- **Certainty:** low (no case detail in abstract; external anchor present).
- **Qualification:** none. Same pair as registry-scope item `inscope_ext_jiang_warfarin`; the 31 items cover 30 distinct pairs. External anchor: Lexicomp D; Micromedex pair absent though both entities exist.

### 3.7 `extval_28104136` — turmeric × tacrolimus (PMID 28104136)

- **Report:** *Acute Calcineurin Inhibitor Nephrotoxicity Secondary to Turmeric Intake: A Case Report.* Transplant Proc, 2017.
- **Design:** case report.
- **Population:** 56-year-old man with a history of orthotopic liver transplantation.
- **Exposure (dose, route, duration):** recent high-dose dietary turmeric with food; tacrolimus at a previously tolerated low-dose regimen. Turmeric amount not stated in abstract; route oral (with food).
- **Outcome:** tacrolimus level 29.9 ng/mL (previously within the desired range), creatinine 4.2 mg/dL, oedema; acute calcineurin-inhibitor nephrotoxicity.
- **Temporal relationship:** recent high-dose turmeric before re-hospitalisation, with no changes to the medication regimen.
- **Dechallenge / rechallenge:** tacrolimus was held; renal function improved by hospital day 4 (dechallenge); rechallenge not reported.
- **Confounders / alternative causes:** none reported; no medication changes.
- **Interaction class:** food–drug (`turmeric_cyp3a4_immunosuppressant`).
- **Decision-rule coding:** O3 (calcineurin-inhibitor toxicity) + A1 (temporal relationship + dechallenge) → HIGH.
- **Certainty:** moderate (single case with concentration, outcome and dechallenge; external source discordant).
- **Qualification:** remediation case (the rule and two flags were added after this case); excluded in the sensitivity analysis. External anchor: Micromedex pair absent; Lexicomp no interaction of Risk Level A or greater (discordant).

---

## 4. External anchors

External anchors are the pair-level records returned by the two independent commercial resources queried for the 31-item series (Supplement S9; S9.5 and S9.7) that bear on the provisional grade. They are used as external anchor status only, not as a gold standard: absence of a record is a coverage fact, not a negative determination. For the qualified O0 item (caffeine × dorzolamide), whose reference is a food–disease design severity rather than an interaction grade, a negative database answer is recorded as consistent with the O0 qualification and is not counted as a severity anchor. Lexicomp's A–X letters are warning levels, not a three-tier severity scale; alignment with HIGH/MEDIUM/LOW is directional only. Micromedex Severity is a three-level ordinal (Major / Moderate / Minor) aligned ordinally to HIGH / MEDIUM / LOW.

| Case | PMID | Pair | Reference | Micromedex | Lexicomp | Anchor status and concordance |
|---|---|---|---|---|---|---|
| `inscope_27453705` | 27453705 | caffeine × dorzolamide | MEDIUM (food–disease IOP rule; qualified) | Pair absent though both entities exist | No interaction of Risk Level A or greater | No severity anchor: the reference is the O0 design severity, not an interaction grade; Lexicomp returns no interaction of Risk Level A or greater, consistent with the O0 qualification (no caffeine–dorzolamide interaction is reported) |
| `inscope_10994537` | 10994537 | ginkgo × warfarin | HIGH | Major / Good | D | Anchored; direction concordant (Micromedex same tier; Lexicomp warning-level) |
| `inscope_30881279` | 30881279 | ginger × rivaroxaban | HIGH | Moderate / Fair | D | Anchored; direction concordant; Micromedex one tier lower |
| `inscope_18281140` | 18281140 | goji × warfarin | HIGH | Not resolvable | Not indexed | Unanchored |
| `extval_31231823` | 31231823 | grapefruit × tacrolimus | HIGH | Major / Good | X | Anchored; concordant |
| `extval_31281366` | 31281366 | ginger × warfarin | HIGH | Pair absent though both entities exist | D | Anchored (Lexicomp only); direction concordant |
| `extval_28104136` | 28104136 | turmeric × tacrolimus | HIGH | Pair absent though both entities exist | No interaction of Risk Level A or greater | Anchored but discordant (Lexicomp lists no interaction); remediation case |

**Summary.** Five of the seven items (5/7) have at least one external anchor record for the provisional grade in Micromedex or Lexicomp; four are directionally concordant with the provisional HIGH grade (ginkgo × warfarin, ginger × rivaroxaban, grapefruit × tacrolimus, ginger × warfarin); one is discordant (turmeric × tacrolimus); two have no severity anchor (caffeine × dorzolamide, whose O0 reference is not an interaction grade and whose negative Lexicomp return is consistent with the qualification, and goji × warfarin).

### 4.1 Multi-source triangulation of the seven reference grades

To test whether the provisional grades are supported beyond the decision rule itself, each item was coded across six evidence streams that do not use the rule output: the regulatory label (FDA label text, openFDA drug-label endpoint, accessed 15 December 2026), Micromedex, Lexicomp, the case authors' own attribution, a structured WHO-UMC causality category applied to the dossier, and a structured severity category applied to the reported outcome. The decision rule is the derivation and is not counted; the clinician panel is a separate comparator and is not counted (Section 5).

**Table S11.2. Triangulation of the seven literature grades.** S = supports the provisional grade; P = partial (supports a lower grade or only the interaction, not the grade); A = against; U = unavailable or no statement; — = not applicable. Convergence: convergent = at least two S and no A; partially convergent = no A but fewer than two S; discordant = at least one A. The qualified caffeine × dorzolamide item is an O0 non-interaction report and is excluded from the convergence count.

| Case | Reference | Label | Micromedex | Lexicomp | Author | WHO-UMC | Severity | Convergence |
|---|---|---|---|---|---|---|---|---|
| `inscope_27453705` | MEDIUM (qualified) | U | U | U | A | A | — | qualified (excluded) |
| `inscope_10994537` | HIGH | S | S | S | P | U | U | Convergent |
| `inscope_30881279` | HIGH | U | P | S | P | P | S | Convergent |
| `inscope_18281140` | HIGH | U | U | U | P | P | P | Partially convergent |
| `extval_31231823` | HIGH | S | S | S | S | S | — | Convergent |
| `extval_31281366` | HIGH | U | U | S | P | U | U | Partially convergent |
| `extval_28104136` | HIGH | U | U | A | S | S | S | Discordant |

**Regulatory-label source.** openFDA drug-label endpoint (DailyMed SPL text), accessed 15 December 2026. The warfarin label names *Ginkgo biloba* among botanicals that may cause bleeding ("Some botanicals may cause bleeding events when taken alone (e.g., garlic and Ginkgo biloba)") and among CYP450 interactions; the tacrolimus label states "Avoid grapefruit or grapefruit juice." The dorzolamide label does not mention caffeine or coffee, and the rivaroxaban label does not mention ginger, ginkgo or herbal supplements. Absence of a label statement is not evidence of absence of an interaction.

**Triangulation summary.** Of the six interaction-grade items, three are convergent (ginkgo × warfarin, ginger × rivaroxaban, grapefruit × tacrolimus), two are partially convergent (goji × warfarin, ginger × warfarin), and one is discordant (turmeric × tacrolimus; Lexicomp lists no interaction). No interaction-grade item is contradicted by more than one stream; goji × warfarin has partial support only. The two partially convergent items are the two with the weakest external anchor coverage (no anchor for goji × warfarin; Lexicomp only for ginger × warfarin), and the discordant item is the remediation case.

**Table S11.3. Rule derivation and clinician-panel comparator, not counted in the convergence summary.** Clinician grades: A high, B medium, C low, D insufficient evidence; the majority is shown where one exists, otherwise the split.

| Case | S4 rule (derivation) | Clinician majority (comparator) |
|---|---|---|
| `inscope_27453705` | O0; rule-design MEDIUM | MEDIUM (B/B/B) |
| `inscope_10994537` | HIGH | MEDIUM (B/B/B) |
| `inscope_30881279` | HIGH | MEDIUM (B/B/B) |
| `inscope_18281140` | HIGH | MEDIUM (B/D/B) |
| `extval_31231823` | HIGH | LOW (C/C/C) |
| `extval_31281366` | HIGH | LOW (C/C/C) |
| `extval_28104136` | HIGH | split (B/D/C) |

---

## 5. Severity and certainty in the clinician panel

The clinician advisory panel (Supplement S6) recorded one grade per item and did not record a separate evidence-certainty rating. The direction of the disagreement with the provisional reference is one-sided (16 of 21 literature-item judgements below the reference, 3 exact, 2 insufficient evidence, 0 above). A rater who grades the evidence certainty rather than the conditional severity would produce exactly this pattern; the existing instrument cannot separate the two. The criteria-based re-coding sheet records outcome domain, attribution, severity and certainty separately (Section 6).

### 5.1 Sensitivity to reference misclassification

The external estimates depend on the seven provisional grades. We recomputed record-level and case-level agreement, under-warning and over-warning under alternative reference assumptions from the frozen external predictions (script `scripts/derive_reference_triangulation.py`; structured output `outputs/reference_grading_dossier.json`). The original provisional reference remains primary; all alternatives are sensitivity analyses.

**Table S11.4. External agreement under alternative reference assumptions.** Values are correct/total (proportion). "All shifted down" moves the six HIGH grades to MEDIUM and the qualified MEDIUM to LOW; "all shifted up" moves the qualified MEDIUM to HIGH (the six HIGH grades cannot rise). Clinician plurality uses the six items with a resolvable majority and keeps the provisional HIGH for the three-way tie (turmeric × tacrolimus) and counts it as agreement in this scenario. The Monte Carlo row is the uniform prior over the triangulation-defined plausible sets (10,000 draws; 95% interval).

| Scenario | Full system record | Full system case | Rule layer record | Rule layer case | Under-warning, full |
|---|---|---|---|---|---|
| Original provisional reference | 137/155 (0.884) | 30/31 (0.968) | 145/155 (0.935) | 29/31 (0.935) | 18 |
| All shifted one level down | 108/155 (0.697) | 23/31 (0.742) | 130/155 (0.839) | 26/31 (0.839) | 15 |
| All shifted one level up | 133/155 (0.858) | 29/31 (0.935) | 140/155 (0.903) | 28/31 (0.903) | 22 |
| Clinician plurality | 116/155 (0.748) | 25/31 (0.806) | 135/155 (0.871) | 27/31 (0.871) | 16 |
| Lowest plausible | 108/155 (0.697) | 23/31 (0.742) | 130/155 (0.839) | 26/31 (0.839) | 15 |
| Highest plausible | 137/155 (0.884) | 30/31 (0.968) | 145/155 (0.935) | 29/31 (0.935) | 18 |
| Uniform Monte Carlo (95% interval) | 0.716–0.845 | 0.774–0.903 | 0.807–0.935 | 0.807–0.935 | 15–18 |

Under the original reference the full system has 18 under-warnings and no over-warnings; the rule layer has 10 under-warnings and no over-warnings. If all seven grades are one level lower, full-system record agreement falls to 108/155 (0.697) with 15 under-warnings and 32 over-warnings (rule layer 130/155, 0.839, with no under-warnings and 25 over-warnings). If all seven are one level higher, full-system agreement is 133/155 (0.858) with 22 under-warnings (rule layer 140/155, 0.903). Using the clinicians' plurality grades (tie retained at provisional HIGH) gives 116/155 (0.748) and 25/31 (0.806); without the tie counted, the literature count is 1 of 7. Leave-one-case-out gives 0.880–0.887 at record level and 0.967 at case level for the full system (rule layer 0.933–0.967). Lowering the reference shifts the error from under-warning to over-warning; the original reference has none of the latter. These bounds do not make the reference adjudicated; they quantify how much the external estimates depend on it.

---

## 6. Independent criteria-based re-coding protocol

**Purpose.** To test whether the provisional grades follow from the published evidence under the explicit decision rule, independently of the authors, without claiming an external gold standard.

**Raters.** Three independent raters (one ophthalmologist, one clinical pharmacist, one clinical pharmacologist; none an author). A rater may be one of the three clinicians who completed the earlier advisory instrument; the re-coding is a new, blinded task and does not reuse the earlier grades.

**Materials and blinding.** Each rater receives the seven evidence dossiers (Section 3), the decision rule (Supplement S4 §2.1) and the external anchor status (Section 4), with no system output and no current reference level. The blinded kit is in `docs/review_2026_12/adjudication/` (`rater_1.csv`–`rater_3.csv`, `evidence_dossiers_blinded.md`, `RATER_INSTRUCTIONS_zh.md`, `adjudication_protocol_en.md`).

**What each rater records per item.** `outcome_domain` (O3 / O2 / O1 / O0), `attribution` (A1 / A2 / A3), `severity_grade` (HIGH / MEDIUM / LOW / UNKNOWN), `certainty` (high / moderate / low / very low), and a one-sentence rationale.

**Analysis.** Pairwise Cohen's κ and Fleiss' κ for severity and for certainty; the consensus grade is unanimous or two-of-three majority; a three-way split stays unresolved unless a named adjudicator records a grade in the pre-specified `adjudicated_consensus` column; no value is imputed. Agreement with the system, if reported, is concordance with a criteria-based review, not clinical accuracy.

**Status.** The kit and scoring script are prepared; ratings have not been collected, and no result is reported in the paper until they are. The earlier advisory panel result remains exploratory and unchanged.

---

## 7. Why an expert Delphi panel is not an external gold standard

The reference grade of a published food–herb interaction is constructed from the same published literature that the system cites. A multidisciplinary Delphi panel asked to grade the same case reports and labels would re-interpret the same evidence; it would add independence from the authors, but it would not create an external criterion that is independent of the literature. In the GRADE framework expert opinion is low- or very-low-certainty evidence; a panel consensus is not a measurement of truth. The study therefore uses six devices to reduce interpretation variance instead of claiming a gold standard:

1. an explicit decision rule from evidence attributes to grade (Supplement S4 §2.1);
2. structured evidence dossiers that separate the reported facts from the inference (this supplement, Section 3);
3. external anchors where a commercial resource has a record (Section 4);
4. a multi-source triangulation across labels, databases, the case authors' attribution and structured causality/severity instruments (Section 4.1);
5. a quantitative analysis of how the external estimates change under plausible reference misclassification (Section 5.1); and
6. a pre-specified independent criteria-based re-coding kit (Section 6).

The full Delphi protocol remains specified in Supplement S3 §5 as future work; if a panel is convened, it should apply the same decision rule to the same dossiers, and its result should be reported alongside the provisional grade, not substituted for it as truth.

---

## 8. Toward a larger external evidence base

The seven-case series is a selection, not a census (S3 §2.2; paper §4 limitation 3). Three further reports that meet the series' inclusion criteria are already known but are outside the frozen series: dong quai × warfarin (PMID 10417036), danshen × aspirin (PMID 43058486) and St John's wort × cyclosporine (PMID 11684566, post-freeze). Building a larger external series requires a pre-registered systematic review: a fixed search strategy across PubMed, Embase and the Chinese databases, dual screening and dual extraction against the same decision rule (Supplement S4 §2.1), and a reported consensus procedure. That is the next study, not a re-grading of the present seven cases.
