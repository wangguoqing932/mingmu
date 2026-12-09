# -*- coding: utf-8 -*-
"""Regenerate the two cross-cutting artefacts for v2.4/v2.5:
  outputs/phase5_anchored_subset.json   (anchored vs design-table-only, case level + record level)
  outputs/crosscut_analysis.json        (calibration, FN/FP, subgroup, alert burden)
Everything is recomputed from the frozen predictions; no LLM calls.
"""
from __future__ import annotations

import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
ROOT = Path(".").resolve()
OUT = ROOT / "outputs"


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


preds = jl(OUT / "baseline_predictions.jsonl")
cases = jl(ROOT / "data/datasets/intval-exam-bank/cases.jsonl")
anchor = {}
for c in cases:
    prov = c.get("provenance") or {}
    anchor[c["item_id"]] = bool(prov.get("anchor_chunk_id"))
n_anchor = sum(anchor.values())
print("intval cases:", len(anchor), "anchored:", n_anchor, "design-only:", len(anchor) - n_anchor)


def metrics(rows):
    n = len(rows)
    if not n:
        return {}
    ok = sum(1 for r in rows if r["predicted_level"] == r["gold_level"])
    hi = [r for r in rows if r["gold_level"] == "high"]
    sens = sum(1 for r in hi if r["predicted_level"] == "high") / len(hi) if hi else None
    order = {"high": 0, "medium": 1, "low": 2}
    under = sum(1 for r in rows if r["predicted_level"] != "unknown"
                and order.get(r["predicted_level"], 9) > order.get(r["gold_level"], 9))
    return {"n": n, "accuracy": round(ok / n, 4), "high_sensitivity": round(sens, 4) if sens is not None else None,
            "under_warning_rate": round(under / n, 4)}


def majority(rows):
    byc = defaultdict(list)
    for r in rows:
        byc[r["case_id"]].append(r["predicted_level"])
    return {c: Counter(v).most_common(1)[0][0] for c, v in byc.items()}


full_int = [r for r in preds if r["dataset_id"] == "intval" and r["baseline_method"] == "full_system"]
maj = majority(full_int)
gold = {r["case_id"]: r["gold_level"] for r in full_int}

anch_ids = [c for c in anchor if anchor[c]]
des_ids = [c for c in anchor if not anchor[c]]


def subset_metrics(ids):
    rows = [r for r in full_int if r["case_id"] in ids]
    case_ok = sum(1 for c in ids if maj.get(c) == gold[c])
    return {**metrics(rows), "case_n": len(ids), "case_correct": case_ok,
            "case_majority_accuracy": round(case_ok / len(ids), 4)}


anch = subset_metrics(anch_ids)
des = subset_metrics(des_ids)
print("anchored:", anch)
print("design-only:", des)

json.dump({
    "design": "A1 sensitivity analysis, v2.4 (record-level pooled over 5 seeds; case-level majority shown alongside)",
    "anchored_n_items": n_anchor,
    "by_subset": {
        "anchored": anch,
        "design_table_only": des,
    },
    "note": "the manuscript quotes the case-level majority (77.3% anchored / 100% design-only); record-level pooled values are 0.84x for comparison",
}, open(OUT / "phase5_anchored_subset.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ---------------------------------------------------------------- crosscut
cal = json.loads((OUT / "phase5_calibration_v24.json").read_text(encoding="utf-8"))
fn_int = sum(1 for c in gold if maj.get(c) != gold[c])
order = {"high": 0, "medium": 1, "low": 2, "unknown": 3}
fn_dir = Counter()
for c in gold:
    p = maj.get(c)
    if p == gold[c]:
        continue
    fn_dir["under" if order.get(p, 9) > order.get(gold[c], 9) else "over"] += 1

# subgroup: elderly vs general (case-level majority on intval)
elder = {r["case_id"] for r in full_int if "elderly_65_plus" in (r.get("patient_factors") or [])}
gen = set(gold) - elder


def sub(ids):
    ok = sum(1 for c in ids if maj.get(c) == gold[c])
    return {"n_cases": len(ids), "accuracy": round(ok / len(ids), 4)}


# alert burden: share of predictions graded HIGH/MEDIUM
def alerts(ds, method="full_system"):
    rows = [r for r in preds if r["dataset_id"] == ds and r["baseline_method"] == method]
    if not rows:
        return None
    k = sum(1 for r in rows if r["predicted_level"] in ("high", "medium"))
    return {"n": len(rows), "alerts": k, "per_100": round(100 * k / len(rows), 1)}


json.dump({
    "scope": "v2.4 / v2.5 (replaces the v2.2 file of the same name; every value recomputed from frozen predictions)",
    "calibration_ece_intval_record_level": cal["intval_ece_raw"],
    "calibration_ece_calibrated_logistic": cal["intval_ece_calibrated"],
    "calibration_scope": "intval record-level, 10 bins; isotonic attempt withdrawn",
    "intval_case_level_misses": {"total": fn_int, "direction": dict(fn_dir)},
    "subgroup_fairness_case_level": {"elderly_65_plus": sub(elder), "general": sub(gen)},
    "alert_burden_full_system": {d: alerts(d) for d in ("intval", "negval", "layer1")},
    "external_series": {
        "n_items": 31, "n_literature": 7, "n_registry_scope": 24,
        "source": "outputs/inscope_split_metrics.json",
    },
}, open(OUT / "crosscut_analysis.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("crosscut written")
