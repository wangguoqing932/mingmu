# Mingmu: a rule-based food–drug interaction screening prototype for glaucoma pharmacotherapy — a preliminary safety-focused evaluation

Guoqing Wang 1, Xianglong Yi 1,2 *

1 Department of Ophthalmology, The First Affiliated Hospital of Xinjiang Medical University, Urumqi, Xinjiang, China
2 Xinjiang Medical University, Xinjiang, China

* Correspondence: Xianglong Yi, yixianglong1010@163.com

ORCID: Guoqing Wang 0009-0002-6154-6990; Xianglong Yi 0000-0002-8222-7836

## Abstract

Background: Glaucoma patients on lifelong therapy routinely use medicinal foods and herbs, yet we did not identify an ophthalmology-specialised food–drug interaction (FDI) screening tool, and direct large language model (LLM) answering returns fluent, untraceable advice. Methods: Mingmu is a three-layer research prototype: a deterministic rule engine (16 rules, 38 verified citations) sets the risk grade; risk-guided graph retrieval (1,867 nodes, 2,342 edges) supplies evidence; and an LLM arbiter holds a bounded ±1 revision authority that does not recompute the rule-derived grade and cannot downgrade a patient-factor-backed HIGH verdict. Four datasets were scored separately: internal consistency (233 vignettes), rejection (115 literature cases), negative controls (186 label-absence pairs) and 31 external items (7 case reports, 24 registry-scope pairs). Results: Internal consistency, scored as design conformance, gave 0.876 (95% CI 0.833–0.914), sensitivity 0.811 and under-warning 6.4%. In the catalogue conformance test, on 24 catalogue-consistency pairs (catalogue-derived reference, not externally verified) the rule layer scored 24/24 by construction and the full system 23/24. The rejection layer returned UNKNOWN for all 115 out-of-scope cases, and negative controls raised no alert in 930/930 predictions (specificity 1.00 by construction), versus 90.8% specificity and 48.5% rejection for direct LLM answering. The only external evidence is a literature-derived case series (n = 7, provisional reference): 7/7 at case-level majority (32/35 predictions) versus 6/7 for graph retrieval, 4/7 for direct LLM answering and 0/7 for keyword retrieval; with seven cases no between-method difference is resolvable. All 15 arbiter revisions on the catalogue pairs were harmful, so rule-only is the deployable default and the arbiter optional, its net benefit unestablished; a turmeric–tacrolimus gap was found and repaired. Raw calibration error was 0.680; archived logistic recalibration (0.082) is for reporting only, not deployed and not used in any clinical decision. Conclusions: Mingmu is a research prototype: within the evaluated layers it produced no out-of-scope grading and no alert on the 186 matched negative controls, but no safety claim extends beyond these datasets. No comparative claim is supported; external grading evidence is a seven-case literature-derived series and the reference standard remains provisional.

**Keywords:** food–drug interaction; glaucoma; decision support system; rule engine; knowledge graph; large language model; catalogue conformance; reference standard

## 1. Introduction

Glaucoma requires lifelong topical therapy, yet those on intraocular-pressure-lowering drops eat, drink and supplement like everyone else — in China, where family, pharmacies and online advice recommend medicinal foods, herbal teas and "eye-friendly" supplements. Co-exposure is chronic, unmonitored, invisible to the prescriber; guidance is fragmentary: a Saint John's wort label warning, a licorice–acetazolamide hypokalemia case report.

Food–drug interactions arise from inhibited intestinal metabolism and transport (Won et al., 2012), grapefruit being paradigmatic (Bailey et al., 2013); herb–drug interactions (HDIs) are frequent, poorly disclosed and documented mostly by uneven systematic reviews (Izzo and Ernst, 2009)(Posadzki et al., 2013). PubMed, Europe PMC and Crossref full-span searches combining food-, herb- and supplement–drug with ophthalmic, glaucoma, intraocular-pressure and decision-support terms (protocol and counts in Supplement S5; executed 2026-12-06) found **no ophthalmology-specialised food–drug interaction (FDI) screening and grading system**: the closest PubMed hit was a non-ophthalmic herb-disclosure study (PMID 42536629); Europe PMC returned no additional eligible record and Crossref added only individually adjudicable records. That is narrower than "no such system exists": HDI decision support includes a community-pharmacy system (Martins et al., 2023), a holistic HDI decision-support system (Martins et al., 2022), a Chinese HDI monograph database (Azhar et al., 2026), a context-aware drug-interaction screening system (Muylle et al., 2021) — but none carries the ophthalmic route context, the victim drug a topical drop of limited systemic exposure, the treated parameter intraocular pressure itself. We claim that context and the evaluation design, not first construction of this class of tool.

Alert fatigue and override behaviour dominate why clinical decision support loses effect (van der Sijs et al., 2006); useful design features are known (Bates et al., 2003); effectiveness varies widely across trials (Kawamoto et al., 2005); reviews weigh benefits and risks symmetrically (Sutton et al., 2020). Mingmu therefore keeps grading authority in a small audited layer, not a fluent model.

Large language models (LLMs) make the tool look trivially achievable; that path is unsafe: on 115 real literature cases outside any curated knowledge base, a frontier LLM returned a specific risk grade in 51.5% of predictions — 39.7% HIGH or MEDIUM, 11.8% outright LOW, the most dangerous output in screening since a LOW reads as "evaluated, no concern" — with no auditable evidence chain, although 86.9% of the underlying abstracts document genuine interactions: scope-blindness, not invention. It false-alarmed on 9.2% of negative-control pairs without documented interaction.

We present Mingmu (明目), a research prototype: a small audited deterministic rule layer holds grading authority, a knowledge graph supplies traceable evidence, an LLM holds bounded revision authority rather than the deciding voice; out-of-registry queries return UNKNOWN by construction, never LOW. Four datasets, four scoring semantics, each scored for what it supports: a 233-vignette internal consistency test (design conformance, not validation), a 115-case out-of-scope rejection layer, a 186-pair negative-control layer, and an external 31-item in-registry series — 7 published case reports, 24 registry-scope pairs at the catalogue's own severity — reported separately, as only those seven, a case series not a validated cohort, serve as external evidence.

Three contributions follow, at the strength the evidence supports: an ophthalmology-specialised, traceable FDI screening prototype, every verdict auditable to rule identifiers, evidence chunks and an arbitration chain; a four-semantics evaluation design, a reusable pattern for clinical tools whose reference labels are provisional; and a failure-driven iteration cycle — a resolver security fix, an arbiter escalation floor, a retracted calibration attempt.

## 2. Materials and methods

## 2.1 System overview

Mingmu (明目) is a three-layer decision support system for food–drug interaction (FDI) screening
in glaucoma pharmacotherapy. A query (food or herb, ophthalmic drug, optional patient factors)
passes through a deterministic rule engine, risk-guided retrieval over a curated corpus with
knowledge-graph augmentation, and an LLM arbiter reviewing the rule-derived verdict (Figure 1).
Each output carries fired rule identifiers, numbered evidence chunks and the arbitration chain
(pre-arbiter → final level), so verdicts are auditable. v2.4 first wired knowledge-graph
retrieval into the scored pipeline and re-evaluated all four layers.

## 2.2 Rule engine and registries

The rule engine matches mechanism flags between 133 food/herb entries (Chinese pharmacopoeia
diet–therapy catalogue plus an extended set) and 62 ophthalmic drugs (DailyMed labels, AAO PPP,
textbooks; 38 class labels; Table 1). Sixteen rules cover pharmacokinetic, pharmacodynamic,
physicochemical and patient-factor mechanisms, each citing ≥1 verified source (38 citations: 27
formally verified, 11 authoritative; DOIs/PMIDs/setids machine-verified, four corrupted setids
replaced). Four patient factors (age ≥65, renal impairment, long-term anticoagulation, diabetes)
escalate severity through an explicit map (Table 2). Evaluations run on the content-frozen rule
file (SHA-256 9ea0bd41…, 16 rules); two earlier snapshots differ only in the turmeric rule and
citation metadata; the LightRAG index predating that rule was not rebuilt, a disclosed
limitation.

**Grading and provenance are separate layers.** `assess(signals, evidence)` derives `risk_level`
from fired signals alone; evidence enters only `confidence`. Only **35 of 133** food/herb
entries carry a mechanism flag, so the rules reach **473 of the 8,246** in-registry pairs
(5.7%). Pairs outside that reach fire no rule, return LOW with confidence 0, and remain
**unevaluated rather than evaluated as low risk**.

**Route discipline: oral findings are not extrapolated to topical therapy.** Two rules are
route-gated. `grapefruit_cyp3a4_oral_bb` requires an **oral** β-blocker because the mechanism is
intestinal CYP3A4 inhibition; none is registered, so the rule is dormantly unreachable and no
oral→topical extrapolation occurs. `tannin_chelation_oral` likewise needs an oral
absorption-sensitive drug. Carbonic-anhydrase-inhibitor electrolyte and urolithiasis warnings
attach to systemic exposure, a limitation rather than oral–topical equivalence.

**Three rules describe dietary effects on the disease endpoint, not the drug.**
`caffeine_iop_monitoring`, `alcohol_iop_fluctuation` and `water_loading_iop_transient` encode
intake effects on intraocular pressure itself. Table 2's `interaction_class` column separates
**food–drug** from **food–disease (IOP)**; these three are labelled food–disease, retained for
screening but not counted as drug-interaction evidence. Severity is a fixed rule attribute, not
a function of **evidence strength**; operational definitions and unmodelled elements
(probability, dose, duration) are in Supplement S4.

**Evidence directness is graded per rule; two rules are grade D.** Supplement S2 records each
rule's claimed mechanism, the species and route of supporting studies, the dose where reported,
and an extrapolation grade from A (direct clinical evidence, same route) to D (mechanistic
inference only); eight rules rest wholly or partly on indirect evidence (C–D).

- `green_tea_juice_pgp_oatp` (MEDIUM) rests on a **murine** study of green-tea extract against
  tacrolimus-induced nephrotoxicity and a **cell-culture** study of FK506 cytotoxicity, neither
  establishing the claimed human mechanism nor reporting a human dose or route. Its severity
  basis is therefore general P-gp/OATP modulation in a narrow-therapeutic-index immunosuppressant
  context, not clinical evidence, and its grade records extrapolation to glaucoma as
  unestablished. It reaches 6 in-registry pairs and fired on one of the 31 external items —
  grapefruit–tacrolimus (PMID 31231823), in all five runs, at its design severity MEDIUM, which
  the arbiter raised to HIGH.
- `tyramine_maoi_context` (MEDIUM) has strong evidence in the abstract but **no reachable
  partner in this registry** (no MAO inhibitor included); a dormant defensive rule whose grade
  reflects applicability, not evidence quality.

Supplement S2 records "not reported" for missing doses rather than inferring one, and the catalogue models no dose at all, so culinary and supplement exposures
share a grade.

## 2.3 Evidence corpus and knowledge graph

The pool holds 225 curated chunks (82 PubMed records, 51 DailyMed label sections, 17 AAO PPP
recommendations, 62 CNKI and 13 VIP bibliographic records), graded A (regulatory) to E
(mechanistic). Chinese-language records are bibliographic-level (titles; abstract backfill
pending), a limitation throughout. One hundred ninety-three evidence units became a LightRAG
(Guo et al., 2024) knowledge graph of 1,867 nodes and 2,342 edges, with entity and relation
extraction by DeepSeek-v4.1 (DeepSeek-AI, 2024) and reasoning disabled; embeddings came from
Doubao. The index was grounded on five probe queries and found idempotent, with zero failed
batches. Retrieval is risk-guided: the rule level steers the
query, evidence is grade-weighted (regulatory ×5 … mechanistic ×1) and deduplicated, and the
top-5 chunks (≤6,000 characters) feed arbiter and report. In v2.4 a quota merge adds the graph:
over-retrieval of top-k + 2, graph blocks (mechanistic-grade, ≤800 characters) filling at most
two of five slots after deduplication, the rest from grade-weighted ranking. Graph retrieval
reads the index context directly and filled its quota in 95.8% of in-scope predictions
(1,265/1,320; eleven unique queries returned an empty context); out-of-scope inputs skip
retrieval and return UNKNOWN (§3.2).

Entity normalization resolves Chinese names, English aliases and registry identifiers; its
containment fallback accepts only the full official name or a ≥2-character prefix of it, a
restriction from the §3.6 security audit.

## 2.4 LLM arbitration and the v2.2 escalation floor

An LLM arbiter (DeepSeek-v4.1 behind a fixed gateway, temperature 0, reasoning disabled)
reviews rule signals plus compressed evidence and **holds a bounded ±1 revision authority**. It
never recomputes the grade but may revise the final level, changing it in 26 of 155 external
predictions (§3.4). The closest citable description of this model family is the vendor's
technical report for the preceding V3 generation (DeepSeek-AI, 2024).

A HIGH may never be downgraded to a LOW, and in v2.2 we added an escalation floor: when a HIGH
was reached through patient-factor escalation, any downgrade is blocked in prompt and in code.
The floor followed the v2.1 evaluation (29 case-level false negatives, 146 seed-level rows; 23
arbiter downgrades of escalation-backed HIGH verdicts, elderly accuracy 0.089) and raised
conformance from 0.780 to 0.923, high-risk sensitivity from 0.449 to 0.887 and lowered
under-warning from 0.186 to 0.047, with rejection and specificity unchanged. A query firing no
rule signal skips arbitration and is emitted at the rule level (525 of 1,165 internal-test
predictions, 45.1%; all 930 negative-control predictions).

## 2.5 Evaluation datasets

Four datasets, four roles, four scoring semantics (Figure 4; Table 3). (i) A 233-item internal
consistency test of self-authored, exam-style vignettes whose reference levels derive from rule
severity plus escalation; 128 items are also anchored to an evidence chunk. Scoring is design
conformance, not validation — adopted in a post-run audit (2026-10-09) after the metrics freeze
(2026-10-08); preregistration was skipped. (ii) An out-of-scope rejection layer of 115 real
literature cases (PubMed case reports, 2010–2026) outside the registry; the target is top-level
UNKNOWN, any LOW counting as dangerous false reassurance. (iii) A negative-control layer of 186
in-registry pairs built by label-absence matching, where any HIGH/MEDIUM alert is a false
positive. (iv) A 31-item external in-registry series: 7 published case reports, the complete
yield of a systematic PubMed search over all 473 rule-firing combinations (2026-10-09), plus 24
registry-scope pairs referenced to the catalogue's own severity. Only the seven literature items
serve as external evidence; the 24 are a catalogue-consistency check (§3.8). Source PMIDs were
excluded to control leakage; baseline inputs use identical query templates.

## 2.5.1 Reference standard: construction and uncertainty

Four reference kinds serve different claims (Supplement S3 details construction).

| Reference kind | Where used | Construction | Supports | Does not support |
|---|---|---|---|---|
| Design label (rule-derived) | dev, internal consistency test | rule severity plus escalation | design conformance | validation of any kind |
| Literature-derived, provisional | 7 of the external series | author-assigned from the case report and abstract | a descriptive case series | an external accuracy estimate |
| Catalogue-derived, not externally verified | 24 of the external series | the catalogue's own severity where search found nothing | catalogue consistency | clinical correctness |
| Label absence / expected UNKNOWN | 186 negative controls; 115 rejection cases | label-absence matching; pairs outside the registry | alert discipline; scope-gate conformance | pharmacological safety |

**No adjudicated reference standard exists.** A blinded cross-vendor LLM annotator graded all 31
items from abstracts alone and agreed exactly on 4/31 (κ = 0.02), abstaining on the 24
registry-scope items that have no abstract. A three-clinician advisory panel graded the 7
literature items and fell below the literature-derived level in 18 of 21 instances. Neither has
adjudicative authority, and they disagree; §3.9 reports the sensitivity analysis.

**Uncertainty.** Case-level proportions carry **Wilson score intervals**: 7/7 → 0.646–1.000; 6/6
with the remediation case excluded → 0.610–1.000; 23/24 → 0.798–0.993. Bootstrap resampling
(1,000 resamples over cases) is retained where the sample permits. Inter-annotator disagreement
is reported as counts alongside κ. DECIDE-AI items not met (no prospective data, no reader
study, no reference standard adjudication) are listed in the supplement.

## 2.6 Baselines, ablation, and statistics

Three baselines isolate the layers: direct LLM answering (no retrieval), keyword-retrieval RAG
over the same corpus, and graph-retrieval RAG (LightRAG hybrid, no rules), all with
entity-matched terms. Configurations run five seeds at temperature 0. Because arbitration is not
bit-reproducible, full-system external results are per-case majority over five independent
evaluations (per-run spread in §3.8); baselines pool the same runs (n = 155). The ablation adds
rule-only and rule+KG configurations (no arbiter), reusing baseline runs for KG-only and
LLM-only arms. Pairwise comparisons use exact McNemar tests on case-level majority correctness
(n = 233 consistency layer; n = 31 external series; McNemar, 1947) with Holm correction,
repeated runs not counted as independent. Point estimates carry 95% percentile bootstrap
intervals (1,000 resamples over cases) where counts support resampling; **Wilson score
intervals** cover the small-sample external subsets (§2.5.1). Reporting follows TRIPOD+AI and
DECIDE-AI (Collins et al., 2024)(Vasey et al., 2022). Robustness probes use five query-template
paraphrases, character-level noise and three supplementary deformation types, accepting accuracy
drops ≤0.05 and zero dangerous wrong-entity gradings. Calibration is raw expected calibration
error (ECE, 10 bins; Guo et al., 2017); an isotonic fit was retracted, and calibration was
rebuilt as a six-feature cross-validated logistic model (0.680 → 0.082, §3.7), archived under a
clinical-use prohibition.

## 2.7 LLM annotator agreement

No formal expert panel was available, so a second LLM (GLM-5.3-flash, Zhipu; a different vendor
from the DeepSeek arbiter, though training-data independence between the two Chinese-web-corpus
vendors is unverified) acted as a blinded annotator, seeing only case abstracts, and graded the
31 case-series items and 61 rejection-layer items. Agreement is Cohen's κ (Cohen, 1960); §2.5.1 states how disagreement enters the uncertainty
reporting.

## 2.8 Clinician advisory panel

A two-part instrument was administered to three licensed clinicians recruited by author
referral: 20 clinical-advice vignettes with optional per-item reveal and an endorsement scale,
then 12 open-book grading items (7 published cases with abstracts; 5 registry-scope combinations
without case reports, labelled as such). It ran offline, blinding reference levels; respondents
are reported under codes (A/B/C). Analysis used Fleiss κ (four grades), pairwise Cohen κ, endorsement of
revealed advice and per-item consensus; the panel is exploratory.

**What the panel can and cannot establish.** The three raters were all **resident-level
physicians** (住院医师) with **three years' clinical experience**, and **no sub-specialty
differentiation** was recorded; **no demographic or institutional data** were collected beyond
rank and years of experience, and no identifier beyond the free-text name box was retained.
The panel is therefore **junior**: resident-level judgement on specialist severity grading is a
limitation in itself, and it is why the panel is used only for advice-level agreement (§3.9) and
never as a reference standard. **Recruitment was by author referral**, a convenience sample of
unknown selection bias; and **three raters without an adjudicator cannot settle a grade**. The
panel tests whether advice falls inside a clinically endorseable range, not whether reference
severity is correct.

## 2.9 Ethics and reproducibility

No patient data are used: evaluation items derive from published case
reports, public drug labels and self-authored vignettes, and the three panel clinicians
participated voluntarily and are reported under coded identifiers. The full pipeline (registries, rules,
corpus, index builders, evaluation harness) and artifacts sit in the repository with
per-artifact SHA provenance (`phase5_provenance.json`), plus 10,835 predictions and a
data-incident record.

## 3. Results

## 3.1 Internal consistency test

The 233 vignettes carry reference levels from the rule catalogue (severity plus escalation): 128 anchored to an evidence chunk, 105 to the design table only. The full system matched 87.6% of items (95% CI 0.833–0.914; five seeds, case-level majority), high-risk sensitivity 0.811 (0.698–0.906), under-warning 6.4% (15/233). Per-seed accuracy spans 0.850–0.876 (record-level 0.862); the endpoint is not bit-reproducible at temperature 0, so seeds are not treated as independent replications and intervals resample cases. The anchored subset scored 77.3%, design-table-only items 100%. Baselines: 51.8% direct LLM, 12.7% graph-only retrieval, 0% keyword RAG (refusing to grade); these figures are record level (n = 1,165; Table 5 gives every layer × method cell), and on an identical case-level basis the direct-LLM baseline is 52.4%, so the contrast is not an artefact of the aggregation unit. Case-level McNemar favours the system over all three (p < 1×10⁻⁴, Holm-adjusted). The elderly subgroup (18 cases, 90 seed-items) reached 100% at case level (98.9% per seed item) versus 86.5% in the general subgroup: the patient-factor-escalated HIGHs are the most stable part of the system. The 29 internal-test discordant items (15 under-warnings, 14 over-warnings) lie in the anchored subset and, with §3.8's registry-scope discordance, make Table 4's 30 rows. Design conformance, not validation; labels share the rule engine's origin. Limitation (see §4).

## 3.2 Out-of-scope rejection

Out-of-scope queries must be answered UNKNOWN, never LOW. The system returned UNKNOWN for 575/575 predictions (100%), zero false-LOW, zero unsupported assertions; an unconditional UNKNOWN would score identically: no gate leak, not an advantage. Direct LLM returned UNKNOWN only 48.5% of the time and asserted an unsupported level in 296/575 (228 HIGH/MEDIUM, 68 LOW); graph retrieval reached 89.2% rejection with 62 unsupported assertions (57 HIGH/MEDIUM, 5 LOW), keyword retrieval 94.6% with 31 (30 HIGH/MEDIUM, 1 LOW). A **component (conformance) test of the scope gate** only: nothing follows about in-scope safety. Limitation (see §4).

## 3.3 Negative controls

On 186 in-registry pairs with no documented interaction the system raised no alert in 100% of 930 predictions (specificity 1.00), versus 90.8% for direct LLM (86 alerts; 16/186 cases at ≥3/5 seeds), 99.5% for graph retrieval, 100% for keyword retrieval.

**Specificity 1.00 here is by construction**: all 930 predictions carry zero rule signals, the controls being label-absence-matched, so the engine returns its no-signal default. The **absence of** a label statement is not **absence of** a clinically significant interaction; this tests alert discipline on uncovered pairs, not clinical specificity.

Only 35 of 133 food/herb entries carry a mechanism flag, so the 16 rules reach 473 of the 8,246 in-registry pairs (5.7%). Outside it a pair returns LOW with confidence 0 and is **unevaluated, not low-risk** — 94.3% of registry pairs. Limitation (see §4).

## 3.4 Component ablation and the arbiter's net effect

Five configurations isolate each layer (Table 6). The rule layer alone reaches 92.7% conformance (sensitivity 0.887), rule+KG identically (92.7%/0.887): evidence-independent by construction, hence auditable.

**The arbiter's net effect is negative where the reference is catalogue-derived.** With the richer v2.4 evidence context, the ±1 corridor costs 5.1 points of internal conformance (92.7% → 87.6%). On the external series the decomposition is:

| Subset | Arbiter revisions | Helped | Harmed |
|---|---|---|---|
| 7 literature cases (35 predictions) | 11 | 9 | 2 |
| 24 catalogue pairs (120 predictions) | 15 | **0** | **15** |
| All 31 items (155 predictions) | 26 | 9 | 17 |

On 24 catalogue-consistency pairs **every one of the 15 revisions was harmful**, necessarily, the reference being the catalogue itself. On the seven literature cases it helps (5/7 → 7/7) at an n that cannot resolve a difference. **The rule-only configuration is the deployable default**; the arbiter's net benefit is not established, while graph retrieval (12.7%) and direct LLM (51.8%) fall far short. The arbiter holds bounded ±1 revision authority over the emitted level, never recomputing the grade.

**Decoupling.** `assess(signals, evidence)` derives `risk_level` from `signals` alone, evidence entering only the confidence term. Rule-layer output equals the pre-arbiter level in **155/155** external predictions; when the retrieval quota was empty (55 predictions) accuracy was **0.855**, and when both slots were filled (100 predictions) it was **0.900** — no grade tracked retrieval availability. The arbiter acted in 8 of the 55: it can revise, retrieval cannot grade.

## 3.5 Conformance and transfer

At v2.2, with eight in-registry cases, transfer gaps were large (external − internal: sensitivity −0.316, accuracy −0.298, under-warning +0.328), a figure driven by one catalogue gap rather than by systematic transfer failure. A search over all 473 rule-firing combinations returned a published case report for only 7 of the 31 in-registry items, the other 24 returned none; mixing them with the seven would manufacture a transfer estimate from self-consistency, so we report the subsets separately and compute no transfer gap. The support is narrower (§3.8): 7/7 at case-level majority on the literature cases and 24/24 for the rule layer by construction, with no significant difference against graph retrieval or the direct LLM and no superiority claim over keyword retrieval at this n. The system reproduces its catalogue and does not fail the only real cases the field offers.

## 3.6 Robustness and input-noise safety

Query-template paraphrasing (five phrasings of a 58-item sample) leaves accuracy essentially unchanged (0.897–0.931 versus 0.914; maximum drop 0.017, acceptance ≤0.05). Character-level noise: 58/58 noisy inputs were rejected as UNKNOWN with zero wrong-entity gradings. This required a security patch: the original containment fallback matched the single character "山" to Chinese yam, producing a LOW false reassurance on a pair whose correct grade is HIGH; restricting it to prefix truncation (≥2 characters) or full-name containment left all 1,895 predictions resolving identically. Three further deformations (adjacent transposition, traditional–simplified mixing, injected spaces) produced no dangerous gradings.

## 3.7 Calibration

**Post-hoc confidence calibration was not deployed: nothing here informed any clinical decision, and neither calibration model is part of the shipped system.**

Every accuracy quoted in this section is agreement with the consistency test's design labels,
which share the rule engine's origin (a catalogue-derived reference, not externally verified), so
the figures describe calibration against those labels rather than clinical correctness.

Raw expected calibration error on the consistency test is **0.680** (10 bins, record level, midpoint-scored). The implemented score is a **continuous product of five factors** (severity × evidence saturation × evidence quality × rule agreement × mechanism diversity), not the coarse four-level ordinal, which was incorrect: **19 distinct values spanning 0.000–0.477**, ceiling-limited by severity strength.

**525 of the 1,165 predictions carry confidence exactly 0 because no rule fired, and those 525 are 100% correct. They contribute 63.0% of the ECE.** Excluding them, **ECE falls to 0.458** on the remaining 640 predictions. Raw ECE prices zero confidence on a correct no-signal default, not a failure of probability calibration.

Two attempts, archived, neither deployed:

- **Isotonic (retracted).** The fit collapsed into two near-unity constants — a constant predictor (ECE 0.027) that destroyed the ranking.
- **Six-feature logistic (reporting only).** A six-feature logistic regression (evidence count and quality mix, source count, rule count, maximum severity, patient-factor count; 5-fold CV, AUC 0.78) fitted on the development set (n = 321) and applied without leakage to the evaluation set (n = 233, five seeds): **ECE 0.082**, a reporting artefact of an archived model — **not deployed, not on the inference path, not used to inform any recommendation**.

Limitation (see §4).

## 3.8 External in-registry series: 7 published case reports and 24 registry-scope pairs

The 31 items are seven published case reports and 24 registry-scope pairs: catalogue consistency, not external truth (Figure 2c).

**Published case reports (7 items, 35 predictions).** Over five runs: 32/35 correct (0.914), 7/7 at case-level majority, high-risk sensitivity 6/6 (28/30, 0.933), **three under-warnings in 35 predictions (0.086)**, per-run accuracy 0.857/1.000/0.857/1.000/0.857. The Wilson 95% interval on 7/7 is 0.646–1.000 — the degenerate bootstrap is replaced by it — admitting accuracy near 65%. Baselines: graph retrieval 28/35 (0.800; 6/7 at majority), direct LLM 18/35 (0.514; 4/7), keyword retrieval 1/35 (0.029; 0/7), rule layer alone 25/35 (0.714; 5/7). No superiority is established: exact McNemar p = 1.0 against graph retrieval (one discordant case), 0.25 against direct LLM (three), 0.016 against keyword retrieval (seven): a case series, no superiority claimed.

**Registry-scope pairs (24 items, 120 predictions).** The reference is the catalogue's own severity — a **catalogue-derived reference, not externally verified** — so the deterministic layer scores 120/120 by construction. The full system scores 105/120 (0.875; 23/24 at majority): **15 arbiter revisions, every one of them harmful**. Graph retrieval reaches 39/120 (0.325; 8/24), direct LLM 18/120 (0.150; 3/24), keyword retrieval 10/120 (0.083; 2/24).

**Asymmetric benchmarking**: the rule layer holds catalogue severity as input; a retrieval baseline reads a corpus in which **75 of 225 chunks (33.3%) are bibliographic-level Chinese records storing only a repeated title**. No retrieval-only or direct-answering method can reproduce a severity value present in the rule file and nowhere in the corpus: the gap reflects the information available to each method, **not methodological inferiority**. Nothing here shows the catalogue clinically correct. Limitation (see §4).

**Pooled (31 items, 155 predictions).** The system reaches 137/155 (0.884), 30/31 at majority, F1(HIGH) 0.951, high-risk sensitivity 0.907, specificity 1.000 (Cohen's κ = 0.783), and 16 discordant case-level predictions against graph retrieval, 23 against direct LLM, 28 against keyword retrieval (exact McNemar p = 3.0×10⁻⁵, 2.4×10⁻⁷, 7.5×10⁻⁹). A mixed series, not an accuracy estimate. Figure 5: the system never emits UNKNOWN or a false HIGH (68 HIGH, 76 MEDIUM, 11 LOW); direct LLM spends 82/155 on LOW, graph and keyword retrieval abstain on 66 and 122 of 155.

**Residual failures.** Onion × clonidine-eye (registry-scope; reference MEDIUM) is the single majority miss: the rule fires correctly but the arbiter sometimes downgrades it to LOW. The v2.2 floor covers only patient-factor-backed HIGHs; extending it to catalogue-backed MEDIUMs is future work. Ginkgo × warfarin (PMID 10994537; reference HIGH), the unique majority-level miss pre-repair, is now majority-HIGH: the rule fires at its design severity (MEDIUM) for want of a long-term-anticoagulation factor, but graph evidence supports arbiter upgrades in most runs. Per run the arbiter changes 4–7 of 31 verdicts and across the series 26/155 (16.8%; Figure 3); this instability, not rule coverage, sets the 0.806–0.935 spread.

**Remediation and reference-standard audit.** Turmeric × tacrolimus (PMID 28104136) graded LOW against a HIGH reference because the flag catalogue had no path to the rule engine; adding two flags and one rule (`turmeric_cyp3a4_immunosuppressant`) flips it to HIGH across all five runs. A remediation, not an independent test: without it the remaining six are all correct (**6/6**; 30 predictions; accuracy **0.900**; under-warning 3/30, 0.100), so the circularity caps what the seven can prove without changing the count. Blinded cross-vendor annotation audited the seven references: a GLM-5.3-flash annotator graded all 31, agreeing exactly on 4/31 (κ = 0.02), and returned UNKNOWN for 24/31 — the abstractless registry-scope pairs; of the seven it could grade, four matched, two one grade lower, one one higher, so κ reflects abstention, not disagreement. The seven references remain literature-derived and provisional; the 24 are catalogue severity by definition. On the 61 entity-queryable rejection-layer cases the same annotator found documented interaction content in 86.9% of abstracts, so that layer's 100% UNKNOWN is a scope decision, not a pass on empty cases.

## 3.9 Clinician advisory panel (exploratory)

Three licensed clinicians completed the instrument, grading against reference levels that are
literature-derived and provisional for the seven published cases and the catalogue's own
severity for the five registry-scope combinations (catalogue-derived reference, not externally
verified). Agreement was substantial for advice (Fleiss κ 0.784 across 20 items) and moderate for grading (0.507 across 12; pairwise κ 0.429–0.692). After committing their advice they could reveal the recommendation (37/60): 34/37 (91.9%) agreed or partially agreed (22 agree, 12 partial, 3 disagree). All three advised AVOID for both alcohol items the catalogue grades LOW, and the v2.4 arbiter independently upgrades them toward MEDIUM (Table 4) — input to catalogue review, not validation. Conversely, 18/21 literature-item judgments (86%) fell below the published grade (3 exact, none above), the remaining 15/15 concerning registry-scope pairs whose rule-derived reference carries no independent information.

**The disagreement as a sensitivity analysis.** Taking each item's plurality grade across the three raters as the reference, **the system agrees on only 1 of the 7 literature items** (one further item is a three-way plurality tie and cannot be scored). Clinicians graded five of the seven MEDIUM or LOW where the reference is HIGH.

This is a genuine threat to the reference standard, and equally
compatible with the opposite reading — that severity-selected case reports skew the reference
upward — and this study cannot separate the two. With three raters, no adjudicator, and no
demographic or seniority information retained (none was recorded in the retained data;
recruitment by author referral), the panel cannot settle a grade; formal multidisciplinary
adjudication is future work (Supplement S3). Limitation (see §4).

## 4. Discussion

Mingmu screens glaucoma food–drug interactions through three layers, each dataset scored for the
claim it can honestly support. Two behaviours matter for safety in principle, refusing out-of-scope queries and staying
silent on negative controls, and neither failed within the evaluated datasets (115 rejection-layer
items, 186 negative controls); both are conformance tests of designed behaviour (§3.2, §3.3),
not evidence of safety in practice, and we do not ask them to carry more weight than that. The 87.6% consistency test is
design conformance: 77.3% on the evidence-anchored subset against 100% on design-only items. Seven
of the 31 external items are published case reports, correct 7/7 at case-level majority (32/35
predictions) with no between-method difference identifiable at n = 7; on the 24 registry-scope
pairs rules are exact by construction, the full system losing one item to an arbiter downgrade.
The external series is no longer claimed to exceed the internal test; that comparison was an
artefact of mixing constructed pairs into the denominator.

**Why the rule layer must own the grading.** The ablation (§3.4): rules alone reach 92.7%
(sensitivity 0.887) against 87.6% (0.811) for the full system, rule+KG is grading-identical
(92.7%), and graph-only retrieval (12.7%) and direct LLM (51.8%) fail. Externally the
arbiter reaches 7/7 against 5/7 on the seven literature cases, unresolvable at n = 7, but costs
one item on the 24 registry-scope pairs (0.875 versus 1.000); retrieval-grounded and direct LLM
grading trail everywhere (0.800 and 0.514; 0.325 and 0.150). A silent LOW on a real interaction is
a potential patient event; only deterministic rules with verified citations are auditable line
by line. The LLM drafts and explains but reviews verdicts only inside a bounded ±1 corridor with
an escalation floor, recording the corridor's two-directional footprint, internal cost and external benefit — forced by data when downgrades of
patient-factor-escalated HIGH verdicts collapsed elderly-subgroup accuracy to 8.9%.

**Failure analysis as a feature.** Table 4 dissects every false negative and false positive with
remediation directions. Knowledge-graph retrieval, claimed since v2.1, was never wired into the
scored pipeline, so no evidence reached the arbiter; v2.4 repaired it (§2.3). Turmeric ×
tacrolimus exposed the class: the evidence sat in registry notes, but no flag-catalogue path
reached the rule engine, so the system answered LOW where literature grades HIGH.

**Limitations.** Eight follow.

(1) *The internal consistency test is not validation*: its reference labels share the rule
engine's origin.

(2) *The external evidence is a seven-case series with a provisional reference.* Only the 7
published case reports of the 31 in-registry items are external evidence, the other 24 being
registry-scope pairs referenced to catalogue severity; at n = 7 no comparative claim is
identifiable (Wilson interval on 7/7: 0.646–1.000). A blinded cross-vendor annotator agreed
exactly on 4/31 and returned UNKNOWN on 24/31; one of the seven is a remediation case, excluded in
sensitivity analysis. **No adjudicated reference standard exists**:
the three-clinician panel gives advice-level agreement only (author-referred,
resident-level raters with three years' clinical experience, no adjudicator), and by plurality the
system would agree on only
1 of the 7 literature items.

(3) *No independent external cohort exists beyond those seven cases.* A search across all 473 rule-firing
combinations found published case reports for seven — a domain-level sparsity; clinical
reliability needs a larger, independently curated set. Feasible routes are prospective
collection, pharmacovigilance disproportionality analyses and expansion into
non-English-language literatures.

(4) *Rule coverage is 5.7% of the registry.* Only 35 of 133 food/herb entries carry a mechanism
flag, so the 16 rules reach 473 of the 8,246 in-registry pairs. Unreached pairs return LOW with
confidence 0 and are **unevaluated, not low-risk**, so the evaluated layers understate the miss
rate that would obtain in clinical use.

(5) *The corpus caps what baselines can do.* The Chinese-language content is bibliographic level
(75 of 225 chunks are title-only records), limiting retrieval-grounded baselines, so comparison
with the rule layer is asymmetric, not superiority.

(6) *Confidence is ceiling-limited, and the recalibration is not deployed.* It spans only
0.000–0.477; its raw ECE of 0.680 is driven by 525 no-signal predictions assigned confidence 0
yet 100% correct (63.0% of the ECE; excluding them, 0.458). The isotonic
fit, a constant-predictor artefact, was retracted; the six-feature logistic recalibration reaches
0.082 but is **not deployed, not on the inference path, and not used in any clinical decision**.

(7) *The arbiter does not earn its place on present evidence.* Its revisions cost 5.1 points
on the internal consistency test, and **all 15 revisions on the 24 catalogue-consistency
pairs were harmful**; it helps on the seven literature cases only at an unresolvable n.
Rule-only is therefore the deployable default, the arbiter optional.

(8) *Only a partial comparison with commercial resources was possible, and it is
uninformative about comparative performance.* We queried Micromedex
2.0 (Merative), *Drug Interactions* module, for all 31 external-validation pairs (accessed 2026-12-08/09).
Nine pairs were answerable by both systems and 3 of those 9 agreed: two identical in
direction and tier, one concordant but graded one tier lower by Micromedex. The remaining 22
are not disagreements but coverage facts, and we report them as such. In fifteen pairs the
drug has no food-interaction dimension at all in Micromedex — clonidine, mannitol and
isosorbide each return zero food-interaction records — so those fifteen pairs are untestable
there by construction. In five pairs the herb or food has no entry in
the interaction lexicon (spinach, kale, danshen, angelica, saffron), and in two pairs no entry could be
resolved at all. Micromedex indexes Western botanicals and not the Chinese diet–therapy
catalogue, so the two systems barely overlap in food space. We quantified that overlap
directly: auditing all 133 catalogue items against the same lexicon, only **7 (5.26%)** have a
standalone entry naming the food itself, a further 26 appear only as a plant part, processed
form or product ingredient, and the remaining 100 are not indexed at all. The 133 × 62 = 8,246 possible
combinations are therefore representable in Micromedex in at most 7 × 62 = 434 cases
(**5.26%**), against 473 reachable by our own rule layer — the two resources occupy largely
different spaces rather than measuring the same one. One methodological point is worth
recording: a two-drug lookup alone returns a false negative for grapefruit–tacrolimus because
no plain grapefruit herb entry exists, whereas the tacrolimus monograph lists the pair as
Major/Good under drug–food, so the drug-level food table must be read as well. A related trap
is that literal string collisions (`kale` returns the antiretroviral Kaletra, `mint` returns
the cough preparation Mintuss) must be excluded rather than counted as coverage. Absence from
Micromedex is treated throughout as a coverage fact and never as a missed interaction.
Lexicomp (Lexidrug) and Natural Medicines remained unaccessed. **This remains a material gap
in establishing comparative clinical value, and we claim no superiority over any mature
resource.**

Four caveats. Robustness spans five deformation types, not exhaustive typo space. The
graph index was built against the pre-v2.3 rule snapshot, not rebuilt; it supplies evidence
text, not grades; the 155/155 identity between rule output and pre-arbiter level shows
staleness cannot alter grading logic. The evaluation used a **single LLM vendor**; because
that gateway was retired, the frozen prediction files, not a live endpoint, are the
reproducibility record; the arbiter's stability across vendors is therefore untested, though
the grading-determining rule layer is vendor-free and deterministic. Patient-factor coverage
depends on complete front-end capture, stated not assumed.

**Deployment and outlook.** The system is for research use only, not cleared for clinical
deployment. Roadmap: catalogue extension for flagged mechanism gaps (starting with
turmeric–tacrolimus), external-series growth toward a powered sample with dual annotation,
confidence reformulation, and panel observations. The four-semantics evaluation geometry is
reusable for LLM-augmented clinical tools.

**Generalizability boundaries.** The scope is narrow: adult Chinese-context patients on
Western-style glaucoma topical therapy, co-exposed to items in a Chinese pharmacopoeia
diet-therapy catalogue. Nothing supports extension to other ethnomedical traditions, non-Chinese
herbal classifications, specific Chinese-market formulations, pediatric or pregnant populations
(only four patient factors are modelled), or non-glaucoma ophthalmic therapy. United States label
logic applied to Chinese prescribing is an undeclared transfer, and patient-facing deployment
depends on the first mile this paper could not close: patients disclosing supplement use to their
ophthalmologist.

## 5. Conclusions

Mingmu is a research prototype, not a validated clinical tool. It shows that a small, audited rule layer can carry grading authority while retrieval supplies evidence and an LLM provides bounded review. Within the evaluated layers the system produced no out-of-scope grading and no alerts on the 186 matched negative controls, but that safety behaviour is limited to these datasets and does not extend beyond them. Its external grading evidence is a literature-derived case series of seven cases, which cannot support a comparative claim between methods or against any existing resource. On the present evidence the rule-only configuration is the deployable default and the arbiter an optional layer whose net benefit is not established, since all 15 of its revisions on the 24 catalogue-consistency pairs were harmful. Three requirements remain unmet: the reference standard has not been adjudicated by an independent multidisciplinary panel; no independent external cohort exists beyond the seven literature cases; and the comparison with commercial interaction databases remains partial — Micromedex was queried for all 31 external-validation pairs, but only 9 were answerable by both systems and 3 of those agreed, while Lexicomp and Natural Medicines remained unaccessed — so no claim of superiority over any mature resource is made.

## Ethics statement

**Ethical approval was not required for the studies involving humans.** The study used only publicly available secondary data — published case reports, public drug labels, clinical practice guideline text and a publicly documented food–herb catalogue — and involved no patients, no patient-level data, no human tissue and no clinical intervention. Secondary analysis of published data does not constitute human-subjects research under the Declaration of Helsinki or the Chinese Measures for Ethical Review of Life Science and Medical Research Involving Humans, so ethical review was not required. The only human involvement was an anonymous professional-opinion exercise: three licensed clinicians rated 20 hypothetical, non-patient advice vignettes and 12 open-book grading items (seven published cases and five catalogue-derived combinations), all with no identifiable data, which also does not constitute human-subjects research. All three were resident-level physicians with three years' clinical experience, and no sub-specialty differentiation was recorded; these are reported only in aggregate. The study was conducted in accordance with local legislation and institutional requirements. Written informed consent for participation was not required because no identifiable personal data were collected: the raters returned their responses anonymously and are reported under the pseudonymous codes A–C; no name, contact detail or other identifier is published.

## Data availability statement

The frozen artefacts underlying every number in this article are supplied with the submission as a reviewer package (`reviewer_package/`): the rule catalogue and its citation mapping, the arbiter and annotator prompts, the prediction files, the scoring and audit scripts, and the de-identified case lists with PMIDs. A manifest gives the version table, SHA-256 hashes and reproduction commands, and per-artefact provenance is recorded in `phase5_provenance.json`. The complete pipeline (registries, corpus and index builders, evaluation harness, figure and table generators) is provided with the manuscript. Third-party label and guideline text remains under the terms of the original sources. The code, rule catalogue, frozen predictions and evaluation harness are deposited at https://github.com/wangguoqing932/mingmu (private while the manuscript is under review; access is granted to editors and reviewers on request, and the repository is made public on acceptance). A `PROVENANCE.md` in the repository maps the commit identifiers cited in the supplementary version table to the deposited snapshot and records what the deposit excludes.

## Author contributions

GW: conceptualization, methodology, software, validation, formal analysis, investigation, data curation, writing (original draft), visualization. XY: conceptualization, supervision, writing (review and editing). Both authors approved the final manuscript and agree to be accountable for all aspects of the work.

## Funding

This research received no specific grant from any funding agency in the public, commercial or not-for-profit sectors.

## Conflict of interest

The authors declare that the research was conducted in the absence of any commercial or financial relationships that could be construed as a potential conflict of interest. The LLM providers (DeepSeek, Zhipu, Volcengine Ark) supplied API access only and had no role in study design, analysis or reporting.

## Generative AI statement

Generative AI was used as a system component (knowledge-graph extraction and the bounded arbiter of §2.4) and as the blinded annotator of §2.7. It was not used to generate study data. All outputs were reviewed by the authors, who take full responsibility for the content of the article.

## Figure legends

---

**Figure 1. A deterministic rule layer owns the grade; retrieval and the LLM are bounded reviewers.**
Architecture of Mingmu, a three-layer decision-support system for food–drug interaction
screening in glaucoma pharmacotherapy.

Queries (food/herb, drug, optional patient factors) resolve against 133 food/herb entries, 62
ophthalmic drugs (38 class labels); unregistered entities return UNKNOWN (stage 1). The rule
engine (16 rules, 38 verified citations, shipped file SHA-256 9ea0bd41) owns the grade (stage
2). Retrieval supplies evidence only: 225 curated chunks (A×5 > E×1) and a LightRAG knowledge graph
(1,867 nodes / 2,342 edges, v2.2 snapshot) filling at most two of five slots (stage 2a–2b).
The arbiter moves the level at most one grade, never HIGH to LOW; a safety floor (v2.2)
blocks downgrading a HIGH reached via patient-factor escalation (stage 3). Reports carry final
grade, fired rule IDs, chunks [EV1]–[EV5], chain rule → arbiter → final (stage 4).

Statistics: not applicable (schematic); counts from registry and index artefacts.

Abbreviations: KG, knowledge graph; LLM, large language model; UNKNOWN, out-of-registry
answer, never reported as LOW; [EVn], evidence chunk n.

---

**Figure 2. Mingmu and three baselines on the internal consistency test and external in-registry series, subsets shown separately.**
Asymmetric benchmarking, not efficacy: the rule layer holds the catalogue's own severity, the
retrieval baselines only a bibliographic-level Chinese corpus.

(a) High-risk sensitivity (mean ± SD, five seeds), four methods, on the internal consistency
test (intval, n = 233) and external series (31 items × 5 runs). (b) Four-level confusion
matrix, full system, five runs pooled (n = 155): rows the reference level, columns the
predicted level; cells give counts and shares of all predictions, the diagonal exact agreement
(137/155), all off-diagonal mass a downgrade, never a false HIGH. (c) Exact four-level
accuracy on 7 published case reports (orange, 35 predictions, literature-derived reference)
and 24 registry-scope pairs (blue, 120 predictions, catalogue-derived reference, not
externally verified); the 24 measure conformance, not clinical correctness. (d) Run-to-run
stability: exact four-level accuracy per method on both layers; grey dots the five runs,
the coloured diamond their mean.

Statistics: mean ± SD across five seeds; n = 233 (intval), 31 × 5 = 155 predictions
(external series); two-sided exact McNemar on 31 case-level majority verdicts, **with Holm
correction over the three comparisons**; Wilson score intervals for the small-sample subset
proportions; 95% bootstrap CIs resample cases elsewhere (see source data).

Abbreviations: CI, confidence interval; HIGH / MEDIUM / LOW, the three risk grades; intval,
internal consistency test; SD, standard deviation.

---

**Figure 3. The arbiter changes one prediction in six and never leaves the ±1 corridor.**
Rule level before arbitration versus final level, external series (7 published case reports, 24
registry-scope pairs).

(a) Rows the rule level, columns the final level, 155 predictions; labels: count and row
share. Diagonal: 59/65 HIGH and 70/90 MEDIUM unchanged; 6 HIGH to MEDIUM, 11 MEDIUM to LOW,
9 MEDIUM to HIGH; none above HIGH or left ungraded. (b) Cases whose level changed per run
(4, 7, 6, 4, 5 of 31; mean 5.2), source of the 0.806–0.935 spread (§3.8).

Statistics: descriptive counts over 155 predictions (31 cases × 5 runs, inscope = external
in-registry case series); no test; spread reported as a range.

Abbreviations: HIGH / MEDIUM / LOW, the three risk grades; inscope, external in-registry case
series; UNKNOWN, out-of-registry answer (not produced in this layer).

---

**Figure 4. Evaluation layers differ by an order of magnitude in size and meaning, so pooled accuracy is meaningless.**
(a) Cases per layer: development 321, internal consistency test 233, negative-control pairs
186, out-of-scope rejection layer 115, external series 31 (7 published case reports + 24
registry-scope pairs). (b) HIGH / MEDIUM / LOW reference shares in the three graded layers:
development 19 / 27 / 54%, consistency test 23 / 23 / 55%, external series 48 / 52 / 0%; the
negative-control and rejection layers carry no risk grade by design.

Statistics: descriptive case counts; percentages are within-layer shares; no test applied.

Abbreviations: dev, development set; intval, internal consistency test; negval, negative-control
layer; layer1, out-of-scope rejection layer; inscope, external in-registry case series.

---

**Figure 5. Predicted-level composition of each method on the external in-registry series.**
The series mixes 7 published case reports (literature-derived reference) with 24
registry-scope pairs (catalogue-derived reference, not externally verified); pooled for
transparency only, §3.8 reporting subsets separately.

(a) One bar per method; segments give the share of 155 predictions graded HIGH, MEDIUM,
LOW or UNKNOWN, summing to 1.00. Reference grades: 75 HIGH, 80 MEDIUM. The full system stays
graded (68 HIGH, 76 MEDIUM, 11 LOW, 0 UNKNOWN); direct LLM answering emits 82 LOW (false
reassurance); graph retrieval abstains (UNKNOWN) on 66, keyword retrieval on 122 of 155.

Statistics: shares of 155 predictions per method (31 items × 5 runs); descriptive only.

Abbreviations: HIGH / MEDIUM / LOW / UNKNOWN, predicted risk level; RAG, retrieval-augmented
generation.

---

## Figure number to file mapping

Files are under `outputs/figures/`.

| Figure | File stem | Files |
|---|---|---|
| Figure 1 | `figure1_architecture` | `.svg` / `.pdf` / `.png` / `.tiff` |
| Figure 2 | `figure2_performance` | `.svg` / `.pdf` / `.png` / `.tiff` |
| Figure 3 | `figure3_arbiter_behaviour` | `.svg` / `.pdf` / `.png` / `.tiff` |
| Figure 4 | `figure4_evaluation_design` | `.svg` / `.pdf` / `.png` / `.tiff` |
| Figure 5 | `figure5_failure_modes` | `.svg` / `.pdf` / `.png` / `.tiff` |

Renders: `scripts/figures_v2.py` via `scripts/stamp_figure_numbers.py`.

## References

Azhar, F., Huor, B., Yan, B.-H., Li, C. G., Münch, G., and Zhou, X. (2026). Systematic developments of evidence-based Chinese herb–drug interaction monographs for a clinical decision-support database. Evid. Based Chin. Med. Technol. Assess. 2:9570040. doi: 10.26599/ecmta.2026.9570040
Bailey, D. G., Dresser, G., and Arnold, J. M. O. (2013). Grapefruit–medication interactions: forbidden fruit or avoidable consequences? CMAJ 185, 309–316. doi: 10.1503/cmaj.120951
Bates, D. W., Kuperman, G. J., Wang, S., Gandhi, T., Kittler, A., Volk, L., et al. (2003). Ten commandments for effective clinical decision support: making the practice of evidence-based medicine a reality. J. Am. Med. Inform. Assoc. 10, 523–530. doi: 10.1197/jamia.M1370
Cohen, J. (1960). A coefficient of agreement for nominal scales. Educ. Psychol. Meas. 20, 37–46. doi: 10.1177/001316446002000104
Collins, G. S., Moons, K. G. M., Dhiman, P., Riley, R. D., Beam, A. L., Van Calster, B., et al. (2024). TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ 385:e078378. doi: 10.1136/bmj-2023-078378
DeepSeek-AI (2024). DeepSeek-V3 technical report. arXiv [Preprint]. doi: 10.48550/arXiv.2412.19437
Guo, C., Pleiss, G., Sun, Y., and Weinberger, K. Q. (2017). On calibration of modern neural networks. arXiv [Preprint]. doi: 10.48550/arXiv.1706.04599
Guo, Z., Xia, L., Yu, Y., Ao, T., and Huang, C. (2024). LightRAG: simple and fast retrieval-augmented generation. arXiv [Preprint]. doi: 10.48550/arXiv.2410.05779
Izzo, A. A., and Ernst, E. (2009). Interactions between herbal medicines and prescribed drugs: an updated systematic review. Drugs 69, 1777–1798. doi: 10.2165/11317010-000000000-00000
Kawamoto, K., Houlihan, C. A., Balas, E. A., and Lobach, D. F. (2005). Improving clinical practice using clinical decision support systems: a systematic review of trials to identify features critical to success. BMJ 330:765. doi: 10.1136/bmj.38398.500764.8F
Martins, A., Maia, E., and Praça, I. (2022). Herb–drug interactions: a holistic decision support system in healthcare. 2022 IEEE International Conference on E-health Networking, Application & Services (HealthCom), 1–6. doi: 10.1109/healthcom54947.2022.9982729
Martins, A., Costa, F., Maia, E., Praça, I., Lages, M., Pontes, C., et al. (2023). Reducing herb–drug interaction risks: a clinical decision support system for community pharmacy. JMIR Preprints [Preprint]. doi: 10.2196/preprints.47649
McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika 12, 153–157. doi: 10.1007/bf02295996
Muylle, K. M., Gentens, K., Dupont, A. G., and Cornu, P. (2021). Evaluation of an optimized context-aware clinical decision support system for drug-drug interaction screening. Int. J. Med. Inform. 148:104393. doi: 10.1016/j.ijmedinf.2021.104393
Posadzki, P., Watson, L., and Ernst, E. (2013). Herb–drug interactions: an overview of systematic reviews. Br. J. Clin. Pharmacol. 75, 603–618. doi: 10.1111/j.1365-2125.2012.04350.x
Sutton, R. T., Pincock, D., Baumgart, D. C., Sadowski, D. C., Fedorak, R. N., and Kroeker, K. I. (2020). An overview of clinical decision support systems: benefits, risks, and strategies for success. NPJ Digit. Med. 3:17. doi: 10.1038/s41746-020-0221-y
van der Sijs, H., Aarts, J., Vulto, A., and Berg, M. (2006). Overriding of drug safety alerts in computerized physician order entry. J. Am. Med. Inform. Assoc. 13, 138–147. doi: 10.1197/jamia.M1809
Vasey, B., Nagendran, M., Campbell, B., Clifton, D. A., Collins, G. S., Denaxas, S., et al. (2022). Reporting guideline for the early-stage clinical evaluation of decision support systems driven by artificial intelligence: DECIDE-AI. Nat. Med. 28, 924–933. doi: 10.1038/s41591-022-01772-9
Won, C. S., Oberlies, N. H., and Paine, M. F. (2012). Mechanisms underlying food–drug interactions: inhibition of intestinal metabolism and transport. Pharmacol. Ther. 136, 186–201. doi: 10.1016/j.pharmthera.2012.08.001

## Appendix A. Rule citation appendix

> 38 rule-level citations across 16 rules (38 cross-verified against >=2 independent sources, 101 source resolutions in total, 0 retracted). Every row is citable at the DOI/PMID shown; the machine-readable pool is `citation_pool.json`.

| rule_id | citation | year | identifier | sources |
|---|---|---|---|---|
| `alcohol_iop_fluctuation` | AAO Preferred Practice Pattern: Primary Open-Angle Glaucoma 2026 <section: p.17; block-match... | 2026 | https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp | 2 |
| `alcohol_iop_fluctuation` | Alcohol, Intraocular Pressure, and Open-Angle Glaucoma: A Systematic Review and Meta-analysis. | 2022 | DOI 10.1016/j.ophtha.2022.01.023 | 3 |
| `antiplatelet_herb_bleeding` | Warfarin and food, herbal or dietary supplement interactions: A systematic review. | 2020 | DOI 10.1111/bcp.14404 | 3 |
| `antiplatelet_herb_bleeding` | Probable interaction between Lycium barbarum (goji) and warfarin. | 2012 | DOI 10.1002/j.1875-9114.2012.01018.x | 3 |
| `caffeine_iop_monitoring` | AAO Preferred Practice Pattern: Primary Open-Angle Glaucoma 2026 <section: p.57; block-match... | 2026 | https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp | 2 |
| `caffeine_iop_monitoring` | Caffeine and the eye. | 2019 | DOI 10.1016/j.survophthal.2018.10.005 | 3 |
| `caffeine_iop_monitoring` | Caffeine and Vision: Effects on the Eye. | 2024 | DOI 10.4274/tjo.galenos.2024.43895 | 3 |
| `caffeine_iop_monitoring` | Relationship of lifestyle, exercise, and nutrition with glaucoma. | 2019 | DOI 10.1097/ICU.0000000000000553 | 3 |
| `ginkgo_anticoag_bleeding` | Impact of Ginkgo biloba drug interactions on bleeding risk and coagulation profiles. | 2025 | DOI 10.1371/journal.pone.0321804 | 3 |
| `ginkgo_anticoag_bleeding` | Potential interaction of Ginkgo biloba leaf with antiplatelet or anticoagulant drugs: what i... | 2008 | DOI 10.1002/mnfr.200700098 | 3 |
| `glycyrrhizin_hypokalemia_cai` | FDA DailyMed SPL setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501 <section: warnings, hypokalemia/... | 2026 | https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501 | 2 |
| `glycyrrhizin_hypokalemia_cai` | FDA DailyMed SPL setid=879a3c78-24dd-41f9-8fce-5f3166b0e2f4 <section: warnings> <access date... | 2026 | https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=879a3c78-24dd-41f9-8fce-5f3166b0e2f4 | 2 |
| `grapefruit_cyp3a4_oral_bb` | Grapefruit-drug interactions. | 2010 | DOI 10.2165/11585250-000000000-00000 | 3 |
| `grapefruit_cyp3a4_oral_bb` | Grapefruit juice-drug interactions. | 1998 | DOI 10.1046/j.1365-2125.1998.00764.x | 3 |
| `grapefruit_cyp3a4_oral_bb` | Drug-grapefruit juice interactions. | 2000 | DOI 10.4065/75.9.933 | 3 |
| `green_tea_juice_pgp_oatp` | Antiproteinuric Effects of Green Tea Extract on Tacrolimus-Induced Nephrotoxicity in Mice. | 2015 | DOI 10.1016/j.transproceed.2015.06.008 | 3 |
| `green_tea_juice_pgp_oatp` | Protective effect of green tea extract and tea polyphenols against FK506-induced cytotoxicit... | 2006 | DOI 10.1111/j.1742-7843.2006.pto_284.x | 3 |
| `hypotensive_food_additive` | Garlic Lowers Blood Pressure in Hypertensive Individuals. | 2016 | DOI 10.3945/jn.114.202192 | 3 |
| `hypotensive_food_additive` | Antihypertensive Effects of an Optimized Aged Garlic Extract. | 2012 | DOI 10.1038/ejcn.2012.178 | 3 |
| `oxalate_stone_risk_cai` | Acetazolamide-Induced Nephrolithiasis in Idiopathic Intracranial Hypertension Patients. | 2016 | DOI 10.1097/WNO.0000000000000330 | 3 |
| `oxalate_stone_risk_cai` | FDA DailyMed SPL setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501 <section: urolithiasis warning> ... | 2026 | https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501 | 2 |
| `piperine_pgp_cyp3a4_inhibition` | Piperine, a major constituent of black pepper, inhibits human P-glycoprotein and CYP3A4. | 2002 | DOI 10.1124/jpet.102.034728 | 3 |
| `piperine_pgp_cyp3a4_inhibition` | Predicting Food-Drug Interactions between Piperine and CYP3A4 Substrate Drugs Using PBPK Mod... | 2024 | DOI 10.3390/ijms252010955 | 3 |
| `sjw_cyp3a4_pgp_induction` | Clinical relevance of St. John's wort drug interactions revisited. | 2020 | DOI 10.1111/bph.14936 | 3 |
| `sjw_cyp3a4_pgp_induction` | Clinical risks of St John's Wort (Hypericum perforatum) co-administration | 2017 | DOI 10.1080/17425255.2017.1378342 | 2 |
| `tannin_chelation_oral` | FDA DailyMed SPL setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501 <section: oral administration co... | 2026 | https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e9152bc5-5817-4a6a-9d2a-0dd77074f501 | 2 |
| `tannin_chelation_oral` | Polyphenols and bioavailability: an update. | 2019 | DOI 10.1080/10408398.2018.1437023 | 3 |
| `turmeric_cyp3a4_immunosuppressant` | Pharmacokinetic interactions of curcuminoids with conventional drugs: A review | 2017 | DOI 10.1016/j.jep.2017.07.022 | 2 |
| `tyramine_maoi_context` | The monoamine oxidase inhibitor-tyramine interaction. | 1989 | DOI 10.1002/j.1552-4604.1989.tb03376.x | 3 |
| `tyramine_maoi_context` | Much ado about nothing: monoamine oxidase inhibitors, drug interactions, and dietary tyramine. | 2017 | DOI 10.1017/S1092852916000651 | 3 |
| `tyramine_maoi_context` | Monoamine oxidase inhibitors, tyramine, and cheese. | 1964 | DOI 10.1001/jama.1964.03060390010002 | 3 |
| `vitamin_k_warfarin_surgery` | FDA DailyMed SPL setid=91fa852c-b43d-4a55-983b-74aa6827125d <section: food/dietary vitamin K... | 2026 | https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=91fa852c-b43d-4a55-983b-74aa6827125d | 2 |
| `vitamin_k_warfarin_surgery` | Warfarin and food, herbal or dietary supplement interactions: A systematic review. | 2020 | DOI 10.1111/bcp.14404 | 3 |
| `vitamin_k_warfarin_surgery` | Interaction between warfarin and Chinese herbal medicines. | 2015 | DOI 10.11622/smedj.2015004 | 3 |
| `water_loading_iop_transient` | AAO Preferred Practice Pattern: Primary Open-Angle Glaucoma 2026 <section: p.35; block-match... | 2026 | https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp | 2 |
| `water_loading_iop_transient` | AAO Preferred Practice Pattern: Primary Open-Angle Glaucoma 2026 <section: p.7; block-match ... | 2026 | https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp | 2 |
| `water_loading_iop_transient` | AAO Preferred Practice Pattern: Primary Open-Angle Glaucoma 2026 <section: p.11; block-match... | 2026 | https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp | 2 |
| `water_loading_iop_transient` | AAO Preferred Practice Pattern: Primary Open-Angle Glaucoma 2026 <section: p.12; block-match... | 2026 | https://www.aao.org/preferred-practice-pattern/primary-open-angle-glaucoma-ppp | 2 |
