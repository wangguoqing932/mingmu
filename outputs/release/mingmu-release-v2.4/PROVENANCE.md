# Provenance and deposit scope — Mingmu v2.4

This note records what the public repository contains, how the deposited snapshot
maps onto the rule versions cited in the manuscript, and what is deliberately
excluded. It is the "provenance note" referred to in the Data availability
statement.

## Repository and snapshot

- Repository: https://github.com/wangguoqing932/mingmu (branch `main`).
- Public deposit: the delivered 2026-12-15 revision snapshot on `main`. It carries the
  delivered 16-rule / 41-citation rule file (`configs/rules.yaml`, SHA-256 `aea7e227`), the
  archived evaluated and baseline rule snapshots, the evaluation datasets, frozen
  predictions, scoring scripts, supplementary material and the reviewer package. The same
  tree is shipped with the submission as `mingmu-release-artefacts-2026-12-10.zip`
  (Data Sheet).
- Earlier public history: commit `d5579a2` (2026-12-09) was an earlier orphan snapshot
  carrying the evaluated 38-citation rule form. The delivered snapshot is a descendant
  commit and supersedes it; `d5579a2` is retained only as history.
- Development-history commit identifiers `8387652` (baseline form) and `62be456` (evaluated
  form) are cited in Supplement S7. They belong to the development repository, not to this
  deposit; the corresponding rule files are preserved byte-for-byte as
  `configs/snapshots/rules_7d4e9406.yaml` and `configs/snapshots/rules_evaluated_9ea0bd41.yaml`
  (also `reviewer_package/rules/`), and byte identity is bound by the SHA-256 values recorded
  in S7 and below.
- Artefact manifest: `reviewer_package/MANIFEST.md` lists the SHA-256 of every file
  in the reviewer package.
- Draft and superseded artefacts are marked in `DEPOSIT_INDEX.md`; they are
  retained for history and are not sources for any reported number.

## Rule-version mapping (supplementary S7)

| Rule file | SHA-256 prefix | Commit | Role |
|---|---|---|---|
| `configs/rules.yaml` at `8387652` (15 rules; CRLF checkout `7d4e9406`; archived copy `configs/snapshots/rules_7d4e9406.yaml`) | `7d4e9406` | `8387652` | v2.1 baseline run vintage: the 2026-10-08/09 baseline rows on intval, negative controls and rejection (`lightrag`/`naive_rag`/`pure_llm`, 2,670 rows each) in `baseline_predictions.jsonl`, and in the ablation the intval `kg_only`/`llm_only` arms; otherwise a historical archive |
| `configs/rules.yaml` at `f238491` (CRLF checkout `353431ee`; archived copy `configs/snapshots/rules_353431ee.yaml`) | `353431ee` | `f238491` | Turmeric rule added; historical archive only |
| `configs/rules.yaml` at `62be456` (development history; evaluated form, 16 rules / 38 citations; CRLF checkout `9ea0bd41`, 21,435 B; LF blob `7db0ef18`; archived copies `configs/snapshots/rules_evaluated_9ea0bd41.yaml` and `reviewer_package/rules/configs_rules.yaml`) | `9ea0bd41` | `62be456` (development history); archived in the public snapshot | 2026-10-22 full system on all four evaluation layers (intval, negative controls, rejection, inscope) and the three inscope baseline arms (`lightrag`/`naive_rag`/`pure_llm`) |
| `configs/rules.yaml` (delivered, 16 rules / 41 citations; `configs/rules.yaml` of the public snapshot) | `aea7e227` | delivered public snapshot (2026-12-15); shipped as `mingmu-release-artefacts-2026-12-10.zip` | 2026-12-11 `rule_only`/`rule_kg`/`rule_llm` replay (Table 4); adds two human citations to the green-tea rule and the turmeric case report; logic and severity identical to the evaluated form |

`8387652` (baseline form) and `62be456` (evaluated form) are development-history commits
cited by Supplement S7; their file contents are preserved in this deposit as archived
snapshots, and byte identity is bound by the SHA-256 prefixes in the table. The file was
named `configs/rules.yaml` at every commit listed above; the `configs/snapshots/*.yaml`
paths are archived copies, not the path that existed at those commits. Git stores the
38-citation form as an LF blob (`7db0ef18`) and checks it out CRLF (`9ea0bd41`). The
delivered 41-citation form (`aea7e227`) is the `configs/rules.yaml` of the public snapshot
(2026-12-15) and of the release archive; the evaluated and baseline bytes are also delivered
as `reviewer_package/rules/configs_rules.yaml`, `configs/snapshots/rules_evaluated_9ea0bd41.yaml`
and `reviewer_package/rules/snapshot_rules_7d4e9406.yaml`.

The two earlier snapshots differ only in the turmeric rule and citation metadata;
rule flags, severity, patient factors and rule bodies are identical field by field
between `353431ee` and `9ea0bd41`. The delivered file adds two human citations to
the green-tea rule (PMID 19629461 and PMID 42226872), adds the Nayeri 2017 turmeric
case report (PMID 28104136), and corrects the turmeric rationale's PMID from the
review (28734960) to the case; replaying the 31 external cases gives the same fired
rules and levels (31/31). The knowledge-graph index was built before the
turmeric rule and was not rebuilt; that staleness is disclosed in the manuscript.

## What is deposited

- Source code of the screening agent (`src/mingmu_agent/`).
- Shipped rule catalogue and archived snapshots (`configs/`).
- Entity registries and a redacted evidence index (`data/seed/`).
- Three evaluation datasets (`data/datasets/`).
- Frozen prediction and summary files behind every number (`outputs/`).
- Scoring and verification scripts (`scripts/`, `reviewer_package/scoring/`).
- The reviewer package with its per-file manifest (`reviewer_package/`).
- Canonical numbers used by the manuscript (`docs/review_2026_12/CANONICAL_NUMBERS.*`).
- The point-by-point response to the reviewers (`docs/review_2026_12/RESPONSE_TO_REVIEWERS.md`; rendered copies `outputs/submission/UPLOAD_SET/04_Response/response_to_reviewers.docx` and `.pdf`).
- The seven literature-case evidence dossiers and the reference-grading record (`docs/manuscript_supplementary/reference_grading_dossier.md`; `outputs/reference_grading_dossier.json`), and the criteria-based re-coding kit (`docs/review_2026_12/adjudication/`).

## What is excluded, and why

| Excluded | Reason |
|---|---|
| `.env`, credentials | Secret hygiene; code reads credentials from environment variables only |
| Unredacted questionnaire responses | Contain respondents' free-text name fields (personal data) |
| `data/raw/`, `data/processed/` | Third-party full text and large derived indexes; not redistributable |
| Original (unredacted) evidence chunks | Copyrighted third-party text; a redacted index is shipped instead |
| Internal audit and submission bookkeeping | Not research artefacts; removed to keep the deposit interpretable |
| Manuscript drafts and figure TIFFs | The manuscript is submitted through the journal; TIFFs are the typesetter's copies |
| Retired-gateway logs and calibrated prediction variants | Not needed to recompute the reported numbers; superseded material |

## Verification

From the deposited release root (the directory containing `scripts/`, `outputs/` and
`reviewer_package/`):

```bash
python -X utf8 scripts/verify_reviewer_manifest.py    # recompute every SHA-256 in the reviewer manifest
python -X utf8 scripts/audit_claims_vs_artifacts.py   # 68 checks, exits 0
python -X utf8 scripts/derive_canonical_numbers.py    # regenerates the canonical numbers
```

In a git clone, where `outputs/baseline_predictions.jsonl` is excluded by `.gitignore`, the
audit reads `reviewer_package/predictions/baseline_predictions.jsonl` (same bytes).
The 103-check revision gate (`scripts/gate_review_revision.py`) runs in the source repository,
where the manuscript source, the section files and the full supplementary set are present; it
is a build-time gate and is not part of this deposit.

The rule layer is deterministic and replays bit-identically on `configs/rules.yaml`.
The LLM arbitration endpoint is not recorded in the deposited files; its five-run
distributions and the frozen prediction files, not a live endpoint, are the reproducibility
record.

## Licences

- Code: MIT (`LICENSE`).
- Data, frozen outputs and documentation: CC BY 4.0 (`LICENSE-DATA`).
- Third-party label and guideline text remains under the original publishers' terms
  and is not redistributed here.
