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
