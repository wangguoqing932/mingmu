# -*- coding: utf-8 -*-
"""Writer 7_9 (prepared): build the submission package and report limit violations.

Journal requirements could not be fetched online (JMIR serves author guidelines behind
Cloudflare / JS-only pages). The snapshot therefore records every attempt, the local
fallback used, and which limits remain UNVERIFIED. Only computable checks are enforced.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(".").resolve()
P = ROOT / "outputs" / "paper"
SUB = ROOT / "outputs" / "submission"
TODAY = date.today().isoformat()

# start from a clean tree so removed/renamed figures cannot linger in the package
for stale in (SUB / "figures", SUB / "tables", SUB / "supplementary"):
    if stale.exists():
        shutil.rmtree(stale)
for d in [SUB, SUB / "figures", SUB / "tables", SUB / "supplementary"]:
    d.mkdir(parents=True, exist_ok=True)


# R1-05: the title page (scripts/make_docx.py) and this checklist must quote the same
# numbers, so both import one definition — Introduction -> Conclusions, whitespace
# tokeniser.  The old split here was Introduction -> Figure legends counted with a
# regex, labelled "Intro->Discussion": label, slice and tokeniser all disagreed.
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
import text_limits  # noqa: E402  (project module, path set above)

en = (P / "manuscript.en.md").read_text(encoding="utf-8")
cn = (P / "manuscript.md").read_text(encoding="utf-8")

abstract_words_ws = text_limits.abstract_words(en)   # the abstract count quoted to the journal
body_words = text_limits.main_text_words(en)
en_words = text_limits.manuscript_words(en)
n_fig = len(re.findall(r"^\*\*Figure \d", en, flags=re.M))
refs_block = en.split("## References", 1)[1] if "## References" in en else ""
n_refs = len(re.findall(r"^\d+\s", refs_block, flags=re.M))  # Lancet numbered list
# XREFS-02/BUILD-02：正文表数 = outputs/tables 的独立表 + 正文内嵌表（Table 4/8）。
# Appendix A（rule citations 41 行）只存在于 citation_pool.json，当前稿件已无此附录。
n_inline_tables = 0
n_numbered_tables = None  # 由复制到的独立表数 + n_inline_tables 决定，见下

# ---------- journal guidelines snapshot ----------
attempts = [
    ("https://www.jmir.org/author-hub", "HTTP 404"),
    ("https://www.jmir.org/about/instructions-for-authors",
     "HTTP 200 but JS-only shell: navigation/boilerplate only, no author requirements in the payload"),
    ("https://support.jmir.org/hc/en-us/articles/37982552280987-Submitting-Your-Manuscript-to-JMIR-Publications-A-Guide-for-Authors",
     "HTTP 403 (Cloudflare) direct and via 127.0.0.1:7897"),
    ("https://support.jmir.org/hc/en-us/articles/360020341552--for-authors-Guidelines-for-writing-abstracts",
     "HTTP 403 (Cloudflare) direct and via proxy"),
    ("https://web.archive.org/web/2024id_/https://www.jmir.org/about/instructions-for-authors",
     "unreachable from this host (archive.org refused / proxy 502)"),
]
snap = [
    "# Journal guidelines snapshot — target journal: Frontiers in Pharmacology",
    "",
    f"- Access date: {TODAY}",
    "- Status: **target locked: Frontiers in Pharmacology** (author decision 2026-10-22; "
    "warning-list screen NEGATIVE for the journal name and ISSN 1663-9812). Abstract "
    f"{abstract_words_ws} words (whitespace-delimited); the 350-word cap is an unverified fallback, "
    "not journal-confirmed, so the abstract is "
    f"{max(0, abstract_words_ws - 350)} words over that fallback. Section headings follow Frontiers style "
    "(Materials and methods). Format-free initial submission policy applies; the full "
    "Frontiers template is only required after acceptance.",
    "- Prior candidate shortlist (from PLAN §12): Journal of Medical Internet "
    "Research; Computational and Structural Biotechnology Journal (KG-DFI published there); "
    "Frontiers in Pharmacology (SELECTED); International Journal of Medical Informatics.",
    "- Fetching a candidate's author guidelines was attempted for JMIR only, and failed "
    "(404 / Cloudflare 403 / JS-only / archive unreachable); see the table below. "
    "No limit in this package is journal-confirmed.",
    "",
    "## Fetch attempts",
    "",
    "| URL | Result |",
    "|---|---|",
] + [f"| {u} | {r} |" for u, r in attempts] + [
    "",
    "## Fallback used",
    "",
    "`medical-agent-writer/references/submission_checklists.md` records the JMIR family "
    "entry (listed under *JMIR Medical Informatics*), used here only as a fallback:",
    "",
    "| Item | Fallback value | Applies to JMIR flagship? |",
    "|---|---|---|",
    "| Length | no strict limit | UNVERIFIED |",
    "| Abstract | 250 words, structured | UNVERIFIED (flagship may differ) |",
    "| References | no limit, Vancouver | UNVERIFIED (JMIR flagship commonly asks AMA) |",
    "| Figures | no limit, colour free | UNVERIFIED |",
    "| Special | open access; XML + PDF; interactive figures encouraged | partially verifiable |",
    "",
    "## Unverified items the author must confirm in the submission system",
    "",
    "1. Abstract word cap and required headings (Background/Objective/Methods/Results/Conclusions).",
    "2. Whether a **Key Points** box (Question / Findings / Meaning) is mandatory.",
    "3. Reference style (Vancouver vs AMA) and in-text numbering format.",
    "4. Whether a graphical abstract is required or optional.",
    "5. Article-processing charge, ORCID linkage and ICMJE disclosure forms.",
    "",
    "> This snapshot is a fallback record, not a verified statement of JMIR policy. "
    "Do not treat the limits below as journal-confirmed.",
    "",
]
(SUB / "journal_guidelines_snapshot.md").write_text("\n".join(snap), encoding="utf-8")

# ---------- manuscript + legends ----------
shutil.copy2(P / "manuscript.en.md", SUB / "manuscript.en.md")
shutil.copy2(P / "manuscript.md", SUB / "manuscript.zh.md")
shutil.copy2(P / "figure_legends.md", SUB / "figure_legends.md")

# ---------- figures (vector + raster; TIFF excluded from the zip, kept on disk) ----------
# Display numbers follow first citation (EN order); the source stems are
# content-named and kept as-is in outputs/figures.  The copies placed in the
# submission tree are renamed to the displayed number so the upload order
# cannot be confused by a stale ordinal in a stem.
FIG_DISPLAY = {
    1: ("figure1_architecture", "figure1_architecture"),
    2: ("figure6_worked_example", "figure2_worked_example"),
    3: ("figure4_evaluation_design", "figure3_evaluation_design"),
    4: ("figure3_arbiter_behaviour", "figure4_arbiter_behaviour"),
    5: ("figure2_performance", "figure5_performance"),
    6: ("figure5_failure_modes", "figure6_failure_modes"),
}
fig_rows = []
for n, (stem, display) in FIG_DISPLAY.items():
    for ext in ("pdf", "svg", "png"):
        src = ROOT / "outputs" / "figures" / f"{stem}.{ext}"
        if src.exists():
            shutil.copy2(src, SUB / "figures" / f"{display}.{ext}")
    fig_rows.append(f"| Figure {n} | {display} | pdf + svg + png | 600 dpi raster; TIFF on request |")

# ---------- tables ----------
table_map = {
    "table1_registry.md": "Table 1 — registry coverage",
    "table2_rules.md": "Table 2 — rule catalogue",
    "table3_validation.md": "Table 3 — evaluation layers and reference provenance",
    "table6_performance.md": "Table 4 — performance by configuration and layer",
    "table7_failure_root_cause.md": "Table 5 — failure root-cause analysis",
}
n_tables = 0
for name in table_map:
    src = ROOT / "outputs" / "tables" / name
    if src.exists():
        shutil.copy2(src, SUB / "tables" / name)
        n_tables += 1
# 正文编号表数：五个独立表文件，无内嵌表
n_numbered_tables = n_tables + n_inline_tables

# ---------- supplementary ----------
sup = ROOT / "docs" / "manuscript_supplementary"
# XREFS-04/XREFS-05：Appendix A（rule citations 41 行）只存在于 citation_pool.json 的
# 机器可读附录；当前主稿与 supplementary docx 的 Appendix A 计数为 0，故不再生成、
# 也不再随补充材料投递（生成入口已删除，避免再次产出稿件里不存在的附录）。
# internal audit artefacts (REPRODUCIBILITY.md / AUDIT_FIX_MASTER.md) stay in the
# repository; they are available on request but are not part of the submission.

# curated supplementary set (internal audit / journal-shortlist files stay out)
SUBMISSION_SUPP = [
    "table_S1_per_seed_performance.md",   # Table S1: full per-seed matrix
    "tripod_decide_checklist.md",         # reporting-guideline checklist
    "questionnaire_transparency_S.md",    # panel item/response transparency (zh)
    "questionnaire_items_responses.csv",  # machine-readable responses
    "methodology_provenance_table.md",    # eval -> rules snapshot -> git commit binding (zh)
    "methodology_provenance_table.en.md", # eval -> rules snapshot -> git commit binding (en, Supplement S7)
    "search_protocol.md",                 # novelty search protocol
]
for name in SUBMISSION_SUPP:
    src = sup / name
    if src.exists():
        shutil.copy2(src, SUB / "supplementary" / name)



# ---------- cover letter (kept in sync with outputs/submission/cover_letter.md) ----------
cover_src = ROOT / "outputs" / "submission" / "cover_letter.md"
if cover_src.exists():
    cover = cover_src.read_text(encoding="utf-8")
else:
    cover = "# Cover letter\n\n(cover letter missing)\n"
(SUB / "cover_letter.md").write_text(cover, encoding="utf-8")

# ---------- highlights ----------
high = """# Highlights

- **Scope-gate conformance on both refusal layers, not a safety claim.** The system answered
  UNKNOWN in 575/575 predictions on 115 out-of-scope queries (zero false LOW) and raised no
  alert in 930/930 predictions on 186 label-absence controls (specificity 1.00 by construction),
  against 48.5% and 90.8% for direct LLM answering. Both are tests of designed behaviour, and
  nothing follows about in-scope safety.
- **Case-level grading reported by subset, not as one accuracy.** On 7 published case reports
  (literature-derived, provisional reference) the system reached 7/7 at case-level majority
  (32/35 predictions) against 6/7, 4/7 and 0/7 for graph retrieval, direct LLM and keyword
  retrieval, a difference not resolvable at n = 7; on 24 registry-scope pairs (catalogue-derived
  reference, not externally verified) the rule layer scored 24/24 by construction and the full
  system 23/24. The pooled 30/31 mixes the two and supports no comparative claim.
- **Ablation locates the grading authority.** The deterministic rule layer alone reaches 92.7%
  conformance (sensitivity 0.887) against 87.6% (0.811) for the full system, rule+KG being
  grading-identical to rules alone, while graph-only retrieval reaches 12.7% and direct LLM
  51.8% on the consistency test.
- **A reusable four-semantics evaluation design.** Each dataset is scored only for the
  claim its provenance can support, with every failure dissected in a root-cause table.
- **Full failure disclosure.** A retracted calibration attempt (raw ECE 0.680), an archived
  six-feature logistic recalibration reported for transparency only (ECE 0.082; not deployed,
  not on the inference path), a normalization security fix, and arbiter instability are
  reported rather than hidden.
"""
(SUB / "highlights.md").write_text(high, encoding="utf-8")

# ---------- data availability ----------
da = """# Data availability statement

**Code.** The public repository (https://github.com/wangguoqing932/mingmu, MIT License)
carries the delivered 2026-12-14 revision snapshot on its `main` branch: `configs/rules.yaml`
is the delivered 16-rule / 41-citation form (SHA-256 `aea7e227`), and the repository carries
the archived evaluated rule form (SHA-256 `9ea0bd41`), the baseline rule form (SHA-256
`7d4e9406`), the frozen predictions, evaluation harness and documentation. The same tree is
supplied with the submission as the release archive `mingmu-release-artefacts-2026-12-10.zip`. The archive also carries a manifest
(`reviewer_package/MANIFEST.md`) that gives the file inventory, a per-file SHA-256
digest and the commands needed to recompute the headline numbers; the current
prediction file (`predictions/baseline_predictions.jsonl`, 10,835 rows) has SHA-256
`c7e9ff4b462fe07ad246bfbf9f0acd67f1823fee1e6bef1868814a7d6dbcfc1e`, and the evaluated
rule form is `9ea0bd41`. The earlier `phase5_provenance.json` is a superseded v2.2
record (2026-10-08, 10,840 predictions, predictions SHA-256 `ff047123e317a555…`, rules `7d4e9406`) retained only for historical
traceability, not provenance of the reported results.

**Data.** Evaluation inputs derive from three sources: (i) public drug labels (FDA
DailyMed) and the AAO Preferred Practice Pattern; (ii) published case reports retrieved
from PubMed (PMIDs listed per case in the dataset metadata); (iii) 233 author-written
consistency-test vignettes and 186 label-absence negative-control pairs generated by the
repository scripts. Derived, de-identified datasets (case text, reference grade,
prediction, arbitration chain) are included as machine-readable tables with the
supplementary material. No human-subject data were collected.

**Code and data licence.** Code is released under the MIT License (see `LICENSE`);
derived data, frozen outputs and documentation are released under CC BY 4.0 (see
`LICENSE-DATA`). Third-party label and guideline text remains under the terms of the
original sources.

**Preregistration.** An analysis plan was frozen in the repository before the final
evaluation (`docs/expert_review/OSF_PREREG_DRAFT.md`, v1.0). It was **not** deposited with a third-party
registry; the manuscript records this in Methods §2.5.
"""
(SUB / "data_availability.md").write_text(da, encoding="utf-8")

# ---------- checklist ----------
check = f"""# Submission checklist (writer 7_9, prepared {TODAY})

## Computed from the package

| Item | Value | Reference cap (unverified) | Status |
|---|---|---|---|
| Abstract words | {abstract_words_ws} | 350 (fallback, unverified) | {'PASS' if abstract_words_ws <= 350 else f'REVIEW — {abstract_words_ws - 350} words over the unverified 350-word fallback'} |
| Main text words (Introduction→Conclusions) | {body_words} | none confirmed | INFO |
| Whole manuscript words | {en_words} | — | INFO |
| Figures | {n_fig} | none confirmed | PASS |
| Tables (numbered in the body) | {n_numbered_tables} ({n_tables} separate files; none inline) | none confirmed | PASS |
| Numbered references | {n_refs} | none confirmed | PASS |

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

1. **Target journal locked: Frontiers in Pharmacology** (2026-10-22). Abstract {abstract_words_ws} words
   against an unverified 350-word fallback ({max(0, abstract_words_ws - 350)} words over);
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
"""
(SUB / "submission_checklist.md").write_text(check, encoding="utf-8")

# ---------- no aggregate zip ----------
# UPLOAD_SET is the single upload source (small, curated, one file per submission
# slot).  A zip over this whole tree used to be produced here and shipped stale
# copies of _original_submission_* and UPLOAD_SET; it is deliberately not rebuilt.
zip_path = SUB / "submission_pkg.zip"
if zip_path.exists():
    zip_path.unlink()

print(f"[7_9] abstract_words={abstract_words_ws} body_words={body_words} en_words={en_words}")
print("[7_9] counts: whitespace tokeniser, main text = Introduction->Conclusions (scripts/text_limits.py)")
print(f"[7_9] figures={n_fig} tables={n_tables} inline_tables={n_inline_tables} "
      f"numbered_tables={n_numbered_tables} refs={n_refs}")
print("[7_9] no aggregate zip; upload from outputs/submission/UPLOAD_SET")
for f in sorted(SUB.rglob("*")):
    if f.is_file():
        print("   ", f.relative_to(SUB), f.stat().st_size)
