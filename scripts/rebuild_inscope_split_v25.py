# -*- coding: utf-8 -*-
"""v2.5 rebuild: split the 31-item external series into literature cases (7) and
registry-scope pairs (24), recompute every external-series number from the frozen
predictions, and emit the figure source data + a machine-readable summary.

Case-level majority blocks now carry `case_majority_wilson95`, the Wilson score
interval reported in the paper; the legacy `ci95` bootstrap is kept but marked
deprecated (see CI95_METHOD).

No LLM calls. Inputs are the frozen prediction files only.
"""
from __future__ import annotations

import io
import json
import math
import random
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
FIG = OUT / "figures" / "source_data"
LEVELS = ["high", "medium", "low", "unknown"]
ORDER = {l: i for i, l in enumerate(LEVELS)}  # high < medium < low  (severity order)


def jl(p: Path) -> list[dict]:
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


cases = jl(ROOT / "data/datasets/extval-literature-cases/cases_inscope.jsonl")
gold = {c["case_id"]: c["gold_risk_level"] for c in cases}
lit_ids = {c["case_id"] for c in cases if not c["case_id"].startswith("inscope_ext_")}
rule_ids = set(gold) - lit_ids
assert len(lit_ids) == 7 and len(rule_ids) == 24, (len(lit_ids), len(rule_ids))

full = jl(OUT / "inscope31_full_multirun.jsonl")
base = jl(OUT / "inscope31_baselines.jsonl")


def lvl(r: dict) -> str:
    return r.get("predicted_level") or r.get("level") or "unknown"


def confusion(rows: list[dict]) -> dict:
    c = Counter()
    for r in rows:
        c[(r["gold_level"], lvl(r))] += 1
    return c


def metrics(rows: list[dict]) -> dict:
    n = len(rows)
    correct = sum(1 for r in rows if lvl(r) == r["gold_level"])
    tp = sum(1 for r in rows if r["gold_level"] == "high" and lvl(r) == "high")
    fn = sum(1 for r in rows if r["gold_level"] == "high" and lvl(r) != "high")
    fp = sum(1 for r in rows if r["gold_level"] != "high" and lvl(r) == "high")
    sens = tp / (tp + fn) if tp + fn else float("nan")
    prec = tp / (tp + fp) if tp + fp else float("nan")
    f1 = 2 * prec * sens / (prec + sens) if prec + sens else 0.0
    # Under-warning follows the manuscript definition: every prediction ranked below
    # the reference (UNKNOWN < LOW < MEDIUM < HIGH), so abstentions enter the
    # numerator. The denominator is always n (abstentions are not dropped).
    under = sum(1 for r in rows if ORDER.get(lvl(r), 9) > ORDER.get(r["gold_level"], 9))
    under_excluding_unknown = sum(
        1 for r in rows
        if lvl(r) != "unknown" and r["gold_level"] != "unknown"
        and ORDER.get(lvl(r), 9) > ORDER.get(r["gold_level"], 9))
    # cohen kappa over the observed label set
    labels = [l for l in LEVELS if any(r["gold_level"] == l for r in rows) or any(lvl(r) == l for r in rows)]
    obs = correct / n
    exp = sum((sum(1 for r in rows if r["gold_level"] == l) / n) * (sum(1 for r in rows if lvl(r) == l) / n)
              for l in labels)
    kappa = (obs - exp) / (1 - exp) if exp != 1 else float("nan")
    return {"n": n, "acc": correct / n, "sens": sens, "f1": f1, "kappa": kappa,
            "under": under / n, "under_excluding_unknown": under_excluding_unknown / n,
            "under_definition": "prediction ranked below the reference on UNKNOWN < LOW < MEDIUM < HIGH; "
                                "UNKNOWN abstentions enter the numerator and the denominator is n"}


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Wilson score interval, rounded as in §2.5.1 and derive_canonical_numbers.py."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(max(0.0, c - h), 3), round(min(1.0, c + h), 3))


def majority(rows: list[dict]) -> dict:
    byc = defaultdict(list)
    for r in rows:
        byc[r["case_id"]].append(lvl(r))
    maj = {c: Counter(v).most_common(1)[0][0] for c, v in byc.items()}
    n = len(maj)
    correct = sum(1 for c, m in maj.items() if m == gold[c])
    hi = [c for c in maj if gold[c] == "high"]
    return {
        "n_cases": n,
        "correct": correct,
        "acc": correct / n,
        "sens": (sum(1 for c in hi if maj[c] == "high") / len(hi)) if hi else float("nan"),
        # The paper's small-proportion interval (§2.5.1): Wilson score over cases.
        "case_majority_wilson95": list(wilson(correct, n)),
        "maj": maj,
    }


def boot_ci(correct_flags: list[int], reps: int = 2000, seed: int = 7) -> list[float]:
    rnd = random.Random(seed)
    n = len(correct_flags)
    accs = []
    for _ in range(reps):
        s = [correct_flags[rnd.randrange(n)] for _ in range(n)]
        accs.append(sum(s) / n)
    accs.sort()
    return [accs[int(0.025 * reps)], accs[int(0.975 * reps) - 1]]


def mcnemar_exact(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


methods = ["lightrag", "pure_llm", "naive_rag"]
# SPLIT-CI-MISMATCH: the case-level proportion in the paper is reported with a Wilson
# score interval (case_majority_wilson95, §2.5).  The percentile bootstrap kept in
# `ci95` is degenerate at saturated proportions (7/7 -> [1, 1]) and is retained for
# audit only; it uses 2,000 resamples, a different pipeline from the 1,000-resample
# bootstrap over cases quoted for the internal test in §2.6, and is not quoted anywhere.
CI95_METHOD = (
    "DEPRECATED percentile bootstrap (2000 resamples, seed 7; degenerate at saturated "
    "proportions), retained for audit only and superseded by case_majority_wilson95; "
    "this 2,000-resample audit pipeline is distinct from the 1,000-resample bootstrap "
    "over cases reported in §2.6 and its interval is not quoted in the manuscript"
)
summary: dict = {
    "design": "v2.5 split: external series = 7 literature cases + 24 registry-scope (rule-derived) pairs",
    "under_definition": "Under-warning counts every prediction ranked below the reference on "
                        "UNKNOWN < LOW < MEDIUM < HIGH; UNKNOWN abstentions enter the numerator and "
                        "the denominator is n. `under_excluding_unknown` is retained for audit only.",
    "ci95_method": CI95_METHOD,
    "n_literature": len(lit_ids), "n_registry_scope": len(rule_ids),
    "literature_case_ids": sorted(lit_ids),
    "registry_scope_case_ids": sorted(rule_ids),
    "subsets": {},
}

for name, ids in (("literature7", lit_ids), ("registry24", rule_ids), ("all31", lit_ids | rule_ids)):
    fs = [r for r in full if r["case_id"] in ids]
    entry = {"full_system": {**metrics(fs), "majority": majority(fs)}}
    entry["full_system"]["majority"].pop("maj")
    for m in methods + ["rule_only", "rule_kg"]:
        rows = [r for r in base if r["baseline_method"] == m and r["case_id"] in ids]
        entry[m] = {**metrics(rows), "majority": majority(rows)}
        entry[m]["majority"].pop("maj")
    # case-level exact McNemar on majority correctness (n = subset size)
    fs_maj = majority(fs)["maj"]
    for m in methods:
        rows = [r for r in base if r["baseline_method"] == m and r["case_id"] in ids]
        m_maj = majority(rows)["maj"]
        b = sum(1 for c in ids if fs_maj[c] == gold[c] and m_maj.get(c) != gold[c])
        c_ = sum(1 for c in ids if fs_maj[c] != gold[c] and m_maj.get(c) == gold[c])
        entry[f"mcnemar_caselevel_vs_{m}"] = {"fs_only": b, "base_only": c_, "p": mcnemar_exact(b, c_)}
    # bootstrap CI over cases for the full system
    flags = [1 if fs_maj[c] == gold[c] else 0 for c in ids]
    entry["full_system"]["majority"]["ci95"] = boot_ci(flags)
    entry["full_system"]["majority"]["ci95_method"] = CI95_METHOD
    summary["subsets"][name] = entry

# per-run accuracy per subset
per_run = {}
for name, ids in (("literature7", lit_ids), ("registry24", rule_ids), ("all31", lit_ids | rule_ids)):
    per_run[name] = {}
    for seed in sorted({r["seed"] for r in full}):
        rows = [r for r in full if r["case_id"] in ids and r["seed"] == seed]
        per_run[name][str(seed)] = round(metrics(rows)["acc"], 4)
summary["per_run_accuracy"] = per_run

# confusion matrices
for name, ids in (("literature7", lit_ids), ("registry24", rule_ids)):
    c = confusion([r for r in full if r["case_id"] in ids])
    summary.setdefault("confusion", {})[name] = {f"{a}->{b}": v for (a, b), v in sorted(c.items())}

(OUT / "inscope_split_metrics.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------------------------------------------------------------- figure source data
# panel b: confusion, now split literature vs registry-scope
rows = []
for name, ids in (("literature", lit_ids), ("registry_scope", rule_ids)):
    c = confusion([r for r in full if r["case_id"] in ids])
    tot = sum(c.values())
    for a in LEVELS:
        for b in LEVELS:
            rows.append({"subset": name, "gold_level": a, "predicted_level": b,
                         "count": c.get((a, b), 0), "proportion": round(c.get((a, b), 0) / tot, 4)})
(FIG / "figure2_confusion.csv").write_text(
    "subset,gold_level,predicted_level,proportion,count\n" +
    "\n".join(f"{r['subset']},{r['gold_level']},{r['predicted_level']},{r['proportion']},{r['count']}" for r in rows),
    encoding="utf-8")

# panel c: accuracy on literature vs registry-scope (replaces the transfer-gap panel)
rows = []
for m in ["full_system"] + methods:
    for name, ids in (("literature", lit_ids), ("registry_scope", rule_ids)):
        if m == "full_system":
            mm = metrics([r for r in full if r["case_id"] in ids])
        else:
            mm = metrics([r for r in base if r["baseline_method"] == m and r["case_id"] in ids])
        rows.append({"method": m, "subset": name, "accuracy": round(mm["acc"], 4)})
(FIG / "figure2_subset_accuracy.csv").write_text(
    "method,subset,accuracy\n" + "\n".join(f"{r['method']},{r['subset']},{r['accuracy']}" for r in rows),
    encoding="utf-8")

# panel d: per-run accuracy, keep both layers, add split
import csv as _csv

rows = []
preds_all = jl(OUT / "baseline_predictions.jsonl")
for m in ["full_system"] + methods:
    src = preds_all
    for ds in ("intval", "inscope"):
        for seed in (42, 123, 456, 789, 1024):
            sub = [r for r in src if r["dataset_id"] == ds and r["seed"] == seed and r["baseline_method"] == m]
            if not sub:
                continue
            mm = metrics(sub)
            rows.append({"method": m, "dataset_id": ds, "dataset_role": "graded", "seed": seed,
                         "sensitivity_high": round(mm["sens"], 4), "specificity_high": "",
                         "f1_high": round(mm["f1"], 4), "exact_4_level_accuracy": round(mm["acc"], 4),
                         "evidence_count": 5})
for name, ids in (("literature", lit_ids), ("registry_scope", rule_ids)):
    for seed in sorted({x["seed"] for x in full}):
        mm = metrics([x for x in full if x["case_id"] in ids and x["seed"] == seed])
        rows.append({"method": "full_system", "dataset_id": f"inscope_{name}", "dataset_role": "external_case_series",
                     "seed": seed, "sensitivity_high": round(mm["sens"], 4), "specificity_high": "",
                     "f1_high": round(mm["f1"], 4), "exact_4_level_accuracy": round(mm["acc"], 4),
                     "evidence_count": 5})
(FIG / "figure2_accuracy_seeds_split.csv").write_text(
    "method,dataset_id,dataset_role,seed,sensitivity_high,specificity_high,f1_high,exact_4_level_accuracy,evidence_count\n" +
    "\n".join(f"{r['method']},{r['dataset_id']},{r['dataset_role']},{r['seed']},{r['sensitivity_high']},"
              f"{r['specificity_high']},{r['f1_high']},{r['exact_4_level_accuracy']},{r['evidence_count']}" for r in rows),
    encoding="utf-8")

# figure 5: add a subset column so the composition can be read per subset
rows = []
for m, src in (("full_system", full), ("lightrag", base), ("naive_rag", base), ("pure_llm", base)):
    for name, ids in (("literature", lit_ids), ("registry_scope", rule_ids)):
        rows_all = [r for r in src if r["case_id"] in ids and (m == "full_system" or r["baseline_method"] == m)]
        tot = len(rows_all)
        for l in LEVELS:
            k = sum(1 for r in rows_all if lvl(r) == l)
            rows.append({"method": m, "subset": name, "level": l, "count": k, "proportion": round(k / tot, 4)})
(FIG / "figure5_failure_modes_split.csv").write_text(
    "method,subset,level,count,proportion\n" +
    "\n".join(f"{r['method']},{r['subset']},{r['level']},{r['count']},{r['proportion']}" for r in rows),
    encoding="utf-8")

# figure 4: layer counts with the split
layers = [{"layer": "development", "count": 321}, {"layer": "internal_consistency", "count": 233},
          {"layer": "negative_control", "count": 186}, {"layer": "out_of_scope", "count": 115},
          {"layer": "external_literature", "count": 7}, {"layer": "external_registry_scope", "count": 24}]
(FIG / "figure4_cases_per_layer.csv").write_text(
    "layer,count\n" + "\n".join(f"{r['layer']},{r['count']}" for r in layers), encoding="utf-8")

print(json.dumps({k: v for k, v in summary.items() if k != "subsets"}, ensure_ascii=False, indent=1)[:1500])
print("\n--- key numbers ---")
for name in ("literature7", "registry24", "all31"):
    e = summary["subsets"][name]
    fs = e["full_system"]
    print(f"{name}: full pooled acc={fs['acc']:.3f} sens={fs['sens']:.3f} | majority {fs['majority']['correct']}/{fs['majority']['n_cases']} "
          f"ci={fs['majority']['ci95']}")
    for m in methods:
        mm = e[m]
        print(f"   {m:10s} pooled={mm['acc']:.3f} majority={mm['majority']['correct']}/{mm['majority']['n_cases']}")
    for m in methods:
        p = e[f"mcnemar_caselevel_vs_{m}"]
        print(f"   McNemar(level) vs {m:10s} b={p['fs_only']:2d} c={p['base_only']:2d} p={p['p']:.3g}")
