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
[POOL-lightrag] knowledge graph of 1,867 nodes and 2,342 edges, with entity and relation
extraction by DeepSeek-v4.1 [POOL-deepseek] and reasoning disabled; embeddings came from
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
technical report for the preceding V3 generation [POOL-deepseek].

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
(n = 233 consistency layer; n = 31 external series) [POOL-mcnemar] with Holm correction,
repeated runs not counted as independent. Point estimates carry 95% percentile bootstrap
intervals (1,000 resamples over cases) where counts support resampling; **Wilson score
intervals** cover the small-sample external subsets (§2.5.1). Reporting follows TRIPOD+AI and
DECIDE-AI [POOL-tripod-ai][POOL-decide-ai]. Robustness probes use five query-template
paraphrases, character-level noise and three supplementary deformation types, accepting accuracy
drops ≤0.05 and zero dangerous wrong-entity gradings. Calibration is raw expected calibration
error (ECE, 10 bins) [POOL-calibration]; an isotonic fit was retracted, and calibration was
rebuilt as a six-feature cross-validated logistic model (0.680 → 0.082, §3.7), archived under a
clinical-use prohibition.

## 2.7 LLM annotator agreement

No formal expert panel was available, so a second LLM (GLM-5.3-flash, Zhipu; a different vendor
from the DeepSeek arbiter, though training-data independence between the two Chinese-web-corpus
vendors is unverified) acted as a blinded annotator, seeing only case abstracts, and graded the
31 case-series items and 61 rejection-layer items. Agreement is Cohen's κ [POOL-kappa]; §2.5.1 states how disagreement enters the uncertainty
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