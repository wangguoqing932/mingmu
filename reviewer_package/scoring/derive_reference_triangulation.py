# -*- coding: utf-8 -*-
"""Triangulate the seven literature reference grades and bound reference misclassification.

Reads outputs/reference_grading_dossier.json and outputs/inscope31_full_multirun.jsonl;
writes the triangulation and bias-analysis blocks back into the dossier JSON.

No network calls at run time.  The regulatory-label statements were read from the
openFDA drug-label endpoint on 2026-12-15; the exact queries and quotations are
recorded in LABEL_EVIDENCE so the coding is auditable.
"""
from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(".").resolve()
DOSSIER = ROOT / "outputs/reference_grading_dossier.json"
PRED = ROOT / "outputs/inscope31_full_multirun.jsonl"

LIT7 = [
    "inscope_27453705",
    "inscope_10994537",
    "inscope_30881279",
    "inscope_18281140",
    "extval_31231823",
    "extval_31281366",
    "extval_28104136",
]

LABEL_EVIDENCE = {
    "source": "openFDA drug-label endpoint (DailyMed SPL text), accessed 2026-12-15",
    "queries": {
        "warfarin": "https://api.fda.gov/drug/label.json?search=openfda.generic_name:%22warfarin%22&limit=1",
        "tacrolimus": "https://api.fda.gov/drug/label.json?search=openfda.generic_name:%22tacrolimus%22&limit=1",
        "dorzolamide": "https://api.fda.gov/drug/label.json?search=openfda.generic_name:%22dorzolamide%22&limit=1",
        "rivaroxaban": "https://api.fda.gov/drug/label.json?search=openfda.generic_name:%22rivaroxaban%22&limit=1",
    },
    "statements": {
        "warfarin": {
            "mentions": ["ginkgo"],
            "not_mentions": ["ginger", "goji", "Lycium barbarum"],
            "quotes": [
                "Some botanicals may cause bleeding events when taken alone (e.g., garlic and Ginkgo biloba)",
                "through CYP450 interactions (e.g., echinacea, grapefruit juice, ginkgo, goldenseal, St. John's wort)",
            ],
        },
        "tacrolimus": {
            "mentions": ["grapefruit", "St John's wort"],
            "not_mentions": ["turmeric", "curcumin"],
            "quotes": [
                "Avoid grapefruit or grapefruit juice.",
                "Avoid eating grapefruit or drinking grapefruit juice or alcohol.",
            ],
        },
        "dorzolamide": {
            "mentions": [],
            "not_mentions": ["caffeine", "coffee"],
            "quotes": [],
        },
        "rivaroxaban": {
            "mentions": [],
            "not_mentions": ["ginger", "ginkgo", "herbal"],
            "quotes": [],
        },
    },
    "note": ("Absence of a label statement is not evidence of absence of an interaction. "
             "A mention is coded supportive only where the label names the herb/food in an "
             "interaction or warning context; a class-level statement is not coded as a specific pair listing."),
}

# Coding of the six non-rule, non-clinician streams.  S = supports the provisional
# grade; P = partial (supports a lower grade or only the interaction, not the grade);
# A = against; U = unavailable/no statement; N = not applicable.
TRIANGULATION = {
    "inscope_27453705": {
        "label": ("U", "Dorzolamide label does not mention caffeine or coffee."),
        "micromedex": ("U", "Pair absent though both entities resolve; no record for the pair."),
        "lexicomp": ("U", "No interaction of Risk Level A or greater (consistent with O0)."),
        "author": ("A", "Authors attribute the acidosis to dorzolamide, not caffeine."),
        "who_umc": ("A", "Not attributed to caffeine; O0 non-interaction report."),
        "severity_instrument": ("N", "No interaction; not graded."),
        "clinician_panel": ("S", "B/B/B = MEDIUM (separate comparator, not counted)."),
        "convergence": "qualified",
    },
    "inscope_10994537": {
        "label": ("S", "Warfarin label names Ginkgo biloba among botanicals that may cause bleeding and CYP450 interactions."),
        "micromedex": ("S", "Major / Good."),
        "lexicomp": ("S", "D (warning level; direction concordant)."),
        "author": ("P", "Narrative states ginkgo has demonstrated effects on warfarin; no case detail."),
        "who_umc": ("U", "No case detail; not assessable."),
        "severity_instrument": ("U", "No case detail."),
        "clinician_panel": ("P", "B/B/B = MEDIUM (separate comparator, not counted)."),
        "convergence": "convergent",
    },
    "inscope_30881279": {
        "label": ("U", "Rivaroxaban label does not mention ginger or herbal supplements."),
        "micromedex": ("P", "Moderate / Fair (one tier lower)."),
        "lexicomp": ("S", "D (warning level; direction concordant)."),
        "author": ("P", "Reports ginger tea and bleeding; abstract does not state a causal conclusion."),
        "who_umc": ("P", "Temporal relationship and plausible mechanism; no dechallenge reported (possible)."),
        "severity_instrument": ("S", "Hemoptysis requiring emergency admission and hospitalisation."),
        "clinician_panel": ("P", "B/B/B = MEDIUM (separate comparator, not counted)."),
        "convergence": "convergent",
    },
    "inscope_18281140": {
        "label": ("U", "Warfarin label does not mention goji or Lycium barbarum."),
        "micromedex": ("U", "Not resolvable."),
        "lexicomp": ("U", "Not indexed."),
        "author": ("P", "Potential herbal-drug interaction, in keeping with a previous case; no severity detail."),
        "who_umc": ("P", "Temporal relationship; no dechallenge and confounders not stated (possible)."),
        "severity_instrument": ("P", "INR elevation without bleeding (moderate)."),
        "clinician_panel": ("P", "B/D/B = MEDIUM majority (separate comparator, not counted)."),
        "convergence": "partially_convergent",
    },
    "extval_31231823": {
        "label": ("S", "Tacrolimus label states: Avoid grapefruit or grapefruit juice."),
        "micromedex": ("S", "Major / Good."),
        "lexicomp": ("S", "X (warning level; direction concordant)."),
        "author": ("S", "The only possible cause was grapefruit consumption."),
        "who_umc": ("S", "Controlled exposure change with no dose change and no alternative cause (probable)."),
        "severity_instrument": ("N", "Pharmacokinetic endpoint only (two-fold concentration change); no clinical event reported."),
        "clinician_panel": ("A", "C/C/C = LOW (separate comparator, not counted)."),
        "convergence": "convergent",
    },
    "extval_31281366": {
        "label": ("U", "Warfarin label does not mention ginger."),
        "micromedex": ("U", "Pair absent though both entities resolve."),
        "lexicomp": ("S", "D (warning level; direction concordant)."),
        "author": ("P", "Discusses the potential interaction; no case detail in abstract."),
        "who_umc": ("U", "No case detail; not assessable."),
        "severity_instrument": ("U", "No case detail."),
        "clinician_panel": ("A", "C/C/C = LOW (separate comparator, not counted)."),
        "convergence": "partially_convergent",
    },
    "extval_28104136": {
        "label": ("U", "Tacrolimus label does not mention turmeric or curcumin."),
        "micromedex": ("U", "Pair absent though both entities resolve."),
        "lexicomp": ("A", "No interaction of Risk Level A or greater."),
        "author": ("S", "First case of a probable food-drug interaction between turmeric and tacrolimus."),
        "who_umc": ("S", "Temporal relationship and dechallenge, no alternative cause (probable)."),
        "severity_instrument": ("S", "Acute calcineurin-inhibitor nephrotoxicity with creatinine 4.2 mg/dL and hospitalisation."),
        "clinician_panel": ("U", "Three-way split B/D/C (separate comparator, not counted)."),
        "convergence": "discordant",
    },
}

# Plausible grades for the illustrative uniform Monte Carlo.  Derived from the
# triangulation: convergent HIGH -> {high, medium}; partial/discordant HIGH ->
# {high, medium, low}; qualified MEDIUM -> {medium, low}.
PLAUSIBLE = {
    "inscope_27453705": ["medium", "low"],
    "inscope_10994537": ["high", "medium"],
    "inscope_30881279": ["high", "medium"],
    "inscope_18281140": ["high", "medium", "low"],
    "extval_31231823": ["high", "medium"],
    "extval_31281366": ["high", "medium", "low"],
    "extval_28104136": ["high", "medium", "low"],
}

ORDER = {"low": 1, "medium": 2, "high": 3}
GRADES = ["low", "medium", "high"]


def shift(g: str, delta: int) -> str:
    i = GRADES.index(g)
    return GRADES[max(0, min(len(GRADES) - 1, i + delta))]


def load_jsonl(p: Path):
    return [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]


def metrics(rows, ref, field):
    by = defaultdict(list)
    ok = n = under = over = 0
    for r in rows:
        cid = r["case_id"]
        p = r[field]
        g = ref[cid]
        n += 1
        ok += (p == g)
        if p != g:
            if ORDER[p] < ORDER[g]:
                under += 1
            elif ORDER[p] > ORDER[g]:
                over += 1
        by[cid].append(p)
    case_ok = sum(1 for cid, ps in by.items()
                  if Counter(ps).most_common(1)[0][0] == ref[cid])
    return {
        "record_correct": ok,
        "record_n": n,
        "record_accuracy": round(ok / n, 4) if n else None,
        "case_correct": case_ok,
        "case_n": len(by),
        "case_accuracy": round(case_ok / len(by), 4) if by else None,
        "under_warnings": under,
        "over_warnings": over,
    }


def scenario(rows, ref, field):
    return metrics(rows, ref, field)


def main() -> int:
    d = json.loads(DOSSIER.read_text(encoding="utf-8"))
    by_id = {it["case_id"]: it for it in d["items"]}
    assert set(by_id) == set(LIT7), sorted(by_id)

    # attach triangulation
    counts = Counter()
    for cid in LIT7:
        it = by_id[cid]
        tri = dict(TRIANGULATION[cid])
        streams = ["label", "micromedex", "lexicomp", "author", "who_umc", "severity_instrument"]
        vals = [tri[s][0] for s in streams]
        if tri["convergence"] == "qualified":
            conv = "qualified"
        elif "A" in vals:
            conv = "discordant"
        elif vals.count("S") >= 2:
            conv = "convergent"
        else:
            conv = "partially_convergent"
        tri["convergence"] = conv
        tri["streams"] = {s: {"code": tri[s][0], "note": tri[s][1]} for s in streams}
        tri["stream_codes"] = {s: tri[s][0] for s in streams}
        tri["counts"] = {k: vals.count(k) for k in ("S", "P", "A", "U", "N")}
        tri["rule_coding"] = {
            "outcome_domain": it.get("outcome_domain", ""),
            "attribution": it.get("attribution", ""),
            "note": "derivation, not counted in the convergence count",
        }
        tri["clinician_comparator"] = {
            "code": tri["clinician_panel"][0],
            "note": tri["clinician_panel"][1],
            "counted": False,
        }
        it["triangulation"] = tri
        counts[conv] += 1

    # bias analysis ---------------------------------------------------------
    rows = load_jsonl(PRED)
    orig = {r["case_id"]: r["gold_level"] for r in rows}
    assert set(LIT7).issubset(orig)

    refs = {}
    refs["original"] = dict(orig)
    refs["all_one_level_lower"] = {**orig, **{c: shift(orig[c], -1) for c in LIT7}}
    refs["all_one_level_higher"] = {**orig, **{c: shift(orig[c], +1) for c in LIT7}}

    # clinician plurality: 6 resolvable items; 28104136 three-way tie kept at provisional
    clinician = {
        "inscope_27453705": "medium",
        "inscope_10994537": "medium",
        "inscope_30881279": "medium",
        "inscope_18281140": "medium",
        "extval_31231823": "low",
        "extval_31281366": "low",
        "extval_28104136": orig["extval_28104136"],
    }
    refs["clinician_plurality"] = {**orig, **clinician}

    # lowest / highest plausible from triangulation sets
    refs["lowest_plausible"] = {**orig, **{c: min(PLAUSIBLE[c], key=lambda x: ORDER[x]) for c in LIT7}}
    refs["highest_plausible"] = {**orig, **{c: max(PLAUSIBLE[c], key=lambda x: ORDER[x]) for c in LIT7}}

    fields = {"full_system": "predicted_level", "rule_layer": "level_before_arbiter"}
    out = {"source": "derived from frozen external predictions and S11 triangulation, 2026-12-15",
           "scenarios": {}, "plausible_sets": PLAUSIBLE}
    for name, ref in refs.items():
        out["scenarios"][name] = {label: scenario(rows, ref, field)
                                  for label, field in fields.items()}

    # leave-one-case-out
    loo = {}
    for c in LIT7:
        rr = {k: v for k, v in orig.items() if k != c}
        sub = [r for r in rows if r["case_id"] != c]
        loo[c] = {label: metrics(sub, rr, field) for label, field in fields.items()}
    out["leave_one_case_out"] = loo
    out["leave_one_case_out_range"] = {
        label: {
            "record_accuracy": [min(v[label]["record_accuracy"] for v in loo.values()),
                                max(v[label]["record_accuracy"] for v in loo.values())],
            "case_accuracy": [min(v[label]["case_accuracy"] for v in loo.values()),
                              max(v[label]["case_accuracy"] for v in loo.values())],
        } for label in fields
    }

    # uniform Monte Carlo over the triangulation-defined plausible sets
    random.seed(20261215)
    N = 10000
    mc = {label: [] for label in fields}
    for _ in range(N):
        ref = {**orig, **{c: random.choice(PLAUSIBLE[c]) for c in LIT7}}
        for label, field in fields.items():
            mc[label].append(metrics(rows, ref, field))

    def pct(vals, p):
        vals = sorted(vals)
        return vals[int(p * (len(vals) - 1))]

    out["monte_carlo_uniform"] = {
        "draws": N,
        "seed": 20261215,
        "prior": "uniform over the triangulation-defined plausible set per case",
        "intervals": {
            label: {
                "record_accuracy_95": [pct([m["record_accuracy"] for m in v], 0.025),
                                       pct([m["record_accuracy"] for m in v], 0.975)],
                "case_accuracy_95": [pct([m["case_accuracy"] for m in v], 0.025),
                                     pct([m["case_accuracy"] for m in v], 0.975)],
                "under_warnings_95": [pct([m["under_warnings"] for m in v], 0.025),
                                      pct([m["under_warnings"] for m in v], 0.975)],
                "over_warnings_95": [pct([m["over_warnings"] for m in v], 0.025),
                                     pct([m["over_warnings"] for m in v], 0.975)],
            } for label, v in mc.items()
        },
    }

    rounded = set()
    for sc in out["scenarios"].values():
        for m in sc.values():
            if m["record_accuracy"] is not None:
                rounded.add(f"{m['record_accuracy']:.3f}")
            if m["case_accuracy"] is not None:
                rounded.add(f"{m['case_accuracy']:.3f}")
    for m in out["monte_carlo_uniform"]["intervals"].values():
        for key in ("record_accuracy_95", "case_accuracy_95"):
            for x in m[key]:
                rounded.add(f"{x:.3f}")
    out["reported_3dp"] = sorted(rounded)

    d["triangulation"] = {
        "source": "S11 §4.1; six streams independent of the rule output; clinician panel shown but not counted",
        "streams": ["label", "micromedex", "lexicomp", "author", "who_umc", "severity_instrument"],
        "convergence_rule": {
            "convergent": ">=2 S and no A",
            "partially_convergent": "no A and fewer than 2 S",
            "discordant": ">=1 A",
            "qualified": "O0 non-interaction item; excluded from convergence count",
        },
        "summary": {
            "convergent": counts["convergent"],
            "partially_convergent": counts["partially_convergent"],
            "discordant": counts["discordant"],
            "qualified": counts["qualified"],
            "n_interaction_grade": 6,
        },
        "label_evidence": LABEL_EVIDENCE,
    }
    d["bias_analysis"] = out

    DOSSIER.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[triangulation] {dict(counts)}")
    print("[triangulation] bias scenarios:")
    for name in ("original", "all_one_level_lower", "all_one_level_higher", "clinician_plurality"):
        print(" ", name, out["scenarios"][name]["full_system"])
    print("[triangulation] MC full record:", out["monte_carlo_uniform"]["intervals"]["full_system"]["record_accuracy_95"],
          "case:", out["monte_carlo_uniform"]["intervals"]["full_system"]["case_accuracy_95"])
    print(f"[triangulation] wrote {DOSSIER}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
