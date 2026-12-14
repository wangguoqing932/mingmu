# Submission checklist (writer 7_9, prepared 2026-12-13)

## Computed from the package

| Item | Value | Reference cap (unverified) | Status |
|---|---|---|---|
| Abstract words | 373 | 350 (fallback, unverified) | REVIEW — 23 words over the unverified 350-word fallback |
| Main text words (Introduction→Conclusions) | 10058 | none confirmed | INFO |
| Whole manuscript words | 12844 | — | INFO |
| Figures | 6 | none confirmed | PASS |
| Tables (numbered in the body) | 8 (6 separate files + 2 inline: Table 4, Table 8) | none confirmed | PASS |
| Numbered references | 41 | none confirmed | PASS |

## Required statements

| Statement | Location | Status |
|---|---|---|
| Ethics / no human subjects | manuscript §2.9 + `docs/Manuscript_Ethics_Statement.md` | PASS |
| Data availability | `data_availability.md` | PASS |
| Reporting guideline (TRIPOD+AI / DECIDE-AI) | §2.6 + `supplementary/tripod_decide_checklist.md` | PASS |
| Funding | none to declare (stated in manuscript) | PASS |
| Conflicts of interest | none to declare (stated in manuscript) | PASS |
| AI-use disclosure | LLM used as system component and as blinded annotator; described in §2.4/§2.7 | PASS |
| Preregistration | not deposited; disclosed in Methods §2.5 | DISCLOSED |

## Blocking items before submission

1. **Target journal locked: Frontiers in Pharmacology** (2026-10-22). Abstract 373 words
   against an unverified 350-word fallback (23 words over);
   headings follow Frontiers style; specialty section to be chosen in the submission system
   (candidates: drug-safety / ethnopharmacology-oriented sections).
2. **Figure/table call-outs** — re-audited 2026-12-11 (all six figures and all eight
   numbered tables now have in-text call-outs; Tables 4 and 8 are set inline in the body,
   and the per-seed matrix reference points to Table S1).
   Re-check once more if any section changes again.
3. **Author metadata** — author list, affiliations, ORCIDs and the corresponding-author
   flag are stored in `outputs/submission/frontiers_upload/_form_fields.json`; ICMJE
   disclosure forms remain external and must be completed at submission.
4. **Docx/HTML exports** — regenerated 2026-12-12 from the current manuscripts with
   `scripts/make_docx.py`; PDFs rendered with LibreOffice 26.8.0.3. English HTML is not
   shipped (docx + md only) unless the target journal asks.
   Regenerate before uploading if the manuscripts change again.
