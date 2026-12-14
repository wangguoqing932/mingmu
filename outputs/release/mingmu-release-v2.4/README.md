# Mingmu artefact release (2026-12-12) — artefacts for the preliminary safety-focused evaluation

Mingmu (明目) is a rule-based food–drug interaction screening prototype for
glaucoma pharmacotherapy. This folder bundles the source code, rule layer,
evaluation datasets, frozen prediction outputs and scoring scripts behind the
numbers reported in the manuscript, so that reviewers and readers can verify
the reported figures from the frozen artefacts without a live LLM-arbiter
endpoint (the LLM-arbiter endpoint was not recorded for either vintage; S7). The frozen five-run
full-system outputs are from the 2026-10-22 series; the 2026-12-11 artefacts are
a separate `rule_only` / `rule_kg` / `rule_llm` replay under the delivered rule
form (`aea7e227`).

**Code is released under the MIT licence; data and documentation under CC BY 4.0
(see `LICENSE` and `LICENSE-DATA`).**

> Run and provenance records carry internal artefact identifiers; they are not
> versions of the manuscript or supplements.

## Try it offline

The deterministic rule layer and the evidence store run without an API key:

```bash
pip install -r requirements-demo.txt
PYTHONUTF8=1 PYTHONPATH=src python scripts/demo_case.py --example   # Figure 2 case
PYTHONUTF8=1 PYTHONPATH=src python scripts/demo_case.py --food "Ginkgo biloba" --drug warfarin
```

See `DEMO.md`. The LLM-arbiter endpoint was not recorded (S7), so
the offline demo stops at the rule-level verdict plus evidence. The frozen five-run full-system
arbiter outputs are the 2026-10-22 series in `reviewer_package/predictions/`; the separate
2026-12-11 `rule_only` / `rule_kg` / `rule_llm` replay is recorded in
`reviewer_package/predictions/ablation_predictions.jsonl`.

## Contents

```
src/mingmu_agent/        Source modules of the screening agent (rule engine,
                         evidence store, retrieval adapters, LLM client,
                         arbiter, report generation).
configs/rules.yaml       The shipped rule layer (16 rules / 41 citations) plus two archived
configs/snapshots/       rule snapshots for provenance.
data/seed/               Entity registries (133 foods/herbs, 62 drugs: 55
                         ophthalmic + 7 oral comorbidity) and a REDACTED
                         evidence-chunk index (see "Redaction" below).
data/datasets/           The three evaluation datasets:
                           dev-guideline-label      development/guideline set
                           intval-exam-bank         internal consistency set
                           extval-literature-cases  external set (cases, the
                                                    in-scope 31, negative
                                                    controls, provisional
                                                    pairs, metadata)
outputs/                 Exactly the frozen prediction / summary files the
                         two scoring scripts read (10,835 predictions across
                         four evaluation layers, plus ablation, calibration,
                         anchored-subset and annotator-agreement records).
docs/review_2026_12/     CANONICAL_NUMBERS.json/.md — the derived numbers
                         the revision quotes, with the field set the derivation
                         script writes.
docs/manuscript_supplementary/
                         questionnaire_items_responses.csv — clinician panel
                         item-level responses used by the numbers script.
scripts/                 The two scoring scripts (below).
reviewer_package/        The assembled reviewer package with a MANIFEST.md
                         listing size + SHA-256 for every included file.
```

## Re-running the verification scripts

Both scripts run offline, with no LLM calls, and read only files inside this
folder. From this folder (the release root), with any Python 3.11+ that has
`pyyaml` installed:

```
python -X utf8 scripts/audit_claims_vs_artifacts.py
python -X utf8 scripts/derive_canonical_numbers.py
```

(On Windows set `PYTHONUTF8=1` first if your console encoding is not UTF-8.)

**`scripts/audit_claims_vs_artifacts.py`** recomputes the manuscript values it
lists directly from the frozen files under `outputs/` — accuracy, sensitivity,
specificity on negative controls, out-of-scope refusal rates, per-method
baselines, the literature/registry split, case-level McNemar p-values, ablation
accuracies, calibration ECE, the confidence distribution (19 distinct values,
0.477 observed maximum on intval, 0.496 across the 1,320 graded predictions,
construction cap 0.525), annotator agreement and the anchored subset — and
compares each against the value claimed in the paper. It is not a proof that
every number in the manuscript is covered. Expected output ends with
`54 checks, 0 DIFF` and exit code 0.

**`scripts/derive_canonical_numbers.py`** derives the revision's reported
numbers it lists (subset metrics with Wilson intervals, per-method accuracies,
arbiter net effect, rule/retrieval decoupling, registry coverage, ECE
decomposition, confidence maxima/cap, construction-guaranteed layers,
clinician-panel sensitivity analysis) and is the generator of
`docs/review_2026_12/CANONICAL_NUMBERS.json` and `.md` in this folder.
Re-running it inside this folder rewrites those two files from the frozen
artefacts included here (verified byte-identical in this release tree); it does
not generate every number in the manuscript.

## What can and cannot be re-executed

- The **rule layer is deterministic and replays**: `configs/rules.yaml` plus
  the registries in `data/seed/` reproduce every rule-level judgement
  bit-identically, and the scoring scripts replay deterministically from the
  frozen files.
- The **arbitration endpoint is not bit-reproducible**, and the LLM-arbiter
  endpoint was not recorded for either vintage (S7). Full-system runs
  (retrieval-augmented arbitration over live LLM calls) therefore cannot be
  re-executed bit-for-bit. The **frozen prediction
  files in `outputs/` are the reproducibility record**: the frozen five-run
  full-system outputs are from the 2026-10-22 series, and external results are
  reported as per-case majority over those five independent runs, with the
  per-run spread disclosed in the manuscript. The separate 2026-12-11
  `rule_only` / `rule_kg` / `rule_llm` replay does not re-create those frozen
  full-system predictions.

## Redaction of `data/seed/evidence_chunks.jsonl`

The audit script reads this file only to assert the size of the evidence pool
(225 chunks). The original file contains copyrighted third-party text —
drug-label excerpts (FDA DailyMed), guideline excerpts (AAO Preferred Practice
Pattern) and PubMed abstracts, plus their titles. The version shipped here is
redacted: **every record is retained** (all 225, same order, same JSON
structure), with each record's identifier (`evidence_id`), source type
(`source_type`) and evidence grade (`evidence_level`) preserved, while the
free-text fields `title` and `text` are replaced with empty strings.
Bibliographic locator fields (PMID, DOI, URL, journal) are retained so the
sources remain identifiable. The record count, and therefore the audit check,
is unchanged.

## What is excluded, and why

| Excluded | Reason |
|---|---|
| `.env`, any credentials | Secret hygiene; API keys must never be redistributed. The code reads credentials from environment variables only. |
| `data/expert_consult_responses/` | Contains respondents' free-text name fields (personal data). |
| `data/raw/`, `data/processed/` | Third-party source text (labels, guidelines, abstracts) and a large derived index; not redistributable and not needed for verification. |
| `data/seed/evidence_chunks.jsonl` (original text) | Copyrighted third-party text; shipped redacted instead (see above). |
| `.tmp/`, `_dom_dump.json`, `SUBMISSION_STATUS.md` | Internal working files and submission-bookkeeping, not research artefacts. |
| `docs/AUDIT_*` | Internal audit working documents. |
| `docs/review_2026_12/` except the two `CANONICAL_NUMBERS` files, the eight C5/Micromedex/S9 files shipped for Supplement S9 (`C5_COMMERCIAL_DB_COMPARISON.md`, `C5_commercial_db_query_sheet_filled.csv`, `lexicomp_7cases_2026-12-10.json`, and five files under `data_collection/micromedex_raw/`, including `saffron_query_2026-12-10.png`), and `data_collection/faers_scan_473_2026-12-11.json` (read by `derive_canonical_numbers.py`) | Internal review-response workflow material; the listed C5/Micromedex/S9 and FAERS files are included because S9 and the numbers script read them. |
| `outputs/paper/` (manuscript drafts) | The manuscript is submitted through the journal channel; drafts are not redistributed here. |
| Other `outputs/` files (backups `.bak*`, logs, figure sources, calibrated prediction variants) | Not read by the two verification scripts; superseded or intermediate material. |

## Licence

- **Code** (`src/`, `scripts/`, `configs/` code): MIT licence — see `LICENSE`.
- **Data, frozen outputs and documentation**: Creative Commons Attribution 4.0
  International (CC BY 4.0) — see `LICENSE-DATA`.
- **Third-party sources** (FDA DailyMed drug labelling, AAO Preferred Practice
  Pattern guidelines, PubMed abstracts) remain under their original terms; the
  redacted evidence index and the registries keep only identifiers, flags and
  locators derived from them.

Please cite the artefacts using `CITATION.cff`.
