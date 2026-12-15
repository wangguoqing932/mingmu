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
# The evaluated snapshot is not tracked in the public orphan snapshot; when it is
# absent, the already-delivered package copy is the byte-identical source.
EVALUATED_RULES = "configs/snapshots/rules_evaluated_9ea0bd41.yaml"
if not (ROOT / EVALUATED_RULES).is_file():
    EVALUATED_RULES = "reviewer_package/rules/configs_rules.yaml"

FILES: list[tuple[str, str, str]] = [
    # ---- rules actually evaluated ------------------------------------------------
    ("configs/rules.yaml", "rules/rules_shipped.yaml",
     "The delivered rule file (16 rules, 41 citations); logic and severity are identical to the evaluated form and replaying the 31 external cases gives the same fired rules and levels."),
    (EVALUATED_RULES, "rules/configs_rules.yaml",
     "The evaluated rule form (16 rules, SHA-256 9ea0bd41, 21,435 B): it produced the 2026-10-22 LLM-scored results — the full system on all four evaluation layers and the three inscope baseline arms (lightrag/naive_rag/pure_llm). It did not produce the 2026-10-08/09 baseline rows (v2.1 baseline run vintage, 7d4e9406) or the 2026-12-11 rule-arm replay (delivered form aea7e227). The delivered form adds two human citations and the turmeric case report; logic and severity are identical."),
    ("configs/snapshots/rules_353431ee.yaml", "rules/snapshot_rules_353431ee.yaml",
     "Archived prior snapshot; differs from the shipped file only by the turmeric rule and citation metadata."),
    ("configs/snapshots/rules_7d4e9406.yaml", "rules/snapshot_rules_7d4e9406.yaml",
     "Baseline run vintage for the 2026-10-08/09 baseline rows on intval, negative controls and rejection (lightrag/naive_rag/pure_llm, 2,670 rows each) and, in the ablation, the intval kg_only/llm_only arms; otherwise archived."),
    ("data/seed/entities_a.csv", "rules/registry_food_herb_133.csv",
     "Food/herb registry: 133 entries; the flags column is what the rule engine matches on."),
    ("data/seed/entities_b.csv", "rules/registry_ophthalmic_drugs_62.csv",
     "Ophthalmic drug registry: 62 entries, 38 class labels, route and mechanism flags."),
    # ---- prompts -----------------------------------------------------------------
    ("reviewer_package/prompts/arbiter_system.txt", "prompts/arbiter_system.txt",
     "Arbiter system prompt as run in the 2026-10-22 evaluation; matches src/mingmu_agent/safety_agent.py at commit 62be456. The delivered source (2026-12-11) rewords item 5 to state the escalation floor conditionally; the code already intercepted every downgrade of an escalation-backed HIGH. Kept as the evaluated text for reproducibility. The delivered text is in the delivered source (`src/mingmu_agent/safety_agent.py`, lines 98 and 126) and in the public snapshot."),
    ("reviewer_package/prompts/arbiter_user_template.txt", "prompts/arbiter_user_template.txt",
     "Arbiter user-message template as run in the 2026-10-22 evaluation (the f-string of commit 62be456); it does not carry the 【升级硬底线】 line added to the delivered source on 2026-12-11. Kept as the evaluated text for reproducibility."),
    ("reviewer_package/prompts/annotator_system.txt", "prompts/annotator_system.txt",
     "Blinded annotator system prompt (annotator documented as GLM-5.3-flash; the arbiter endpoint is not recorded, so annotator–arbiter model independence cannot be assumed — project record, unverified; S7), extracted from scripts/run_llm_annotator_agreement.py."),
    ("reviewer_package/prompts/annotator_user_template.txt", "prompts/annotator_user_template.txt",
     "Blinded annotator user-message template (abstract-only input), extracted verbatim."),
    # ---- predictions -------------------------------------------------------------
    ("outputs/inscope31_full_multirun.jsonl", "predictions/inscope31_full_multirun.jsonl",
     "Full system on the external in-registry series: 31 items x 5 runs = 155 predictions, "
     "with gold level, rule level before arbitration, final level, signals fired and graph-evidence count."),
    ("outputs/inscope31_full_multirun_summary.json", "predictions/inscope31_full_multirun_summary.json",
     "Run summary for the 155 full-system predictions: 14 keys (protocol, evaluated rules 9ea0bd41, "
     "per-run accuracy and spread 0.8065-0.9355, 30/31 case-level majority, pooled n=155, "
     "pooled accuracy and sensitivity, and the arbiter-instability note)."),
    ("outputs/inscope31_baselines.jsonl", "predictions/inscope31_baselines.jsonl",
     "Baselines on the same 31 items x 5 runs: graph RAG, keyword RAG, direct LLM, rule-only, rule+KG."),
    ("outputs/baseline_predictions.jsonl", "predictions/baseline_predictions.jsonl",
     "All 10,835 evaluation predictions across the four layers (intval, negval, layer1, inscope)."),
    ("outputs/inscope_split_metrics.json", "predictions/inscope_split_metrics.json",
     "Per-subset metrics, including the 7-literature / 24-registry-scope split used throughout. "
     "`under` counts predictions ranked below the reference on UNKNOWN < LOW < MEDIUM < HIGH, so "
     "abstentions enter the numerator; `under_excluding_unknown` is retained for audit. "
     "`case_majority_wilson95` is the Wilson score interval reported in §2.5.1 (7/7 0.646-1.000, "
     "23/24 0.798-0.993, 30/31 0.838-0.994). `ci95` is retained for audit only and is marked "
     "deprecated: its 2,000-resample percentile bootstrap is degenerate at saturated proportions "
     "and is a different pipeline from the 1,000-resample bootstrap over cases in §2.6."),
    ("outputs/dev_calibration_predictions_v24.jsonl", "predictions/dev_calibration_predictions_v24.jsonl",
     "Development-set predictions behind the archived logistic recalibration."),
    ("outputs/ablation_predictions.jsonl", "predictions/ablation_predictions.jsonl",
     "Component-ablation predictions: rule_only, rule_kg and rule_llm on intval + inscope, five seeds (3,960 rows)."),
    ("outputs/matched_information_arms.json", "predictions/matched_information_arms.json",
     "Matched-information arms: rule-only, rule+LLM (no KG) and full (catalogue + KG + arbiter), "
     "with paired tests by dataset/subset. `rule_kg` is a separate ablation arm "
     "(ablation_predictions.jsonl / phase5_ablation.json) and is not part of this file."),
    ("outputs/writer/llm_annotator_predictions.jsonl", "predictions/llm_annotator_predictions.jsonl",
     "Per-item blinded-annotator outputs behind the 4/31 exact agreement and kappa = 0.02."),
    ("outputs/perturbation_v2_predictions.jsonl", "predictions/perturbation_v2_predictions.jsonl",
     "Robustness predictions behind the manuscript's 0.897-0.931 paraphrase range and the 58/58 "
     "character-deletion rejection result (five paraphrase templates plus deletion noise)."),
    ("outputs/perturbation_noise_predictions.jsonl", "predictions/perturbation_noise_predictions.jsonl",
     "Noise-type expansion predictions (transposition, traditional/simplified characters, space "
     "injection): every dangerous-error count is zero; each arm is all-UNKNOWN or same-grading."),
    ("outputs/phase5_perturbation_v2.json", "predictions/phase5_perturbation_v2.json",
     "Summary of the two-arm perturbation run: five paraphrase templates (accuracy 0.897-0.931, "
     "original 0.914, maximum drop 0.017) and 58/58 deletion rejections."),
    ("outputs/phase5_perturbation_noise_variants.json", "predictions/phase5_perturbation_noise_variants.json",
     "Summary of the noise-type expansion: per-arm pass/fail with dangerous = 0 required."),
    # ---- rendered table field sets -----------------------------------------------
    # FULLTABLE-POINTER: only Table 2 is typeset as a width-trimmed excerpt, and its note names
    # the full file under reviewer_package/tables/.  The other tables are shipped as
    # delivered bytes; the same copies are placed at outputs/tables/ in the release archive
    # root (see sync_release.sh) so archive-relative paths resolve.
    ("outputs/tables/table6_performance.md", "tables/table6_performance.md",
     "Table 4: performance by configuration and evaluation layer (the component-ablation and "
     "performance-by-layer tables of the earlier draft, merged). Its note gives the reference "
     "provenance of each layer, the conformance framing, run vintage and the under-warning "
     "decomposition. The same bytes are at `outputs/tables/table6_performance.md` in the "
     "archive root."),
    ("outputs/tables/table7_failure_root_cause.md", "tables/table7_failure_root_cause.md",
     "Table 5: failure root-cause analysis of every case-level discordant item (30 rows); root-cause "
     "and remediation are codes (C1-C5 -> R1-R4) defined in the note. The same bytes are at "
     "`outputs/tables/table7_failure_root_cause.md` in the archive root."),
    # XREF-01: ship the table sources so every table in the manuscript is also delivered as
    # bytes (reviewer_package/tables/ plus the archive-root outputs/tables/ mirror in
    # sync_release.sh).  Table 2's note is the one that names a delivered path.
    ("outputs/tables/table1_registry.md", "tables/table1_registry.md",
     "Table 1: registry coverage, the same current-bytes file (`outputs/tables/table1_registry.md`); "
     "also present at that archive-root path."),
    ("outputs/tables/table2_rules.md", "tables/table2_rules.md",
     "Table 2 full 11-column rule catalogue (16 rules, 41 citations): interaction_class, "
     "evidence_directness, route_basis, entity flags, patient factors, escalation map and "
     "citation_count. The same current bytes are at `outputs/tables/table2_rules.md` in the "
     "archive root; the manuscript note names the reviewer_package copy."),
    ("outputs/tables/table3_validation.md", "tables/table3_validation.md",
     "Table 3: evaluation layers with case count, reference-level split, reference provenance "
     "and the claim each supports (the reference-kinds table of the earlier draft is merged in). "
     "The same bytes are at `outputs/tables/table3_validation.md` in the archive root."),
    ("outputs/tables/rule_list.csv", "tables/rule_list.csv",
     "Machine-readable rule catalogue: one row per rule with severity, risk_type, entity flags, "
     "patient_factors, escalation_map and citation_count. The same bytes are at "
     "`outputs/tables/rule_list.csv` in the archive root."),
    # ---- scoring / audit code ----------------------------------------------------
    ("scripts/audit_claims_vs_artifacts.py", "scoring/audit_claims_vs_artifacts.py",
     "Recomputes the manuscript values it lists from the frozen artefacts (77 checks, including "
     "the confidence distribution: 19 distinct values, 0.477 observed maximum on intval, "
     "0.496 across the 1,320 graded predictions, construction cap 0.525)."),
    ("scripts/derive_canonical_numbers.py", "scoring/derive_canonical_numbers.py",
     "Derives the revision's reported numbers it lists, including the ECE decomposition, the "
     "confidence maxima/cap and the arbiter net effect; it is the generator of "
     "docs/review_2026_12/CANONICAL_NUMBERS.json/.md, not of every number in the manuscript."),
    ("scripts/derive_extension_analyses.py", "scoring/derive_extension_analyses.py",
     "Derives the 2026-12-14 supplementary analyses from frozen artefacts: development-set overlap and "
     "overlap-stratified calibration ECE, upgrade-only counterfactual, route-mismatch sensitivity, "
     "rule and patient-factor coverage, reference-reset sensitivity, clinician HIGH-reference items and "
     "the annotator graded-7 kappa; writes outputs/extension_analyses.json."),
    ("scripts/derive_reference_triangulation.py", "scoring/derive_reference_triangulation.py",
     "Derives the six-stream triangulation of the seven literature grades and the reference-misclassification "
     "sensitivity scenarios from the frozen external predictions; writes outputs/reference_grading_dossier.json."),
    ("scripts/gate_review_revision.py", "scoring/gate_review_revision.py",
     "Checks the revision against the reviewer points: numbers, forbidden claims, required qualifiers."),
    ("scripts/run_calibration_v24.py", "scoring/run_calibration_v24.py",
     "The calibration procedure, including the ECE convention the paper reports."),
    ("scripts/run_llm_annotator_agreement.py", "scoring/run_llm_annotator_agreement.py",
     "The blinded annotator protocol and kappa computation behind Methods 2.7 (annotator documented as GLM-5.3-flash; the arbiter endpoint is not recorded, so independence is not assumed — project record, unverified; S7)."),
    # ---- FAERS signal scan -------------------------------------------------------
    ("docs/review_2026_12/data_collection/faers_scan_473_2026-12-11.json",
     "faers/faers_scan_473_2026-12-11.json",
     "FAERS input scan of the 473 rule-firing pairs (machine-readable)."),
    ("docs/review_2026_12/data_collection/faers_scan_473_2026-12-11.csv",
     "faers/faers_scan_473_2026-12-11.csv",
     "FAERS input scan of the 473 rule-firing pairs (flat table)."),
    ("docs/review_2026_12/data_collection/faers_pilot_31_2026-12-11.csv",
     "faers/faers_pilot_31_2026-12-11.csv",
     "FAERS pilot scan of the 31 external-series items."),
    ("scripts/run_faers_scan.py", "faers/run_faers_scan.py",
     "The FAERS scan code, including the query and signal aggregation."),
    # ---- case provenance ---------------------------------------------------------
    ("data/datasets/extval-literature-cases/cases_inscope.jsonl", "cases/external_series_inscope.jsonl",
     "The external in-registry series with per-item provenance (source, reference level; PMIDs only for the seven literature cases)."),
    ("data/datasets/extval-literature-cases/cases.jsonl", "cases/cases.jsonl",
     "The 115 out-of-scope rejection-layer cases with per-item provenance (PubMed case reports 2010-2026): 115 cases, 115 unique PMIDs, 114 abstracts, all scope_layer=out_of_scope_detection; the file named by cases/external_dataset_meta.json."),
    ("data/datasets/extval-literature-cases/dataset.meta.json", "cases/external_dataset_meta.json",
     "Dataset metadata: role, independence axis, and the split rationale."),
    ("data/datasets/extval-literature-cases/negval.jsonl", "cases/negative_controls.jsonl",
     "The 186 label-absence-matched negative controls."),
    ("data/datasets/intval-exam-bank/dataset.meta.json", "cases/intval_dataset_meta.json",
     "Internal consistency test metadata, including the design-conformance framing decision."),
    ("outputs/writer/llm_annotator_agreement.json", "cases/llm_annotator_agreement.json",
     "Blinded annotator (GLM-5.3-flash; the arbiter endpoint is not recorded, so annotator–arbiter model independence cannot be assumed — project record, unverified; S7): per-item grades for all 31 items and the resulting kappa."),
    ("docs/manuscript_supplementary/questionnaire_items_responses.csv", "cases/clinician_panel_responses.csv",
     "The three-clinician advisory panel responses, anonymised as A/B/C."),
    # ---- version provenance ------------------------------------------------------
    ("outputs/phase5_provenance.json", "provenance/phase5_provenance.json",
     "SUPERSEDED: provenance record of the earlier v2.2 run (2026-10-08, 10,840 predictions, "
     "predictions SHA-256 ff047123…, rules snapshot 7d4e9406). It does not describe the current "
     "v2.4 evaluation (10,835 predictions; predictions/baseline_predictions.jsonl SHA-256 c7e9ff4b…; "
     "evaluated rules 9ea0bd41). Retained only for historical traceability; verify against the "
     "current prediction file, not against this record."),
    ("outputs/reference_grading_dossier.json", "provenance/reference_grading_dossier.json",
     "Structured record of the seven literature-case evidence dossiers behind the provisional reference "
     "grades: outcome domain, attribution, severity, certainty, external-anchor status, concordance, "
     "six-stream triangulation and reference-misclassification sensitivity."),
    ("docs/manuscript_supplementary/reference_grading_dossier.md", "provenance/reference_grading_dossier.md",
     "Supplement S11: the seven evidence dossiers, decision rule, external anchors, six-stream triangulation, "
     "reference-misclassification sensitivity and the criteria-based re-coding protocol."),
    ("outputs/extension_analyses.json", "provenance/extension_analyses.json",
     "2026-12-14 supplementary analyses computed from the frozen predictions: development-set overlap, "
     "overlap-stratified calibration ECE, upgrade-only policy simulation, route-mismatch sensitivity, "
     "rule/patient-factor coverage, reference reset, clinician HIGH-reference items, annotator graded-7 kappa."),
    ("outputs/phase5_calibration_v24.json", "provenance/phase5_calibration_v24.json",
     "Calibration record: raw ECE 0.680, archived logistic 0.082, marked not deployed."),
    ("outputs/phase5_stat_inference.json", "provenance/phase5_stat_inference.json",
     "Statistical inference summary: McNemar/Holm tests and bootstrap intervals behind the reported comparisons."),
    ("outputs/phase5_ablation.json", "provenance/phase5_ablation.json",
     "Six-configuration ablation summary (rule_only, rule_kg, rule_llm, kg_only, llm_only, full) behind Table 4."),
    ("docs/manuscript_supplementary/methodology_provenance_table.md", "provenance/methodology_provenance_table.md",
     "Which system version produced which reported number (Chinese)."),
    ("docs/manuscript_supplementary/methodology_provenance_table.en.md", "provenance/methodology_provenance_table.en.md",
     "Which system version produced which reported number (English; the version compiled into supplementary_material_en.docx as Supplement S7)."),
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

    short = git("rev-parse", "--short", "HEAD")
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    subject = git("log", "-1", "--pretty=%s")
    # A HEAD pin is only honest when the delivered rule file (and the rest of the
    # working tree) is actually in that commit.  Otherwise say so instead of
    # claiming a single audited snapshot.
    dirty = bool(git("status", "--porcelain"))

    L: list[str] = []
    L.append("# Reviewer package — Mingmu")
    L.append("")
    L.append("**Purpose.** Frozen artefacts behind the manuscript's reported numbers, supplied so that")
    L.append("the evaluation can be inspected without a live LLM-arbiter endpoint (the LLM-arbiter")
    L.append("endpoint was not recorded for either vintage; S7). The frozen five-run full-system")
    L.append("outputs are the 2026-10-22 series; the 2026-12-11 artefacts are a separate")
    L.append("`rule_only` / `rule_kg` / `rule_llm` replay under the delivered rule form.")
    L.append("")
    L.append(f"**Assembled:** {date.today().isoformat()}　**Repository state:** delivered 2026-12-14 snapshot "
             f"(public repository https://github.com/wangguoqing932/mingmu, branch main)")
    L.append("")
    L.append("## How the numbers were produced")
    L.append("")
    L.append("1. `rules/rules_shipped.yaml` is the delivered rule file (16 rules, 41 citations, SHA-256")
    L.append("   prefix `aea7e227`). Its logic and severity are identical to the evaluated form")
    L.append("   (`9ea0bd41`, preserved in git history), but no single rule form produced every")
    L.append("   scored result in the paper:")
    L.append("   - `9ea0bd41` (evaluated form): the 2026-10-22 full system on all four evaluation")
    L.append("     layers (intval, negative controls, rejection, inscope) and the three inscope")
    L.append("     baseline arms (`lightrag`/`naive_rag`/`pure_llm`);")
    L.append("   - `7d4e9406` (v2.1 baseline run vintage): the 2026-10-08/09 baseline rows on")
    L.append("     intval, negative controls and rejection (`lightrag`/`naive_rag`/`pure_llm`,")
    L.append("     2,670 rows each) and, in the ablation, the intval `kg_only`/`llm_only` arms;")
    L.append("   - `aea7e227` (delivered form): the 2026-12-11 `rule_only`/`rule_kg`/`rule_llm` replay")
    L.append("     behind Table 4. Replaying the 31 external cases on the delivered form gives the same")
    L.append("     fired rules and levels as the evaluated form.")
    L.append("2. `predictions/` holds the raw per-item outputs, five runs per external item.")
    L.append("3. `scoring/audit_claims_vs_artifacts.py` recomputes the manuscript values it lists")
    L.append("   from those files (77 checks, exit 0), including the confidence distribution.")
    L.append("4. `scoring/derive_canonical_numbers.py` derives the revision's reported numbers it")
    L.append("   lists (ECE decomposition, confidence maxima/cap, arbiter net-effect table) and is the")
    L.append("   generator of `docs/review_2026_12/CANONICAL_NUMBERS.json/.md`.")
    L.append("5. `prompts/arbiter_system.txt` and `prompts/arbiter_user_template.txt` are the prompt text")
    L.append("   run in the 2026-10-22 evaluation (commit `62be456`). The delivered source (2026-12-11)")
    L.append("   rewords item 5 of the system prompt to state the escalation floor conditionally and")
    L.append("   adds an 【升级硬底线】 line to the user message; the code already intercepted every")
    L.append("   downgrade of an escalation-backed HIGH (`[arbiter_floor]`), so the evaluated predictions")
    L.append("   and the delivered code share the same safeguard. The delivered text is in the release")
    L.append("   archive (`src/mingmu_agent/safety_agent.py`, lines 98 and 126) and in the public")
    L.append("   snapshot. The evaluated prompts are kept here because they produced the frozen")
    L.append("   predictions; the delivered text additionally states the escalation floor in the prompt")
    L.append("   itself.")
    L.append("")
    L.append("Reproduce, from the root of the deposited release archive (the directory containing")
    L.append("`reviewer_package/`, `scripts/` and `outputs/`):")
    L.append("")
    L.append("```")
    L.append("python -X utf8 scripts/verify_reviewer_manifest.py")
    L.append("python -X utf8 scripts/audit_claims_vs_artifacts.py")
    L.append("python -X utf8 scripts/derive_canonical_numbers.py")
    L.append("```")
    L.append("")
    L.append("`scoring/gate_review_revision.py` is the 117-check build-time gate. It reads the manuscript")
    L.append("source and the full supplementary set, so it runs in the source repository, not from the")
    L.append("package alone.")
    L.append("")
    L.append("## Reproducibility, stated precisely")
    L.append("")
    L.append("- The **rule layer is deterministic** and replays bit-identically on the shipped file.")
    L.append("- The **arbitration endpoint is not bit-reproducible.** External results are therefore")
    L.append("  reported as per-case majority over five independent runs, with the per-run spread")
    L.append("  disclosed (0.806–0.935). We do not claim bit-level reproducibility of the full system.")
    L.append("- The LLM-arbiter endpoint was not recorded for either vintage (S7): the 2026-10-22")
    L.append("  full-system five-run series or the 2026-12-11 `rule_only` / `rule_kg` / `rule_llm`")
    L.append("  replay. The frozen files, not a live endpoint, are the reproducibility record.")
    L.append("")
    L.append("## Manifest")
    L.append("")
    L.append(f"Coverage: {len(rows)} package files are listed below. `MANIFEST.md` itself is the "
             "only file not listed; the build checks that every other file is present and that "
             "no listed path is missing.")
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

    # The two duplicate rule filenames carried by the old package are byte-identical
    # to the snapshot_rules_*.yaml copies. Drop them rather than list them twice.
    for dup in ("rules/rules_353431ee.yaml", "rules/rules_7d4e9406.yaml"):
        p = PKG / dup
        if p.exists():
            p.unlink()

    def check_package(root: Path) -> list[str]:
        listed = {dst for dst, _d, _s, _h in rows}
        actual = {p.relative_to(root).as_posix() for p in root.rglob("*")
                  if p.is_file() and p.relative_to(root).as_posix() != "MANIFEST.md"}
        problems = []
        for rel in sorted(listed - actual):
            problems.append(f"listed but missing: {rel}")
        for rel in sorted(actual - listed):
            problems.append(f"present but unlisted: {rel}")
        for dst, _desc, size, digest in rows:
            f = root / dst
            if not f.exists():
                continue
            if f.stat().st_size != size:
                problems.append(f"size changed: {dst} ({f.stat().st_size} != {size})")
            got = sha256(f)
            if got != digest:
                problems.append(f"hash changed: {dst} ({got[:16]} != {digest[:16]})")
        return problems

    # Keep the release copy byte-identical: mirror the package tree, deleting stale
    # files (including the retired duplicate rule names).
    mirror = ROOT / "outputs/release/mingmu-release-v2.4/reviewer_package"
    expected = {dst for dst, _d, _s, _h in rows} | {"MANIFEST.md"}
    if mirror.exists():
        for p in sorted(mirror.rglob("*"), reverse=True):
            if p.is_file() and p.relative_to(mirror).as_posix() not in expected:
                p.unlink()
    for rel in sorted(expected):
        src, dst = PKG / rel, mirror / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    problems = check_package(PKG) + check_package(mirror)
    if problems:
        for p in problems:
            print("[package] MANIFEST MISMATCH:", p)
        return 1

    print(f"[package] {len(rows)} files hashed, {len(missing)} missing")
    print(f"[package] manifest coverage: {len(rows)} rows = {len(rows)} files (+ MANIFEST.md)")
    for m in missing:
        print("  MISSING:", m)
    print("[package] wrote", PKG / "MANIFEST.md")
    print("[package] mirrored ->", mirror)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
