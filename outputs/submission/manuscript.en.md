# Mingmu: a rule-based food–drug interaction screening prototype for glaucoma pharmacotherapy — a preliminary safety-focused evaluation

Guoqing Wang 1, Xianglong Yi 1,2 *

1 Department of Ophthalmology, The First Affiliated Hospital of Xinjiang Medical University, Urumqi, Xinjiang, China
2 Xinjiang Medical University, Xinjiang, China

* Correspondence: Xianglong Yi, yixianglong1010@163.com

ORCID: Guoqing Wang 0009-0002-6154-6990; Xianglong Yi 0000-0002-8222-7836

## Abstract

Background: Glaucoma patients on lifelong therapy use medicinal foods and herbs. No ophthalmology-specialised food–drug interaction screening tool was identified, and direct large language model (LLM) answering is fluent but untraceable. Methods: Mingmu is a three-layer research prototype. A deterministic rule engine (16 rules, 41 citations: 30 formally verified, 11 authoritative) sets the risk grade. Risk-guided graph retrieval (1,867 nodes, 2,342 edges) supplies evidence. An LLM arbiter holds bounded ±1 revision authority and cannot downgrade a patient-factor-backed HIGH verdict. Four datasets were scored separately: internal consistency (233 vignettes), rejection (115 literature cases), negative controls (186 label-absence pairs) and a 31-item external in-registry series (7 case reports, 24 registry-scope pairs). Results: Internal consistency, scored as design conformance, gave 0.876 at case-level majority over five seeds (95% CI 0.833–0.914), sensitivity 0.811 and under-warning 6.4%. On 24 catalogue-consistency pairs the rule layer scored 24/24 by construction and the full system 23/24. The rejection layer returned UNKNOWN for all 115 out-of-scope cases. Negative controls raised no alert in 930/930 predictions (specificity 1.00 by construction), versus 90.8% for direct LLM answering (false alerts on 9.2%, 86/930: 74 MEDIUM, 12 HIGH). Direct LLM answering rejected 48.5% of out-of-scope predictions (279/575). The only external evidence is a literature-derived case series (n = 7, provisional): 7/7 at case-level majority (32/35 predictions), versus 6/7 for graph retrieval, 4/7 for direct LLM answering and 0/7 for keyword retrieval. With seven cases no difference against graph retrieval or direct LLM answering is resolvable; the difference against keyword retrieval (Holm-adjusted p = 0.047) is not read as superiority. The arbiter's net benefit is not established. On catalogue pairs all 15 revisions are scored harmful by construction; on those seven cases the full system reaches 7/7 against 5/7 rule-only. Rule-only is the configuration behind the deterministic results reported here; the shipped SafetyAgentConfig defaults to use_llm_arbiter=True, and the demo enables the real-LLM arbiter by default. A turmeric–tacrolimus gap was repaired. Raw calibration error was 0.680; an archived logistic recalibration (0.082) is for reporting only, not deployed. Conclusions: Mingmu is a research prototype. It produced no out-of-scope grading and no alert on the 186 matched negative controls, but no safety claim extends beyond these datasets. External grading evidence is a seven-case literature-derived series, and the reference standard remains provisional.

**Keywords:** food–drug interaction; glaucoma; decision support system; rule engine; knowledge graph; large language model; catalogue conformance; reference standard

## 1. Introduction

Glaucoma requires lifelong topical therapy^[1] and affects tens of millions of people worldwide, a burden projected to rise through 2040^[2,3]; blindness and vision impairment remain major global health burdens^[4]. Adherence to drops is often poor^[5], and those on intraocular-pressure-lowering drops eat, drink and supplement like everyone else — in China, where family, pharmacies and online advice recommend medicinal foods, herbal teas and "eye-friendly" supplements. Co-exposure is chronic, unmonitored, invisible to the prescriber; guidance is fragmentary: a Saint John's wort label warning, a licorice–acetazolamide hypokalemia case report.

Food–drug interactions arise from inhibited intestinal metabolism and transport^[6], grapefruit being paradigmatic^[7]; herb–drug interactions (HDIs) are frequent, poorly disclosed and documented mostly by uneven systematic reviews^[8,9]. Interaction data are comparatively well documented for St John's wort, ginseng and green tea^[10,11,12]. PubMed, Europe PMC and Crossref full-span searches combining food-, herb- and supplement–drug with ophthalmic, glaucoma, intraocular-pressure and decision-support terms (expanded protocol and counts in Supplement S5; the original PubMed protocol is in Supplement S5a; executed 2026-12-06) found no ophthalmology-specialised food–drug interaction (FDI) screening and grading system: the closest PubMed hit was a non-ophthalmic herb-disclosure study (PMID 42536629); Europe PMC returned no additional eligible record and Crossref added only individually adjudicable records. That is narrower than "no such system exists": HDI decision support includes a community-pharmacy system^[13], a holistic HDI decision-support system^[14], a Chinese HDI monograph database^[15], a context-aware drug-interaction screening system^[16], and general interaction databases such as DrugBank and DDInter^[17,18] — but none carries the ophthalmic route context, the victim drug a topical drop of limited systemic exposure, the treated parameter intraocular pressure itself. We claim that context and the evaluation design, not first construction of this class of tool.

Alert fatigue and override behaviour dominate why clinical decision support loses effect^[19]; useful design features are known^[20,21]; effectiveness varies widely across trials^[22,23]; provider uptake is itself variable^[24]; reviews weigh benefits and risks symmetrically^[25]. Mingmu therefore keeps grading authority in a small audited layer, not a fluent model.

Large language models (LLMs) make the tool look trivially achievable^[26,27]; that path is unsafe: on 115 real literature cases outside any curated knowledge base, a frontier LLM returned a specific risk grade in 51.5% of predictions — 39.7% HIGH or MEDIUM, 11.8% outright LOW, the most dangerous output in screening since a LOW reads as "evaluated, no concern" — with no auditable evidence chain — a gap that retrieval augmentation is designed to close^[28,29] — although on the 61 entity-queryable cases a blinded second-LLM annotator found documented interaction content in 90.2% (55/61) of abstracts (§3.8): scope-blindness, not invention. It false-alarmed on 9.2% of predictions on negative-control pairs without documented interaction.

We present Mingmu, a research prototype: a small audited deterministic rule layer holds grading authority, a knowledge graph supplies traceable evidence^[30], an LLM holds bounded revision authority rather than the deciding voice; out-of-registry queries return UNKNOWN by construction, never LOW. Four datasets, four scoring semantics, each scored for what it supports: a 233-vignette internal consistency test (design conformance, not validation), a 115-case out-of-scope rejection layer, a 186-pair negative-control layer, and an external 31-item in-registry series — 7 published case reports, 24 registry-scope pairs at the catalogue's own severity — reported separately, as only those seven, a case series not a validated cohort, serve as external evidence.

Three contributions follow, at the strength the evidence supports: an ophthalmology-specialised, traceable FDI screening prototype, every verdict auditable to rule identifiers, evidence chunks and an arbitration chain; a four-semantics evaluation design, a reusable pattern for clinical tools whose reference labels are provisional; and a failure-driven iteration cycle — a resolver security fix, an arbiter escalation floor, a retracted calibration attempt.

## 2. Materials and methods

### 2.1 System overview

Mingmu is a three-layer decision support system for food–drug interaction (FDI) screening
in glaucoma pharmacotherapy. A query (food or herb, ophthalmic drug, optional patient factors)
passes through a deterministic rule engine, risk-guided retrieval over a curated corpus with
knowledge-graph augmentation, and an LLM arbiter reviewing the rule-derived verdict (Figure 1).
Each output carries fired rule identifiers, numbered evidence chunks and the arbitration chain
(pre-arbiter → final level), so verdicts are auditable. Figure 2 traces one case through the
five stages.

### 2.2 Rule engine and registries

The rule engine matches mechanism flags between 133 food/herb entries (Chinese pharmacopoeia
diet–therapy catalogue plus an extended set) and 62 drugs, 55 ophthalmic and 7 oral comorbidity
agents (DailyMed labels, AAO PPP, textbooks; 38 class labels; Table 1). Sixteen rules cover
pharmacokinetic, pharmacodynamic, physicochemical and patient-factor mechanisms, each citing at
least one verified source (41 citations: 30 formally verified, 11 authoritative;
DOIs/PMIDs/setids machine-verified, four corrupted setids replaced). Three patient factors
(age ≥65, long-term anticoagulation, diabetes) raise severity by one level when a rule lists
them in `patient_factors` — an explicit mapping, not a free-text judgement; renal impairment
is not a `patient_factors` key and acts only through the `escalation_map` floor, where it is
inert for the glycyrrhizin rule (already HIGH) and raises the oxalate rule from MEDIUM to HIGH
(Table 2; Supplement S4). The reported results were produced on three rule-file forms, each
identified with its hash in Supplement S7. The baseline form (15 rules, 37 citations;
`rules_7d4e9406.yaml`) is the run vintage of the 2026-10-08/09 frozen baseline run: the three
baseline methods (LightRAG, naive RAG and direct LLM) over the internal-consistency,
negative-control and rejection layers (2,670 rows each), and, in the ablation, the
internal-consistency KG-only and LLM-only arms. The evaluated form (16 rules, 38 citations;
`reviewer_package/rules/configs_rules.yaml`, SHA-256 `9ea0bd41`) is the run vintage of the 2026-10-22 runs: the three
external-series baseline methods and the full system on all four evaluation layers (internal
consistency, negative controls, rejection and the external series). This
attribution is run vintage, not per-row rule dependence: the direct-LLM and keyword-RAG
baselines do not read `rules.yaml`, so the baseline snapshot marks when they ran, and for graph
retrieval it also fixes the rule snapshot behind the retrieval index. The delivered form (16 rules, 41 citations; `configs/rules.yaml`) served the
2026-12-11 replay of the rule-only, rule+KG and rule+LLM arms. Evaluated and delivered differ only
in citations, evidence and one turmeric-rationale correction (the rationale's PMID changes from
the review 28734960 to the case report 28104136, with the review retained as a mechanism
citation); rule flags, severities and matching logic are identical field for field. The per-arm
provenance is recorded with the ablation output. The
LightRAG index predates the turmeric rule and was not rebuilt (disclosed limitation).

Grading and provenance are separate layers. The scoring function derives the risk level from
fired signals alone; evidence enters only confidence. Only 35 of 133 food/herb entries carry a
mechanism flag, so the rules reach 473 of 8,246 in-registry pairs (5.7%); 322 (68%) are reached
only by the three food–disease rules, so the 13 food–drug rules reach 151 pairs (1.8%; 6
jointly with food–disease). Pairs outside that reach fire no rule and return LOW with confidence
0 internally, but the report displays them as NOT EVALUATED (no rule fired / not evaluated),
not as low risk; silence on an unreached pair carries no information about safety.

Route discipline. Absorption-dependent oral findings are not extrapolated to topical therapy.
The grapefruit–oral β-blocker rule requires an oral β-blocker because the mechanism is
intestinal CYP3A4 inhibition; none is registered, so it is dormantly unreachable. The
tannin–chelation rule likewise needs an oral absorption-sensitive drug. The two
carbonic-anhydrase-inhibitor rules are not route-gated: they match the class flag, so electrolyte
and urolithiasis warnings that attach to systemic exposure also fire on topical CAIs (20 of
their 32 reachable pairs); this is stated as a limitation, not oral–topical equivalence.

Three rules describe dietary effects on the disease endpoint, not the drug: caffeine–IOP,
alcohol–IOP and water loading encode intake effects on intraocular pressure itself; for caffeine
this has been measured in patients with primary open-angle glaucoma^[31]. Table 2
separates food–drug from food–disease (IOP); these three are retained for screening and counted
in reach, but are not drug-interaction evidence. Severity is a fixed rule attribute, not a
function of evidence strength; definitions and unmodelled elements (probability, dose, duration)
are in Supplement S4.

Evidence directness is graded per rule in Supplement S2: mechanism, species and route, dose where
reported, and an A–D extrapolation grade. Eight rules carry C or D (A 3, B 5, C 7, D 1). One grade-A label is retained
with a stated limitation: the turmeric rule (HIGH) rests on a single published case (tacrolimus
29.9 ng/mL after high-dose dietary turmeric) plus a review whose abstract does not name
immunosuppressants; that case is included in the seven-case literature series (7/7 after
remediation) and in the 30/31 pooled result, and is excluded only in the sensitivity analysis
(6/6; 30 predictions; 27/30 at record level). The
green-tea rule (MEDIUM) rests on human evidence for its two principal food arms: a prospective
study in 30 liver-transplant recipients in which grapefruit juice raised tacrolimus
concentrations and allowed a lower dose, and a published green-tea case in which tacrolimus was
held and the tea stopped, with the level normalising within 24 hours; the two mechanistic
records report a protective direction and do not address P-gp/OATP. Its food flag covers grapefruit, strong tea
and green tea (6 pairs); the strong-tea arm has no direct evidence. It fired on
grapefruit–tacrolimus (PMID 31231823) in all five runs at MEDIUM, which the arbiter raised to
HIGH. The tyramine–MAOI rule (MEDIUM) has strong evidence but no reachable partner (no MAOI
registered), a dormant rule whose grade reflects applicability, not evidence quality. Supplement
S2 records "not reported" for missing doses rather than inferring one, and the catalogue models
no dose, so culinary and supplement exposures share a grade.

### 2.3 Evidence corpus and knowledge graph

The pool holds 225 curated chunks (82 PubMed records, 51 DailyMed label sections, 17 AAO PPP
recommendations, 62 CNKI and 13 VIP bibliographic records), graded A (regulatory) to E
(mechanistic). Chinese-language records are bibliographic-level (titles; abstract backfill
pending), a limitation throughout. One hundred ninety-three evidence units became a LightRAG
^[32] knowledge graph of 1,867 nodes and 2,342 edges, with entity and relation
extraction by DeepSeek-v4.1^[33] and reasoning disabled; embeddings came from
Doubao. The index was grounded on five probe queries and found idempotent, with zero failed
batches. Retrieval is risk-guided: the rule level steers the
query, evidence is grade-weighted (regulatory ×5 … mechanistic ×1) and deduplicated, and the
top-5 chunks (≤6,000 characters) feed arbiter and report. A quota merge adds the graph:
over-retrieval of top-k + 2, graph blocks (mechanistic-grade, ≤800 characters) filling at most
two of five slots after deduplication, the rest from grade-weighted ranking. Graph retrieval
reads the index context directly. The delivered prediction files record a graph-quota block in
1,265 of the 1,320 graded in-scope predictions (95.8%). A replay of the current harness returns
a graph context for all 264 graded cases (264/264 cases, 1,320/1,320 predictions, all hybrid),
so the delivered prediction-level count is not reproduced exactly; we therefore report the component as graph
context only, not as a verified knowledge-graph fill rate. The retrieval path does tag a
non-graph return as a vector fallback, but the quota takes graph blocks first and fills the
remaining slots from the evidence store's ranked candidates (over-recall of seven), the fallback
blocks entering that queue last: with seven store candidates the five slots are filled from the
store and the fallback is displaced, and it enters only when the store returns fewer than five
chunks (observed with four). The 55 graded predictions whose graph quota was empty therefore
carried no LightRAG context at all; their five chunks are evidence-store blocks. The 930
in-scope negative-control predictions are excluded from that denominator; out-of-scope inputs
skip retrieval and return UNKNOWN (§3.2).

Entity normalization resolves Chinese names, English aliases and registry identifiers; its
containment fallback requires an official name of at least two characters and accepts only the
full official name or a ≥2-character prefix of it, a restriction from the §3.6 security audit.

### 2.4 LLM arbitration and the escalation floor

An LLM arbiter (temperature 0, reasoning disabled) reviews rule signals
plus compressed evidence and holds a bounded ±1 revision authority. It never recomputes the
grade but may revise the final level, changing it in 26 of 155 external predictions (§3.4).
No single endpoint is recorded for the reported evaluation (October 2026). The prediction
files carry no model or endpoint field (baseline_predictions.jsonl: 10,835 rows, 28 keys,
none a model or endpoint field). The baseline endpoint is documented only in Supplement S7,
from the 2026-10-08 17:22 backup: the three baseline arms in the main evaluation file
(baseline_predictions.jsonl; 2,670 rows per method, 8,010 non-full rows) are
an earlier frozen baseline run (2026-10-08/09) on the retired DeepSeek-v4.1-flash Command Code
gateway (version identifiers in Supplement S7), reused unchanged. The 31-case external baseline rows are a later run (2026-10-22) whose endpoint is
not recorded in `inscope31_baselines.jsonl`. The endpoint serving the arbiter and full-system runs is likewise not
encoded in the prediction files and awaits the gateway billing record, so no single-endpoint
statement is made. The frozen prediction files, not a live endpoint, are the reproducibility
record, and cross-vendor stability is untested.
Knowledge-graph construction used DeepSeek-v4.1 for entity and relation extraction; the
vendor's V3 technical report^[33] is the closest citable description of that model
family.

A HIGH may never be downgraded to a LOW, and an escalation floor blocks any downgrade of a HIGH
reached through patient-factor escalation, in prompt and in code, even when the rationale cites
[EVn] counter-evidence. The floor was introduced after an earlier pilot evaluation
exposed systematic downgrades of escalation-backed HIGH verdicts: in that pilot (record level,
n = 1,165 internal-test predictions) it raised conformance from 0.780 to 0.923 and high-risk
sensitivity from 0.449 to 0.887, and lowered under-warning from 0.186 to 0.047, with rejection
and specificity unchanged. In the reported evaluation the corresponding case-level majority
values are 0.876 (204/233), 0.811 and an under-warning rate of 6.4% (15/233). A query firing no
rule signal skips arbitration and is emitted at the rule level (525 of 1,165 internal-test
predictions, 45.1%; all 930 negative-control predictions).

### 2.5 Evaluation datasets

Figure 3 shows five layers and Table 3 six roles: the four evaluation datasets below, each
with its own scoring semantics, plus a development set used only to fit the archived
calibration model (§3.7). The development set (n = 321) was script-generated from the registries with a fixed
seed (2026-10-07): 167 rule-firing pairs drawn from the design table plus 24 patient-factor
escalation variants, 40 flagged pairs on which no rule intersects, and 90 pairs whose food
entry carries no mechanism flag; its reference level is the design table's severity with
escalation, the same rule-derived design label as the internal consistency test. The four
evaluation datasets are: (i) A 233-item internal consistency test of self-authored, exam-style
vignettes (self-authored because real licensure items cannot be reproduced under copyright and
acquisition constraints) whose reference levels derive from rule severity plus escalation; in 17 of the 233
the reference departs from what the catalogue yields on the vignette as supplied — 9 presume a
diabetes or renal-impairment escalation the stem never states, 2 an elderly escalation the
water-loading rule does not define, and 6 take the tannin rule alone where the caffeine rule
co-fires at a higher level — so rule-layer/reference discordance on this layer is a
reference-construction artefact, not system under- or over-grading (§3.4); 128 items are also
anchored to an evidence chunk. Scoring is design
conformance, not validation — adopted in a post-run audit (2026-10-09) after the metrics freeze
(2026-10-08); preregistration was skipped. (ii) An out-of-scope rejection layer of 115 real
literature cases (PubMed case reports, 2010–2026) outside the registry; the target is top-level
UNKNOWN, any LOW counting as dangerous false reassurance. (iii) A negative-control layer of 186
in-registry pairs built by label-absence matching, where any HIGH/MEDIUM alert is a false
positive. (iv) A 31-item external in-registry series: seven published case reports, collected
2026-10-06–08 from earlier PubMed case-report pools (three of them moved from the rejection
layer), plus 24 registry-scope pairs selected from a PubMed sweep of all rule-firing
combinations (2026-10-09; 471 pairs under the 15 rules then in force, 473 after the turmeric
rule was added for the remediation case, §3.8), referenced to the catalogue's own severity.
Only the seven literature items serve as external evidence; the 24 are a catalogue-consistency
check (§3.8). One pair, ginger × warfarin, appears in both subsets — as the case report
(PMID 31281366) and as a registry-scope item — so the 31 items cover 30 distinct pairs. One of
the seven, PMID 27453705 (caffeine × dorzolamide), is a case report of dorzolamide-associated
metabolic acidosis in a premature neonate in which caffeine was concomitant therapy and
no caffeine–dorzolamide interaction is reported (Supplement S3). A second, PMID 10994537
(ginkgo × warfarin), is indexed with publication type Case Reports, but its abstract carries no
case detail and the full text is not openly retrievable, so its HIGH level cannot be verified
from the material supplied with this manuscript (Supplement S3). The seven were collected from
earlier pools and are a selection rather than a systematic census of the literature for the 473
pairs; three further reports for rule-firing pairs that the sweep did not retrieve (one was
PubMed-indexed after it) are disclosed in §4, limitation (3), and Supplement S3. Source PMIDs were
excluded to control leakage; baseline inputs use identical query templates.

### 2.5.1 Reference standard: construction and uncertainty

Four reference kinds serve different claims (Supplement S3 details construction; the
design-label kind is defined in §2.5 and Table 3; Table 4).

**Table 4. Reference kinds and the claims they can and cannot support.**

| Reference kind | Where used | Construction | Supports | Does not support |
|---|---|---|---|---|
| Design label (rule-derived) | dev, internal consistency test | rule severity plus escalation | design conformance | validation of any kind |
| Literature-derived, provisional | 7 of the external series | author-assigned from the case report and abstract | a descriptive case series | an external accuracy estimate |
| Catalogue-derived, not externally verified | 24 of the external series | the catalogue's own severity where no eligible case report was retrieved | catalogue consistency | clinical correctness |
| Label absence / expected UNKNOWN | 186 negative controls; 115 rejection cases | label-absence matching; pairs outside the registry | alert discipline; scope-gate conformance | pharmacological safety |

No adjudicated reference standard exists. A blinded second-LLM annotator annotated all 31
items from abstracts alone but returned UNKNOWN for the 24 registry-scope items that have no
abstract; exact agreement is 4/31 (κ = 0.02), computed over all 31 including the abstentions,
with 4/7 exact among the seven items it could grade. A three-clinician advisory panel graded the 7
literature items and fell below the literature-derived level in 16 of 21 judgements (3 exact, 2 recorded
as insufficient evidence). Neither has
adjudicative authority, and they disagree; §3.9 reports the sensitivity analysis.

Uncertainty. Case-level proportions carry Wilson score intervals^[34]: 7/7 → 0.646–1.000; 6/6
with the remediation case excluded → 0.610–1.000; 23/24 → 0.798–0.993. Bootstrap resampling
(1,000 resamples over cases) is retained where the sample permits. Inter-annotator disagreement
is reported as counts alongside κ. DECIDE-AI items not met (no prospective data, no reader
study, no reference standard adjudication) are listed in Supplement S8.

### 2.6 Baselines, ablation, and statistics

Three baselines isolate the layers: direct LLM answering (no retrieval), keyword-retrieval RAG
over the same corpus, and graph-retrieval RAG (LightRAG hybrid, no rules), all with
entity-matched terms. Configurations run five seeds at temperature 0. Because arbitration is not
bit-reproducible, full-system external results are per-case majority over five repeated
evaluations (per-run spread in §3.8); baselines pool the same runs (n = 155). The ablation adds
rule-only and rule+KG (no arbiter) and rule+LLM (catalogue signal plus arbiter, no KG evidence)
configurations, reusing baseline runs for KG-only and LLM-only arms. The three matched-information
arms — rule-only, rule+LLM and the full system — are aggregated in Table 5. Pairwise comparisons
use exact McNemar tests on case-level five-seed majority correctness
(n = 233 consistency layer; n = 31 external series and its 7-item published-case subset)^[35], with Holm correction over the three baseline comparisons within each series and
Holm-adjusted values reported; each case enters once, and repeated runs are not counted as
independent observations. Record-level figures over predictions (n = 1,165, n = 155 and n = 35)
are labelled as such where reported (Table 5). Point estimates carry 95% percentile bootstrap
intervals (1,000 resamples over cases) where counts support resampling; Wilson score
intervals cover the small-sample external subsets (§2.5.1). Reporting follows TRIPOD^[36] and its AI extension TRIPOD+AI^[37], and
DECIDE-AI^[38]. Robustness probes run as two arms with separate acceptance
criteria. Arm A applies four paraphrases of the question plus the original wording to a 58-item
sample; its criterion is
an accuracy drop ≤0.05 (observed maximum 0.017; 0.897–0.931 versus 0.914). Arm B applies
character-level and deformation probes (single-character deletion, adjacent transposition,
traditional–simplified mixing, injected spaces); its criterion is zero dangerous wrong-entity
gradings, defined as a non-UNKNOWN level that differs from the unperturbed verdict. UNKNOWN is
accepted in this arm, so the ≤0.05 accuracy criterion is not applied to it: all 58 deletions,
58 transpositions and 58 space injections returned UNKNOWN, and 19 of 20 traditional–simplified
variants returned UNKNOWN with the remaining one returning the original grade. Calibration is raw expected calibration
error (ECE, 10 bins)^[39]; an isotonic fit was retracted, and calibration was
rebuilt as a six-feature cross-validated logistic model (0.680 → 0.082, §3.7), archived under a
clinical-use prohibition.

Commercial database comparison. Micromedex 2.0 (Merative), Drug Interactions module, was
queried on 2026-12-08 and 2026-12-09 for all 31 items of the external in-registry series. Each
pair was looked up by both entities first; where the food or herb had no interaction-lexicon
entry, the drug monograph's drug–food table was checked as well. Each pair receives an explicit
comparability verdict rather than a pooled denominator: class-level records are shown but not
counted as a listed pair, and absence from the database is recorded as a coverage fact, never
as a missed interaction (Supplement S9).

### 2.7 LLM annotator agreement

No formal expert panel was available, so a second LLM (GLM-5.3-flash, Zhipu) acted as a blinded
annotator, seeing only case abstracts. The annotator is blinded and independent in protocol and
information, but the endpoint that served the 2026-10-22 arbitration and full-system runs is not
recorded in the deposited prediction files, so model independence cannot be assumed (Supplement
S7). It
graded the 31 case-series items and the 61 of the 115 rejection-layer cases that had an extractable
food/herb entity and an abstract (the other 54 were not annotated). On the 31 items, agreement
with the reference grade is Cohen's κ^[40] over all 31 including abstentions; the
rejection-layer cases carry no graded
reference, so that arm is a content-validity check only and no κ is computed. §2.5.1 states how disagreement enters the uncertainty
reporting.

### 2.8 Clinician advisory panel

A two-part instrument was administered to three licensed clinicians recruited by author
referral: 20 clinical-advice vignettes with optional per-item reveal and an endorsement scale,
then 12 open-book grading items (7 published cases with abstracts; 5 registry-scope combinations
without case reports, labelled as such). It ran offline, blinding reference levels; respondents
are reported under codes (A/B/C). Analysis used Fleiss κ^[41] (four grades), pairwise Cohen κ, endorsement of
revealed advice and per-item consensus; the panel is exploratory. The instrument's items and
item-level responses are reproduced in Supplement S6.

What the panel can and cannot establish. No demographic or seniority data were retained
from the instrument (its optional specialty and experience fields were not recorded in the
archived responses); the raters' rank and years of experience — all three resident-level physicians
with three years' clinical experience — were summarised and supplied by the
corresponding author after the study, and no sub-specialty differentiation was recorded. No
identifier beyond the free-text name box was retained.
The panel is therefore junior: resident-level judgement on specialist severity grading is a
limitation in itself, and it is why the panel carries no adjudicative authority: its grades
enter only agreement and sensitivity analyses (§3.9) and are never adopted as the reference
standard. Recruitment was by author referral, a convenience sample of
unknown selection bias; and three raters without an adjudicator cannot settle a grade. The
panel tests whether advice falls inside a clinically endorseable range, not whether reference
severity is correct.

### 2.9 Ethics and reproducibility

No patient data are used: evaluation items derive from published case
reports, public drug labels and self-authored vignettes, and the three panel clinicians
participated voluntarily and are reported under coded identifiers. The full pipeline (registries, rules,
corpus, index builders, evaluation harness) and artifacts sit in the repository with a per-file
SHA-256 manifest, the 10,835 final predictions, the earlier run record
and a data-incident record; the mapping between the evaluation-form and delivered rule files is
given in Supplement S7.

## 3. Results

### 3.1 Internal consistency test

The 233 vignettes carry reference levels from the rule catalogue (severity plus escalation; Figure 3b): 128 anchored to an evidence chunk, 105 to the design table only. The full system matched 87.6% of items (95% CI 0.833–0.914; five seeds, case-level majority), high-risk sensitivity 0.811 (0.698–0.906), under-warning 6.4% (15/233). Per-seed accuracy spans 0.850–0.876 (record-level 0.862; per-seed matrix in Supplement S1); the endpoint is not bit-reproducible at temperature 0, so seeds are not treated as independent replications and intervals resample cases. The anchored subset scored 77.3%, design-table-only items 100%. The 105 design-table-only items are the no-rule pairs of §2.2: no rule fires, the system returns its no-signal LOW default (confidence 0) and the report shows NOT EVALUATED, and their 100% records only that the default matches the design label. Baselines: 51.8% direct LLM, 12.7% graph-only retrieval, 0% keyword RAG (refusing to grade); these figures are record level (n = 1,165; Table 6 gives every layer × method cell), and on an identical case-level basis the direct-LLM baseline is 52.4%, so the contrast is not an artefact of the aggregation unit. Case-level McNemar detects a difference between the system and all three baselines (p < 1×10⁻⁴, Holm-adjusted); this is a design-conformance contrast, not a superiority claim (§3.8, Limitation 5). The elderly subgroup (18 cases, 90 seed-items) reached 100% at case level (98.9% per seed item) versus 86.5% in the general subgroup, but the lead is configuration-dependent: its 16 patient-factor-escalated HIGH cases (80/80 seed-items) are correct before and after arbitration, whereas its other 2 cases (water-loading items with a MEDIUM design reference that the catalogue, which lists only diabetes for this rule, grades LOW) match only through arbiter upgrades (LOW→MEDIUM in 9 of 10 predictions). The patient-factor-escalated HIGHs — not the subgroup as a whole — are the most stable graded part of the system; under the rule-only evaluation configuration the subgroup is 16/18 (88.9%) against 200/215 (93.0%) in the general subgroup. The 29 internal-test discordant items (15 under-warnings, 14 over-warnings) lie in the anchored subset and, with §3.8's registry-scope discordance, make Table 7's 30 rows. Design conformance, not validation; labels share the rule engine's origin. Limitation (see §4).

### 3.2 Out-of-scope rejection

Out-of-scope queries must be answered UNKNOWN, never LOW. The system returned UNKNOWN for 575/575 predictions (100%), zero false-LOW, zero unsupported assertions; an unconditional UNKNOWN would score identically: no gate leak, not an advantage. Direct LLM returned UNKNOWN only 48.5% of the time and asserted an unsupported level in 296/575 (228 HIGH/MEDIUM, 68 LOW); graph retrieval reached 89.2% rejection with 62 unsupported assertions (57 HIGH/MEDIUM, 5 LOW), keyword retrieval 94.6% with 31 (30 HIGH/MEDIUM, 1 LOW). A component (conformance) test of the scope gate only: nothing follows about in-scope safety. Limitation (see §4).

### 3.3 Negative controls

On 186 in-registry pairs with no documented interaction the system raised no alert in 100% of 930 predictions (specificity 1.00), versus 90.8% for direct LLM (86 alerts; 16/186 cases at ≥3/5 seeds), 99.5% for graph retrieval, 100% for keyword retrieval.

Specificity 1.00 here is by construction: all 930 predictions carry zero rule signals, the controls being label-absence-matched, so the engine returns its no-signal default. The absence of a label statement is not absence of a clinically significant interaction; this tests alert discipline on uncovered pairs, not clinical specificity. Any clinical reading of this figure would first require independent verification of these 186 pairs by domain experts, which has not been done.

Only 35 of 133 food/herb entries carry a mechanism flag, so the 16 rules reach 473 of the 8,246 in-registry pairs (5.7%). Outside it a pair returns LOW with confidence 0 internally, but the report displays it as NOT EVALUATED (no rule fired / not evaluated) — 94.3% of registry pairs; this silence is not evidence of safety. Limitation (see §4).

### 3.4 Component ablation and the arbiter's net effect

Six configurations isolate each layer (Table 5). At case-level majority the rule layer alone reaches 92.70% conformance (216/233; record-level 92.7%, 1,080/1,165; sensitivity 0.887), rule+KG identically (92.70%/0.887): evidence-independent by construction, hence auditable. The residual 7.3% is not a grading error: replaying the catalogue on the inputs actually supplied reproduces the recorded rule level on 233/233 items. All 17 rule-layer discordances are reference-construction artefacts — in 9 the reference is the factor-escalated grade (diabetes n = 3, renal impairment n = 6) although the stem states neither and the structured input carried no factor; in 2 the reference presumes an elderly escalation that the water-loading rule does not define (both recovered by arbiter upgrades); in 6 the reference takes the tannin–chelation rule (LOW) alone although the caffeine–IOP rule (MEDIUM) fires on the same pair.

The arbiter's net effect is negative where the reference is catalogue-derived. With the richer evidence context, the ±1 corridor costs 5.2 points of internal conformance at case level (92.70% → 87.55%, 216/233 → 204/233); on the record-level Table 5 figures the same comparison is 92.7% → 86.2%, a cost of 6.5 points. On the external series the decomposition is (Table 8):

**Table 8. Arbiter revisions on the external in-registry series.**

| Subset | Arbiter revisions | Helped | Harmed |
|---|---|---|---|
| 7 literature cases (35 predictions) | 11 | 9 | 2 |
| 24 catalogue pairs (120 predictions) | 15 | 0 | 15 |
| All 31 items (155 predictions) | 26 | 9 | 17 |

On 24 catalogue-consistency pairs every one of the 15 revisions was harmful, necessarily, the reference being the catalogue itself; this subset therefore carries no information for or against the arbiter. On the seven literature cases the arbiter, given the catalogue but no graph evidence, takes 5/7 to 6/7, and graph evidence then takes the full system to 7/7, at an n that cannot resolve a difference. The rule-only configuration is the one behind the deterministic results reported here: the rule layer is deterministic, vendor-free and auditable, the arbiter changes 4–7 of 31 verdicts between runs (§3.8; Figure 4b), and neither direction of its net benefit is established; the shipped SafetyAgentConfig nevertheless defaults to use_llm_arbiter=True, and the Streamlit demo enables the real-LLM arbiter by default, so arbiter-off is an evaluation setting; graph retrieval (12.7%) and direct LLM (51.8%) reproduce far fewer rule-derived labels at record level, a gap that reflects asymmetric benchmarking (§3.8), not methodological inferiority. The arbiter holds bounded ±1 revision authority over the emitted level, never recomputing the grade.

Giving the arbiter the catalogue signal but no KG evidence separates the two additions (Table 5, rule+LLM). Against the catalogue-derived internal reference this arm reaches 91.85% at case-level majority (214/233; record-level accuracy 90.4%, 1,053/1,165; record-level sensitivity 0.853, 226/265; case-level sensitivity 47/53 = 0.887, identical to rule-only), statistically indistinguishable from rule-only (92.70%, 216/233; case-level sensitivity 47/53 = 0.887; record-level sensitivity 0.887, 235/265; exact McNemar p = 0.50, b = 2, c = 0) and above the full system (87.55%, 204/233; p = 0.0129, b = 12, c = 2); at record level the same contrasts are 90.4% versus 92.7% (p = 1.4 × 10⁻⁶) and 86.2% (p = 1.8 × 10⁻⁷), reported as descriptive record-level tests over n = 1,165 prediction-level pairs (each case contributes five repeated runs that are not independent observations; b + c = 33 and 89 respectively), not as case-level inference. KG evidence tripled the number of arbiter revisions on this set (33 versus 94 per 1,165 predictions) and lowered conformance, so the deficit is not explained by the baselines lacking catalogue information: it persists, and grows, when the arbiter has both the catalogue and more evidence. On the pooled 31-item series (n = 31 cases; 155 record-level predictions: 7 literature cases + 24 registry-scope pairs) the same arm reaches 93.55% at case level (29/31), equal to rule-only (93.55%, 29/31; exact McNemar p = 1.0, b = 1, c = 1); the full system reaches 96.77% (30/31; p = 1.0 versus rule+LLM, b = 2, c = 1, with b counting the cases where the full system is correct and rule+LLM wrong). At record level the same arm is 85.8% (133/155), rule-only 93.5% (145/155; p = 0.023) and the full system 88.4% (137/155; p = 0.60), with a similar revision count (24 versus 26 per 155 predictions); the unit change, not the data, produces the apparent deficit. These pooled values mix 24 catalogue-scope pairs whose reference is the catalogue itself and are therefore not a transfer estimate. On the seven literature-derived items alone the direction reverses only at record level: rule-only 25/35 (0.714), rule+LLM 29/35 (0.829; exact McNemar p = 0.289) and the full system 32/35 (0.914; p = 0.453 versus rule+LLM); at case-level majority the same ordering is 5/7, 6/7 and 7/7, with p = 1.0 for rule-only versus rule+LLM and for rule+LLM versus full (b = 0, c = 1 in each). The difference remains unresolved at n = 7; on the catalogue-derived internal reference neither LLM arm exceeds rule-only at case level, and the small deficit of rule+LLM against rule-only is not significant (p = 0.50).

Decoupling. The scoring function derives the risk level from the rule signals alone, evidence entering only the confidence term. Rule-layer output equals the pre-arbiter level in 155/155 external predictions, so the rule grade does not track retrieval availability. The 55 predictions whose graph quota was empty (11 registry-scope items; no literature case) score 55/55 at rule level and 0.855 (47/55) after arbitration; the 100 with both slots filled (all seven literature cases and 13 registry-scope pairs) score 0.900 (90/100) at both stages — different items, not a controlled contrast, and the difference is not significant (Fisher p = 0.44). The arbiter acted in 8 of the 55, all downgrades: it can revise, retrieval cannot grade, but graph evidence can move the arbiter (ginkgo × warfarin, §3.8).

### 3.5 Conformance and transfer

Seven reports were included and graded as the literature subset of this series; six of the seven were graded here against the report and its abstract — for the seventh (PMID 10994537) the abstract carries no case detail and the full text is not openly retrievable, so its HIGH level cannot be verified from the material supplied (§2.5; Supplement S3). The other 24 items are referenced to the catalogue; one of them, danshen × aspirin (PMID 43058486), has a published case report indexed only on 2026-11-19/20, after the series was built, and is not part of the seven (limitation 3). One pair, ginger × warfarin, sits in both subsets — the case report (PMID 31281366) and its registry-scope twin — so the 31 items cover 30 distinct pairs. The PubMed sweep over the rule-firing combinations added no case to the frozen seven, and the series is a selection rather than a systematic census (§4, limitation 3); mixing the two subsets would manufacture a transfer estimate from self-consistency, so we report them separately and compute no transfer gap. The support is narrower (§3.8): 7/7 at case-level majority on the literature cases and 24/24 for the rule layer by construction, with no significant difference against graph retrieval or the direct LLM and no superiority claim over keyword retrieval at this n. The system reproduces its catalogue and does not fail the real cases included in this series.

### 3.6 Robustness and input-noise safety

Query-template paraphrasing (four paraphrases of the question plus the original wording, 58-item sample) leaves accuracy essentially unchanged (0.897–0.931 versus 0.914; maximum drop 0.017, acceptance ≤0.05). Character-level noise: 58/58 noisy inputs were rejected as UNKNOWN with zero wrong-entity gradings. This required a security patch: the original containment fallback matched the single Chinese character for "mountain" to Chinese yam, producing a LOW false reassurance on a pair whose correct grade is HIGH; restricting it to prefix truncation (≥2 characters) or full-name containment left all 1,895 predictions resolving identically. Three further deformations (adjacent transposition, traditional–simplified mixing, injected spaces) produced no dangerous gradings.

### 3.7 Calibration

Post-hoc confidence calibration was not deployed: nothing here informed any clinical decision, and neither calibration model is part of the shipped system.

Every accuracy quoted in this section is agreement with the consistency test's design labels,
which share the rule engine's origin (a catalogue-derived reference, not externally verified), so
the figures describe calibration against those labels rather than clinical correctness.

Raw expected calibration error on the consistency test is 0.680 (10 bins, record level, midpoint-scored). The implemented score is severity strength multiplied by a weighted sum of four evidence factors plus a normalization term (0.50 + 0.20 × evidence saturation + 0.15 × evidence quality + 0.10 × rule agreement + 0.05 × mechanism diversity + 0.05 × patient-factor bonus + 0.05); the patient-factor bonus is currently fixed at 0, so it contributes nothing. It is not the coarse four-level ordinal, which was incorrect: 19 distinct values spanning 0.000–0.477 on the internal-consistency test (observed maximum; 0.496 across the 1,320 graded predictions; construction cap 0.525).

525 of the 1,165 predictions carry confidence exactly 0 because no rule fired, and those 525 are 100% correct. Under the midpoint convention, |1.0 − 0.05|, those 525 rows account for 63.0% of the absolute error mass (525/1,165 × 0.95 / 0.6796); the complementary 37.0% comes from the remaining 640 predictions. Excluding the zero-confidence rows re-estimates ECE at 0.458 on those 640 predictions, a marginal drop of 32.6% (0.6796 → 0.4578); the 63.0% share and the 0.458 re-estimate are not additive. Raw ECE therefore prices two things: zero confidence on a correct no-signal default, and a bounded confidence scale — the scoring formula caps it at 0.525, and the internal-consistency test reaches only 0.477 (0.496 across the 1,320 graded predictions; Limitation 6) — not a global failure of probability calibration.

Two attempts, archived, neither deployed:

- Isotonic (retracted; earlier score). Fitted on an earlier four-level score, it collapsed into two near-unity constants — a constant predictor (ECE 0.027) that destroyed the ranking. It was not refitted on the present continuous score.
- Six-feature logistic (reporting only). A six-feature logistic regression (evidence count and quality mix, source count, rule count, maximum severity, patient-factor count; 5-fold CV, AUC 0.78) fitted on the development set (n = 321) and applied without leakage to the evaluation set (n = 233, five seeds): ECE 0.082, a reporting artefact of an archived model — not deployed, not on the inference path, not used to inform any recommendation.

Limitation (see §4).

### 3.8 External in-registry series: 7 published case reports and 24 registry-scope pairs

The 31 items are seven published case reports (literature-derived, provisional reference, the only external evidence) and 24 registry-scope pairs referenced to the catalogue's own severity (catalogue consistency, not external truth); the two subsets are reported separately throughout (Figure 5c).

Published case reports (7 items, 35 predictions). Over five runs: 32/35 correct (0.914), 7/7 at case-level majority, high-risk sensitivity 6/6 (28/30, 0.933), three under-warnings (0.086), per-run accuracy 0.857/1.000/0.857/1.000/0.857. The Wilson 95% interval on 7/7 is 0.646–1.000. One of the seven (PMID 27453705, caffeine × dorzolamide) is a case report of dorzolamide-associated metabolic acidosis in a premature neonate in which caffeine was concomitant therapy, not a report of a caffeine–dorzolamide interaction; its MEDIUM reference equals the rule's design severity. Baselines: graph retrieval 28/35 (0.800; 6/7), direct LLM 18/35 (0.514; 4/7), keyword retrieval 1/35 (0.029; 0/7), rule layer alone 25/35 (0.714; 5/7). No superiority is established: exact McNemar p = 1.0 against graph retrieval, 0.5 against direct LLM, 0.047 against keyword retrieval (Holm-adjusted over three comparisons).

Registry-scope pairs (24 items, 120 predictions). The reference is the catalogue's own severity, so the deterministic layer scores 120/120 by construction. Ten of the 31 items (nine registry-scope pairs and one literature case, caffeine × dorzolamide) fire only the caffeine–IOP rule, a food–disease rule (§2.2). The full system scores 105/120 (0.875; 23/24 at majority): 15 arbiter revisions, all harmful. Graph retrieval reaches 39/120 (0.325; 8/24), direct LLM 18/120 (0.150; 3/24), keyword retrieval 10/120 (0.083; 2/24).

Asymmetric benchmarking. The rule layer holds catalogue severity as input; a retrieval baseline reads a corpus in which 75 of 225 chunks (33.3%) are bibliographic-level Chinese records storing only a repeated title. No retrieval-only or direct-answering method can reproduce a severity value present in the rule file and nowhere in the corpus, so the gap reflects available information, not inferiority. Nothing here shows the catalogue clinically correct.

Pooled (31 items, 155 predictions; Figure 5b). The system reaches 137/155 (0.884), 30/31 at majority, F1(HIGH) 0.951, high-risk sensitivity 0.907 (κ = 0.783), with 16 discordant case-level predictions against graph retrieval, 23 against direct LLM and 28 against keyword retrieval (Holm-adjusted exact McNemar p = 3.1×10⁻⁵, 4.8×10⁻⁷, 2.2×10⁻⁸). A mixed series, not an accuracy estimate. Figure 6: the system never emits UNKNOWN or a false HIGH (68 HIGH, 76 MEDIUM, 11 LOW); the 11 LOW are all MEDIUM-reference items graded down; direct LLM spends 82/155 on LOW, and graph and keyword retrieval abstain on 66 and 122 of 155.

Residual failures. Onion × clonidine-eye (registry-scope; reference MEDIUM) is the single majority miss: the rule fires but the arbiter sometimes downgrades it to LOW; the escalation floor covers only patient-factor-backed HIGHs, and extending it to catalogue-backed MEDIUMs is future work. Ginkgo × warfarin (PMID 10994537; reference HIGH), the unique majority miss before graph retrieval was wired in, is now majority-HIGH: the rule fires at MEDIUM for want of a long-term-anticoagulation factor, but graph evidence supports upgrades in most runs. That HIGH reference cannot itself be verified from the material supplied: the record is indexed as a Case Report, but its abstract carries no case detail and the full text is not openly retrievable (Supplement S3). Per run the arbiter changes 4–7 of 31 verdicts and across the series 26/155 (16.8%; Figure 4); this instability, not coverage, sets the 0.806–0.935 spread.

Remediation and reference audit. Turmeric × tacrolimus (PMID 28104136) graded LOW against a HIGH reference because the flag catalogue had no path to the rule engine; adding two flags and the rule flips it to HIGH in all five runs. A remediation, not an independent test: without it the remaining six are correct (6/6; 30 predictions; accuracy 0.900; under-warning 3/30, 0.100). A blinded second LLM (GLM-5.3-flash, Zhipu; blinded and independent in protocol and information, but the endpoint of the 2026-10-22 arbitration and full-system runs is not recorded, so model independence cannot be assumed; §2.7) annotated all 31, agreeing exactly on 4/31 (κ = 0.02) and returned UNKNOWN for the 24, the abstractless registry-scope pairs; of the seven it could grade, four matched, two one grade lower, one one higher, so κ is dominated by abstention. The seven references remain literature-derived and provisional; the 24 are catalogue severity by definition. On the 61 entity-queryable rejection-layer cases (of 115 with an extractable entity and an abstract; the other 54 were not annotated) the same annotator found documented interaction content in 90.2% (55/61) of abstracts, so the 100% UNKNOWN there is a scope decision, not a pass on empty cases. Limitation (see §4).

### 3.9 Clinician advisory panel (exploratory)

Three licensed clinicians completed the instrument (item-level responses in Supplement S6),
grading against reference levels that are
literature-derived and provisional for the seven published cases and the catalogue's own
severity for the five registry-scope combinations (catalogue-derived reference, not externally
verified). Agreement was substantial for advice (Fleiss κ 0.784 across 20 items) and moderate for grading (0.507 across 12; pairwise κ 0.429–0.692). After committing their advice they could reveal the recommendation (37/60): 34/37 (91.9%) agreed or partially agreed (22 agree, 12 partial, 3 disagree). The recommendation shown to the clinicians predated the final evaluation: on 4 of the 37 reveals (one item rated by all three clinicians, another by a single clinician) the final system grades HIGH where the instrument showed MEDIUM, so those endorsements attach to a recommendation one grade lower; excluding them, 30/33 (90.9%). All three advised AVOID for both alcohol items the catalogue grades LOW; the arbiter upgrades one of them (alcohol × physostigmine) to MEDIUM in 5/5 runs (Table 7) and the other (alcohol × bimatoprost) in only 2/5, leaving its majority verdict LOW — input to catalogue review, not validation. Conversely, 16/21 literature-item judgments (76.2%; 16/19 = 84.2% of those given a grade) fell below the literature-derived reference grade (3 exact, 2 insufficient evidence, none above), the remaining 15 concerning registry-scope pairs (14 below, 1 insufficient evidence) whose rule-derived reference carries no independent information.

The disagreement as a sensitivity analysis. Taking each item's plurality grade across the three raters as the reference, the system agrees on only 1 of the 7 literature items (one further item is a three-way plurality tie and cannot be scored). Clinicians graded five of the seven MEDIUM or LOW where the reference is HIGH.

This is a genuine threat to the reference standard, and equally
compatible with the opposite reading — that the clinicians graded leniently — and this study cannot separate the two. With three raters, no adjudicator, and no
demographic or specialty information recorded by the instrument (the rank and years of experience
stated in §2.8 were supplied afterwards in aggregate by the corresponding author;
recruitment by author referral), the panel cannot settle a grade; formal multidisciplinary
adjudication is future work (Supplement S3). Limitation (see §4).

## 4. Discussion

Mingmu screens glaucoma food–drug interactions through three layers, each dataset scored for the
claim it can support. The two safety behaviours, refusing out-of-scope queries and staying
silent on negative controls, did not fail (115 rejection-layer items, 186 negative controls),
but both are conformance tests of designed behaviour (§3.2, §3.3), not evidence of clinical
safety. The 87.6% consistency test (case-level majority) is design conformance: 77.3% on the evidence-anchored
subset and 100% on design-only items. Seven of the 31 external in-registry items are published
case reports, correct 7/7 at case-level majority (32/35 predictions); at n = 7 the comparisons
with graph retrieval and direct LLM answering are not significant (Holm-adjusted p = 1.0 and
0.5), and the difference from keyword retrieval (Holm-adjusted p = 0.047) reflects an
asymmetric benchmark. The 24 registry-scope pairs are exact by construction, with the full
system losing one item to an arbiter downgrade. The external series is no longer claimed to
exceed the internal test; that comparison mixed constructed pairs into the denominator.

Why the rule layer owns grading. In the ablation, rules alone reach 92.70% at case-level
majority (216/233; record-level sensitivity 0.887), the full system 87.55% (204/233; 0.811), and
rule+KG is grading-identical (92.70%); graph-only retrieval (12.7%) and direct LLM (51.8%)
reproduce far fewer rule-derived labels at record level under asymmetric benchmarking (§3.8). The ablation cannot show that rules grade better than retrieval, because
its reference is the rule file; it shows that only the rule layer reproduces the catalogue
deterministically, and rule output equals the pre-arbiter level in 155/155 external predictions.
Externally, the full system reaches 7/7 versus 5/7 rule-only on the seven literature cases — the
arbiter without graph evidence gives 6/7 — unresolvable at
n = 7, but loses one registry-scope item (23/24 versus 24/24 at majority; 105/120 versus 120/120
over five runs). On the 24 catalogue-consistency pairs, retrieval-grounded and direct answering
score 0.325 and 0.150 at record level against a rule-favouring reference; on the seven
literature cases, 0.800 and 0.514 at record level against 0.914. Neither is resolvable at n = 7 or readable as superiority. A silent LOW
on a real interaction is a potential patient event; only deterministic rules with verified
citations are auditable line by line. The LLM drafts and explains but reviews verdicts only
inside a bounded ±1 corridor with an escalation floor; the corridor's two-directional footprint
is recorded rather than tuned away, its internal cost and an external gain confined to seven
cases. The floor was forced by data, when downgrades of patient-factor-escalated HIGH verdicts
collapsed elderly-subgroup accuracy to 8.9%.

Failure analysis as a feature. Table 7 dissects every case-level false negative and false positive
(all 30 case-level majority discordances) with remediation directions. Graph retrieval is wired into the scored pipeline, so graph evidence can
reach the arbiter. Turmeric × tacrolimus exposed the class: the evidence sat in registry notes,
but no flag-catalogue path reached the rule engine, so the system answered LOW where the
literature grades HIGH.

Limitations. Eight follow.

(1) *The internal consistency test is not validation*: its reference labels share the rule
engine's origin.

(2) *The external evidence is a seven-case series with a provisional reference.* Only the 7
published case reports among the 31 in-registry items are external evidence; the other 24 are
registry-scope pairs referenced to catalogue severity. The seven are a selection, not a census
(limitation 3), and one of them, PMID 10994537 (ginkgo × warfarin), carries a HIGH level that
cannot be verified from the material supplied: the record is indexed as a Case Report, but its
abstract carries no case detail and the full text is not openly retrievable (Supplement S3). At
n = 7 (Wilson interval 0.646–1.000) the comparisons with graph retrieval and direct LLM answering
are not significant (Holm-adjusted
p = 1.0 and 0.5), and the difference from keyword retrieval (Holm-adjusted p = 0.047) reflects
an asymmetric benchmark. A blinded second-LLM annotator (GLM-5.3-flash, Zhipu; blind to registry and pipeline; the endpoint of the 2026-10-22 arbitration runs is not recorded, so model independence cannot be assumed; §2.7) agreed exactly on 4/31 and returned UNKNOWN on 24/31; one of the seven
is a remediation case, excluded in sensitivity analysis. No adjudicated reference exists: the
three-clinician panel has no adjudicative authority (author-referred, resident-level, three
years' experience, no adjudicator), and if its plurality grade were the reference the system
would agree on only 1 of 7 literature items (§3.9).

(3) *No independent external cohort beyond these seven cases was identified.* Seven cases were
included in this series, collected from earlier pools; the 2026-10-09 sweep added no case to the
frozen seven, and the series is a selection rather than a systematic census of the literature.
Three further published reports bear on rule-firing pairs but are not part of the seven-case
series. Dong quai × warfarin (PMID 10417036; Pharmacotherapy 1999;19:870-6; indexed as a Case
Report) reports a more than twofold rise in prothrombin time and INR in a 46-year-old woman after
four weeks of concurrent dong quai; the pair is one of the 473, fires `antiplatelet_herb_bleeding`
at HIGH, and meets the four inclusion criteria of the supplementary search (S3 §2.2), but the
sweep did not retrieve it, so it is absent from the seven rather than excluded by a stated
criterion. It cannot be added
retrospectively without changing the seven-item denominator and every derived external estimate,
and no five-run full-system prediction exists for it. For reference, rule_llm was replayed on
2026-12-11 with a live LLM arbiter; arbitration is not bit-reproducible and the endpoint serving
that run was not recorded (S7), so new five-run predictions are not guaranteed
endpoint-comparable. Danshen × aspirin (PMID 43058486; BMC Gastroenterol 2026;26:786; Case Report)
reports a large duodenal-bulb ulcer with an adherent clot in a 68-year-old man on aspirin who
took a danshen extract; the pair is item 3 of the 24 registry-scope pairs and fires the same rule
at HIGH. Its PubMed record was indexed on 2026-11-19/20, after the sweep that built the 24, and
the later supplementary search did not retrieve it either (the PubMed strings targeted
IOP-lowering drugs or Chinese-language records, and the Embase herb arm as executed excluded
danshen); the record does not state the route of administration, so route-based exclusion cannot
be confirmed. It is concordant with the catalogue grade and leaves the 23/24 and 105/120 results
unchanged; what is withdrawn is any implication that no published case report exists for these
pairs (S3; S5 §6). CNKI (46 records), Wanfang (37), VIP (1,357 across four strings; 80 screened)
and Embase (three query sets, 183; 57 screened) were searched, and no
screened record entered the series. Embase also identified one eligible case after the freeze,
St John's wort with cyclosporine (Am J Kidney Dis 2001;38:1105-1107), but it has no five-run
prediction and is reported only as a rule-layer post hoc
check: the deterministic rule `sjw_cyp3a4_pgp_induction` assigns high severity, concordant with
the published loss of cyclosporine activity, and the 31-item estimates are unchanged. CINAHL was
not searchable without a subscription, so this yield bounds what our search reached, not the
domain. A FAERS scan of all 473 pairs is
reported in S10 as an exploratory signal layer (41 signals among 87 evaluable pairs; signal
status unrelated to catalogue severity, Fisher p = 0.56), but spontaneous reports have no
food-exposure field and cannot substitute for an adjudicated cohort.

(4) *Rule coverage is 5.7% of the registry.* Only 35 of 133 food/herb entries carry a mechanism
flag, so the 16 rules reach 473 of 8,246 pairs. Unreached pairs return LOW with confidence 0
internally but are displayed as NOT EVALUATED (no rule fired / not evaluated); the system's
silence on an unreachable pair therefore carries no information, and the evaluated layers
understate the true miss rate in clinical use.

(5) *The corpus caps what baselines can do.* The Chinese content is bibliographic level (75 of
225 chunks are title-only), so comparison with the rule layer is asymmetric, not superiority.

(6) *Confidence is bounded by construction, and the recalibration is not deployed.* It spans
0.000–0.477 on the internal-consistency test (observed maximum; 0.496 across the 1,320 graded
predictions; construction cap 0.525); its raw ECE of 0.680 comes from zero confidence on a
correct no-signal default (525 predictions, 100% correct, 63.0% of absolute error mass under the
midpoint convention: 525/1,165 × |1.0−0.05| / 0.6796) and from a scale whose construction cap is
0.525; the complementary mass share is
37.0%. Excluding those rows re-estimates ECE at 0.458 on the remaining 640 predictions, a 32.6%
marginal drop (0.6796 → 0.4578); the 63.0% share and the 0.458 re-estimate are not additive. The isotonic fit on the earlier four-level score, a
constant-predictor artefact, was retracted; the six-feature logistic recalibration reaches 0.082
but is not deployed, not on the inference path, and not used in any clinical decision.

(7) *The arbiter does not earn its place on present evidence.* Its revisions cost 5.2 points at
case level (6.5 points on the record-level Table 5 figures) on the internal consistency test
(design conformance, limitation 1); all 15 revisions on the 24
catalogue pairs were harmful by construction and cannot count against it; its only gain is on the
seven literature cases (5/7 → 6/7 with the arbiter but no graph evidence, 7/7 for the full
system) at an unresolvable n. Neither direction is established
clinically: rule-only under-grades two published HIGH cases (grapefruit × tacrolimus, ginkgo ×
warfarin) as MEDIUM, and the arbiter changes 4–7 of 31 verdicts between runs (§3.8; Figure 4b). Rule-only
is the configuration behind the deterministic results reported here, chosen for determinism and
vendor independence; it is not the default configuration of the shipped code. SafetyAgentConfig
defaults to use_llm_arbiter=True, the Streamlit demo enables the real-LLM arbiter by default, and
the evaluation scripts set it to False for the rule-only and rule+KG arms, so arbiter-off is an
evaluation setting, not the library default.

(8) *Only a partial comparison with commercial resources was possible, and it is uninformative
about comparative performance.* Micromedex 2.0 (Merative, Drug Interactions) was queried for all
31 items (7 case reports, 24 registry pairs; 2026-12-08/09; per-pair adjudication and the
food-lexicon audit in S9); Lexicomp Drug Interactions (Wolters Kluwer, via UpToDate) was queried
on 2026-12-10 for the same 31 items (30 distinct pairs; S9.7). Answerable in Micromedex: eight
distinct pairs (nine rows; ginger × warfarin appears in both subsets). Lexicomp resolved both
items for 18 of the 30 distinct pairs (S9.7). Where Micromedex lists a
pair (three rows; query_no 2, 3, 5), all three are concordant (3/3; two identical, one a tier
lower in Micromedex; Micromedex Major/Moderate/Minor is aligned ordinally to Mingmu
HIGH/MEDIUM/LOW in S9.1, and the Mingmu level compared here is the case-level majority over the
five runs, not a translation of the Micromedex scale); the other five pairs (six rows) have no
Micromedex record and are not
counted as a miss; the remaining 22 rows were unanswerable. Fifteen pairs
involve a drug with no food-interaction dimension
in Micromedex (clonidine, mannitol, isosorbide), five involve a herb absent from its lexicon,
and two could not be resolved. Only 6 of 133 catalogue items (4.51%) have a standalone
whole-entity lexicon entry, so 372 of 8,246 combinations (6 × 62; 4.51%) pair a drug with a food
that is itself indexed at that whole-entity level; this is the narrowest reading, not an upper
bound, and none of the nine answerable rows falls within it. Counting the 33 items with any
indexable entry (6 whole-entity, 11 preparation-only, 16 combination-only) gives up to 2,046
combinations (33 × 62; 24.8%). A two-drug lookup alone returns a false negative for grapefruit–tacrolimus, because the pair
is listed in the tacrolimus drug–food table, not as a grapefruit herb entry; literal string
collisions (kale/Kaletra, mint/Mintuss) were excluded. Absence is treated as a coverage fact,
never as a missed interaction; the comparison supports no superiority claim. Natural Medicines
was not accessible and was not compared, so of the three resources named by the reviewers only
Micromedex and Lexicomp were completed; "reported in full" is not extended to the third.

Four caveats. Robustness spans five deformation types, not all typo space. The graph index
predates the final turmeric rule and was not rebuilt; it supplies evidence text, not grades, and
the 155/155 identity shows staleness cannot alter grading logic. The three baseline arms in the
main evaluation file (baseline_predictions.jsonl; 2,670 rows per method, 8,010 non-full rows)
are an earlier frozen run (2026-10-08/09) on the retired DeepSeek-v4.1-flash
Command Code gateway (version identifiers in Supplement S7); the 31-case external baseline rows
and the arbiter/full-system runs are later (2026-10-22), and their endpoint is not recorded in
the prediction files, so no single-endpoint
statement is made. The frozen prediction files, not a live endpoint, are the reproducibility
record, so cross-vendor stability is untested, although the grading rule layer is vendor-free
and deterministic. Patient-factor
coverage depends on complete front-end capture, stated not assumed.

Deployment and outlook. The system is for research use only, not cleared for clinical
deployment. The roadmap is catalogue extension for mechanism gaps of the kind the turmeric case
exposed (that case is remediated, §3.8), external-series growth toward a powered sample with dual
annotation, non-English literature expansion, confidence reformulation, and panel observations.
The four-semantics evaluation
geometry is reusable for LLM-augmented clinical tools.

Generalizability boundaries. The scope is narrow: adult Chinese-context patients on
Western-style glaucoma topical therapy, co-exposed to items in a Chinese pharmacopoeia
diet-therapy catalogue. Nothing supports extension to other ethnomedical traditions, non-Chinese
herbal classifications, specific Chinese-market formulations, pediatric or pregnant populations
(only four patient factors are modelled), or non-glaucoma ophthalmic therapy. US label logic
applied to Chinese prescribing is an undeclared transfer, and patient-facing deployment depends
on the first mile this paper could not close: patients disclosing supplement use to their
ophthalmologist.

## 5. Conclusions

Mingmu is a research prototype for ophthalmic food–drug interaction screening, built so that every verdict can be traced: a small audited rule layer holds the grade, risk-guided retrieval supplies citable evidence, and an LLM may revise the level only within a bounded corridor. In the evaluated layers it produced no out-of-scope grading and no alert on the 186 matched negative controls, and it reproduced its design reference on the internal consistency test; the only external evidence is a seven-case literature-derived series and the reference standard remains provisional, so this evidence cannot support a comparative claim between methods or against existing resources. Its present contribution is therefore a traceable screening architecture and a reusable evaluation design for clinical tools whose reference labels are provisional — not a validated clinical product. Clinical deployment will require prospective evaluation against an adjudicated reference standard, an independent external cohort, and a complete comparison with established interaction databases. The rule catalogue, frozen predictions and evaluation harness are released so that the work can be reproduced and extended.

## Ethics statement

Ethical approval was not required for the studies involving humans because the study used only publicly available secondary data — published case reports, public drug labels, clinical practice guideline text and a publicly documented food–herb catalogue — and involved no patients, no patient-level data, no human tissue and no clinical intervention. Secondary analysis of published data does not constitute human-subjects research under the Declaration of Helsinki or the Chinese Measures for Ethical Review of Life Science and Medical Research Involving Humans, so ethical review was not required. The only human involvement was a professional-opinion exercise: three licensed clinicians recruited by author referral rated 20 hypothetical, non-patient advice vignettes and 12 open-book grading items (seven published cases and five catalogue-derived combinations) without patient data; this also does not constitute human-subjects research. The study was conducted in accordance with local legislation and institutional requirements. Written informed consent for participation was not required because no identifiable personal data were analysed or published: the instrument's one identity field, a free-text name used only to distinguish and resume responses, was not used in the analysis, responses are reported under the codes A–C, and no name, contact detail or other identifier is published. All three were resident-level physicians with three years' clinical experience (rank and years summarised and supplied by the corresponding author after the study), and no sub-specialty differentiation was recorded; these are reported only in aggregate.

## Data availability statement

The frozen artefacts underlying the headline numbers in this article are supplied with the submission as a reviewer package: the rule catalogue and its citation mapping, the arbiter prompt, the prediction files, the scoring and audit code, and the de-identified case lists with PMIDs. A manifest gives the file inventory, a SHA-256 digest of every file and the commands needed to recompute the headline numbers. The package is delivered as the release archive `mingmu-release-artefacts-2026-12-10.zip`; its `configs/rules.yaml` is the delivered 16-rule / 41-citation form (SHA-256 `aea7e227`), and the archive also carries the evaluated 16-rule / 38-citation bytes used for the 2026-10-22 runs. The development pipeline (registries, corpus and index builders, evaluation harness, figure and table generators) is present in the public repository, but at the earlier 38-citation snapshot; the release archive is the delivered record. Third-party label and guideline text remains under the terms of the original sources. The public repository at https://github.com/wangguoqing932/mingmu stands at commit `d5579a2` (origin/main, 2026-12-09), the latest commit of the two-commit public orphan snapshot; the snapshot carries the earlier 38-citation rule form (SHA-256 `7db0ef18`) and does not contain the delivered 2026-12-11 tree. The local build head `e9a0b9d` is neither pushed nor an ancestor of origin/main, and repository visibility was not independently verified. The release archive includes a provenance note (`PROVENANCE.md`) that maps the commit identifiers cited in the supplementary provenance table (Supplement S7) to the delivered tree and records what the archive excludes. Code is released under the MIT licence; data, frozen outputs and documentation under CC BY 4.0.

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
Architecture. Queries resolve against 133 food/herb entries and 62 drugs (55 ophthalmic, 7 oral);
unregistered entities return UNKNOWN (1). The rule engine (16 rules, 41 citations) owns the grade
(2); retrieval supplies evidence only (lower layer); the arbiter moves the level at most one grade, never
HIGH to LOW (3); reports carry the grade, rule IDs, evidence chunks and the chain (4). Schematic; no
statistics.

---

**Figure 2. A worked example: screening report and five-stage trace.**
(a) The report as displayed for ginkgo biloba × warfarin with no patient factors: final level
HIGH, confidence 0.283, one fired rule (ginkgo–anticoagulant bleeding, baseline MEDIUM), five
evidence chunks (two from the knowledge graph, grades B/C), and the rule-to-arbiter chain.
(b) The same case through Query → Rule layer → Evidence → LLM arbiter → Report; the arbiter
raises MEDIUM to HIGH by one grade, an upgrade reproduced in four of five runs. Reference level
HIGH (literature case, PMID 10994537); the rule-only output would be MEDIUM. That HIGH reference
cannot be verified from the material supplied: the record is indexed as a Case Report, but its
abstract carries no case detail and the full text is not openly retrievable (§3.8; Supplement S3).

---

**Figure 3. Evaluation layers differ by an order of magnitude in size and meaning, so pooled accuracy is meaningless.**
(a) Cases per layer: development 321, internal consistency 233, negative controls 186, rejection
115, external series 31 (7 case reports + 24 registry-scope pairs). (b) Reference-grade shares
(HIGH/MEDIUM/LOW): development 19/27/54%, consistency 23/23/55%, external 48/52/0%; the
negative-control and rejection layers carry no risk grade by design.

---

**Figure 4. The arbiter changes one prediction in six and never leaves the ±1 corridor.**
(a) Rule level (rows) versus final level (columns), 155 predictions: 6 HIGH→MEDIUM, 11
MEDIUM→LOW, 9 MEDIUM→HIGH; none above HIGH or ungraded. (b) Cases changed per run (4, 7, 6, 4, 5
of 31; mean 5.2), source of the 0.806–0.935 spread.

---

**Figure 5. Mingmu and three baselines on the internal consistency test and external in-registry series, subsets shown separately.**
(a) Record-level high-risk sensitivity (mean ± SD, five seeds) on the internal consistency test (n = 233) and
external series (31 × 5 runs). (b) Confusion matrix, full system, five runs pooled (n = 155; record level): rows
reference, columns predicted; diagonal exact agreement 137/155, all off-diagonal mass a downgrade,
never a false HIGH. (c) Exact four-level accuracy on 7 published case reports (orange; 35
predictions; literature-derived) and 24 registry-scope pairs (blue; 120 predictions;
catalogue-derived, not externally verified). (d) Run-to-run stability: dots, five runs; diamond,
their mean. Statistics: exact McNemar on case-level five-seed majority with Holm correction; Wilson
intervals for small subsets.

---

**Figure 6. Predicted-level composition of each method on the external in-registry series.**
Shares of 155 predictions graded HIGH, MEDIUM, LOW or UNKNOWN (reference: 75 HIGH, 80 MEDIUM). The
full system stays graded (68/76/11/0); direct LLM answering emits 82 LOW; graph and keyword
retrieval abstain on 66 and 122. Pooled for transparency only; §3.8 reports the subsets separately.

---

## References

1 Weinreb RN, Aung T, Medeiros FA. The pathophysiology and treatment of glaucoma: a review. JAMA 2014; 311: 1901–11. doi: 10.1001/jama.2014.3192
2 Quigley HA, Broman AT. The number of people with glaucoma worldwide in 2010 and 2020. Br J Ophthalmol 2006; 90: 262–7. doi: 10.1136/bjo.2005.081224
3 Tham YC, Li X, Wong TY, Quigley HA, Aung T, Cheng CY. Global prevalence of glaucoma and projections of glaucoma burden through 2040: a systematic review and meta-analysis. Ophthalmology 2014; 121: 2081–90. doi: 10.1016/j.ophtha.2014.05.013
4 Bourne R, Steinmetz JD, Flaxman S, Briant PS, Taylor HR, Resnikoff S, et al. Trends in prevalence of blindness and distance and near vision impairment over 30 years: an analysis for the Global Burden of Disease Study. Lancet Glob Health 2021; 9: e130–43. doi: 10.1016/S2214-109X(20)30425-3
5 Tapply I, Broadway DC. Improving adherence to topical medication in patients with glaucoma. Patient Prefer Adherence 2021; 15: 1477–89. doi: 10.2147/ppa.s264926
6 Won CS, Oberlies NH, Paine MF. Mechanisms underlying food–drug interactions: inhibition of intestinal metabolism and transport. Pharmacol Ther 2012; 136: 186–201. doi: 10.1016/j.pharmthera.2012.08.001
7 Bailey DG, Dresser G, Arnold JMO. Grapefruit–medication interactions: forbidden fruit or avoidable consequences? CMAJ 2013; 185: 309–16. doi: 10.1503/cmaj.120951
8 Izzo AA, Ernst E. Interactions between herbal medicines and prescribed drugs: an updated systematic review. Drugs 2009; 69: 1777–98. doi: 10.2165/11317010-000000000-00000
9 Posadzki P, Watson L, Ernst E. Herb–drug interactions: an overview of systematic reviews. Br J Clin Pharmacol 2013; 75: 603–18. doi: 10.1111/j.1365-2125.2012.04350.x
10 Mannel M. Drug interactions with St John's wort: mechanisms and clinical implications. Drug Saf 2004; 27: 773–97. doi: 10.2165/00002018-200427110-00003
11 Coon JT, Ernst E. Panax ginseng: a systematic review of adverse effects and drug interactions. Drug Saf 2002; 25: 323–44. doi: 10.2165/00002018-200225050-00003
12 Albassam A, Markowitz J. An appraisal of drug-drug interactions with green tea (Camellia sinensis). Planta Med 2017; 83: 496–508. doi: 10.1055/s-0043-100934
13 Martins A, Costa F, Maia E, Praça I, Lages M, Pontes C, et al. Reducing herb–drug interaction risks: a clinical decision support system for community pharmacy. JMIR Preprints [Preprint] 2023. doi: 10.2196/preprints.47649
14 Martins A, Maia E, Praça I. Herb–drug interactions: a holistic decision support system in healthcare. In: 2022 IEEE International Conference on E-health Networking, Application & Services (HealthCom); 2022. p. 1–6. doi: 10.1109/healthcom54947.2022.9982729
15 Azhar F, Huor B, Yan BH, Li CG, Münch G, Zhou X. Systematic developments of evidence-based Chinese herb–drug interaction monographs for a clinical decision-support database. Evid Based Chin Med Technol Assess 2026; 2: 9570040. doi: 10.26599/ecmta.2026.9570040
16 Muylle KM, Gentens K, Dupont AG, Cornu P. Evaluation of an optimized context-aware clinical decision support system for drug-drug interaction screening. Int J Med Inform 2021; 148: 104393. doi: 10.1016/j.ijmedinf.2021.104393
17 Wishart DS, Feunang YD, Guo AC, Lo EJ, Marcu A, Grant JR, et al. DrugBank 5.0: a major update to the DrugBank database for 2018. Nucleic Acids Res 2018; 46: D1074–82. doi: 10.1093/nar/gkx1037
18 Tian Y, Yi J, Wang N, Wu C, Peng J, Liu S, et al. DDInter 2.0: an enhanced drug interaction resource with expanded data coverage, new interaction types, and improved user interface. Nucleic Acids Res 2025; 53: D1356–62. doi: 10.1093/nar/gkae726
19 van der Sijs H, Aarts J, Vulto A, Berg M. Overriding of drug safety alerts in computerized physician order entry. J Am Med Inform Assoc 2006; 13: 138–47. doi: 10.1197/jamia.M1809
20 Bates DW, Kuperman GJ, Wang S, Gandhi T, Kittler A, Volk L, et al. Ten commandments for effective clinical decision support: making the practice of evidence-based medicine a reality. J Am Med Inform Assoc 2003; 10: 523–30. doi: 10.1197/jamia.M1370
21 Roshanov PS, Fernandes N, Wilczynski JM, Hemens BJ, You JJ, Handler SM, et al. Features of effective computerised clinical decision support systems: meta-regression of 162 randomised trials. BMJ 2013; 346: f657. doi: 10.1136/bmj.f657
22 Kawamoto K, Houlihan CA, Balas EA, Lobach DF. Improving clinical practice using clinical decision support systems: a systematic review of trials to identify features critical to success. BMJ 2005; 330: 765. doi: 10.1136/bmj.38398.500764.8F
23 Bright TJ, Wong A, Dhurjati R, Bristow E, Bastian L, Coeytaux RR, et al. Effect of clinical decision-support systems: a systematic review. Ann Intern Med 2012; 157: 29–43. doi: 10.7326/0003-4819-157-1-201207030-00450
24 Kouri A, Yamada J, Lam Shin Cheung J, Van de Velde S, Gupta S. Do providers use computerized clinical decision support systems? A systematic review and meta-regression of clinical decision support uptake. Implement Sci 2022; 17: 21. doi: 10.1186/s13012-022-01199-3
25 Sutton RT, Pincock D, Baumgart DC, Sadowski DC, Fedorak RN, Kroeker KI. An overview of clinical decision support systems: benefits, risks, and strategies for success. NPJ Digit Med 2020; 3: 17. doi: 10.1038/s41746-020-0221-y
26 Thirunavukarasu AJ, Ting DSJ, Elangovan K, Gutierrez L, Tan TF, Ting DSW. Large language models in medicine. Nat Med 2023; 29: 1930–40. doi: 10.1038/s41591-023-02448-8
27 Singhal K, Azizi S, Tu T, Mahdavi SS, Wei J, Chung HW, et al. Large language models encode clinical knowledge. Nature 2023; 620: 172–80. doi: 10.1038/s41586-023-06291-2
28 Lewis P, Perez E, Piktus A, Petroni F, Karpukhin V, Goyal N, et al. Retrieval-augmented generation for knowledge-intensive NLP tasks. arXiv [Preprint] 2020. doi: 10.48550/arXiv.2005.11401
29 Zakka C, Shad R, Chaurasia A, Dalal AR, Kim JL, Moor M, et al. Almanac — retrieval-augmented language models for clinical medicine. NEJM AI 2024; 1. doi: 10.1056/AIoa2300068
30 Ji S, Pan S, Cambria E, Marttinen P, Yu PS. A survey on knowledge graphs: representation, acquisition, and applications. IEEE Trans Neural Netw Learn Syst 2022; 33: 494–514. doi: 10.1109/tnnls.2021.3070843
31 Chandra P, Gaur A, Varma S. Effect of caffeine on the intraocular pressure in patients with primary open angle glaucoma. Clin Ophthalmol 2011; 5: 1623–9. doi: 10.2147/opth.s25291
32 Guo Z, Xia L, Yu Y, Ao T, Huang C. LightRAG: simple and fast retrieval-augmented generation. arXiv [Preprint] 2024. doi: 10.48550/arXiv.2410.05779
33 DeepSeek-AI. DeepSeek-V3 technical report. arXiv [Preprint] 2024. doi: 10.48550/arXiv.2412.19437
34 Wilson EB. Probable inference, the law of succession, and statistical inference. J Am Stat Assoc 1927; 22: 209–12. doi: 10.1080/01621459.1927.10502953
35 McNemar Q. Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika 1947; 12: 153–7. doi: 10.1007/bf02295996
36 Collins GS, Reitsma JB, Altman DG, Moons KGM. Transparent reporting of a multivariable prediction model for individual prognosis or diagnosis (TRIPOD): the TRIPOD statement. BMJ 2015; 350: g7594. doi: 10.1136/bmj.g7594
37 Collins GS, Moons KGM, Dhiman P, Riley RD, Beam AL, Van Calster B, et al. TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ 2024; 385: e078378. doi: 10.1136/bmj-2023-078378
38 Vasey B, Nagendran M, Campbell B, Clifton DA, Collins GS, Denaxas S, et al. Reporting guideline for the early-stage clinical evaluation of decision support systems driven by artificial intelligence: DECIDE-AI. Nat Med 2022; 28: 924–33. doi: 10.1038/s41591-022-01772-9
39 Guo C, Pleiss G, Sun Y, Weinberger KQ. On calibration of modern neural networks. arXiv [Preprint] 2017. doi: 10.48550/arXiv.1706.04599
40 Cohen J. A coefficient of agreement for nominal scales. Educ Psychol Meas 1960; 20: 37–46. doi: 10.1177/001316446002000104
41 Fleiss JL. Measuring nominal scale agreement among many raters. Psychol Bull 1971; 76: 378–82. doi: 10.1037/h0031619
