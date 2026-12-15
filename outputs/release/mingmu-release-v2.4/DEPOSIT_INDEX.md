# Deposit index — Mingmu artifact deposit (delivered revision, 2026-12-15)

This index separates the artefacts that describe the reported evaluation from drafts
retained only for history. It is referred to from `PROVENANCE.md`.

The public repository snapshot on `main` (2026-12-15) carries the delivered tree: 16 rules /
41 citations (`configs/rules.yaml`, SHA-256 `aea7e227…`), the archived rule snapshots
(`configs/snapshots/`), the reviewer package with its per-file SHA-256 manifest
(`reviewer_package/MANIFEST.md`), and the frozen predictions and scoring scripts behind the
reported numbers. The same tree is shipped as
`outputs/submission/UPLOAD_SET/03_Supplementary/mingmu-release-artefacts-2026-12-10.zip`.

## Current artefacts

| Path | Status | Note |
|---|---|---|
| `README.md` | current | Research-prototype description: 16 rules / 41 citations, four evaluation layers. |
| `configs/rules.yaml` | current | Delivered rule file, 16 rules / 41 citations, SHA-256 `aea7e227…`. |
| `configs/snapshots/rules_evaluated_9ea0bd41.yaml` | current | Evaluated rule form (16 rules / 38 citations; CRT check-out SHA-256 `9ea0bd41…`). |
| `configs/snapshots/rules_7d4e9406.yaml` | current | Baseline-run rule form (15 rules / 37 citations; SHA-256 `7d4e9406…`). |
| `PROVENANCE.md` | current | Deposit scope and rule-version mapping. |
| `reviewer_package/MANIFEST.md` | current | Per-file size and SHA-256 for every reviewer-package file. |
| `docs/manuscript_supplementary/methodology_provenance_table.en.md` | current | Supplement S7, English (the version compiled into `supplementary_material_en.docx`); all three rule forms behind the reported numbers: baseline (`7d4e9406`), evaluated (`9ea0bd41`) and delivered (`aea7e227`). |
| `docs/manuscript_supplementary/methodology_provenance_table.md` | current | Supplement S7, Chinese mirror of the `.en.md`. |
| `docs/review_2026_12/CANONICAL_NUMBERS.json` / `.md` | current | Numbers the audit script checks against; quotes no review material. |
| `docs/review_2026_12/RESPONSE_TO_REVIEWERS.md` | current | Point-by-point response to the reviewers (rendered DOCX/PDF under `outputs/submission/UPLOAD_SET/04_Response/`). |
| `docs/manuscript_supplementary/reference_grading_dossier.md` | current | Supplement S11: the seven literature-case evidence dossiers, the decision-rule summary, the external anchor table, the six-stream triangulation, the reference-misclassification sensitivity and the criteria-based re-coding protocol. |
| `outputs/reference_grading_dossier.json` | current | Structured record of the same seven dossiers (outcome domain, attribution, severity, certainty, anchor status, concordance, triangulation and reference-misclassification sensitivity). |
| `docs/review_2026_12/adjudication/` | current | Pre-specified three-rater criteria-based re-coding kit: protocol, rater instructions, blinded dossiers, key and blank sheets. |
| `outputs/extension_analyses.json` | current | 2026-12-14 supplementary analyses derived from the frozen predictions (development-set overlap, upgrade-only counterfactual, route mismatch, coverage, reference reset, clinician HIGH-reference items, annotator graded-7 kappa). |
| `outputs/paper/manuscript.en.md` | current | English manuscript source. |
| `outputs/paper/manuscript.md` | current | Chinese manuscript source. |
| `outputs/submission/UPLOAD_SET/` | current | Submission upload set (manuscript DOCX/PDF, figures, supplementary, response letter, tracked changes). |

## Superseded artefacts (retained for history only)

| Path | Status | Note |
|---|---|---|
| `outputs/Mingmu_manuscript_v2.5_EN.docx` | SUPERSEDED | v2.5 draft; not the submitted manuscript and not a source for any reported number. |
| `outputs/明目_manuscript_v2.5_CN.docx` | SUPERSEDED | v2.5 draft; not the submitted manuscript and not a source for any reported number. |
| `outputs/paper/render/明目_manuscript_v2.5_CN.pdf` | SUPERSEDED | PDF render of the v2.5 draft. |
| `outputs/paper/manuscript_cn.docx` | SUPERSEDED | Older Chinese manuscript carrying the 38-citation rule form; the current Chinese manuscript is `outputs/paper/manuscript_cn_formatted.docx`. |
| `outputs/submission/_original_submission_2026-10-22/` | SUPERSEDED | Original submission snapshot, retained to document what reviewers read. |

The deposit scope is stated in `README.md` and `PROVENANCE.md`.
