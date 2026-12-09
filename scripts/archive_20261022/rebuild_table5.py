# -*- coding: utf-8 -*-
"""Rebuild Table 5 with all 18 case-level discordant items (11 FN + 7 FP), in English."""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

T = Path("outputs/tables")
preds = [json.loads(l) for l in open("outputs/baseline_predictions.jsonl", encoding="utf-8")]
fs = [r for r in preds if r["baseline_method"] == "full_system"]

by = defaultdict(list)
for r in fs:
    by[r["case_id"]].append(r)

majority = {}
for cid, rs in by.items():
    votes = Counter(x["predicted_level"] for x in rs)
    majority[cid] = {
        "gold": rs[0]["gold_level"],
        "pred": votes.most_common(1)[0][0],
        "pre": Counter(x.get("level_before_arbiter") for x in rs).most_common(1)[0][0],
        "dataset": rs[0]["dataset_id"],
        "a": rs[0]["entity_a"],
        "b": rs[0]["entity_b"],
        "signals": rs[0].get("signals_fired") or [],
    }

existing = list(csv.DictReader((T / "fn_root_cause.csv").open(encoding="utf-8")))
seen = {r["case_id"] for r in existing}

CAUSE = {
    "rule_no_fire": "rule not reachable: catalogue flag gap",
    "escalation_gap": "escalation gap (patient-factor annotation)",
    "rule_severity_gap": "catalogue severity vs vignette design intent",
}
REMED = {
    "rule_no_fire": "Fixed 2026-10-19: +2 flags and +1 rule "
                    "(turmeric_cyp3a4_immunosuppressant); stable HIGH across five runs. "
                    "This row records the pre-fix v2.2 state.",
    "escalation_gap": "Input-side dependency, not a system defect: escalation needs "
                      "patient-factor capture at the front end (input contract; Methods D2).",
    "rule_severity_gap": "Severity-alignment review: catalogue severity versus the design "
                         "intent of the vignette (to be settled after citation verification).",
}


FOOD_EN = {
    "bocai": "spinach", "gaotangyinliao": "sugar-sweetened beverages",
    "hongcha": "black tea", "lvcha": "green tea", "nongcha": "strong tea",
    "shuifuhuo": "rapid water loading", "tiancaigen": "beetroot",
    "xiancai": "amaranth greens", "xigrapefruit": "grapefruit",
    "\u94f6\u674f\u53f6": "ginkgo", "jianghuang": "turmeric", "heihujiao": "black pepper",
    "bibo": "long pepper",
}
DRUG_EN = {
    "\u4e59\u9170\u5511\u80fa": "acetazolamide", "\u4e59\u9170\u80c6\u78b1(\u672f\u4e2d)": "acetylcholine (intraoperative)",
    "\u500d\u4ed6\u6d1b\u5c14": "betaxolol", "\u534e\u6cd5\u6797": "warfarin",
    "\u5e03\u6797\u4f50\u80fa": "brinzolamide", "\u5e03\u6797\u4f50\u80fa/\u567b\u5417\u6d1b\u5c14": "brinzolamide/timolol",
    "\u5e03\u6797\u4f50\u80fa/\u6eb4\u83ab\u5c3c\u5b9a": "brinzolamide/brimonidine",
    "\u62c9\u5766\u524d\u5217\u7d20/\u567b\u5417\u6d1b\u5c14": "latanoprost/timolol",
    "\u73af\u5b62\u7d20": "cyclosporine",
    "\u8d1d\u7f8e\u524d\u5217\u7d20/\u567b\u5417\u6d1b\u5c14": "bimatoprost/timolol",
    "\u918b\u7532\u5511\u80fa": "methazolamide",
    "\u4ed6\u514b\u83ab\u53f8": "tacrolimus",
}


def pair_en(a: str, b: str) -> str:
    return f"{FOOD_EN.get(a, a)} \u00d7 {DRUG_EN.get(b, b)}"


rows = []
INVAL_EXISTING = [r for r in existing if r["dataset"] == "intval"]
for r in INVAL_EXISTING:  # 11 intval under-warnings
    m = majority.get(r["case_id"], {})
    rows.append({
        "case_id": r["case_id"], "set": r["dataset"], "error": r["error_kind"],
        "pair": pair_en(m.get("a", "?"), m.get("b", "?")), "gold": r["gold"],
        "pred": r["majority_prediction"], "pre": r["rule_level_before_arbiter"] or "—",
        "cause": CAUSE.get(r["root_cause_auto"], r["root_cause_auto"] or "—"),
        "remed": REMED.get(r["root_cause_auto"], (r["remediation_direction"] or "").replace("|", "/")),
    })

# the seven missing over-warnings, derived from the frozen predictions
for cid in sorted(by):
    m = majority[cid]
    if m["pred"] == m["gold"] or cid in seen:
        continue
    if cid == "intval_0110":
        cause = "arbiter upgrade without a patient factor"
        remed = ("Upward use of the ±1 corridor on a pair with no patient factor; "
                 "upward arbitration without supporting factors is registered for the "
                 "v2.5 arbiter review.")
    else:
        cause = "rule co-firing (caffeine + tannin) raises severity"
        remed = ("Two rules fire on the same pair and the aggregation takes the maximum "
                 "severity; precedence between the caffeine and tannin rules for tea × "
                 "carbonic-anhydrase-inhibitor pairs is registered for catalogue review.")
    rows.append({
        "case_id": cid, "set": m["dataset"], "error": "FP_over_warning",
        "pair": pair_en(m["a"], m["b"]), "gold": m["gold"], "pred": m["pred"],
        "pre": m["pre"], "cause": cause, "remed": remed,
    })

# external series: the single case-level majority miss (all five runs pooled)
multi = [json.loads(l) for l in open("outputs/inscope31_full_multirun.jsonl", encoding="utf-8")]
mby = defaultdict(list)
for r in multi:
    mby[r["case_id"]].append(r)
for cid, rs in mby.items():
    pred = Counter(x["predicted_level"] for x in rs).most_common(1)[0][0]
    gold = rs[0]["gold_level"]
    if pred != gold:
        rows.append({
            "case_id": cid, "set": "inscope", "error": "FN_under_warning",
            "pair": pair_en(rs[0]["entity_a"], rs[0]["entity_b"]),
            "gold": gold, "pred": pred,
            "pre": Counter(x.get("level_before_arbiter") for x in rs).most_common(1)[0][0],
            "cause": "escalation gap (patient-factor annotation)",
            "remed": REMED["escalation_gap"],
        })

order = {"inscope": 0, "intval": 1}
rows.sort(key=lambda r: (order.get(r["set"], 9), r["case_id"]))

out = ["# Table 5. Failure root-cause analysis of every case-level discordant item", "",
       "| # | Pair | Set | Error | Reference → majority | Rule level before arbiter | Root cause | Remediation |",
       "|---|---|---|---|---|---|---|---|"]
for i, r in enumerate(rows, 1):
    out.append(f"| {i} | {r['pair']} (`{r['case_id']}`) | {r['set']} | {r['error']} | "
               f"{r['gold']} → {r['pred']} | {r['pre']} | {r['cause']} | {r['remed']} |")
out += ["",
        f"n = {len(rows)} case-level discordant items across the frozen evaluation sets: "
        f"{sum(1 for r in rows if r['error'].startswith('FN'))} under-warnings and "
        f"{sum(1 for r in rows if r['error'].startswith('FP'))} over-warnings. "
        "Pair labels use registry IDs; the matching display names are in the case files. "
        "Source: `outputs/tables/fn_root_cause.csv` plus the over-warnings and the external "
        "majority miss recomputed from `outputs/baseline_predictions.jsonl` and "
        "`outputs/inscope31_full_multirun.jsonl`. Turmeric \u00d7 tacrolimus was the pre-fix "
        "failure that motivated the catalogue change; it grades HIGH under the shipped rules "
        "and is therefore not a current discordant item (\u00a73.8)."]
(T / "table5_failure_root_cause.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("rows:", len(rows), "FN:", sum(1 for r in rows if r['error'].startswith('FN')),
      "FP:", sum(1 for r in rows if r['error'].startswith('FP')))
print("\n".join(out[:6]))
