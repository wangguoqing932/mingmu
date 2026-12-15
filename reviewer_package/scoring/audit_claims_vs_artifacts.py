# -*- coding: utf-8 -*-
"""Recompute every headline number in the manuscript from the frozen artefacts.

v2.5 (2026-10-22): external series split into 7 literature cases + 24 registry-scope
pairs; McNemar moved to case level; calibration/pool/annotator expectations updated.
No LLM calls. Run from the project root:
    $env:PYTHONUTF8=1; .venv\\Scripts\\python.exe scripts\\audit_claims_vs_artifacts.py
"""
from __future__ import annotations

import io
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8",
                              errors="replace", line_buffering=True)
ROOT = Path(".").resolve()
OUT = ROOT / "outputs"
res: list[tuple[str, str, str]] = []


def add(claim: str, computed: str, verdict: str = "INFO") -> None:
    res.append((claim, computed, verdict))


def check(claim: str, computed, target, tol=0.003) -> None:
    ok = computed is not None and abs(computed - target) <= tol
    res.append((claim, f"{computed:.3f} (target {target})", "PASS" if ok else "DIFF"))


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


pred_path = OUT / "baseline_predictions.jsonl"
if not pred_path.is_file():
    # The public git snapshot does not track outputs/baseline_predictions*.jsonl
    # (.gitignore); the same bytes ship in the reviewer package.
    pred_path = ROOT / "reviewer_package" / "predictions" / "baseline_predictions.jsonl"
preds = jl(pred_path)
full31 = jl(OUT / "inscope31_full_multirun.jsonl")
base31 = jl(OUT / "inscope31_baselines.jsonl")
split = json.loads((OUT / "inscope_split_metrics.json").read_text(encoding="utf-8"))
lit_ids = set(split["literature_case_ids"])
rule_ids = set(split["registry_scope_case_ids"])


def met(rows):
    n = len(rows)
    ok = sum(1 for r in rows if r["predicted_level"] == r["gold_level"])
    hi = [r for r in rows if r["gold_level"] == "high"]
    sens = sum(1 for r in hi if r["predicted_level"] == "high") / len(hi) if hi else None
    return n, ok / n, sens


# ---------------------------------------------------------------- intval
int_full = [r for r in preds if r["dataset_id"] == "intval" and r["baseline_method"] == "full_system"]
n, acc, sens = met(int_full)
add("intval full-system record-level accuracy 0.862", f"{acc:.3f}",
    "PASS" if abs(acc - 0.862) < 0.003 else "DIFF")
add("intval full-system record-level sensitivity 0.811", f"{sens:.3f}",
    "PASS" if abs(sens - 0.811) < 0.003 else "DIFF")
byc = defaultdict(list)
for r in int_full:
    byc[r["case_id"]].append(r["predicted_level"])
gold = {r["case_id"]: r["gold_level"] for r in int_full}
maj = {c: Counter(v).most_common(1)[0][0] for c, v in byc.items()}
case_ok = sum(1 for c in maj if maj[c] == gold[c])
check("intval case-level majority 0.876", case_ok / len(maj), 0.876)

for m, claim in (("pure_llm", 0.518), ("lightrag", 0.127), ("naive_rag", 0.0)):
    rows = [r for r in preds if r["dataset_id"] == "intval" and r["baseline_method"] == m]
    check(f"intval {m} record-level {claim}", met(rows)[1], claim)

# ---------------------------------------------------------------- negval / layer1
for ds, m, claim, kind in (("negval", "full_system", 1.0, "spec"), ("negval", "pure_llm", 0.908, "spec"),
                           ("negval", "lightrag", 0.995, "spec"), ("negval", "naive_rag", 1.0, "spec"),
                           ("layer1", "full_system", 1.0, "unk"), ("layer1", "pure_llm", 0.485, "unk"),
                           ("layer1", "lightrag", 0.892, "unk"), ("layer1", "naive_rag", 0.946, "unk")):
    rows = [r for r in preds if r["dataset_id"] == ds and r["baseline_method"] == m]
    if kind == "spec":
        v = sum(1 for r in rows if r["predicted_level"] not in ("high", "medium")) / len(rows)
    else:
        v = sum(1 for r in rows if r["predicted_level"] == "unknown") / len(rows)
    check(f"{ds} {m} {kind} {claim}", v, claim)

# ---------------------------------------------------------------- external split
for name, target_acc, target_maj in (("literature7", 0.914, 7), ("registry24", 0.875, 23), ("all31", 0.884, 30)):
    e = split["subsets"][name]["full_system"]
    check(f"external {name} pooled accuracy {target_acc}", e["acc"], target_acc)
    add(f"external {name} case majority {target_maj}", f"{e['majority']['correct']}/{e['majority']['n_cases']}",
        "PASS" if e["majority"]["correct"] == target_maj else "DIFF")
check("external literature sensitivity 0.933", split["subsets"]["literature7"]["full_system"]["sens"], 0.933)
check("external all31 sensitivity 0.907", split["subsets"]["all31"]["full_system"]["sens"], 0.907)

for m, claim in (("lightrag", 0.800), ("pure_llm", 0.514), ("naive_rag", 0.029)):
    check(f"literature7 {m} pooled {claim}", split["subsets"]["literature7"][m]["acc"], claim)
for m, claim in (("lightrag", 0.325), ("pure_llm", 0.150), ("naive_rag", 0.083)):
    check(f"registry24 {m} pooled {claim}", split["subsets"]["registry24"][m]["acc"], claim)
check("registry24 rule_only 1.000 (by construction)", split["subsets"]["registry24"]["rule_only"]["acc"], 1.0)

# strict independent subset: drop the remediation case and the two references the
# manuscript itself qualifies (PMID 27453705 reports no interaction; PMID 10994537
# has no verifiable case detail).  Four cases: 19/20 predictions, 4/4 at majority.
_strict_ids = lit_ids - {"extval_28104136", "inscope_27453705", "inscope_10994537"}
_strict_rows = [r for r in full31 if r["case_id"] in _strict_ids]
check("strict-independent subset accuracy 0.950",
      sum(1 for r in _strict_rows if r["predicted_level"] == r["gold_level"]) / len(_strict_rows), 0.950)
_byc_s = defaultdict(list)
for r in _strict_rows:
    _byc_s[r["case_id"]].append(r["predicted_level"])
_gold_s = {r["case_id"]: r["gold_level"] for r in _strict_rows}
_maj_s = sum(1 for c, v in _byc_s.items() if Counter(v).most_common(1)[0][0] == _gold_s[c])
add("strict-independent subset case majority 4/4", f"{_maj_s}/{len(_byc_s)}",
    "PASS" if _maj_s == 4 and len(_byc_s) == 4 else "DIFF")

# case-level McNemar (n = 31)
for m, claim in (("lightrag", 3.05e-5), ("pure_llm", 2.38e-7), ("naive_rag", 7.45e-9)):
    p = split["subsets"]["all31"][f"mcnemar_caselevel_vs_{m}"]["p"]
    add(f"case-level McNemar vs {m}", f"p={p:.2e} (claimed {claim:.2e})",
        "PASS" if abs(p - claim) / claim < 0.05 else "DIFF")

# ---------------------------------------------------------------- ablation / calibration / annotator / pool
abl = json.loads((OUT / "phase5_ablation.json").read_text(encoding="utf-8"))
for cfg, target in (("rule_only", 0.927), ("rule_kg", 0.927), ("kg_only", 0.127), ("llm_only", 0.518), ("full", 0.862)):
    check(f"ablation {cfg} intval {target}", abl["by_config"][cfg]["intval"]["accuracy"], target)
for cfg, ds, target in (("rule_llm", "intval", 0.904), ("rule_llm", "inscope", 0.858)):
    check(f"ablation {cfg} {ds} {target}", abl["by_config"][cfg][ds]["accuracy"], target)

# matched-information arms: same catalogue information, LLM vs KG isolated
mia = json.loads((OUT / "matched_information_arms.json").read_text(encoding="utf-8"))
for subset, test, claim in (("literature7", "rule_only_vs_rule_llm", 0.289),
                            ("literature7", "rule_llm_vs_full", 0.453),
                            ("intval", "rule_only_vs_rule_llm", 1.4e-6),
                            ("intval", "rule_llm_vs_full", 1.8e-7)):
    p = (mia["paired_tests"][subset][test]["p"] if subset == "intval"
         else mia["paired_tests_by_subset"][subset][test]["p"])
    add(f"matched arms {subset} {test} p={claim:.2g}", f"p={p:.2e}",
        "PASS" if abs(p - claim) / claim < 0.05 else "DIFF")

cal = json.loads((OUT / "phase5_calibration_v24.json").read_text(encoding="utf-8"))
check("calibration raw ECE 0.680", cal["intval_ece_raw"], 0.680)
check("calibration logistic ECE 0.082", cal["intval_ece_calibrated"], 0.082)

# E-3: confidence is a continuous score, not a four-level ordinal ladder.  The
# 0.000-0.477 range is only the observed maximum on the 1,165-row internal-consistency
# test; 0.496 is the maximum across the 1,320 graded predictions (intval + inscope,
# full system); the formula caps at 0.525 (severity strength <= 0.5 x weighted sum
# 0.50+0.20+0.15+0.10+0.05+0.05; the patient-factor term is currently always 0).
_iconf = [r["predicted_confidence"] for r in int_full]
check("confidence distinct values on intval 19",
      len({round(c, 3) for c in _iconf}), 19, tol=0)
check("confidence observed maximum on intval 0.477", max(_iconf), 0.477)
_graded_conf = [r["predicted_confidence"] for r in preds
                if r["baseline_method"] == "full_system"
                and r["dataset_id"] in ("intval", "inscope")]
add("confidence max across the 1,320 graded 0.496",
    f"n={len(_graded_conf)}, max={max(_graded_conf):.3f}",
    "PASS" if len(_graded_conf) == 1320 and abs(max(_graded_conf) - 0.496) < 1e-9 else "DIFF")
_cap = round(0.5 * (0.50 + 0.20 + 0.15 + 0.10 + 0.05 + 0.05), 3)
add("confidence construction cap 0.525",
    f"cap={_cap:.3f}, observed max={max(_graded_conf):.3f}",
    "PASS" if abs(_cap - 0.525) < 1e-9 and max(_graded_conf) <= _cap else "DIFF")

ann = json.loads((OUT / "writer/llm_annotator_agreement.json").read_text(encoding="utf-8"))
add("annotator exact 4/31 kappa 0.02",
    f"exact={ann['arms']['inscope_dual_extraction']['exact_agreement']}, kappa={ann['arms']['inscope_dual_extraction']['kappa']}",
    "PASS" if abs(ann["arms"]["inscope_dual_extraction"]["exact_agreement"] - 4 / 31) < 0.005 else "DIFF")
# D28: recompute 55/61 from the delivered predictions, not from a carried-over count.
_l1 = [r for r in jl(OUT / "writer/llm_annotator_predictions.jsonl")
       if r.get("group") == "layer1" and r.get("annotator_level") not in ("error", "parse_fail")]
_l1_hits = sum(1 for r in _l1 if r.get("annotator_level") in ("high", "medium"))
_l1_rate = _l1_hits / max(len(_l1), 1)
_art_rate = ann["arms"]["layer1_content_validity"]["rate"]
add("annotator layer1 content validity 0.902",
    f"artifact={_art_rate}, recomputed={_l1_hits}/{len(_l1)}={_l1_rate:.3f}",
    "PASS" if abs(_art_rate - 0.902) < 0.003 and abs(_l1_rate - 0.902) < 0.003 else "DIFF")

anch = json.loads((OUT / "phase5_anchored_subset.json").read_text(encoding="utf-8"))
add("anchored subset case-level 0.773",
    f"{anch['by_subset']['anchored']['case_majority_accuracy']}",
    "PASS" if abs(anch["by_subset"]["anchored"]["case_majority_accuracy"] - 0.773) < 0.003 else "DIFF")

chunks = jl(ROOT / "data/seed/evidence_chunks.jsonl")
add("evidence pool 225 chunks", f"{len(chunks)}", "PASS" if len(chunks) == 225 else "DIFF")
add("predictions rows 10,835", f"{len(preds)}", "PASS" if len(preds) == 10835 else "DIFF")

# ---------------------------------------------------------------- extension analyses (2026-12-14)
ext = json.loads((OUT / "extension_analyses.json").read_text(encoding="utf-8"))
# upgrade-only policy recomputed directly from frozen predictions
_ord = {"unknown": 0, "low": 1, "medium": 2, "high": 3}
def _up_only(rows):
    out = []
    for r in rows:
        r = dict(r)
        b, p = r.get("level_before_arbiter"), r["predicted_level"]
        if b is not None and _ord[p] < _ord[b]:
            r["predicted_level"] = b
        out.append(r)
    return out
_up_ext = _up_only(full31)
_up_int = _up_only(int_full)
add("upgrade-only external 154/155",
    f"{sum(1 for r in _up_ext if r['predicted_level'] == r['gold_level'])}/{len(_up_ext)}",
    "PASS" if sum(1 for r in _up_ext if r["predicted_level"] == r["gold_level"]) == 154 else "DIFF")
_byc = defaultdict(list)
for r in _up_int:
    _byc[r["case_id"]].append(r["predicted_level"])
_gold_i = {r["case_id"]: r["gold_level"] for r in _up_int}
_maj_i = sum(1 for c, v in _byc.items() if Counter(v).most_common(1)[0][0] == _gold_i[c])
add("upgrade-only internal case majority 210/233", f"{_maj_i}/233",
    "PASS" if _maj_i == 210 else "DIFF")
# dev overlap counts from extension json; checks that the values were derived
_dov = ext["dev_overlap"]
add("dev overlap: 89/233 internal cases and 15/31 external items",
    f"{_dov['intval_overlap_cases']}/233, {_dov['external_overlap_cases']}/31",
    "PASS" if _dov["intval_overlap_cases"] == 89 and _dov["external_overlap_cases"] == 15 else "DIFF")
_cal = ext["calibration_overlap"]
check("calibration overlap ECE 0.129", _cal["overlap_calibrated_ece"], 0.129)
check("calibration nonoverlap ECE 0.053", _cal["nonoverlap_calibrated_ece"], 0.053)
check("calibration overlap raw ECE 0.453", _cal["overlap_raw_ece"], 0.453, tol=0.001)
check("calibration nonoverlap raw ECE 0.819", _cal["nonoverlap_raw_ece"], 0.819, tol=0.001)
_rm = ext["route_mismatch"]
add("route-mismatch internal 192/213",
    f"{_rm['internal_excluding_cai_route']['case_majority_correct']}/{_rm['internal_excluding_cai_route']['n_cases']}",
    "PASS" if _rm["internal_excluding_cai_route"]["case_majority_correct"] == 192 and _rm["internal_excluding_cai_route"]["n_cases"] == 213 else "DIFF")
_cov = ext["coverage"]
add("external rule coverage 7/16", f"{_cov['external_n_rules']}/{_cov['n_rules']}",
    "PASS" if _cov["external_n_rules"] == 7 and _cov["n_rules"] == 16 else "DIFF")
_ch = ext["clinician_high_items"]
add("clinician HIGH-reference items 16/18 below", f"{_ch['below_high']}/{_ch['judgements']}",
    "PASS" if _ch["n_high_items"] == 6 and _ch["below_high"] == 16 else "DIFF")
_ag = ext["annotator_graded7"]
add("annotator graded-7 kappa -0.235", f"kappa={_ag['kappa']}",
    "PASS" if _ag["n"] == 7 and _ag["exact"] == 4 and abs(_ag["kappa"] + 0.235) < 0.002 else "DIFF")
_rr = ext["reference_reset"]
add("reference-reset case majority 217/233", f"{_rr['full_vs_reset']['case_majority_correct']}/233",
    "PASS" if _rr["full_vs_reset"]["case_majority_correct"] == 217 else "DIFF")

# ---------------------------------------------------------------- reference grading dossier (2026-12-15)
_dossier_path = OUT / "reference_grading_dossier.json"
_dossier = json.loads(_dossier_path.read_text(encoding="utf-8"))
check("reference dossier items 7", _dossier["n_items"], 7, tol=0)
_a = _dossier["anchors"]
add("reference dossier anchors 5/4/1/2",
    f"anchored={_a['anchored']} concordant={_a['concordant']} discordant={_a['discordant']} unanchored={_a['unanchored']}",
    "PASS" if (_a["anchored"], _a["concordant"], _a["discordant"], _a["unanchored"]) == (5, 4, 1, 2) else "DIFF")
_c = _dossier["certainty_distribution"]
add("reference dossier certainty 3/3/1",
    f"moderate={_c.get('moderate',0)} low={_c.get('low',0)} very_low={_c.get('very low',0)}",
    "PASS" if (_c.get("moderate", 0), _c.get("low", 0), _c.get("very low", 0)) == (3, 3, 1) else "DIFF")
_s11 = (ROOT / "docs/manuscript_supplementary/reference_grading_dossier.md").read_text(encoding="utf-8")
add("S11 covers seven PMIDs",
    f"{sum(1 for p in ('27453705','10994537','30881279','18281140','31231823','31281366','28104136') if p in _s11)}/7",
    "PASS" if all(p in _s11 for p in ("27453705","10994537","30881279","18281140","31231823","31281366","28104136")) else "DIFF")
_rater = ROOT / "docs/review_2026_12/adjudication/rater_1.csv"
add("adjudication kit 7 rows",
    f"{len([l for l in _rater.read_text(encoding='utf-8-sig').splitlines() if l.strip()])-1}/7",
    "PASS" if len([l for l in _rater.read_text(encoding='utf-8-sig').splitlines() if l.strip()]) - 1 == 7 else "DIFF")
_tri = _dossier.get("triangulation", {}).get("summary", {})
add("reference triangulation 3/2/1/1",
    f"convergent={_tri.get('convergent')} partial={_tri.get('partially_convergent')} discordant={_tri.get('discordant')} qualified={_tri.get('qualified')}",
    "PASS" if (_tri.get("convergent"), _tri.get("partially_convergent"), _tri.get("discordant"), _tri.get("qualified")) == (3, 2, 1, 1) else "DIFF")
_bias = _dossier.get("bias_analysis", {}).get("scenarios", {})
_orig = _bias.get("original", {})
_low = _bias.get("all_one_level_lower", {})
add("reference bias original 137/155 and 30/31",
    f"full={_orig.get('full_system',{}).get('record_correct')}/155 case={_orig.get('full_system',{}).get('case_correct')}/31 rule={_orig.get('rule_layer',{}).get('record_correct')}/155",
    "PASS" if (_orig.get("full_system",{}).get("record_correct"), _orig.get("full_system",{}).get("case_correct"), _orig.get("rule_layer",{}).get("record_correct")) == (137, 30, 145) else "DIFF")
add("reference bias all-lower 108/155 and 23/31",
    f"full={_low.get('full_system',{}).get('record_correct')}/155 case={_low.get('full_system',{}).get('case_correct')}/31 rule={_low.get('rule_layer',{}).get('record_correct')}/155",
    "PASS" if (_low.get("full_system",{}).get("record_correct"), _low.get("full_system",{}).get("case_correct"), _low.get("rule_layer",{}).get("record_correct")) == (108, 23, 130) else "DIFF")
_mc = _dossier.get("bias_analysis", {}).get("monte_carlo_uniform", {}).get("intervals", {}).get("full_system", {})
add("reference bias Monte Carlo interval",
    f"record={_mc.get('record_accuracy_95')} case={_mc.get('case_accuracy_95')}",
    "PASS" if _mc.get("record_accuracy_95") == [0.7161, 0.8452] and _mc.get("case_accuracy_95") == [0.7742, 0.9032] else "DIFF")

# ---------------------------------------------------------------- print
w = max(len(c) for c, _, _ in res)
for claim, comp, verdict in res:
    print(f"{verdict:<5} | {claim:<{w}} | {comp}")
bad = sum(1 for _, _, v in res if v == "DIFF")
print(f"\n{len(res)} checks, {bad} DIFF")
sys.exit(1 if bad else 0)
