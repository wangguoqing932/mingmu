# Mingmu release v2.4 — artefacts for the preliminary safety-focused evaluation

Mingmu (明目) is a rule-based food–drug interaction screening prototype for
glaucoma pharmacotherapy. This folder bundles the source code, rule layer,
evaluation datasets, frozen prediction outputs and scoring scripts behind the
numbers reported in the manuscript, so that reviewers and readers can verify
every headline figure without access to the (retired) LLM gateway.

**No licence is granted by this release yet — see the "Licence" section at the
end of this file.**

## Contents

```
src/mingmu_agent/        Source modules of the screening agent (rule engine,
                         evidence store, retrieval adapters, LLM client,
                         arbiter, report generation).
configs/rules.yaml       The shipped rule layer (16 rules) plus two archived
configs/snapshots/       rule snapshots for provenance.
data/seed/               Entity registries (133 foods/herbs, 62 ophthalmic
                         drugs) and a REDACTED evidence-chunk index (see
                         "Redaction" below).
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
docs/review_2026_12/     CANONICAL_NUMBERS.json/.md — the single source of
                         every number the revision may quote.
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

**`scripts/audit_claims_vs_artifacts.py`** recomputes every headline number in
the manuscript directly from the frozen files under `outputs/` — accuracy,
sensitivity, specificity on negative controls, out-of-scope refusal rates,
per-method baselines, the literature/registry split, case-level McNemar
p-values, ablation accuracies, calibration ECE, annotator agreement and the
anchored subset — and compares each against the value claimed in the paper.
Expected output ends with `44 checks, 0 DIFF` and exit code 0.

**`scripts/derive_canonical_numbers.py`** derives every number the revision may
quote (subset metrics with Wilson intervals, per-method accuracies, arbiter net
effect, rule/retrieval decoupling, registry coverage, ECE decomposition,
construction-guaranteed layers, clinician-panel sensitivity analysis) and
writes `docs/review_2026_12/CANONICAL_NUMBERS.json` and `.md` in this folder.
Re-running it inside this folder regenerates files numerically identical to
the copies shipped here.

## What can and cannot be re-executed

- The **rule layer is deterministic and replays**: `configs/rules.yaml` plus
  the registries in `data/seed/` reproduce every rule-level judgement
  bit-identically, and the scoring scripts replay deterministically from the
  frozen files.
- The **arbitration LLM endpoint has been retired**. Full-system runs
  (retrieval-augmented arbitration over live LLM calls) therefore cannot be
  re-executed and are not bit-reproducible by design. The **frozen prediction
  files in `outputs/` are the reproducibility record**: external results are
  reported as per-case majority over five independent runs, with the per-run
  spread disclosed in the manuscript.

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
| `docs/review_2026_12/` except the two `CANONICAL_NUMBERS` files | Internal review-response workflow material. |
| `outputs/paper/` (manuscript drafts) | The manuscript is submitted through the journal channel; drafts are not redistributed here. |
| Other `outputs/` files (backups `.bak*`, logs, figure sources, calibrated prediction variants) | Not read by the two verification scripts; superseded or intermediate material. |

## Licence

**TO BE CONFIRMED BY THE AUTHORS.** No licence has been chosen or granted for
this release yet. Candidate options under discussion (MIT for code, CC BY 4.0
for data and documentation) are described in `LICENSE.placeholder.txt`; until
the authors decide, all rights are reserved by the authors and reuse is not
permitted beyond scholarly review of this artefact package.

Third-party underlying sources (FDA DailyMed drug labelling, AAO Preferred
Practice Pattern guidelines, PubMed abstracts) remain under their original
terms; the redacted evidence index and the registries keep only identifiers,
flags and locators derived from them.
