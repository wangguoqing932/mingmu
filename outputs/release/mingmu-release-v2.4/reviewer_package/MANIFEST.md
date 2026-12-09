# Reviewer package — Mingmu

**Purpose.** Frozen artefacts behind every number in the manuscript, supplied so that
the evaluation can be inspected without access to the retired LLM gateway.

**Assembled:** 2026-12-09　**Repository state:** `9e3b494` on `main`
**Commit subject:** state(writer): t7_1-t7_9 all author-confirmed via official update_state sync

## How the numbers were produced

1. `rules/rules_shipped.yaml` is the content-frozen rule file (16 rules, SHA-256 prefix
   `9ea0bd41`). Every scored evaluation in the paper ran on it.
2. `predictions/` holds the raw per-item outputs, five runs per external item.
3. `scoring/audit_claims_vs_artifacts.py` recomputes every headline number in the
   manuscript from those files (44 checks, exit 0).
4. `scoring/derive_canonical_numbers.py` derives the revision's numbers, including the
   ECE decomposition and the arbiter net-effect table.

Reproduce, from the project root:

```
python -X utf8 scripts/audit_claims_vs_artifacts.py
python -X utf8 scripts/derive_canonical_numbers.py
python -X utf8 scripts/gate_review_revision.py
```

## Reproducibility, stated precisely

- The **rule layer is deterministic** and replays bit-identically on the shipped file.
- The **arbitration endpoint is not bit-reproducible.** External results are therefore
  reported as per-case majority over five independent runs, with the per-run spread
  disclosed (0.806–0.935). We do not claim bit-level reproducibility of the full system.
- The LLM gateway used for evaluation has been retired. The frozen files, not a live
  endpoint, are the reproducibility record.

## Manifest

| File | Size (bytes) | SHA-256 | What it is |
|---|---|---|---|
| `rules/rules_shipped.yaml` | 21,435 | `9ea0bd41e94bfe49…` | The content-frozen rule file every scored evaluation ran on (16 rules, 38 citations). |
| `rules/snapshot_rules_353431ee.yaml` | 16,327 | `353431ee5f7ce530…` | Archived prior snapshot; differs from the shipped file only by the turmeric rule and citation metadata. |
| `rules/snapshot_rules_7d4e9406.yaml` | 15,638 | `7d4e9406cb2b9362…` | Second archived snapshot, retained for provenance. |
| `rules/registry_food_herb_133.csv` | 12,131 | `9457ce1a0374a8b6…` | Food/herb registry: 133 entries; the flags column is what the rule engine matches on. |
| `rules/registry_ophthalmic_drugs_62.csv` | 9,626 | `33256b50f336c7c9…` | Ophthalmic drug registry: 62 entries, 38 class labels, route and mechanism flags. |
| `prompts/arbiter_system.txt` | 977 | `52d0dde527c1c123…` | Arbiter system prompt, extracted verbatim from src/mingmu_agent/safety_agent.py. |
| `prompts/arbiter_user_template.txt` | 1,228 | `1c2c904cf0eb935d…` | Arbiter user-message template (the exact f-string that builds the call). |
| `predictions/inscope31_full_multirun.jsonl` | 134,214 | `8356ecce21d18a28…` | Full system on the external in-registry series: 31 items x 5 runs = 155 predictions, with gold level, rule level before arbitration, final level, signals fired and graph-evidence count. |
| `predictions/inscope31_baselines.jsonl` | 335,335 | `ff3cd3e4d7b0d352…` | Baselines on the same 31 items x 5 runs: graph RAG, keyword RAG, direct LLM, rule-only, rule+KG. |
| `predictions/baseline_predictions.jsonl` | 8,882,236 | `c7e9ff4b462fe07a…` | All 10,835 evaluation predictions across the four layers (intval, negval, layer1, inscope). |
| `predictions/inscope_split_metrics.json` | 10,194 | `74bbcb509a270e96…` | Per-subset metrics, including the 7-literature / 24-registry-scope split used throughout. |
| `predictions/dev_calibration_predictions_v24.jsonl` | 65,804 | `0694fb51ec8b5afa…` | Development-set predictions behind the archived logistic recalibration. |
| `scoring/audit_claims_vs_artifacts.py` | 7,176 | `2af14100eefebbb3…` | Recomputes every headline number in the manuscript from the frozen artefacts (44 checks). |
| `scoring/derive_canonical_numbers.py` | 19,798 | `4c813b60a5327894…` | Derives every number the revision quotes, plus the ECE decomposition and arbiter net effect. |
| `scoring/gate_review_revision.py` | 21,848 | `1cdcc9fc3d2be2ca…` | Checks the revision against the reviewer points: numbers, forbidden claims, required qualifiers. |
| `scoring/run_calibration_v24.py` | 10,950 | `38bc3dd9aca521d4…` | The calibration procedure, including the ECE convention the paper reports. |
| `cases/external_series_inscope.jsonl` | 35,587 | `a5adc6b3ce0b78db…` | The external in-registry series with per-item provenance (PMID, source, reference level). |
| `cases/external_dataset_meta.json` | 2,465 | `e65b01644760a4e7…` | Dataset metadata: role, independence axis, and the split rationale. |
| `cases/negative_controls.jsonl` | 127,671 | `c34cc4a49aeba644…` | The 186 label-absence-matched negative controls. |
| `cases/intval_dataset_meta.json` | 1,680 | `742af1b1ca93525d…` | Internal consistency test metadata, including the design-conformance framing decision. |
| `cases/llm_annotator_agreement.json` | 5,437 | `a0f28c72e939ab5e…` | Blinded cross-vendor annotator: per-item grades for all 31 items and the resulting kappa. |
| `cases/clinician_panel_responses.csv` | 4,999 | `0b1c513d3d58c65c…` | The three-clinician advisory panel responses, anonymised as A/B/C. |
| `provenance/phase5_provenance.json` | 1,367 | `1148bac7168e13c1…` | Per-artefact SHA-256 provenance recorded at evaluation time. |
| `provenance/phase5_calibration_v24.json` | 640 | `90b898a9f369eea0…` | Calibration record: raw ECE 0.680, archived logistic 0.082, marked not deployed. |
| `provenance/methodology_version_table.md` | 3,585 | `95d134b54ce56c65…` | Which system version produced which reported number. |

Full digests:

```
9ea0bd41e94bfe49162cddc55e21f77d1f48c09cda3cbac09a87cafd88bc9dd6  rules/rules_shipped.yaml
353431ee5f7ce530079a3193855fc597fd6452748deef3d9773f3f95a495a6f0  rules/snapshot_rules_353431ee.yaml
7d4e9406cb2b9362858aee5f3eb450dc4a9b607b9f49530af15ba2bcb096dad9  rules/snapshot_rules_7d4e9406.yaml
9457ce1a0374a8b6670e1257720b3f5fb60ecbe0cc37c6c459cddf3c3db4409f  rules/registry_food_herb_133.csv
33256b50f336c7c9946f84e0cf2b77743b4a2b7ee6af679127cd96f9e0625b5e  rules/registry_ophthalmic_drugs_62.csv
52d0dde527c1c123b3542d529daef3b641e12ba6439c096f24300dac48b84c25  prompts/arbiter_system.txt
1c2c904cf0eb935d217616882d5870bbbfe1ab77d727d4c5c5134c49b3c88ca4  prompts/arbiter_user_template.txt
8356ecce21d18a282d85c62b6d0c6fb742748caafec4e9eb085405c5679195b5  predictions/inscope31_full_multirun.jsonl
ff3cd3e4d7b0d3521e5943bf3cfef5dbb28e4ecdcd8fbb1de4067445ff80030b  predictions/inscope31_baselines.jsonl
c7e9ff4b462fe07ad246bfbf9f0acd67f1823fee1e6bef1868814a7d6dbcfc1e  predictions/baseline_predictions.jsonl
74bbcb509a270e9666f2f6357b70a0663a0ddbeeb2b8267cd45372f5591dd154  predictions/inscope_split_metrics.json
0694fb51ec8b5afab4093415e91cbdf8a9c21337f0a08e2d5b1564da2ec438b6  predictions/dev_calibration_predictions_v24.jsonl
2af14100eefebbb3813f8491a91df13615f23def2dfcbd1563328ac47c594311  scoring/audit_claims_vs_artifacts.py
4c813b60a53278945dbaa2b3e90137734be35f00327b7abfd9a4ef0a064e6043  scoring/derive_canonical_numbers.py
1cdcc9fc3d2be2ca868d828933bd1238a91b3ea7973091fd25e4b914d91cdea2  scoring/gate_review_revision.py
38bc3dd9aca521d47f6924e2c9858fa59118db890f19c4e4c8aee61cdddabba0  scoring/run_calibration_v24.py
a5adc6b3ce0b78dbfb53607d7bd74a2ce79b78596d977a520f751d4cf2cdbf38  cases/external_series_inscope.jsonl
e65b01644760a4e7b6994f0a33a42cc7d9b0c487c4d5c63ef99a2c3a004718bb  cases/external_dataset_meta.json
c34cc4a49aeba644463af5ee67609d56da2032653c4577fce891c94d413eb3ed  cases/negative_controls.jsonl
742af1b1ca93525dcdfd3e0ffe5c8de2186634dffb567765261ca74799779948  cases/intval_dataset_meta.json
a0f28c72e939ab5e0f3b65d7406944ad9514a2ccbe8ec5957bae534d58e3b4b4  cases/llm_annotator_agreement.json
0b1c513d3d58c65c34c943ebf765d603e625203afe0cfb001bf52521c6fe8a67  cases/clinician_panel_responses.csv
1148bac7168e13c17f794b25c1b19e7cc72c94d771b8354b801e1fa320a8b7f4  provenance/phase5_provenance.json
90b898a9f369eea0c96fa54bca36ce1348f64d925b8e165f258b8ff4fed82e57  provenance/phase5_calibration_v24.json
95d134b54ce56c6591624773bf7a731633b2ed97c13f9a1582661164015955da  provenance/methodology_version_table.md
```

## Licensing

Third-party drug-label text (FDA DailyMed) and guideline excerpts (AAO Preferred
Practice Pattern) remain under their original terms and are not redistributed here;
the registries contain identifiers and flags derived from them.

