# -*- coding: utf-8 -*-
"""R2-6 matched-information arms: score rule_only vs rule_llm vs full.

rule_only  = catalogue severity only
rule_llm   = catalogue severity + LLM arbiter, no KG  (new arm)
full       = catalogue severity + KG + LLM arbiter

The three arms are paired by (dataset_id, case_id, seed). Accuracy, high
sensitivity and under-warning follow phase5_scoring.score_group('graded').
McNemar tests compare correctness on the paired subset.

Usage:
  .venv/Scripts/python.exe -X utf8 scripts/analyze_matched_arms.py
"""
from __future__ import annotations

import csv
import io
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, str(ROOT / "scripts"))

from phase5_scoring import score_group  # noqa: E402

ABL = ROOT / "outputs/ablation_predictions.jsonl"
BASE = ROOT / "outputs/baseline_predictions.jsonl"
OUT_JSON = ROOT / "outputs/matched_information_arms.json"
OUT_CSV = ROOT / "outputs/tables/table_matched_information.csv"


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def mcnemar(b: int, c: int) -> dict:
    """Two-sided exact McNemar (binomial) for discordant counts b, c."""
    n = b + c
    if n == 0:
        return {"b": b, "c": c, "p": 1.0}
    k = min(b, c)
    if n <= 100:
        tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
        p = min(1.0, 2 * tail)
    else:
        z = (abs(b - c) - 1) / math.sqrt(n)
        p = math.erfc(z / math.sqrt(2))
    return {"b": b, "c": c, "p": p}


def main() -> int:
    abl = load_jsonl(ABL)
    base = load_jsonl(BASE)

    preds: dict[str, dict[tuple, str]] = defaultdict(dict)
    gold: dict[tuple, str] = {}
    for r in abl:
        key = (r["dataset_id"], r["case_id"], r["seed"])
        preds[r["ablation"]][key] = r["level"]
        gold[key] = r["gold_level"]
    for r in base:
        if r.get("baseline_method") != "full_system":
            continue
        key = (r["dataset_id"], r["case_id"], r["seed"])
        preds["full"][key] = r["predicted_level"]
        gold[key] = r["gold_level"]

    arms = ["rule_only", "rule_llm", "full"]
    result = {"arms": arms, "by_dataset": {}, "paired_tests": {}}
    rows = []
    for ds in ["intval", "inscope"]:
        result["by_dataset"][ds] = {}
        for arm in arms:
            plist = [{"predicted_level": v, "gold_level": gold[k]}
                     for k, v in preds[arm].items() if k[0] == ds]
            s = score_group(plist, "graded")
            result["by_dataset"][ds][arm] = s
            rows.append([arm, ds, s.get("n", 0),
                         f"{s.get('accuracy', 0):.4f}",
                         f"{s.get('high_sensitivity', 0):.4f}",
                         f"{s.get('under_warning_rate', 0):.4f}"])

    # The 31-item external series splits into the 7 literature cases and the 24
    # catalogue-scope pairs; report the matched arms on each side as well as pooled.
    split = json.loads((ROOT / "outputs/inscope_split_metrics.json").read_text(encoding="utf-8"))
    lit7 = set(split["literature_case_ids"])
    subsets = {
        "literature7": lambda cid: cid in lit7,
        "registry24": lambda cid: cid not in lit7,
    }
    result["by_subset"] = {}
    for name, keep in subsets.items():
        result["by_subset"][name] = {}
        for arm in arms:
            plist = [{"predicted_level": v, "gold_level": gold[k]}
                     for k, v in preds[arm].items() if k[0] == "inscope" and keep(k[1])]
            result["by_subset"][name][arm] = score_group(plist, "graded")

    for ds in ["intval", "inscope"]:
        result["paired_tests"][ds] = {}
        for a1, a2 in [("rule_only", "rule_llm"), ("rule_llm", "full"), ("rule_only", "full")]:
            keys = [k for k in preds[a1] if k[0] == ds and k in preds[a2]]
            b = c = 0
            for k in keys:
                ok1 = preds[a1][k] == gold[k]
                ok2 = preds[a2][k] == gold[k]
                if ok1 and not ok2:
                    b += 1
                elif ok2 and not ok1:
                    c += 1
            result["paired_tests"][ds][f"{a1}_vs_{a2}"] = {"n_pairs": len(keys), **mcnemar(b, c)}

    result["paired_tests_by_subset"] = {}
    for name, keep in subsets.items():
        result["paired_tests_by_subset"][name] = {}
        for a1, a2 in [("rule_only", "rule_llm"), ("rule_llm", "full"), ("rule_only", "full")]:
            keys = [k for k in preds[a1]
                    if k[0] == "inscope" and keep(k[1]) and k in preds[a2]]
            b = c = 0
            for k in keys:
                ok1 = preds[a1][k] == gold[k]
                ok2 = preds[a2][k] == gold[k]
                if ok1 and not ok2:
                    b += 1
                elif ok2 and not ok1:
                    c += 1
            result["paired_tests_by_subset"][name][f"{a1}_vs_{a2}"] = {
                "n_pairs": len(keys), **mcnemar(b, c)
            }

    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["arm", "dataset", "n", "accuracy", "high_sensitivity", "under_warning_rate"])
        w.writerows(rows)

    print("[matched-information arms]")
    for row in rows:
        print("  ", row)
    print("[paired McNemar]")
    for ds, tests in result["paired_tests"].items():
        for name, t in tests.items():
            print(f"   {ds:8s} {name:24s} n={t['n_pairs']:5d} b={t['b']:4d} c={t['c']:4d} p={t['p']:.3g}")
    print(f"[write] {OUT_JSON}")
    print(f"[write] {OUT_CSV}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
