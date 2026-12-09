# -*- coding: utf-8 -*-
"""Turn the three filled rater sheets into the numbers the paper needs.

Reads docs/review_2026_12/adjudication/ once the raters have filled rater_1..3.csv, and reports:
  - inter-rater agreement: pairwise Cohen's kappa, Fleiss' kappa (3 raters, 4 grades), exact agreement
  - the consensus reference distribution per subset (7 published case reports / 24 registry-scope pairs)
  - how many of the current reference levels the adjudication changes, and in which direction
  - the system's case-level accuracy against the adjudicated consensus, per subset, with Wilson
    intervals: full system (majority over the five frozen runs) and the rule layer on its own

Consensus rule: unanimous, else two-of-three majority. Items with a three-way split stay
unresolved unless the named adjudicator records a grade in `adjudicated_consensus` in
`adjudication_key.csv`. Nothing is imputed.

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/score_adjudication.py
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
ORDER = {g: i for i, g in enumerate(("unknown", "low", "medium", "high"))}
RUNS = 5


def normalise(v: str) -> str:
    t = (v or "").strip().lower()
    return t if t in GRADES else ""


def read_xlsx(path) -> dict[str, dict[str, str]]:
    """Read a filled rater workbook: the scoring sheet holds item_id in the last column
    and the three answer columns under their Chinese headers."""
    try:
        from openpyxl import load_workbook
    except ImportError:
        raise SystemExit(
            "[fail] reading .xlsx needs openpyxl, which this interpreter lacks.\n"
            "       Run with a Python that has it, e.g.:\n"
            "         python -X utf8 scripts/score_adjudication.py\n"
            "       (the venv does not ship openpyxl; the system Python does),\n"
            "       or export each rater sheet to rater_N.csv and re-run."
        )

    wb = load_workbook(path, data_only=True)
    ws = wb['② 评分表'] if '② 评分表' in wb.sheetnames else wb.worksheets[-1]
    # locate the header row: the one containing both item_id and 严重度
    hdr = None
    for r in range(1, 12):
        vals = [str(ws.cell(row=r, column=c).value or '') for c in range(1, ws.max_column + 1)]
        if any('item_id' in v for v in vals) and any('严重度' in v for v in vals):
            hdr = r
            break
    if hdr is None:
        raise SystemExit(f"[fail] cannot find header row in {path.name}")

    cols = {}
    for c in range(1, ws.max_column + 1):
        head = str(ws.cell(row=hdr, column=c).value or '').strip()
        if head == 'item_id':
            cols['item_id'] = c
        elif head.startswith('严重度'):
            cols['grade'] = c
        elif head.startswith('把握度'):
            cols['confidence'] = c
        elif head.startswith('理由'):
            cols['rationale'] = c

    out: dict[str, dict[str, str]] = {}
    for r in range(hdr + 1, ws.max_row + 1):
        item = str(ws.cell(row=r, column=cols['item_id']).value or '').strip()
        if not item:
            continue
        out[item] = {
            'item_id': item,
            'grade': ws.cell(row=r, column=cols['grade']).value,
            'confidence': ws.cell(row=r, column=cols['confidence']).value,
            'rationale': ws.cell(row=r, column=cols['rationale']).value,
        }
    return out


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    pairs = [(x, y) for x, y in zip(a, b) if x and y]
    n = len(pairs)
    if n < 2:
        return None
    po = sum(1 for x, y in pairs if x == y) / n
    ca, cb = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    pe = sum(ca[g] / n * cb[g] / n for g in GRADES)
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


def fleiss_kappa(matrix: list[list[str]]) -> float | None:
    """matrix: one row per item, one column per rater (normalised grades)."""
    rows = [r for r in matrix if all(r)]
    n_raters, n_items = len(rows[0]), len(rows)
    if n_items < 2:
        return None
    p_j = Counter(g for r in rows for g in r)
    p_bar_e = sum((c / (n_items * n_raters)) ** 2 for c in p_j.values())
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


def main() -> int:
    key = {r["item_id"]: r for r in csv.DictReader(KEY.open(encoding="utf-8-sig"))} if KEY.exists() else {}
    if not key:
        print(f"[fail] key not found: {KEY} (run scripts/build_adjudication_kit.py first)")
        return 1
    sheets: dict[str, dict[str, str]] = {}
    for name in RATERS:
        xlsx = KIT / f"{name}.xlsx"
        path = KIT / f"{name}.csv"
        if xlsx.exists():
            sheets[name] = read_xlsx(xlsx)
        elif path.exists():
            sheets[name] = {r["item_id"]: (r or {})
                            for r in csv.DictReader(path.open(encoding="utf-8-sig"))}
        else:
            print(f"[fail] missing {path.name} (or {xlsx.name})")
            return 1

    def grade(name: str, item: str) -> str:
        row = sheets[name].get(item, {})
        return normalise(row.get("grade", "") if isinstance(row, dict) else "")

    filled = {name: sum(1 for it in key if grade(name, it)) for name in RATERS}
    if not any(filled.values()):
        print(f"[waiting] no grades filled yet (rater sheets carry {len(key)} items each).")
        return 0
    complete = [it for it in key if all(grade(n, it) for n in RATERS)]

    matrix = [[grade(n, it) for n in RATERS] for it in complete]
    pairwise = {f"{a} vs {b}": cohen_kappa([grade(a, it) for it in complete],
                                           [grade(b, it) for it in complete])
                for a, b in [("rater_1", "rater_2"), ("rater_1", "rater_3"), ("rater_2", "rater_3")]}
    exact = (round(sum(1 for r in matrix if len(set(r)) == 1) / len(matrix), 3) if matrix else None)

    # ---- consensus
    per_item = {}
    for it in complete:
        g = [grade(n, it) for n in RATERS]
        c = Counter(g)
        top, cnt = c.most_common(1)[0]
        if cnt == len(RATERS):
            per_item[it] = {"consensus": top, "basis": "unanimous", "grades": g}
        elif cnt >= 2:
            per_item[it] = {"consensus": top, "basis": "majority", "grades": g}
        else:
            adj = normalise(key[it].get("adjudicated_consensus", "") or "")
            per_item[it] = {"consensus": adj or None,
                            "basis": "adjudicator" if adj else "unresolved", "grades": g}

    by_subset: dict[str, list[str]] = defaultdict(list)
    for it, d in per_item.items():
        by_subset[key[it]["evidence_type"]].append(it)

    result: dict = {
        "n_items_in_kit": len(key),
        "grades_filled_per_rater": filled,
        "n_items_with_all_three_grades": len(complete),
        "agreement": {"pairwise_cohens_kappa": pairwise,
                      "fleiss_kappa": fleiss_kappa(matrix),
                      "unanimous_share": exact},
        "subsets": {},
        "items": {it: {**d, "current_reference": normalise(key[it]["current_reference_level"]),
                       "evidence_type": key[it]["evidence_type"],
                       "remediation_case": key[it]["remediation_case"]} for it, d in per_item.items()},
    }

    # ---- system vs adjudicated consensus
    if PRED.exists():
        preds = [json.loads(l) for l in PRED.open(encoding="utf-8") if l.strip()]
        full: dict[str, list[str]] = defaultdict(list)
        rule: dict[str, set[str]] = defaultdict(set)
        for p in preds:
            if p.get("case_id") in key:
                full[p["case_id"]].append(normalise(p.get("predicted_level", "")))
                rule[p["case_id"]].add(normalise(p.get("level_before_arbiter", "")))
        system = {}
        for it in key:
            votes = [v for v in full.get(it, []) if v]
            runs = Counter(votes).most_common()
            if runs and runs[0][1] * 2 > RUNS:
                system[it] = {"full_majority": runs[0][0], "rule_layer": next(iter(rule[it])) if len(rule[it]) == 1 else None}

        for subset, items in by_subset.items():
            stats = {}
            for arm, field in (("full_system_majority", "full_majority"), ("rule_layer", "rule_layer")):
                pairs = [(system[it][field], per_item[it]["consensus"]) for it in items
                         if it in system and per_item[it]["consensus"] and system[it][field]]
                k, n = sum(1 for s, a in pairs if s == a), len(pairs)
                stats[arm] = {"n": n, "agree": k,
                              "agreement": round(k / n, 3) if n else None,
                              "wilson95": wilson(k, n),
                              "cohens_kappa": cohen_kappa([s for s, _ in pairs], [a for _, a in pairs])}
            resolved = [it for it in items if per_item[it]["consensus"]]
            stats["consensus_distribution"] = dict(Counter(per_item[it]["consensus"] for it in resolved))
            stats["basis"] = dict(Counter(per_item[it]["basis"] for it in items))
            stats["n"] = len(items)
            result["subsets"][subset] = stats

        changed = []
        for it, d in result["items"].items():
            if d["consensus"] and d["current_reference"] and d["consensus"] != d["current_reference"]:
                changed.append({"item_id": it, "current": d["current_reference"],
                                "adjudicated": d["consensus"],
                                "direction": "lower" if ORDER[d["consensus"]] < ORDER[d["current_reference"]] else "higher",
                                "remediation_case": d["remediation_case"]})
        result["reference_levels_changed"] = {"n": len(changed),
                                               "of_resolved": sum(1 for d in per_item.values() if d["consensus"]),
                                               "directions": dict(Counter(c["direction"] for c in changed)),
                                               "items": changed}

    OUTJSON.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    a = result["agreement"]
    print(f"[adjudication] 已填：{filled}；三人齐全 {len(complete)}/{len(key)} 项")
    print(f"[adjudication] 两两 Cohen κ：{pairwise}")
    print(f"[adjudication] Fleiss κ：{a['fleiss_kappa']}；三人一致比例：{a['unanimous_share']}")
    for subset, s in result.get("subsets", {}).items():
        print(f"  {subset}: n={s['n']} 共识分布={s['consensus_distribution']} 依据={s['basis']}")
        for arm in ("full_system_majority", "rule_layer"):
            if arm in s:
                x = s[arm]
                print(f"     系统对共识 [{arm}]: {x['agree']}/{x['n']} = {x['agreement']}  Wilson95 {x['wilson95']}  κ {x['cohens_kappa']}")
    ch = result.get("reference_levels_changed", {})
    print(f"[adjudication] 相对现行参考级别改变 {ch.get('n')}/{ch.get('of_resolved')} 项 {ch.get('directions')}")
    print(f"[adjudication] 明细 -> {OUTJSON}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
