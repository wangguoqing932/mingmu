# Table 3. Reference-label distribution per evaluation layer

| Layer | Role | Label semantics | Level / status | Cases | Reference provenance |
|---|---|---|---|---|---|
| dev | dev_tuning | gold_risk_level | high | 61 | design label (guideline-derived development table) |
| dev | dev_tuning | gold_risk_level | low | 174 | design label (guideline-derived development table) |
| dev | dev_tuning | gold_risk_level | medium | 86 | design label (guideline-derived development table) |
| intval | internal | gold_risk_level | high | 53 | design label (design intent, scored as conformance) |
| intval | internal | gold_risk_level | low | 127 | design label (design intent, scored as conformance) |
| intval | internal | gold_risk_level | medium | 53 | design label (design intent, scored as conformance) |
| negval | in_scope_negative | expected(negative_control) | low | 186 | label absence (not evidence of absence) |
| layer1 | out_of_scope_detection | expected_behavior | UNKNOWN | 115 | expected UNKNOWN (scope-gate target) |
| inscope-literature | in_scope_positive | literature-derived | high | 6 | literature-derived, provisional; includes the remediation case (development), turmeric × tacrolimus (PMID 28104136) |
| inscope-literature | in_scope_positive | literature-derived | medium | 1 | literature-derived, provisional |
| inscope-registry | catalogue_consistency | rule severity (catalogue) | high | 9 | catalogue-derived, not externally verified |
| inscope-registry | catalogue_consistency | rule severity (catalogue) | medium | 15 | catalogue-derived, not externally verified |

**Rendered excerpt.** The typeset table prints 5 of the 6 columns in the source table; `Label semantics` is omitted for width, not because it is absent from the source — every row carries it (`gold_risk_level` on dev/intval, `expected(negative_control)` on negval, `expected_behavior` on layer1, `literature-derived` on inscope-literature, `rule severity (catalogue)` on inscope-registry). The complete 6-column table is delivered with the reviewer package as `reviewer_package/tables/table3_validation.md` (the same current bytes are at `outputs/tables/table3_validation.md`).

Layers differ in what a label means: `dev`/`intval` levels are rule-derived design labels (agreement = design conformance, not validation); `negval` is label absence; `layer1` expects UNKNOWN; the external series splits into 7 literature-derived references (provisional; 7/7, Wilson 95% CI 0.646–1.000) and 24 catalogue-derived pairs (not externally verified; 23/24, 0.798–0.993). Turmeric × tacrolimus is a remediation case, excluded in the sensitivity analysis (6/6, 0.610–1.000). Provenance definitions: Supplement S3.
