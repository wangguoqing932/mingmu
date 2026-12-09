# Provenance and deposit note

This repository is the **artifact deposit** for the manuscript

> *Mingmu: an explainable rule–retrieval–LLM cascade for food–drug interaction screening
> in glaucoma pharmacotherapy* (revision, December 2026)

## What this deposit is

A single snapshot commit of the code, rule catalogue, frozen predictions, evaluation
harness, supplementary material and reviewer package, published so that every number in the
manuscript can be recomputed and every rule can be traced to its citation.

## Commit identifiers used in the manuscript

The manuscript's supplementary version table (S7) cites short commit identifiers from the
**development repository**, which carries the full project history:

| Cited id | What it pins |
|---|---|
| `8387652` | Regression baseline: evaluation runs against rules snapshot `7d4e9406` |
| `f238491` | In-scope 31 re-evaluation against rules snapshot `353431ee` |
| `62be456` | Delivered rule file `configs/rules.yaml` (16 rules, 38 citations) and every v2.4 scoring result |

Those identifiers resolve in the development repository, not in this deposit. The deposit
carries the **same file contents**, and the stronger binding — the SHA-256 of each rule
snapshot, recorded in the same S7 table and in `phase5_provenance.json` — verifies byte for
byte inside this repository:

- `configs/snapshots/rules_7d4e9406.yaml`
- `configs/snapshots/rules_353431ee.yaml`
- `configs/rules.yaml` (distributed version)

A bundle of the full development history is available from the corresponding author on
request.

## What differs from the development repository

- **TIFF figure exports are not included.** They are large raster renderings of the SVG
  vector figures, and two historical versions exceeded GitHub's 100 MB per-file limit. The
  canonical figures are the `*.svg` files; PNG previews are included; the TIFFs supplied to
  the journal are in the submission package.
- **Unredacted clinician questionnaire responses are not included.** They contain the
  participants' names. The redacted, code-level responses are in
  `docs/manuscript_supplementary/questionnaire_items_responses.csv`, which is the version
  reported in the manuscript.
- **The peer-review correspondence is not included.** While the manuscript is under review,
  the reviewers' reports and our point-by-point response are confidential to the authors and
  the editorial office. `docs/review_2026_12/` therefore holds no reviewer text on this
  branch; the one file kept from that directory is `CANONICAL_NUMBERS.md` (with its `.json`),
  the table of numbers the audit script checks against, which quotes no review material.
- Local build caches, LibreOffice profiles and one-off diagnostic scripts are excluded; see
  `.gitignore`.

## How to check the deposit

```bash
# every gate the manuscript reports
.venv/Scripts/python.exe -X utf8 scripts/gate_review_revision.py     # 87 checks, expect 0 fail
.venv/Scripts/python.exe -X utf8 scripts/audit_claims_vs_artifacts.py # 44 checks, expect 0 diff
```

`reviewer_package/MANIFEST.md` lists the frozen artefacts with per-file SHA-256 and the
commands that regenerate each one.
