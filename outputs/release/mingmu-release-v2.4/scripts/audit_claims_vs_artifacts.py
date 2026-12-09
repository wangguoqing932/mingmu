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

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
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


preds = jl(OUT / "baseline_predictions.jsonl")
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

# case-level McNemar (n = 31)
for m, claim in (("lightrag", 3.05e-5), ("pure_llm", 2.38e-7), ("naive_rag", 7.45e-9)):
    p = split["subsets"]["all31"][f"mcnemar_caselevel_vs_{m}"]["p"]
    add(f"case-level McNemar vs {m}", f"p={p:.2e} (claimed {claim:.2e})",
        "PASS" if abs(p - claim) / claim < 0.05 else "DIFF")

# ---------------------------------------------------------------- ablation / calibration / annotator / pool
abl = json.loads((OUT / "phase5_ablation.json").read_text(encoding="utf-8"))
for cfg, target in (("rule_only", 0.927), ("rule_kg", 0.927), ("kg_only", 0.127), ("llm_only", 0.518), ("full", 0.862)):
    check(f"ablation {cfg} intval {target}", abl["by_config"][cfg]["intval"]["accuracy"], target)

cal = json.loads((OUT / "phase5_calibration_v24.json").read_text(encoding="utf-8"))
check("calibration raw ECE 0.680", cal["intval_ece_raw"], 0.680)
check("calibration logistic ECE 0.082", cal["intval_ece_calibrated"], 0.082)

ann = json.loads((OUT / "writer/llm_annotator_agreement.json").read_text(encoding="utf-8"))
add("annotator exact 4/31 kappa 0.02",
    f"exact={ann['arms']['inscope_dual_extraction']['exact_agreement']}, kappa={ann['arms']['inscope_dual_extraction']['kappa']}",
    "PASS" if abs(ann["arms"]["inscope_dual_extraction"]["exact_agreement"] - 4 / 31) < 0.005 else "DIFF")
add("annotator layer1 content validity 0.869",
    f"{ann['arms']['layer1_content_validity']['rate']}",
    "PASS" if abs(ann["arms"]["layer1_content_validity"]["rate"] - 0.869) < 0.003 else "DIFF")

anch = json.loads((OUT / "phase5_anchored_subset.json").read_text(encoding="utf-8"))
add("anchored subset case-level 0.773",
    f"{anch['by_subset']['anchored']['case_majority_accuracy']}",
    "PASS" if abs(anch["by_subset"]["anchored"]["case_majority_accuracy"] - 0.773) < 0.003 else "DIFF")

chunks = jl(ROOT / "data/seed/evidence_chunks.jsonl")
add("evidence pool 225 chunks", f"{len(chunks)}", "PASS" if len(chunks) == 225 else "DIFF")
add("predictions rows 10,835", f"{len(preds)}", "PASS" if len(preds) == 10835 else "DIFF")

# ---------------------------------------------------------------- print
w = max(len(c) for c, _, _ in res)
for claim, comp, verdict in res:
    print(f"{verdict:<5} | {claim:<{w}} | {comp}")
bad = sum(1 for _, _, v in res if v == "DIFF")
print(f"\n{len(res)} checks, {bad} DIFF")
sys.exit(1 if bad else 0)
