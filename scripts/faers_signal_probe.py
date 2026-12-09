# -*- coding: utf-8 -*-
"""Probe the public FDA adverse-event database (openFDA / FAERS) for the 31 external pairs.

Why: Reviewer 3 (Major 1) asked for a larger, independently curated dataset, and Reviewer 1
(point 1) noted that only seven of the 31 items rest on independent ground truth. A licensed
commercial interaction database was not available, but FAERS is a public, citable, independent
record of what clinicians actually reported. This script asks a narrow question: **does the
pharmacovigilance record contain these food/herb x drug pairs at all, and if so how often?**

Counts only — no severity grading is inferred from FAERS, and nothing here is treated as a
reference standard. Output: outputs/faers/faers_signals.json plus a printed table.

Run from the project root:
    .venv\\Scripts\\python.exe -X utf8 scripts/faers_signal_probe.py
"""
from __future__ import annotations

import csv
import io
import json
import math
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
ROOT = Path(".").resolve()
OUT = ROOT / "outputs/faers"
BASE = "https://api.fda.gov/drug/event.json"
UA = "mingmu-faers-probe/1.0"

# item_id -> (food query term, drug query term); both are searched in patient.drug.medicinalproduct
TERMS = {
    "inscope_27453705": ("CAFFEINE", "DORZOLAMIDE"),
    "inscope_10994537": ("GINKGO", "WARFARIN"),
    "inscope_30881279": ("GINGER", "RIVAROXABAN"),
    "inscope_18281140": ("GOJI", "WARFARIN"),
    "extval_31231823": ("GRAPEFRUIT", "TACROLIMUS"),
    "extval_31281366": ("GINGER", "WARFARIN"),
    "extval_28104136": ("TURMERIC", "TACROLIMUS"),
    "inscope_ext_bocai_warfarin": ("SPINACH", "WARFARIN"),
    "inscope_ext_danggui_aspirin": ("DONG QUAI", "ASPIRIN"),
    "inscope_ext_danshen_aspirin": ("DANSHEN", "ASPIRIN"),
    "inscope_ext_dasuan_clonidine-eye": ("GARLIC", "CLONIDINE"),
    "inscope_ext_dasuan_mannitol": ("GARLIC", "MANNITOL"),
    "inscope_ext_gouqizi_aspirin": ("GOJI", "ASPIRIN"),
    "inscope_ext_hongcha_clonidine-eye": ("BLACK TEA", "CLONIDINE"),
    "inscope_ext_hongcha_isosorbide": ("BLACK TEA", "ISOSORBIDE"),
    "inscope_ext_hongcha_mannitol": ("BLACK TEA", "MANNITOL"),
    "inscope_ext_jiang_aspirin": ("GINGER", "ASPIRIN"),
    "inscope_ext_jiang_warfarin": ("GINGER", "WARFARIN"),
    "inscope_ext_jianghuang_aspirin": ("TURMERIC", "ASPIRIN"),
    "inscope_ext_kafei_clonidine-eye": ("CAFFEINE", "CLONIDINE"),
    "inscope_ext_kafei_isosorbide": ("CAFFEINE", "ISOSORBIDE"),
    "inscope_ext_kafei_mannitol": ("CAFFEINE", "MANNITOL"),
    "inscope_ext_lvcha_clonidine-eye": ("GREEN TEA", "CLONIDINE"),
    "inscope_ext_lvcha_isosorbide": ("GREEN TEA", "ISOSORBIDE"),
    "inscope_ext_lvcha_mannitol": ("GREEN TEA", "MANNITOL"),
    "inscope_ext_qincai_clonidine-eye": ("CELERY", "CLONIDINE"),
    "inscope_ext_qincai_mannitol": ("CELERY", "MANNITOL"),
    "inscope_ext_xihonghua_aspirin": ("SAFFRON", "ASPIRIN"),
    "inscope_ext_yangcong_clonidine-eye": ("ONION", "CLONIDINE"),
    "inscope_ext_yangcong_mannitol": ("ONION", "MANNITOL"),
    "inscope_ext_yuyigalan_warfarin": ("KALE", "WARFARIN"),
}


def total(search: str) -> int:
    """Number of reports matching `search`; openFDA answers 404 for zero matches.

    The endpoint occasionally stalls, so each query is retried with a growing timeout.
    """
    q = urllib.parse.urlencode({"search": search, "limit": 1})
    ctx = ssl.create_default_context(cafile=__import__("certifi").where())
    last: Exception | None = None
    for attempt, timeout in enumerate((60, 90, 120), 1):
        req = urllib.request.Request(f"{BASE}?{q}", headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
                return int(json.loads(r.read())["meta"]["results"]["total"])
        except urllib.error.HTTPError as e:
            if e.code == 404:  # "No matches found"
                return 0
            last = e
        except Exception as e:  # timeouts, resets
            last = e
        time.sleep(3 * attempt)
    raise RuntimeError(f"query failed after 3 attempts: {search} ({last!r})")


def field(name: str) -> str:
    return f'patient.drug.medicinalproduct:"{name}"'


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    cache: dict[str, int] = {}
    overall = total("_exists_:receivedate")
    print(f"[faers] total reports in the public release: {overall:,}")
    result = {"queried": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "source": BASE,
              "total_reports": overall, "field": "patient.drug.medicinalproduct", "pairs": {}}
    for i, (item, (food, drug)) in enumerate(TERMS.items(), 1):
        fq, dq = field(food), field(drug)
        both = total(f"{fq} AND {dq}")
        time.sleep(0.25)
        if fq not in cache:
            cache[fq] = total(fq)
            time.sleep(0.25)
        if dq not in cache:
            cache[dq] = total(dq)
            time.sleep(0.25)
        a, n_food, n_drug = both, cache[fq], cache[dq]
        c = max(n_drug - a, 0)          # drug, without this food
        b = max(n_food - a, 0)          # food, without this drug
        d = max(overall - a - b - c, 0)  # neither
        entry = {"food_term": food, "drug_term": drug, "both": a, "food_only": b,
                 "drug_only": c, "neither": d, "n_food": n_food, "n_drug": n_drug}
        if a >= 3 and b and c and d:  # conventional minimum for a disproportionality statistic
            prr = (a / (a + c)) / (b / (b + d))
            ror = (a * d) / (b * c)
            se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
            entry.update({"prr": round(prr, 2), "ror": round(ror, 2),
                          "ror_95ci": [round(math.exp(math.log(ror) - 1.96 * se), 2),
                                       round(math.exp(math.log(ror) + 1.96 * se), 2)]})
        result["pairs"][item] = entry
        flag = "" if a == 0 else "  <-- co-reported"
        print(f"  {i:2d}. {item:38s} {food:10s} x {drug:12s} both={a:5d}  food={n_food:8d}  drug={n_drug:9d}{flag}")
    OUT.joinpath("faers_signals.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    nz = [k for k, v in result["pairs"].items() if v["both"]]
    print(f"\n[faers] pairs with at least one co-report: {len(nz)}/{len(TERMS)} -> {nz}")
    print(f"[faers] written: {OUT / 'faers_signals.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
