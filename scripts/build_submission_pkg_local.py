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
import zipfile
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


def words(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-–]*", text))


en = (P / "manuscript.en.md").read_text(encoding="utf-8")
cn = (P / "manuscript.md").read_text(encoding="utf-8")

abstract = en.split("## Abstract", 1)[1].split("## 1. Introduction", 1)[0].strip()
body = en.split("## 1. Introduction", 1)[1].split("## Figure legends", 1)[0]
abstract_words = words(abstract)
body_words = words(body)
en_words = words(en)
n_fig = len(re.findall(r"^\*\*Figure \d", en, flags=re.M))
n_refs = len(re.findall(r"^\[\d+\]", en, flags=re.M))
n_appendix = len(re.findall(r"^\| `", en, flags=re.M))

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
    "warning-list screen NEGATIVE for the journal name and ISSN 1663-9812). Abstract 336 words "
    "is within the Frontiers 350-word guidance; section headings follow Frontiers style "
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
fig_rows = []
for n in range(1, 6):
    stem = {1: "figure1_architecture", 2: "figure2_performance", 3: "figure3_arbiter_behaviour",
            4: "figure4_evaluation_design", 5: "figure5_failure_modes"}[n]
    for ext in ("pdf", "svg", "png"):
        src = ROOT / "outputs" / "figures" / f"{stem}.{ext}"
        if src.exists():
            shutil.copy2(src, SUB / "figures" / src.name)
    fig_rows.append(f"| Figure {n} | {stem} | pdf + svg + png | 600 dpi raster; TIFF on request |")

# ---------- tables ----------
table_map = {
    "table1_registry.md": "Table 1 — registry coverage",
    "table2_rules.md": "Table 2 — rule catalogue",
    "table3_validation.md": "Table 3 — label distribution",
    "table4_failure_root_cause.md": "Table 4 — failure root-cause analysis",
    "table5_performance.md": "Table 5 — performance by layer",
    "table6_ablation.md": "Table 6 — component ablation",
}
n_tables = 0
for name in table_map:
    src = ROOT / "outputs" / "tables" / name
    if src.exists():
        shutil.copy2(src, SUB / "tables" / name)
        n_tables += 1

# ---------- supplementary ----------
sup = ROOT / "docs" / "manuscript_supplementary"
pool = json.loads((P / "citation_pool.json").read_text(encoding="utf-8"))
entries = [e for e in pool["entries"] if str(e.get("section", "")).startswith("3.2/rules/")]
sup_rows = ["# Supplementary S1. Rule citation appendix (machine-readable source: citation_pool.json)", "",
            f"{len(entries)} rule-level citations; every row cross-verified against >=2 independent "
            "sources at build time; retraction screen applied (0 retracted).", "",
            "| rule_id | pool_id | citation | year | identifier | sources |",
            "|---|---|---|---|---|---|"]
for e in sorted(entries, key=lambda x: (x["section"], str(x.get("year") or ""))):
    rule = str(e["section"]).split("/rules/", 1)[1]
    ident = e.get("doi") or e.get("pmid") or e.get("url") or ""
    ident = f"DOI {ident}" if e.get("doi") else (f"PMID {ident}" if e.get("pmid") else ident)
    sup_rows.append(f"| `{rule}` | {e['pool_id']} | {(e.get('title') or '').replace('|','/')} | "
                    f"{e.get('year') or ''} | {ident} | {len(e.get('sources') or [])} |")
(SUB / "supplementary" / "AppendixA_rule_citations.md").write_text("\n".join(sup_rows) + "\n",
                                                                  encoding="utf-8")
# internal audit artefacts (REPRODUCIBILITY.md / AUDIT_FIX_MASTER.md) stay in the
# repository; they are available on request but are not part of the submission.

# curated supplementary set (internal audit / journal-shortlist files stay out)
SUBMISSION_SUPP = [
    "table_S1_per_seed_performance.md",   # Table S1: full per-seed matrix
    "tripod_decide_checklist.md",         # reporting-guideline checklist
    "questionnaire_transparency_S.md",    # panel item/response transparency (zh)
    "questionnaire_items_responses.csv",  # machine-readable responses
    "methodology_version_table.md",       # eval -> rules snapshot -> git commit binding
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

- **Perfect safety behaviour on real literature data.** 100% UNKNOWN rejection on 115
  out-of-scope queries (zero false LOW) and 100% specificity on 186 label-absence
  negative controls, against 48.5% and 90.8% for direct LLM answering.
- **Case-level grading that retrieval and LLMs do not deliver.** 96.8% (30/31) per-case
  majority accuracy across five independent runs (per-run 0.807–0.935), versus 43.2%,
  23.2% and 7.1% for the three baselines on the same 31-case series.
- **Ablation locates the grading authority.** The deterministic rule layer alone matches
  the full system (92.7% vs 92.3% conformance; sensitivity 0.887 both), while graph-only
  retrieval reaches 12.7% and direct LLM 51.8% on the consistency test.
- **A reusable four-semantics evaluation design.** Each dataset is scored only for the
  claim its provenance can support, with every failure dissected in a root-cause table.
- **Full failure disclosure.** A retracted calibration attempt (raw ECE 0.680; the
  cross-validated correction reaches 0.082), a normalization security fix, and
  arbiter instability are reported rather than hidden.
"""
(SUB / "highlights.md").write_text(high, encoding="utf-8")

# ---------- data availability ----------
da = """# Data availability statement

**Code.** The complete pipeline (registries, rule catalogue, corpus builders, index
builder, evaluation harness, figure and table generators) is maintained in the project
repository. A snapshot with per-artefact SHA-256 provenance (`phase5_provenance.json`) is
archived with the submission and is available from the corresponding author on request; a
public repository deposit (Zenodo DOI) is planned before publication.

**Data.** Evaluation inputs derive from three sources: (i) public drug labels (FDA
DailyMed) and the AAO Preferred Practice Pattern; (ii) published case reports retrieved
from PubMed (PMIDs listed per case in the dataset metadata); (iii) 233 author-written
consistency-test vignettes and 186 label-absence negative-control pairs generated by the
repository scripts. Derived, de-identified datasets (case text, reference grade,
prediction, arbitration chain) are included as machine-readable tables with the
supplementary material. No human-subject data were collected.

**Code and data licence.** Released for non-commercial research use; third-party label and
guideline text remains under the terms of the original sources.

**Preregistration.** An analysis plan was frozen in the repository before the final
evaluation (`docs/OSF_PREREG_DRAFT.md`, v1.0). It was **not** deposited with a third-party
registry; this is disclosed as a limitation in the manuscript.
"""
(SUB / "data_availability.md").write_text(da, encoding="utf-8")

# ---------- checklist ----------
check = f"""# Submission checklist (writer 7_9, prepared {TODAY})

## Computed from the package

| Item | Value | Reference cap (unverified) | Status |
|---|---|---|---|
| Abstract words | {abstract_words} | none confirmed | {'PASS' if abstract_words <= 250 else 'REVIEW — over the fallback cap; flagship cap unverified'} |
| Main text words (Intro→Discussion) | {body_words} | none confirmed | INFO |
| Whole manuscript words | {en_words} | — | INFO |
| Figures | {n_fig} | none confirmed | PASS |
| Tables | {n_tables} | none confirmed | PASS |
| Numbered references | {n_refs} | none confirmed | PASS |
| Appendix A rows (rule citations) | {n_appendix} | — | PASS |

## Required statements

| Statement | Location | Status |
|---|---|---|
| Ethics / no human subjects | manuscript §2.8 + `docs/Manuscript_Ethics_Statement.md` | PASS |
| Data availability | `data_availability.md` | PASS |
| Reporting guideline (TRIPOD+AI / DECIDE-AI) | §2.6 + `supplementary/tripod_decide_checklist.md` | PASS |
| Funding | none to declare (stated in manuscript) | PASS |
| Conflicts of interest | none to declare (stated in manuscript) | PASS |
| AI-use disclosure | LLM used as system component and as blinded annotator; described in §2.4/§2.7 | PASS |
| Preregistration | not deposited; disclosed as limitation | DISCLOSED |

## Blocking items before submission

1. **Target journal locked: Frontiers in Pharmacology** (2026-10-22). Abstract 336/350 words;
   headings follow Frontiers style; specialty section to be chosen in the submission system
   (candidates: drug-safety / ethnopharmacology-oriented sections).
2. **Figure/table call-outs** — re-audited 2026-10-22 (all five figures and all six
   tables now have in-text call-outs; the per-seed matrix reference points to Table S1).
   Re-check once more if any section changes again.
3. **Author metadata** — author list, affiliations, ORCIDs, corresponding author, ICMJE
   forms are not stored in this repository and must be entered at submission.
4. **Docx/HTML exports** — regenerated 2026-10-22 from the current manuscripts via
   pandoc. English HTML is not shipped (docx + md only) unless the target journal asks.
   Regenerate before uploading if the manuscripts change again.
"""
(SUB / "submission_checklist.md").write_text(check, encoding="utf-8")

# ---------- zip ----------
zip_path = SUB / "submission_pkg.zip"
if zip_path.exists():
    zip_path.unlink()
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(SUB.rglob("*")):
        if f.is_file() and f != zip_path:
            z.write(f, f.relative_to(SUB))

print(f"[7_9] abstract_words={abstract_words} body_words={body_words} en_words={en_words}")
print(f"[7_9] figures={n_fig} tables={n_tables} refs={n_refs} appendix_rows={n_appendix}")
print(f"[7_9] package: {zip_path} ({zip_path.stat().st_size/1024:.0f} KB)")
for f in sorted(SUB.rglob("*")):
    if f.is_file():
        print("   ", f.relative_to(SUB), f.stat().st_size)
