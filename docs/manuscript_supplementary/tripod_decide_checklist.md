# Supplementary S8. TRIPOD+AI and DECIDE-AI compliance checklist

## TRIPOD+AI (Collins et al. 2024, BMJ 2024;385:e078378)

| Item | Section | Status | Notes |
|------|---------|--------|-------|
| 1. Title identifies AI prediction model | Title | ✅ | Title now positions the work as a preliminary evaluation of a research prototype |
| 2. Abstract: structured summary | Abstract | ✅ | Background/Methods/Results/Conclusions, with the three evidence classes named separately (internal consistency, catalogue conformance, literature-derived case series) |
| 3. Supplies/codes: repository available | §2.9 + `reviewer_package/MANIFEST.md` | ⚠️ | No public repository; frozen artefacts supplied as `reviewer_package/` with per-file SHA-256 and pinned commit. A public deposit will follow acceptance |
| 4. Participants: eligibility + setting | §2.5 | ✅ | Four datasets, four provenance types, each stated per layer |
| 5. Outcome: definition + timing | §2.5, §2.5.1 | ✅ | Four scoring semantics matched to provenance; the reference standard per layer is stated in Methods, not deferred |
| 6. Predictors: all candidate predictors | §2.2 | ✅ | **16 rules, 38 verified citations** (27 formally verified + 11 authoritative), shipped file SHA-256 `9ea0bd41` |
| 7. Sample size | §2.5, §3.5, §3.8 | ✅ | 233 (consistency) + 115 (rejection) + 186 (negative controls) + **31 (external: 7 literature + 24 registry-scope)**; the sparsity of the literature series is measured, not assumed |
| 8. Missing data | §2.3 | ✅ | Bibliographic-level Chinese corpus disclosed with counts |
| 9. Statistical analysis | §2.6 | ✅ | Case-level McNemar with Holm correction; **Wilson score intervals for small-sample proportions** (bootstrap only where n permits) |
| 10. Model specification | §2.1–§2.4 | ✅ | Three-layer architecture fully specified, including the grading/evidence boundary |
| 11. Model performance | §3.1–§3.4, §3.8 | ✅ | Layer-aware metrics with intervals; the external series reported as two subsets throughout |
| 12. Calibration | §3.7 | ⚠️ | **Raw ECE = 0.680** (10 bins, midpoint convention), reported as the headline. Dominated by 525 zero-confidence no-signal predictions that are 100% correct and contribute 63.0% of the ECE; excluding them, ECE = 0.458. Confidence is a continuous score (19 distinct values, 0.000–0.477), not a four-level ordinal ladder. An isotonic fit was retracted as a constant-predictor artefact (ECE 0.027, uninformative). A six-feature logistic recalibration reaches 0.082 but is **archived for reporting only; not deployed and not used in any clinical decision**. Any calibration figure carried in an earlier (v2.3) version of this checklist is superseded, historical only, and is not a result of the present evaluation |
| 13. Model presentation | §4 + figure legends | ✅ | Full arbitration chain + numbered evidence blocks; each figure carries its number in the canvas |
| 14. Reusable code | `reviewer_package/` + REPRODUCIBILITY.md | ⚠️ | Scoring and audit scripts plus frozen predictions supplied; the LLM gateway has been retired, so the frozen files are the reproducibility record |

## DECIDE-AI (Vasey et al. 2022, Nat Med)

| Item | Section | Status | Notes |
|------|---------|--------|-------|
| 1. Care context | §1, §2.1 | ✅ | Glaucoma pharmacotherapy, Chinese medicinal-food context |
| 2. Model output | §2.1 | ✅ | Four-level grade + structured report with rule IDs, evidence chunks, arbitration chain |
| 3. Model role | §1, §5 | ✅ | Screening aid, research prototype, not cleared for clinical deployment |
| 4. Pre-intervention | §2.5, §2.5.1 | ⚠️ | Retrospective and literature-based. The reference level of each layer is stated together with its provenance and what it cannot support; no layer supplies an adjudicated standard (row 10), so agreement is reported as conformance, not as clinical accuracy |
| 5. Post-intervention | — | ❌ | No prospective or deployment data. The calibration exports are archived for reporting only; not deployed and not used in any clinical decision. Stated as a limitation |
| 6. Fidelity | §2.6, §2.4 | ✅ | Five runs; the rule layer is deterministic and replays identically (rule-derived level equals the pre-arbiter level in 155/155 external predictions); the arbitration endpoint is **not** bit-reproducible and is reported as a five-run distribution spanning 0.806–0.935 on the 31-item series |
| 7. Human–AI interaction | §2.8, §3.9 | ⚠️ | No reader study and no decision-making endpoint. An interactive application exists but was not evaluated with users; the three-clinician advisory panel assessed advice endorsement and independent grading only, and its disagreement with the literature grades is not adjudicated (row 11) |
| 8. Fairness | §3.1 | ⚠️ | Only the elderly subgroup was examined (18 cases, 100% case-level conformance versus 86.5% in the general subgroup); no sex, ethnicity, comorbidity or site subgroup was analysed. Because baseline comparisons run under asymmetric benchmarking, the layer gaps are not read as a fairness claim |
| 9. Safeguards | §2.4 | ✅ | Escalation floor, scope gate, ±1 corridor, HIGH→LOW prohibition; negative-control specificity 1.00 by construction (zero rule signals in all 930 predictions) |
| 10. Reference standard | §2.5.1 + Supplement S3 | ❌ | **No adjudicated reference standard.** Three non-adjudicating mechanisms (literature-derived grades, blinded LLM annotation, advisory panel); uncertainties reported (Wilson, κ, disagreement counts); formal adjudication specified as required future work |
| 11. Uncertainty of the reference | §2.5.1, §3.5, §3.9 | ✅ | Wilson intervals replace the degenerate bootstrap; 18/21 clinician judgements below the literature grade reported with the sensitivity analysis (system agrees on 1/7 under clinician plurality) |
| 12. Failure analysis | §3.8, Table 4 | ✅ | Every case-level discordance dissected with root cause and remediation direction (30 rows = 29 internal + 1 registry-scope) |

## What is still open

| Item | Why | Where acknowledged |
|---|---|---|
| Adjudicated reference standard | Needs ethics review, a multidisciplinary panel and two Delphi rounds | §2.5.1; §4; Supplement S3 |
| Independent external cohort | No source exists; sparsity measured across all 473 rule-firing combinations | §3.5; §4 |
| Prospective / deployment evaluation | Out of scope for this study | §4; §5 |
| Reader study | Not performed | Supplement S3 (DECIDE-AI item 7) |
| Public code repository | Author decision pending; frozen artefacts supplied instead | Data availability statement |
