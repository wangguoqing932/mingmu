# Supplementary S8. TRIPOD+AI and DECIDE-AI compliance checklist

## TRIPOD+AI (Collins et al. 2024, BMJ 2024;385:e078378)

| Item | Section | Status | Notes |
|------|---------|--------|-------|
| 1. Title identifies AI prediction model | Title | ✅ | Title now positions the work as a preliminary evaluation of a research prototype |
| 2. Abstract: structured summary | Abstract | ✅ | Background/Methods/Results/Conclusions, with the three evidence classes named separately (internal consistency, catalogue conformance, literature-derived case series) |
| 3. Supplies/codes: repository available | Data availability statement; §2.9 + `reviewer_package/MANIFEST.md` | ✅ | The code, rule catalogue, frozen predictions and evaluation harness are in the public repository https://github.com/wangguoqing932/mingmu (delivered 2026-12-14 snapshot; 16 rules / 41 citations) and also supplied as `reviewer_package/` with per-file SHA-256 (`reviewer_package/MANIFEST.md`) and `PROVENANCE.md`; the release archive is the same tree |
| 4. Participants: eligibility + setting | §2.5 | ✅ | Four datasets, four provenance types, each stated per layer |
| 5. Outcome: definition + timing | §2.5, §2.5.1 | ✅ | Four scoring semantics matched to provenance; the reference standard per layer is stated in Methods, not deferred |
| 6. Predictors: all candidate predictors | §2.2 | ✅ | **16 rules, 41 verified citations** (30 formally verified + 11 authoritative), shipped file SHA-256 `aea7e227` |
| 7. Sample size | §2.5, §3.5, §3.8 | ✅ | 233 (consistency) + 115 (rejection) + 186 (negative controls) + **31 (external: 7 literature + 24 registry-scope)**; the sparsity of the literature series is measured, not assumed |
| 8. Missing data | §2.3 | ✅ | Bibliographic-level Chinese corpus disclosed with counts |
| 9. Statistical analysis | §2.6 | ✅ | Case-level McNemar with Holm correction; **Wilson score intervals for small-sample proportions** (bootstrap only where n permits) |
| 10. Model specification | §2.1–§2.4 | ✅ | Three-layer architecture fully specified, including the grading/evidence boundary |
| 11. Model performance | §3.1–§3.4, §3.8 | ✅ | Layer-aware metrics with intervals; the external series reported as two subsets throughout |
| 12. Calibration | §3.7 | ⚠️ | **Raw ECE = 0.680** (10 bins, midpoint convention), reported as the headline. The 63.0% figure is the zero-confidence rows' share of absolute error mass under the midpoint convention (525/1,165 × abs(1.0−0.05) / 0.6796); the 525 zero-confidence no-signal predictions are 100% correct. Excluding them, ECE is re-estimated at 0.458 on the remaining 640 predictions, a 32.6% marginal drop (0.6796→0.4578). The 63.0% and 0.458 figures are not additive; the complementary mass share is 37.0%. Confidence is a continuous score, not a four-level ordinal ladder: 19 of the 26 distinct values observed across the 1,320 graded predictions appear on the internal-consistency test, spanning 0.000–0.477 there (the observed maximum; 0.496 across all 1,320; construction cap 0.525, because severity strength caps the product). An isotonic fit was retracted as a constant-predictor artefact (ECE 0.027, uninformative). A six-feature logistic recalibration reaches 0.082 (all 1,165 internal-test predictions) but is **archived for reporting only; not deployed and not used in any clinical decision**. The development set (321 cases) shares 79 food–drug pairs with the 233-vignette test (89 cases, 445 predictions) and 15 of the 31 external items; by overlap, raw ECE falls from 0.453 to 0.129 on the 445 overlapping predictions and from 0.819 to 0.053 on the 720 predictions from the 144 non-overlapping cases. Any calibration figure carried in an earlier draft of this checklist is superseded, historical only, and is not a result of the present evaluation |
| 13. Model presentation | §4 + figure legends | ✅ | Full arbitration chain + numbered evidence blocks; figure numbers are carried by the legend and file name — the images themselves carry no number badge (panel letters only) |
| 14. Reusable code | `reviewer_package/` + REPRODUCIBILITY.md | ⚠️ | Scoring and audit scripts plus frozen predictions supplied; the LLM endpoints are not fully recorded, so the frozen files are the reproducibility record |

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
| 8. Fairness | §3.1 | ⚠️ | Only the elderly subgroup was examined (18 cases, 100% case-level conformance versus 86.5% in the general subgroup). This is configuration-dependent: under the rule-only evaluation configuration the elderly subgroup is 16/18 (88.9%) versus 200/215 (93.0%) in the general subgroup; the patient-factor-escalated HIGHs — not the subgroup as a whole — are the stable graded part. No sex, ethnicity, comorbidity or site subgroup was analysed. Because baseline comparisons run under asymmetric benchmarking, the layer gaps are not read as a fairness claim |
| 9. Safeguards | §2.4 | ✅ | Escalation floor, scope gate, ±1 corridor, HIGH→LOW prohibition; negative-control specificity 1.00 by construction (zero rule signals in all 930 predictions) |
| 10. Reference standard | §2.5.1 + Supplement S3 | ❌ | **No adjudicated reference standard.** Three non-adjudicating mechanisms (literature-derived grades, blinded LLM annotation, advisory panel); uncertainties reported (Wilson, κ, disagreement counts); formal adjudication specified as required future work |
| 11. Uncertainty of the reference | §2.5.1, §3.5, §3.9 | ✅ | Wilson intervals replace the degenerate bootstrap; 16/21 clinician judgements below the literature grade (76.2%; 2 further answers recorded as insufficient evidence) reported with the sensitivity analysis (system agrees on 1/7 under clinician plurality) |
| 12. Failure analysis | §3.1, §3.8, Table 5 | ✅ | Every case-level discordance dissected with root cause and remediation direction (30 rows = 29 internal + 1 registry-scope) |

## What is still open

| Item | Why | Where acknowledged |
|---|---|---|
| Adjudicated reference standard | Needs ethics review, a multidisciplinary panel and two Delphi rounds | §2.5.1; §4; Supplement S3 |
| Independent external cohort | No ready-made source was located: 7 cases were included in this series; CNKI, Wanfang, VIP and Embase were searched with no case added to the frozen series; two further reports that meet the series' inclusion criteria are disclosed in Supplement S3 — PMID 10417036 (dong quai × warfarin, *Pharmacotherapy* 1999, never retrieved by the pools used to build the series) and PMID 43058486 (danshen × aspirin, PubMed-indexed 2026-11-20, after the series was frozen); neither is counted in the literature-derived series: the dong quai × warfarin pair has no five-run full-system prediction: rule_llm was replayed on 2026-12-11 with a live LLM arbiter, but arbitration is not bit-reproducible and the endpoint serving that run was not recorded (S7), so new five-run predictions are not guaranteed endpoint-comparable; the danshen × aspirin pair is already item 3 of the 24 catalogue-derived items, so it cannot become a literature-derived reference without changing the series definition. One further eligible Embase case (St John's wort × cyclosporine) was reported only as a rule-layer post hoc check because no five-run prediction exists, and CINAHL was not searched (no subscription) | §3.5; §4 limitation (3); Supplement S3 §2.2–2.3 |
| Prospective / deployment evaluation | Out of scope for this study | §4; §5 |
| Reader study | Not performed | Supplement S3 (DECIDE-AI item 7) |
