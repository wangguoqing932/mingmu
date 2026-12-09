"""Assemble reviewer_package/ with real files and real hashes.

Reviewer 2 (point 7) and Reviewer 3 (Major 19) ask for the evaluated rules, case
provenance, prompts, predictions and scoring code with a version manifest. This
copies exactly those artefacts and records their SHA-256, so the manifest cannot
claim a file the package does not contain.

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/build_reviewer_package.py
"""
from __future__ import annotations

import hashlib
import io
import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

ROOT = Path(".").resolve()
PKG = ROOT / "reviewer_package"

# (source, destination inside the package, what it is)
FILES: list[tuple[str, str, str]] = [
    # ---- rules actually evaluated ------------------------------------------------
    ("configs/rules.yaml", "rules/rules_shipped.yaml",
     "The content-frozen rule file every scored evaluation ran on (16 rules, 38 citations)."),
    ("configs/snapshots/rules_353431ee.yaml", "rules/snapshot_rules_353431ee.yaml",
     "Archived prior snapshot; differs from the shipped file only by the turmeric rule and citation metadata."),
    ("configs/snapshots/rules_7d4e9406.yaml", "rules/snapshot_rules_7d4e9406.yaml",
     "Second archived snapshot, retained for provenance."),
    ("data/seed/entities_a.csv", "rules/registry_food_herb_133.csv",
     "Food/herb registry: 133 entries; the flags column is what the rule engine matches on."),
    ("data/seed/entities_b.csv", "rules/registry_ophthalmic_drugs_62.csv",
     "Ophthalmic drug registry: 62 entries, 38 class labels, route and mechanism flags."),
    # ---- prompts -----------------------------------------------------------------
    ("reviewer_package/prompts/arbiter_system.txt", "prompts/arbiter_system.txt",
     "Arbiter system prompt, extracted verbatim from src/mingmu_agent/safety_agent.py."),
    ("reviewer_package/prompts/arbiter_user_template.txt", "prompts/arbiter_user_template.txt",
     "Arbiter user-message template (the exact f-string that builds the call)."),
    # ---- predictions -------------------------------------------------------------
    ("outputs/inscope31_full_multirun.jsonl", "predictions/inscope31_full_multirun.jsonl",
     "Full system on the external in-registry series: 31 items x 5 runs = 155 predictions, "
     "with gold level, rule level before arbitration, final level, signals fired and graph-evidence count."),
    ("outputs/inscope31_baselines.jsonl", "predictions/inscope31_baselines.jsonl",
     "Baselines on the same 31 items x 5 runs: graph RAG, keyword RAG, direct LLM, rule-only, rule+KG."),
    ("outputs/baseline_predictions.jsonl", "predictions/baseline_predictions.jsonl",
     "All 10,835 evaluation predictions across the four layers (intval, negval, layer1, inscope)."),
    ("outputs/inscope_split_metrics.json", "predictions/inscope_split_metrics.json",
     "Per-subset metrics, including the 7-literature / 24-registry-scope split used throughout."),
    ("outputs/dev_calibration_predictions_v24.jsonl", "predictions/dev_calibration_predictions_v24.jsonl",
     "Development-set predictions behind the archived logistic recalibration."),
    # ---- scoring / audit code ----------------------------------------------------
    ("scripts/audit_claims_vs_artifacts.py", "scoring/audit_claims_vs_artifacts.py",
     "Recomputes every headline number in the manuscript from the frozen artefacts (44 checks)."),
    ("scripts/derive_canonical_numbers.py", "scoring/derive_canonical_numbers.py",
     "Derives every number the revision quotes, plus the ECE decomposition and arbiter net effect."),
    ("scripts/gate_review_revision.py", "scoring/gate_review_revision.py",
     "Checks the revision against the reviewer points: numbers, forbidden claims, required qualifiers."),
    ("scripts/run_calibration_v24.py", "scoring/run_calibration_v24.py",
     "The calibration procedure, including the ECE convention the paper reports."),
    # ---- case provenance ---------------------------------------------------------
    ("data/datasets/extval-literature-cases/cases_inscope.jsonl", "cases/external_series_inscope.jsonl",
     "The external in-registry series with per-item provenance (PMID, source, reference level)."),
    ("data/datasets/extval-literature-cases/dataset.meta.json", "cases/external_dataset_meta.json",
     "Dataset metadata: role, independence axis, and the split rationale."),
    ("data/datasets/extval-literature-cases/negval.jsonl", "cases/negative_controls.jsonl",
     "The 186 label-absence-matched negative controls."),
    ("data/datasets/intval-exam-bank/dataset.meta.json", "cases/intval_dataset_meta.json",
     "Internal consistency test metadata, including the design-conformance framing decision."),
    ("outputs/writer/llm_annotator_agreement.json", "cases/llm_annotator_agreement.json",
     "Blinded cross-vendor annotator: per-item grades for all 31 items and the resulting kappa."),
    ("docs/manuscript_supplementary/questionnaire_items_responses.csv", "cases/clinician_panel_responses.csv",
     "The three-clinician advisory panel responses, anonymised as A/B/C."),
    # ---- version provenance ------------------------------------------------------
    ("outputs/phase5_provenance.json", "provenance/phase5_provenance.json",
     "Per-artefact SHA-256 provenance recorded at evaluation time."),
    ("outputs/phase5_calibration_v24.json", "provenance/phase5_calibration_v24.json",
     "Calibration record: raw ECE 0.680, archived logistic 0.082, marked not deployed."),
    ("docs/manuscript_supplementary/methodology_version_table.md", "provenance/methodology_version_table.md",
     "Which system version produced which reported number."),
]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git(*args: str) -> str:
    try:
        return subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except Exception:
        return "(git unavailable)"


def main() -> int:
    rows: list[tuple[str, str, int, str]] = []
    missing: list[str] = []

    for src, dst, desc in FILES:
        s = ROOT / src
        if not s.exists():
            missing.append(src)
            continue
        d = PKG / dst
        if s.resolve() == d.resolve():
            pass  # already in place (extracted prompts)
        else:
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, d)
        rows.append((dst, desc, d.stat().st_size, sha256(d)))

    commit = git("rev-parse", "HEAD")
    short = git("rev-parse", "--short", "HEAD")
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    subject = git("log", "-1", "--pretty=%s")

    L: list[str] = []
    L.append("# Reviewer package — Mingmu")
    L.append("")
    L.append("**Purpose.** Frozen artefacts behind every number in the manuscript, supplied so that")
    L.append("the evaluation can be inspected without access to the retired LLM gateway.")
    L.append("")
    L.append(f"**Assembled:** {date.today().isoformat()}　**Repository state:** `{short}` on `{branch}`")
    L.append(f"**Commit subject:** {subject}")
    L.append("")
    L.append("## How the numbers were produced")
    L.append("")
    L.append("1. `rules/rules_shipped.yaml` is the content-frozen rule file (16 rules, SHA-256 prefix")
    L.append("   `9ea0bd41`). Every scored evaluation in the paper ran on it.")
    L.append("2. `predictions/` holds the raw per-item outputs, five runs per external item.")
    L.append("3. `scoring/audit_claims_vs_artifacts.py` recomputes every headline number in the")
    L.append("   manuscript from those files (44 checks, exit 0).")
    L.append("4. `scoring/derive_canonical_numbers.py` derives the revision's numbers, including the")
    L.append("   ECE decomposition and the arbiter net-effect table.")
    L.append("")
    L.append("Reproduce, from the project root:")
    L.append("")
    L.append("```")
    L.append("python -X utf8 scripts/audit_claims_vs_artifacts.py")
    L.append("python -X utf8 scripts/derive_canonical_numbers.py")
    L.append("python -X utf8 scripts/gate_review_revision.py")
    L.append("```")
    L.append("")
    L.append("## Reproducibility, stated precisely")
    L.append("")
    L.append("- The **rule layer is deterministic** and replays bit-identically on the shipped file.")
    L.append("- The **arbitration endpoint is not bit-reproducible.** External results are therefore")
    L.append("  reported as per-case majority over five independent runs, with the per-run spread")
    L.append("  disclosed (0.806–0.935). We do not claim bit-level reproducibility of the full system.")
    L.append("- The LLM gateway used for evaluation has been retired. The frozen files, not a live")
    L.append("  endpoint, are the reproducibility record.")
    L.append("")
    L.append("## Manifest")
    L.append("")
    L.append("| File | Size (bytes) | SHA-256 | What it is |")
    L.append("|---|---|---|---|")
    for dst, desc, size, digest in rows:
        L.append(f"| `{dst}` | {size:,} | `{digest[:16]}…` | {desc} |")
    L.append("")
    L.append("Full digests:")
    L.append("")
    L.append("```")
    for dst, _desc, _size, digest in rows:
        L.append(f"{digest}  {dst}")
    L.append("```")
    L.append("")
    if missing:
        L.append("## Not included (source file absent at assembly time)")
        L.append("")
        for m in missing:
            L.append(f"- `{m}` — absent from the workspace when this package was built; "
                     f"the manifest does not claim it.")
        L.append("")
    L.append("## Licensing")
    L.append("")
    L.append("Third-party drug-label text (FDA DailyMed) and guideline excerpts (AAO Preferred")
    L.append("Practice Pattern) remain under their original terms and are not redistributed here;")
    L.append("the registries contain identifiers and flags derived from them.")
    L.append("")
    (PKG / "MANIFEST.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"[package] {len(rows)} files hashed, {len(missing)} missing")
    for m in missing:
        print("  MISSING:", m)
    print("[package] wrote", PKG / "MANIFEST.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
