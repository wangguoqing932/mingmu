# -*- coding: utf-8 -*-
"""Score the criteria-based re-coding sheets for the seven literature items.

Reads docs/review_2026_12/adjudication/rater_1..3.csv (7 items each) once the raters have
filled them, and reports:
  - inter-rater agreement on severity and on certainty: pairwise Cohen's kappa, Fleiss'
    kappa and the unanimous share
  - the consensus severity (and certainty) per item: unanimous, two-of-three majority, or
    unresolved (a three-way split; the named adjudicator can record a grade in
    `adjudicated_consensus` in adjudication_key.csv)
  - how many current provisional reference grades the criteria-based review changes, and
    in which direction
  - the system's case-level agreement with the consensus (full system majority over the
    five frozen runs; rule layer alone), with Wilson intervals. This is concordance with
    an independent criteria-based review, not clinical accuracy.

Run from the project root:
    python -X utf8 scripts/score_adjudication.py
"""
from __future__ import annotations

import csv
import io
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
ROOT = Path(".").resolve()
KIT = ROOT / "docs/review_2026_12/adjudication"
KEY = KIT / "adjudication_key.csv"
RATERS = ("rater_1", "rater_2", "rater_3")
OUTJSON = KIT / "adjudication_result.json"
PRED = ROOT / "outputs/inscope31_full_multirun.jsonl"
GRADES = ("high", "medium", "low", "unknown")
CERTAINTIES = ("high", "moderate", "low", "very low")
ORDER = {g: i for i, g in enumerate(("unknown", "low", "medium", "high"))}
RUNS = 5


def norm_grade(v: str) -> str:
    t = (v or "").strip().lower()
    return t if t in GRADES else ""


def norm_certainty(v: str) -> str:
    t = " ".join((v or "").strip().lower().replace("_", " ").split())
    return t if t in CERTAINTIES else ""


def cohen_kappa(a: list[str], b: list[str], labels: tuple[str, ...]) -> float | None:
    pairs = [(x, y) for x, y in zip(a, b) if x and y]
    n = len(pairs)
    if n < 2:
        return None
    po = sum(1 for x, y in pairs if x == y) / n
    ca, cb = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    pe = sum(ca[l] / n * cb[l] / n for l in labels)
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


def fleiss_kappa(matrix: list[list[str]], labels: tuple[str, ...]) -> float | None:
    rows = [r for r in matrix if all(r)]
    if len(rows) < 2:
        return None
    n_raters, n_items = len(rows[0]), len(rows)
    p_j = Counter(l for r in rows for l in r)
    p_bar_e = sum((p_j.get(l, 0) / (n_items * n_raters)) ** 2 for l in labels)
    p_i = []
    for r in rows:
        c = Counter(r)
        p_i.append((sum(v * v for v in c.values()) - n_raters) / (n_raters * (n_raters - 1)))
    p_bar = sum(p_i) / n_items
    return None if p_bar_e == 1 else round((p_bar - p_bar_e) / (1 - p_bar_e), 3)


def wilson(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    if n == 0:
        return [0.0, 1.0]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 3), round(min(1.0, c + h), 3)]


def read_sheet(path: Path) -> dict[str, dict[str, str]]:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {r["item_id"]: r for r in csv.DictReader(f) if r.get("item_id")}


def main() -> int:
    if not KEY.exists():
        print(f"[fail] key not found: {KEY} (run scripts/build_adjudication_kit.py first)")
        return 1
    key = {r["item_id"]: r for r in csv.DictReader(KEY.open(encoding="utf-8-sig"))}
    sheets = {}
    for name in RATERS:
        p = KIT / f"{name}.csv"
        if not p.exists():
            print(f"[fail] missing {p.name}")
            return 1
        sheets[name] = read_sheet(p)

    def g(name: str, item: str) -> str:
        return norm_grade(sheets[name].get(item, {}).get("severity_grade", "") or
                          sheets[name].get(item, {}).get("grade", ""))

    def c(name: str, item: str) -> str:
        return norm_certainty(sheets[name].get(item, {}).get("certainty", ""))

    filled = {name: sum(1 for it in key if g(name, it)) for name in RATERS}
    filled_c = {name: sum(1 for it in key if c(name, it)) for name in RATERS}
    if not any(filled.values()):
        print(f"[waiting] no grades filled yet (rater sheets carry {len(key)} items each).")
        return 0
    complete = [it for it in key if all(g(n, it) for n in RATERS)]
    complete_c = [it for it in key if all(c(n, it) for n in RATERS)]

    matrix = [[g(n, it) for n in RATERS] for it in complete]
    matrix_c = [[c(n, it) for n in RATERS] for it in complete_c]
    pairwise = {f"{a} vs {b}": cohen_kappa([g(a, it) for it in complete],
                                           [g(b, it) for it in complete], GRADES)
                for a, b in [("rater_1", "rater_2"), ("rater_1", "rater_3"), ("rater_2", "rater_3")]}
    pairwise_c = {f"{a} vs {b}": cohen_kappa([c(a, it) for it in complete_c],
                                             [c(b, it) for it in complete_c], CERTAINTIES)
                  for a, b in [("rater_1", "rater_2"), ("rater_1", "rater_3"), ("rater_2", "rater_3")]}
    exact = (round(sum(1 for r in matrix if len(set(r)) == 1) / len(matrix), 3) if matrix else None)
    exact_c = (round(sum(1 for r in matrix_c if len(set(r)) == 1) / len(matrix_c), 3) if matrix_c else None)

    def consensus3(vals: list[str], adj: str = "") -> tuple[str | None, str]:
        cnt = Counter(vals).most_common()
        if cnt[0][1] == len(vals):
            return cnt[0][0], "unanimous"
        if cnt[0][1] >= 2:
            return cnt[0][0], "majority"
        adj = norm_grade(adj)
        return (adj or None), ("adjudicator" if adj else "unresolved")

    per_item = {}
    for it in complete:
        cons, basis = consensus3([g(n, it) for n in RATERS], key[it].get("adjudicated_consensus", ""))
        cvals = [c(n, it) for n in RATERS]
        ccons, cbasis = consensus3(cvals) if all(cvals) else (None, "missing")
        per_item[it] = {
            "consensus": cons, "basis": basis,
            "grades": [g(n, it) for n in RATERS],
            "certainty_consensus": ccons, "certainty_basis": cbasis,
            "certainty_grades": cvals,
        }

    result: dict = {
        "n_items_in_kit": len(key),
        "grades_filled_per_rater": filled,
        "certainty_filled_per_rater": filled_c,
        "n_items_with_all_three_grades": len(complete),
        "n_items_with_all_three_certainty": len(complete_c),
        "agreement": {
            "severity": {
                "pairwise_cohens_kappa": pairwise,
                "fleiss_kappa": fleiss_kappa(matrix, GRADES),
                "unanimous_share": exact,
            },
            "certainty": {
                "pairwise_cohens_kappa": pairwise_c,
                "fleiss_kappa": fleiss_kappa(matrix_c, CERTAINTIES),
                "unanimous_share": exact_c,
            },
        },
        "items": {
            it: {**d, "current_reference": norm_grade(key[it]["current_reference_level"]),
                 "current_certainty": key[it].get("certainty", ""),
                 "remediation_case": key[it].get("remediation_case", "no"),
                 "outcome_domain": key[it].get("outcome_domain", ""),
                 "attribution": key[it].get("attribution", "")}
            for it, d in per_item.items()
        },
    }

    # System agreement (concordance) with the criteria-based consensus
    if PRED.exists():
        preds = [json.loads(l) for l in PRED.open(encoding="utf-8") if l.strip()]
        full: dict[str, list[str]] = defaultdict(list)
        rule: dict[str, set[str]] = defaultdict(set)
        for p in preds:
            if p.get("case_id") in key:
                full[p["case_id"]].append(norm_grade(p.get("predicted_level", "")))
                rule[p["case_id"]].add(norm_grade(p.get("level_before_arbiter", "")))
        system = {}
        for it in key:
            votes = [v for v in full.get(it, []) if v]
            runs = Counter(votes).most_common()
            if runs and runs[0][1] * 2 > RUNS:
                system[it] = {"full_majority": runs[0][0],
                              "rule_layer": next(iter(rule[it])) if len(rule[it]) == 1 else None}
        stats = {}
        for arm, field in (("full_system_majority", "full_majority"), ("rule_layer", "rule_layer")):
            pairs = [(system[it][field], per_item[it]["consensus"]) for it in complete
                     if it in system and per_item[it]["consensus"] and system[it][field]]
            k, n = sum(1 for s, a in pairs if s == a), len(pairs)
            stats[arm] = {"n": n, "agree": k, "agreement": round(k / n, 3) if n else None,
                          "wilson95": wilson(k, n),
                          "cohens_kappa": cohen_kappa([s for s, _ in pairs], [a for _, a in pairs], GRADES)}
        stats["consensus_distribution"] = dict(Counter(per_item[it]["consensus"] for it in complete
                                                       if per_item[it]["consensus"]))
        stats["basis"] = dict(Counter(per_item[it]["basis"] for it in complete))
        stats["n"] = len(complete)
        result["system_vs_consensus"] = stats

        changed = [{"item_id": it, "current": d["current_reference"], "consensus": d["consensus"],
                    "direction": "lower" if ORDER[d["consensus"]] < ORDER[d["current_reference"]] else "higher",
                    "remediation_case": d["remediation_case"]}
                   for it, d in result["items"].items()
                   if d["consensus"] and d["current_reference"] and d["consensus"] != d["current_reference"]]
        result["reference_levels_changed"] = {
            "n": len(changed), "of_resolved": sum(1 for d in per_item.values() if d["consensus"]),
            "directions": dict(Counter(c["direction"] for c in changed)), "items": changed,
        }

    OUTJSON.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    a = result["agreement"]["severity"]
    print(f"[criteria-review] 已填：{filled}；三人齐全 {len(complete)}/{len(key)} 项")
    print(f"[criteria-review] 严重度 两两 Cohen κ：{pairwise}")
    print(f"[criteria-review] 严重度 Fleiss κ：{a['fleiss_kappa']}；三人一致比例：{a['unanimous_share']}")
    print(f"[criteria-review] 确定性 Fleiss κ：{result['agreement']['certainty']['fleiss_kappa']}；三人一致比例：{result['agreement']['certainty']['unanimous_share']}")
    sv = result.get("system_vs_consensus", {})
    if sv:
        print(f"[criteria-review] 共识分布 {sv.get('consensus_distribution')}；依据 {sv.get('basis')}")
        for arm in ("full_system_majority", "rule_layer"):
            x = sv[arm]
            print(f"     系统对共识 [{arm}]: {x['agree']}/{x['n']} = {x['agreement']}  Wilson95 {x['wilson95']}  κ {x['cohens_kappa']}")
    ch = result.get("reference_levels_changed", {})
    print(f"[criteria-review] 相对现行暂定级别改变 {ch.get('n')}/{ch.get('of_resolved')} 项 {ch.get('directions')}")
    print(f"[criteria-review] 明细 -> {OUTJSON}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
