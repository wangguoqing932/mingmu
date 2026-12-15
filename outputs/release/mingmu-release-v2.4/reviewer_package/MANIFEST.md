# Reviewer package — Mingmu

**Purpose.** Frozen artefacts behind the manuscript's reported numbers, supplied so that
the evaluation can be inspected without a live LLM-arbiter endpoint (the LLM-arbiter
endpoint was not recorded for either vintage; S7). The frozen five-run full-system
outputs are the 2026-10-22 series; the 2026-12-11 artefacts are a separate
`rule_only` / `rule_kg` / `rule_llm` replay under the delivered rule form.

**Assembled:** 2026-12-16　**Repository state:** delivered 2026-12-14 snapshot (public repository https://github.com/wangguoqing932/mingmu, branch main)

## How the numbers were produced

1. `rules/rules_shipped.yaml` is the delivered rule file (16 rules, 41 citations, SHA-256
   prefix `aea7e227`). Its logic and severity are identical to the evaluated form
   (`9ea0bd41`, preserved in git history), but no single rule form produced every
   scored result in the paper:
   - `9ea0bd41` (evaluated form): the 2026-10-22 full system on all four evaluation
     layers (intval, negative controls, rejection, inscope) and the three inscope
     baseline arms (`lightrag`/`naive_rag`/`pure_llm`);
   - `7d4e9406` (v2.1 baseline run vintage): the 2026-10-08/09 baseline rows on
     intval, negative controls and rejection (`lightrag`/`naive_rag`/`pure_llm`,
     2,670 rows each) and, in the ablation, the intval `kg_only`/`llm_only` arms;
   - `aea7e227` (delivered form): the 2026-12-11 `rule_only`/`rule_kg`/`rule_llm` replay
     behind Table 4. Replaying the 31 external cases on the delivered form gives the same
     fired rules and levels as the evaluated form.
2. `predictions/` holds the raw per-item outputs, five runs per external item.
3. `scoring/audit_claims_vs_artifacts.py` recomputes the manuscript values it lists
   from those files (77 checks, exit 0), including the confidence distribution.
4. `scoring/derive_canonical_numbers.py` derives the revision's reported numbers it
   lists (ECE decomposition, confidence maxima/cap, arbiter net-effect table) and is the
   generator of `docs/review_2026_12/CANONICAL_NUMBERS.json/.md`.
5. `prompts/arbiter_system.txt` and `prompts/arbiter_user_template.txt` are the prompt text
   run in the 2026-10-22 evaluation (commit `62be456`). The delivered source (2026-12-11)
   rewords item 5 of the system prompt to state the escalation floor conditionally and
   adds an 【升级硬底线】 line to the user message; the code already intercepted every
   downgrade of an escalation-backed HIGH (`[arbiter_floor]`), so the evaluated predictions
   and the delivered code share the same safeguard. The delivered text is in the release
   archive (`src/mingmu_agent/safety_agent.py`, lines 98 and 126) and in the public
   snapshot. The evaluated prompts are kept here because they produced the frozen
   predictions; the delivered text additionally states the escalation floor in the prompt
   itself.

Reproduce, from the root of the deposited release archive (the directory containing
`reviewer_package/`, `scripts/` and `outputs/`):

```
python -X utf8 scripts/verify_reviewer_manifest.py
python -X utf8 scripts/audit_claims_vs_artifacts.py
python -X utf8 scripts/derive_canonical_numbers.py
```

`scoring/gate_review_revision.py` is the 117-check build-time gate. It reads the manuscript
source and the full supplementary set, so it runs in the source repository, not from the
package alone.

## Reproducibility, stated precisely

- The **rule layer is deterministic** and replays bit-identically on the shipped file.
- The **arbitration endpoint is not bit-reproducible.** External results are therefore
  reported as per-case majority over five independent runs, with the per-run spread
  disclosed (0.806–0.935). We do not claim bit-level reproducibility of the full system.
- The LLM-arbiter endpoint was not recorded for either vintage (S7): the 2026-10-22
  full-system five-run series or the 2026-12-11 `rule_only` / `rule_kg` / `rule_llm`
  replay. The frozen files, not a live endpoint, are the reproducibility record.

## Manifest

Coverage: 56 package files are listed below. `MANIFEST.md` itself is the only file not listed; the build checks that every other file is present and that no listed path is missing.

| File | Size (bytes) | SHA-256 | What it is |
|---|---|---|---|
| `rules/rules_shipped.yaml` | 22,375 | `aea7e227bc0e57e4…` | The delivered rule file (16 rules, 41 citations); logic and severity are identical to the evaluated form and replaying the 31 external cases gives the same fired rules and levels. |
| `rules/configs_rules.yaml` | 21,435 | `9ea0bd41e94bfe49…` | The evaluated rule form (16 rules, SHA-256 9ea0bd41, 21,435 B): it produced the 2026-10-22 LLM-scored results — the full system on all four evaluation layers and the three inscope baseline arms (lightrag/naive_rag/pure_llm). It did not produce the 2026-10-08/09 baseline rows (v2.1 baseline run vintage, 7d4e9406) or the 2026-12-11 rule-arm replay (delivered form aea7e227). The delivered form adds two human citations and the turmeric case report; logic and severity are identical. |
| `rules/snapshot_rules_353431ee.yaml` | 16,327 | `353431ee5f7ce530…` | Archived prior snapshot; differs from the shipped file only by the turmeric rule and citation metadata. |
| `rules/snapshot_rules_7d4e9406.yaml` | 15,638 | `7d4e9406cb2b9362…` | Baseline run vintage for the 2026-10-08/09 baseline rows on intval, negative controls and rejection (lightrag/naive_rag/pure_llm, 2,670 rows each) and, in the ablation, the intval kg_only/llm_only arms; otherwise archived. |
| `rules/registry_food_herb_133.csv` | 12,131 | `9457ce1a0374a8b6…` | Food/herb registry: 133 entries; the flags column is what the rule engine matches on. |
| `rules/registry_ophthalmic_drugs_62.csv` | 9,626 | `33256b50f336c7c9…` | Ophthalmic drug registry: 62 entries, 38 class labels, route and mechanism flags. |
| `prompts/arbiter_system.txt` | 977 | `52d0dde527c1c123…` | Arbiter system prompt as run in the 2026-10-22 evaluation; matches src/mingmu_agent/safety_agent.py at commit 62be456. The delivered source (2026-12-11) rewords item 5 to state the escalation floor conditionally; the code already intercepted every downgrade of an escalation-backed HIGH. Kept as the evaluated text for reproducibility. The delivered text is in the delivered source (`src/mingmu_agent/safety_agent.py`, lines 98 and 126) and in the public snapshot. |
| `prompts/arbiter_user_template.txt` | 1,228 | `1c2c904cf0eb935d…` | Arbiter user-message template as run in the 2026-10-22 evaluation (the f-string of commit 62be456); it does not carry the 【升级硬底线】 line added to the delivered source on 2026-12-11. Kept as the evaluated text for reproducibility. |
| `prompts/annotator_system.txt` | 501 | `11763a070ea7a5c5…` | Blinded annotator system prompt (annotator documented as GLM-5.3-flash; the arbiter endpoint is not recorded, so annotator–arbiter model independence cannot be assumed — project record, unverified; S7), extracted from scripts/run_llm_annotator_agreement.py. |
| `prompts/annotator_user_template.txt` | 237 | `fe7d2bc6d161677f…` | Blinded annotator user-message template (abstract-only input), extracted verbatim. |
| `predictions/inscope31_full_multirun.jsonl` | 134,214 | `8356ecce21d18a28…` | Full system on the external in-registry series: 31 items x 5 runs = 155 predictions, with gold level, rule level before arbitration, final level, signals fired and graph-evidence count. |
| `predictions/inscope31_full_multirun_summary.json` | 1,094 | `05b24c2f11acee57…` | Run summary for the 155 full-system predictions: 14 keys (protocol, evaluated rules 9ea0bd41, per-run accuracy and spread 0.8065-0.9355, 30/31 case-level majority, pooled n=155, pooled accuracy and sensitivity, and the arbiter-instability note). |
| `predictions/inscope31_baselines.jsonl` | 335,335 | `ff3cd3e4d7b0d352…` | Baselines on the same 31 items x 5 runs: graph RAG, keyword RAG, direct LLM, rule-only, rule+KG. |
| `predictions/baseline_predictions.jsonl` | 8,882,236 | `c7e9ff4b462fe07a…` | All 10,835 evaluation predictions across the four layers (intval, negval, layer1, inscope). |
| `predictions/inscope_split_metrics.json` | 17,440 | `27128ff1c622bf38…` | Per-subset metrics, including the 7-literature / 24-registry-scope split used throughout. `under` counts predictions ranked below the reference on UNKNOWN < LOW < MEDIUM < HIGH, so abstentions enter the numerator; `under_excluding_unknown` is retained for audit. `case_majority_wilson95` is the Wilson score interval reported in §2.5.1 (7/7 0.646-1.000, 23/24 0.798-0.993, 30/31 0.838-0.994). `ci95` is retained for audit only and is marked deprecated: its 2,000-resample percentile bootstrap is degenerate at saturated proportions and is a different pipeline from the 1,000-resample bootstrap over cases in §2.6. |
| `predictions/dev_calibration_predictions_v24.jsonl` | 65,804 | `0694fb51ec8b5afa…` | Development-set predictions behind the archived logistic recalibration. |
| `predictions/ablation_predictions.jsonl` | 1,308,746 | `40259ffb2a0813ae…` | Component-ablation predictions: rule_only, rule_kg and rule_llm on intval + inscope, five seeds (3,960 rows). |
| `predictions/matched_information_arms.json` | 6,425 | `2695906db4d4c811…` | Matched-information arms: rule-only, rule+LLM (no KG) and full (catalogue + KG + arbiter), with paired tests by dataset/subset. `rule_kg` is a separate ablation arm (ablation_predictions.jsonl / phase5_ablation.json) and is not part of this file. |
| `predictions/llm_annotator_predictions.jsonl` | 29,749 | `7f83554ce49963ed…` | Per-item blinded-annotator outputs behind the 4/31 exact agreement and kappa = 0.02. |
| `predictions/perturbation_v2_predictions.jsonl` | 78,425 | `8a24c00ccc792fae…` | Robustness predictions behind the manuscript's 0.897-0.931 paraphrase range and the 58/58 character-deletion rejection result (five paraphrase templates plus deletion noise). |
| `predictions/perturbation_noise_predictions.jsonl` | 19,356 | `eb1e6399748da3e9…` | Noise-type expansion predictions (transposition, traditional/simplified characters, space injection): every dangerous-error count is zero; each arm is all-UNKNOWN or same-grading. |
| `predictions/phase5_perturbation_v2.json` | 633 | `9b97c75558a60f0e…` | Summary of the two-arm perturbation run: five paraphrase templates (accuracy 0.897-0.931, original 0.914, maximum drop 0.017) and 58/58 deletion rejections. |
| `predictions/phase5_perturbation_noise_variants.json` | 704 | `1a7377162d94be6c…` | Summary of the noise-type expansion: per-arm pass/fail with dangerous = 0 required. |
| `tables/table6_performance.md` | 3,101 | `d7f042a6eb7e6c1a…` | Table 4: performance by configuration and evaluation layer (the component-ablation and performance-by-layer tables of the earlier draft, merged). Its note gives the reference provenance of each layer, the conformance framing, run vintage and the under-warning decomposition. The same bytes are at `outputs/tables/table6_performance.md` in the archive root. |
| `tables/table7_failure_root_cause.md` | 4,531 | `15f5fc0b3fa052ae…` | Table 5: failure root-cause analysis of every case-level discordant item (30 rows); root-cause and remediation are codes (C1-C5 -> R1-R4) defined in the note. The same bytes are at `outputs/tables/table7_failure_root_cause.md` in the archive root. |
| `tables/table1_registry.md` | 637 | `42e042bb1cd9a597…` | Table 1: registry coverage, the same current-bytes file (`outputs/tables/table1_registry.md`); also present at that archive-root path. |
| `tables/table2_rules.md` | 5,934 | `4af92f591ad4a175…` | Table 2 full 11-column rule catalogue (16 rules, 41 citations): interaction_class, evidence_directness, route_basis, entity flags, patient factors, escalation map and citation_count. The same current bytes are at `outputs/tables/table2_rules.md` in the archive root; the manuscript note names the reviewer_package copy. |
| `tables/table3_validation.md` | 1,648 | `9e5992269abd58c7…` | Table 3: evaluation layers with case count, reference-level split, reference provenance and the claim each supports (the reference-kinds table of the earlier draft is merged in). The same bytes are at `outputs/tables/table3_validation.md` in the archive root. |
| `tables/rule_list.csv` | 2,052 | `9f625bfeefc48614…` | Machine-readable rule catalogue: one row per rule with severity, risk_type, entity flags, patient_factors, escalation_map and citation_count. The same bytes are at `outputs/tables/rule_list.csv` in the archive root. |
| `scoring/audit_claims_vs_artifacts.py` | 17,790 | `1f1be8b6688b4f13…` | Recomputes the manuscript values it lists from the frozen artefacts (77 checks, including the confidence distribution: 19 distinct values, 0.477 observed maximum on intval, 0.496 across the 1,320 graded predictions, construction cap 0.525). |
| `scoring/derive_canonical_numbers.py` | 31,182 | `6ab8b3a19b2a0f22…` | Derives the revision's reported numbers it lists, including the ECE decomposition, the confidence maxima/cap and the arbiter net effect; it is the generator of docs/review_2026_12/CANONICAL_NUMBERS.json/.md, not of every number in the manuscript. |
| `scoring/derive_extension_analyses.py` | 18,648 | `26220df6556a63f6…` | Derives the 2026-12-14 supplementary analyses from frozen artefacts: development-set overlap and overlap-stratified calibration ECE, upgrade-only counterfactual, route-mismatch sensitivity, rule and patient-factor coverage, reference-reset sensitivity, clinician HIGH-reference items and the annotator graded-7 kappa; writes outputs/extension_analyses.json. |
| `scoring/derive_reference_triangulation.py` | 17,131 | `741fe3bd4540646b…` | Derives the six-stream triangulation of the seven literature grades and the reference-misclassification sensitivity scenarios from the frozen external predictions; writes outputs/reference_grading_dossier.json. |
| `scoring/gate_review_revision.py` | 33,356 | `2ec484083274a0e1…` | Checks the revision against the reviewer points: numbers, forbidden claims, required qualifiers. |
| `scoring/run_calibration_v24.py` | 10,950 | `38bc3dd9aca521d4…` | The calibration procedure, including the ECE convention the paper reports. |
| `scoring/run_llm_annotator_agreement.py` | 7,609 | `426cb3df6a7aa5bb…` | The blinded annotator protocol and kappa computation behind Methods 2.7 (annotator documented as GLM-5.3-flash; the arbiter endpoint is not recorded, so independence is not assumed — project record, unverified; S7). |
| `faers/faers_scan_473_2026-12-11.json` | 254,449 | `be974eb928d26deb…` | FAERS input scan of the 473 rule-firing pairs (machine-readable). |
| `faers/faers_scan_473_2026-12-11.csv` | 72,907 | `2f7f77d404a33f3d…` | FAERS input scan of the 473 rule-firing pairs (flat table). |
| `faers/faers_pilot_31_2026-12-11.csv` | 3,085 | `40aae80df80cda20…` | FAERS pilot scan of the 31 external-series items. |
| `faers/run_faers_scan.py` | 10,914 | `1dc93fdb1d6e3228…` | The FAERS scan code, including the query and signal aggregation. |
| `cases/external_series_inscope.jsonl` | 27,145 | `fdef3a38a51ff9bd…` | The external in-registry series with per-item provenance (source, reference level; PMIDs only for the seven literature cases). |
| `cases/cases.jsonl` | 236,175 | `15c353d2f828d848…` | The 115 out-of-scope rejection-layer cases with per-item provenance (PubMed case reports 2010-2026): 115 cases, 115 unique PMIDs, 114 abstracts, all scope_layer=out_of_scope_detection; the file named by cases/external_dataset_meta.json. |
| `cases/external_dataset_meta.json` | 2,605 | `893cb3d06a27892d…` | Dataset metadata: role, independence axis, and the split rationale. |
| `cases/negative_controls.jsonl` | 127,671 | `c34cc4a49aeba644…` | The 186 label-absence-matched negative controls. |
| `cases/intval_dataset_meta.json` | 1,680 | `742af1b1ca93525d…` | Internal consistency test metadata, including the design-conformance framing decision. |
| `cases/llm_annotator_agreement.json` | 5,652 | `803861b86a1f33ac…` | Blinded annotator (GLM-5.3-flash; the arbiter endpoint is not recorded, so annotator–arbiter model independence cannot be assumed — project record, unverified; S7): per-item grades for all 31 items and the resulting kappa. |
| `cases/clinician_panel_responses.csv` | 5,707 | `a3435af4c373e81b…` | The three-clinician advisory panel responses, anonymised as A/B/C. |
| `provenance/phase5_provenance.json` | 1,367 | `1148bac7168e13c1…` | SUPERSEDED: provenance record of the earlier v2.2 run (2026-10-08, 10,840 predictions, predictions SHA-256 ff047123…, rules snapshot 7d4e9406). It does not describe the current v2.4 evaluation (10,835 predictions; predictions/baseline_predictions.jsonl SHA-256 c7e9ff4b…; evaluated rules 9ea0bd41). Retained only for historical traceability; verify against the current prediction file, not against this record. |
| `provenance/reference_grading_dossier.json` | 36,259 | `7c0c49a97369650a…` | Structured record of the seven literature-case evidence dossiers behind the provisional reference grades: outcome domain, attribution, severity, certainty, external-anchor status, concordance, six-stream triangulation and reference-misclassification sensitivity. |
| `provenance/reference_grading_dossier.md` | 29,362 | `3840fcffcdc99a58…` | Supplement S11: the seven evidence dossiers, decision rule, external anchors, six-stream triangulation, reference-misclassification sensitivity and the criteria-based re-coding protocol. |
| `provenance/extension_analyses.json` | 10,055 | `86e62eb38deae1ea…` | 2026-12-14 supplementary analyses computed from the frozen predictions: development-set overlap, overlap-stratified calibration ECE, upgrade-only policy simulation, route-mismatch sensitivity, rule/patient-factor coverage, reference reset, clinician HIGH-reference items, annotator graded-7 kappa. |
| `provenance/phase5_calibration_v24.json` | 640 | `90b898a9f369eea0…` | Calibration record: raw ECE 0.680, archived logistic 0.082, marked not deployed. |
| `provenance/phase5_stat_inference.json` | 2,253 | `703c26ef3ed04c32…` | Statistical inference summary: McNemar/Holm tests and bootstrap intervals behind the reported comparisons. |
| `provenance/phase5_ablation.json` | 7,826 | `7b030ee669a3c5b4…` | Six-configuration ablation summary (rule_only, rule_kg, rule_llm, kg_only, llm_only, full) behind Table 4. |
| `provenance/methodology_provenance_table.md` | 7,692 | `b2822788dce3a9d8…` | Which system version produced which reported number (Chinese). |
| `provenance/methodology_provenance_table.en.md` | 7,520 | `510dd429e597fe69…` | Which system version produced which reported number (English; the version compiled into supplementary_material_en.docx as Supplement S7). |

Full digests:

```
aea7e227bc0e57e4b2d52de009549317207ba5116fc33b9a6cf5aa7f0fa57f31  rules/rules_shipped.yaml
9ea0bd41e94bfe49162cddc55e21f77d1f48c09cda3cbac09a87cafd88bc9dd6  rules/configs_rules.yaml
353431ee5f7ce530079a3193855fc597fd6452748deef3d9773f3f95a495a6f0  rules/snapshot_rules_353431ee.yaml
7d4e9406cb2b9362858aee5f3eb450dc4a9b607b9f49530af15ba2bcb096dad9  rules/snapshot_rules_7d4e9406.yaml
9457ce1a0374a8b6670e1257720b3f5fb60ecbe0cc37c6c459cddf3c3db4409f  rules/registry_food_herb_133.csv
33256b50f336c7c9946f84e0cf2b77743b4a2b7ee6af679127cd96f9e0625b5e  rules/registry_ophthalmic_drugs_62.csv
52d0dde527c1c123b3542d529daef3b641e12ba6439c096f24300dac48b84c25  prompts/arbiter_system.txt
1c2c904cf0eb935d217616882d5870bbbfe1ab77d727d4c5c5134c49b3c88ca4  prompts/arbiter_user_template.txt
11763a070ea7a5c52f5938710da00ebf9e86d37de57db4aaa9cfff5863b695d6  prompts/annotator_system.txt
fe7d2bc6d161677f1a8b480656fa8553369d8847452da2f9db260e1f70ee200c  prompts/annotator_user_template.txt
8356ecce21d18a282d85c62b6d0c6fb742748caafec4e9eb085405c5679195b5  predictions/inscope31_full_multirun.jsonl
05b24c2f11acee57d60f12e169e5bb2e3bf9000513bc95e9fc8c76eedbd8848a  predictions/inscope31_full_multirun_summary.json
ff3cd3e4d7b0d3521e5943bf3cfef5dbb28e4ecdcd8fbb1de4067445ff80030b  predictions/inscope31_baselines.jsonl
c7e9ff4b462fe07ad246bfbf9f0acd67f1823fee1e6bef1868814a7d6dbcfc1e  predictions/baseline_predictions.jsonl
27128ff1c622bf38dd000c525a96b3afd217f339247efb62fd92cd7b8c3ef0bf  predictions/inscope_split_metrics.json
0694fb51ec8b5afab4093415e91cbdf8a9c21337f0a08e2d5b1564da2ec438b6  predictions/dev_calibration_predictions_v24.jsonl
40259ffb2a0813aee1e79f3f7c4e75fc2eb8521b51cd638dc26c55c197c297ad  predictions/ablation_predictions.jsonl
2695906db4d4c8112928a4c7aba67b8df76fbb99618e5dc7f60851406405772d  predictions/matched_information_arms.json
7f83554ce49963edd66d42213a35ebf77818b5ac9b4b79161e727efff2755ec3  predictions/llm_annotator_predictions.jsonl
8a24c00ccc792fae218a47d336ab64234aa6fde312b1bdd539f1051c7703ff78  predictions/perturbation_v2_predictions.jsonl
eb1e6399748da3e99a923d7254bc85c37ce1bf5453a6e9f174d501afb685ebd7  predictions/perturbation_noise_predictions.jsonl
9b97c75558a60f0e96aba899a5eb63e5e5aee64832c6a031de35a831153a04c7  predictions/phase5_perturbation_v2.json
1a7377162d94be6c96614cb18ce7d87525134a0ace293ccd448a4602855f91b1  predictions/phase5_perturbation_noise_variants.json
d7f042a6eb7e6c1a0514dbb13ce703541984b7089adf1111125926d76206c9ea  tables/table6_performance.md
15f5fc0b3fa052aeea08fb1b68c5422b5aa9966b61db43ed71268958fa9a9e2a  tables/table7_failure_root_cause.md
42e042bb1cd9a59781d1f19555de2e168f22fdd50bef81cbc612d18e461c3287  tables/table1_registry.md
4af92f591ad4a17585bc14e54ab10411cffbc1a7eafbd76f35dcaf7ca1f7b556  tables/table2_rules.md
9e5992269abd58c7ea9e4a5872993b56b9999108e9090c2091445968a42fbc1d  tables/table3_validation.md
9f625bfeefc48614d197ad062b032a54bc8fc2bfd639d8994b1333fb36d4104a  tables/rule_list.csv
1f1be8b6688b4f13928b6d781b5fb0c23a93bdb21c3a0e25f51c4e3e2eb303f0  scoring/audit_claims_vs_artifacts.py
6ab8b3a19b2a0f2273efac3f67b1333836ea3559512acc18c20e89feadc540d3  scoring/derive_canonical_numbers.py
26220df6556a63f6ba067a404bbd60078af4f53748558d26046a9e4a8b12eb71  scoring/derive_extension_analyses.py
741fe3bd4540646b76759cea6c3d8d81095aae3a4dadaa47e02206eb6f8d50e4  scoring/derive_reference_triangulation.py
2ec484083274a0e130f20b96b611f494fa4f11a0182e3762859bd2a917f32b63  scoring/gate_review_revision.py
38bc3dd9aca521d47f6924e2c9858fa59118db890f19c4e4c8aee61cdddabba0  scoring/run_calibration_v24.py
426cb3df6a7aa5bb2ba52ec7b111db9197a5a37c8b70eaf3835a0c9ee650d2ff  scoring/run_llm_annotator_agreement.py
be974eb928d26debf0e481872ebb148a02937c4fb9d0d4a69a8e0c29f3fe5232  faers/faers_scan_473_2026-12-11.json
2f7f77d404a33f3d790544310204abcf6dc413b527e10515241c634849510e89  faers/faers_scan_473_2026-12-11.csv
40aae80df80cda20470bb4e6fd455c5ef6ab28716807a8115760a13fd7b521a1  faers/faers_pilot_31_2026-12-11.csv
1dc93fdb1d6e322846495e5ee4e5071311b921e25da1644882cb2a2bf82b0bf4  faers/run_faers_scan.py
fdef3a38a51ff9bdf19c7521e4671d75c48c50f08139f4228c07ea11048612aa  cases/external_series_inscope.jsonl
15c353d2f828d8487d7b53f2e5fcedac4efa516bda716ce0b2bc21bd9ee5bb57  cases/cases.jsonl
893cb3d06a27892d5b98456a25a660a998796448535f7d9df398903acf88455c  cases/external_dataset_meta.json
c34cc4a49aeba644463af5ee67609d56da2032653c4577fce891c94d413eb3ed  cases/negative_controls.jsonl
742af1b1ca93525dcdfd3e0ffe5c8de2186634dffb567765261ca74799779948  cases/intval_dataset_meta.json
803861b86a1f33ace476d1f2aa935b52364ee7973637b79febabbe21d21f1026  cases/llm_annotator_agreement.json
a3435af4c373e81b64cef2f49693b7a061184922b8bc805b0797980d9ac169eb  cases/clinician_panel_responses.csv
1148bac7168e13c17f794b25c1b19e7cc72c94d771b8354b801e1fa320a8b7f4  provenance/phase5_provenance.json
7c0c49a97369650a2946f91f02795ca765e715669839b9f80edc7570a670b4af  provenance/reference_grading_dossier.json
3840fcffcdc99a584bf137e3b1cade4243b0d9318b0d5a7917d67648311f9a60  provenance/reference_grading_dossier.md
86e62eb38deae1ea3c95040a45e87732f83d69fe692c1e076f8bd8063687f187  provenance/extension_analyses.json
90b898a9f369eea0c96fa54bca36ce1348f64d925b8e165f258b8ff4fed82e57  provenance/phase5_calibration_v24.json
703c26ef3ed04c3241eaa93d9a2307144b66303fbf01060f525473d929b802ae  provenance/phase5_stat_inference.json
7b030ee669a3c5b44a770b56748a72ee8d6db1e7419dbd2416d0285cba4d3b8c  provenance/phase5_ablation.json
b2822788dce3a9d8e86db1a765d1a3c33b6c7306b1b4996b6c9eae08344b5bcb  provenance/methodology_provenance_table.md
510dd429e597fe69ff04e8b4a34925515d1b77adfb7ab37b75d27d07377b2af3  provenance/methodology_provenance_table.en.md
```

## Licensing

Third-party drug-label text (FDA DailyMed) and guideline excerpts (AAO Preferred
Practice Pattern) remain under their original terms and are not redistributed here;
the registries contain identifiers and flags derived from them.

