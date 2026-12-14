# -*- coding: utf-8 -*-
"""Derive the supplementary analyses added on 2026-12-14 from frozen artefacts.

Everything is computed from frozen outputs; no LLM calls and no network.

Analyses:
  1. Development-set overlap with the evaluation sets (pair-level), and the
     calibration ECE split by overlap (archived logistic model, six features
     extracted by the deterministic rule-only pipeline).
  2. Upgrade-only counterfactual: block every arbiter downgrade (keep upgrades)
     on the external series and the internal consistency test.
  3. Route-mismatch sensitivity: internal items driven by the two non-route-gated
     CAI rules on topical CAI drugs; external items firing only a food-disease rule.
  4. Rule coverage of the external series, and patient-factor coverage of every
     evaluation layer.
  5. Reference-reset sensitivity on the internal consistency test (17 items whose
     reference departs from the rule output on the supplied inputs).
  6. Clinician panel: HIGH-reference items only.
  7. Annotator agreement on the seven items the annotator actually graded.

Writes outputs/extension_analyses.json.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import pickle
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(".").resolve()
OUT = ROOT / "outputs"
DEST = OUT / "extension_analyses.json"
sys.path.insert(0, str(ROOT / "src"))

ORDER = {"unknown": 0, "low": 1, "medium": 2, "high": 3}


def jl(p: Path):
    return [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]


def maj(levels):
    return Counter(levels).most_common(1)[0][0]


def ece_midpoint(pairs, n_bins: int = 10) -> float:
    b = defaultdict(list)
    for c, y in pairs:
        b[min(int(c * n_bins), n_bins - 1)].append(y)
    total = len(pairs)
    return sum(abs(sum(v) / len(v) - (k + 0.5) / n_bins) * len(v) for k, v in b.items()) / total


def canonical_maps():
    foods = list(csv.DictReader((ROOT / "data/seed/entities_a.csv").open(encoding="utf-8-sig")))
    drugs = list(csv.DictReader((ROOT / "data/seed/entities_b.csv").open(encoding="utf-8-sig")))
    aa, ba = {}, {}
    for f in foods:
        aa[f["food_id"]] = f["food_id"]
        aa[f["primary_name"]] = f["food_id"]
        for a in (f.get("aliases") or "").replace(";", ",").split(","):
            if a.strip():
                aa[a.strip()] = f["food_id"]
    for d in drugs:
        ba[d["entity_b_id"]] = d["entity_b_id"]
        ba[d["generic_name"]] = d["entity_b_id"]
        for a in (d.get("aliases") or "").replace(";", ",").split(","):
            if a.strip():
                ba[a.strip()] = d["entity_b_id"]
    return foods, drugs, aa, ba


def main() -> int:
    full = jl(OUT / "inscope31_full_multirun.jsonl")
    preds = jl(OUT / "baseline_predictions.jsonl")
    split = json.loads((OUT / "inscope_split_metrics.json").read_text(encoding="utf-8"))
    lit7 = set(split["literature_case_ids"])
    strict4 = lit7 - {"extval_28104136", "inscope_27453705", "inscope_10994537"}
    int_full = [r for r in preds if r["dataset_id"] == "intval" and r["baseline_method"] == "full_system"]
    dev = jl(ROOT / "data/datasets/dev-guideline-label/cases.jsonl")
    intv = jl(ROOT / "data/datasets/intval-exam-bank/cases.jsonl")
    inc = jl(ROOT / "data/datasets/extval-literature-cases/cases_inscope.jsonl")
    rej = jl(ROOT / "data/datasets/extval-literature-cases/cases.jsonl")
    neg = jl(ROOT / "data/datasets/extval-literature-cases/negval.jsonl")
    foods, drugs, aa, ba = canonical_maps()
    devpairs = {(aa.get(c["entity_a"]), ba.get(c["entity_b"])) for c in dev} - {(None, None)}
    intvpairs = {(aa.get(c["entity_a"]), ba.get(c["entity_b"])) for c in intv} - {(None, None)}
    incpair = {c["case_id"]: (c.get("entity_a_id"), c.get("entity_b_id")) for c in inc}

    facts: dict = {"source": "frozen artefacts, derived 2026-12-14"}

    # ---- 1. dev overlap ---------------------------------------------------
    intv_overlap_cases = {c["item_id"] for c in intv
                          if (aa.get(c["entity_a"]), ba.get(c["entity_b"])) in devpairs}
    ext_overlap_cases = {cid for cid, p in incpair.items() if p in devpairs}
    facts["dev_overlap"] = {
        "dev_n": len(dev),
        "dev_unique_pairs": len(devpairs),
        "intval_cases": len(intv),
        "intval_overlap_pairs": len(devpairs & intvpairs),
        "intval_overlap_cases": len(intv_overlap_cases),
        "intval_nonoverlap_cases": len(intv) - len(intv_overlap_cases),
        "intval_overlap_predictions": sum(1 for r in int_full if r["case_id"] in intv_overlap_cases),
        "intval_nonoverlap_predictions": sum(1 for r in int_full if r["case_id"] not in intv_overlap_cases),
        "external_overlap_cases": len(ext_overlap_cases),
        "external_overlap_literature": len(ext_overlap_cases & lit7),
        "external_overlap_registry": len(ext_overlap_cases - lit7),
        "external_nonoverlap_cases": len(incpair) - len(ext_overlap_cases),
    }

    # calibration overlap split: use archived model + deterministic features
    spec = importlib.util.spec_from_file_location(
        "calmod", str(ROOT / "scripts/run_calibration_v24.py"))
    calmod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(calmod)
    from mingmu_agent.evidence_store import EvidenceStore
    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig
    agent = SafetyAgent(
        evidence_store=EvidenceStore(), lightrag=None, llm_client=None,
        config=SafetyAgentConfig(use_lightrag=False, use_llm_arbiter=False, tiered_arbiter=True),
    )
    feat_by_case = {}
    for c in intv:
        cid = c.get("case_id") or c.get("item_id")
        rep = agent.evaluate(c.get("entity_a") or "", c.get("entity_b") or "",
                             c.get("patient_factors") or [], case_id=f"feat_{cid}")
        feat_by_case[cid] = calmod.extract_features(rep)
    obj = pickle.load((OUT / "writer/calibration_model_v24.pkl").open("rb"))
    model, FEATS = obj["model"], list(obj["features"])
    import numpy as np
    rows = []
    for r in int_full:
        f = feat_by_case[r["case_id"]]
        pcal = float(model.predict_proba(np.array([[f[k] for k in FEATS]], dtype=float))[0, 1])
        y = 1 if r["predicted_level"] == r["gold_level"] else 0
        rows.append((r["predicted_confidence"], y, pcal, r["case_id"] in intv_overlap_cases))
    ov = [(r[0], r[1], r[2]) for r in rows if r[3]]
    non = [(r[0], r[1], r[2]) for r in rows if not r[3]]
    facts["calibration_overlap"] = {
        "all_n": len(rows),
        "all_raw_ece": round(ece_midpoint([(r[0], r[1]) for r in rows]), 4),
        "all_calibrated_ece": round(ece_midpoint([(r[2], r[1]) for r in rows]), 4),
        "overlap_n": len(ov),
        "overlap_raw_ece": round(ece_midpoint([(r[0], r[1]) for r in ov]), 4),
        "overlap_calibrated_ece": round(ece_midpoint([(r[2], r[1]) for r in ov]), 4),
        "nonoverlap_n": len(non),
        "nonoverlap_raw_ece": round(ece_midpoint([(r[0], r[1]) for r in non]), 4),
        "nonoverlap_calibrated_ece": round(ece_midpoint([(r[2], r[1]) for r in non]), 4),
    }

    # external overlap split: full-system metrics
    def subset_metrics(rows):
        by = defaultdict(list)
        gold = {}
        for r in rows:
            by[r["case_id"]].append(r["predicted_level"])
            gold[r["case_id"]] = r["gold_level"]
        rec = sum(1 for r in rows if r["predicted_level"] == r["gold_level"])
        cm = sum(1 for c, v in by.items() if maj(v) == gold[c])
        return {
            "n_predictions": len(rows),
            "n_cases": len(by),
            "correct": rec,
            "accuracy": round(rec / len(rows), 4),
            "case_majority_correct": cm,
            "case_majority_accuracy": round(cm / len(by), 4),
        }
    facts["external_overlap_split"] = {
        "overlap": subset_metrics([r for r in full if r["case_id"] in ext_overlap_cases]),
        "nonoverlap": subset_metrics([r for r in full if r["case_id"] not in ext_overlap_cases]),
    }

    # ---- 2. upgrade-only counterfactual -----------------------------------
    def upgrade_only(rows, dataset_key="dataset_id"):
        out = []
        for r in rows:
            r = dict(r)
            b, p = r.get("level_before_arbiter"), r["predicted_level"]
            if b is not None and ORDER[p] < ORDER[b]:
                r["predicted_level"] = b
            out.append(r)
        return out

    def perf(rows):
        by = defaultdict(list)
        gold = {}
        for r in rows:
            by[r["case_id"]].append(r["predicted_level"])
            gold[r["case_id"]] = r["gold_level"]
        rec = sum(1 for r in rows if r["predicted_level"] == r["gold_level"])
        cm = sum(1 for c, v in by.items() if maj(v) == gold[c])
        hi = [r for r in rows if r["gold_level"] == "high"]
        sens = sum(1 for r in hi if r["predicted_level"] == "high") / len(hi) if hi else None
        under = sum(1 for r in rows if ORDER[r["predicted_level"]] < ORDER[r["gold_level"]])
        return {
            "n_predictions": len(rows), "n_cases": len(by),
            "record_correct": rec, "record_accuracy": round(rec / len(rows), 4),
            "case_majority_correct": cm, "case_majority_accuracy": round(cm / len(by), 4),
            "high_sensitivity": round(sens, 4) if sens is not None else None,
            "under_warning": under, "under_warning_rate": round(under / len(rows), 4),
        }

    up_int = upgrade_only(int_full)
    up_ext = upgrade_only(full)
    for name, base_rows, up_rows in (("internal", int_full, up_int), ("external", full, up_ext)):
        d = {
            "full": perf(base_rows),
            "rule_only": perf([dict(r, predicted_level=r["level_before_arbiter"]) for r in base_rows]),
            "upgrade_only": perf(up_rows),
        }
        facts.setdefault("upgrade_only_policy", {})[name] = d
    # direction counts
    def dir_counts(rows):
        ch = [r for r in rows if r["level_before_arbiter"] != r["predicted_level"]]
        down = [r for r in ch if ORDER[r["predicted_level"]] < ORDER[r["level_before_arbiter"]]]
        up = [r for r in ch if ORDER[r["predicted_level"]] > ORDER[r["level_before_arbiter"]]]
        return {
            "changes": len(ch), "downgrades": len(down), "upgrades": len(up),
            "downgrades_help": sum(1 for r in down if r["predicted_level"] == r["gold_level"]),
            "upgrades_help": sum(1 for r in up if r["predicted_level"] == r["gold_level"]),
        }
    facts["arbiter_direction"] = {
        "internal": dir_counts(int_full), "external": dir_counts(full),
        "strict4": subset_metrics([r for r in up_ext if r["case_id"] in strict4]),
    }
    facts["upgrade_only_policy"]["external_subsets"] = {
        "literature7": perf([r for r in up_ext if r["case_id"] in lit7]),
        "strict4": perf([r for r in up_ext if r["case_id"] in strict4]),
        "registry24": perf([r for r in up_ext if r["case_id"] not in lit7]),
    }

    # ---- 3. route mismatch -----------------------------------------------
    top_cai = {d["entity_b_id"] for d in drugs
               if "局部" in (d.get("drug_class") or "")
               and "carbonic_anhydrase_inhibitor" in (d.get("flags") or "")}
    cai_rule = {"glycyrrhizin_hypokalemia_cai", "oxalate_stone_risk_cai"}
    intval_cai = set()
    cai_rules_used = Counter()
    for c in intv:
        rid = (c.get("knowledge_point") or {}).get("rule_id")
        eb = ba.get(c.get("entity_b"))
        if eb in top_cai and rid in cai_rule:
            intval_cai.add(c["item_id"])
            cai_rules_used[rid] += 1
    keep_int = [r for r in int_full if r["case_id"] not in intval_cai]
    fd_rules = {"caffeine_iop_monitoring", "alcohol_iop_fluctuation", "water_loading_iop_transient"}
    by_case_rules = defaultdict(set)
    for r in full:
        by_case_rules[r["case_id"]].update(r.get("signals_fired") or [])
    fd_cases = {c for c, s in by_case_rules.items() if s and s <= fd_rules}
    facts["route_mismatch"] = {
        "topical_cai_drugs": sorted(top_cai),
        "internal_cai_route_cases": len(intval_cai),
        "internal_cai_rules_used": dict(cai_rules_used),
        "internal_overall": perf(int_full),
        "internal_excluding_cai_route": perf(keep_int),
        "external_food_disease_only_cases": len(fd_cases),
        "external_non_food_disease": perf([r for r in full if r["case_id"] not in fd_cases]),
    }

    # ---- 4. rule coverage + patient factors ------------------------------
    import yaml
    rules = [x["id"] for x in yaml.safe_load((ROOT / "configs/rules.yaml").open(encoding="utf-8"))["rules"]]
    ext_rules = sorted(set().union(*[set(r.get("signals_fired") or []) for r in full]))
    int_rules = Counter((c.get("knowledge_point") or {}).get("rule_id")
                        for c in intv if (c.get("knowledge_point") or {}).get("rule_id"))
    s4_rules = sorted(set().union(*[set(r.get("signals_fired") or [])
                                   for r in full if r["case_id"] in strict4]))
    facts["coverage"] = {
        "n_rules": len(rules),
        "external_rules_fired": ext_rules,
        "external_n_rules": len(ext_rules),
        "external_rules_never_fired": [r for r in rules if r not in ext_rules],
        "strict4_rules_fired": s4_rules,
        "internal_rules_fired": sorted(int_rules),
        "internal_n_rules": len(int_rules),
        "internal_rules_never_fired": [r for r in rules if r not in int_rules],
        "patient_factors": {
            "intval": dict(Counter(f for c in intv for f in (c.get("patient_factors") or []))),
            "external31": dict(Counter(f for c in inc for f in (c.get("patient_factors") or []))),
            "rejection115": dict(Counter(f for c in rej for f in (c.get("patient_factors") or []))),
            "negative186": dict(Counter(f for c in neg for f in (c.get("patient_factors") or []))),
            "dev": dict(Counter(f for c in dev for f in (c.get("patient_factors") or []))),
        },
    }

    # ---- 5. reference-reset sensitivity ----------------------------------
    byb = defaultdict(list)
    for r in int_full:
        byb[r["case_id"]].append(r["level_before_arbiter"])
    corrected = {c: maj(v) for c, v in byb.items()}
    orig = {r["case_id"]: r["gold_level"] for r in int_full}
    changed = [c for c in corrected if corrected[c] != orig[c]]
    def vs(rows, ref):
        by = defaultdict(list)
        for r in rows:
            by[r["case_id"]].append(r["predicted_level"])
        cm = sum(1 for c, v in by.items() if maj(v) == ref[c])
        return {
            "record_correct": sum(1 for r in rows if r["predicted_level"] == ref[r["case_id"]]),
            "record_accuracy": round(sum(1 for r in rows if r["predicted_level"] == ref[r["case_id"]]) / len(rows), 4),
            "case_majority_correct": cm,
            "case_majority_accuracy": round(cm / len(by), 4),
            "n_cases": len(by),
        }
    facts["reference_reset"] = {
        "n_cases_reference_departs_from_rule": len(changed),
        "full_vs_original": vs(int_full, orig),
        "full_vs_reset": vs(int_full, corrected),
    }

    # ---- 6. clinician HIGH-reference items -------------------------------
    q = list(csv.DictReader((ROOT / "docs/manuscript_supplementary/questionnaire_items_responses.csv").open(encoding="utf-8-sig")))
    p2 = [r for r in q if r["part"] == "P2_case_grading"]
    lit_items = [r for r in p2 if r["group_or_scenario"].startswith("A_literature")]
    GRADE = {"A": "high", "B": "medium", "C": "low", "D": "unknown"}
    high_items = [r for r in lit_items if r["reference_level"] == "high"]
    below_high = exact_high = unk_high = 0
    high_detail = []
    for r in high_items:
        gs = [GRADE[r[k]] for k in ("clinician_A", "clinician_B", "clinician_C")]
        pl, _ = (None, None)
        c = Counter(gs)
        top = c.most_common()
        pl = None if len(top) > 1 and top[0][1] == top[1][1] else top[0][0]
        high_detail.append({"case_id": r["item_id"], "grades": gs, "plurality": pl})
        below_high += sum(1 for g in gs if g != "unknown" and ORDER[g] < ORDER["high"])
        exact_high += sum(1 for g in gs if g == "high")
        unk_high += sum(1 for g in gs if g == "unknown")
    facts["clinician_high_items"] = {
        "n_high_items": len(high_items),
        "judgements": 3 * len(high_items),
        "below_high": below_high,
        "exact_high": exact_high,
        "insufficient": unk_high,
        "detail": high_detail,
    }

    # ---- 7. annotator agreement on the seven graded items ----------------
    ann = json.loads((OUT / "writer/llm_annotator_agreement.json").read_text(encoding="utf-8"))
    per = ann["arms"]["inscope_dual_extraction"]["per_item"]
    graded = [p for p in per if p["annotator"] != "unknown"]
    labels = ["high", "medium", "low", "unknown"]
    n = len(graded)
    po = sum(1 for p in graded if p["lit"] == p["annotator"]) / n
    pe = sum((sum(1 for p in graded if p["lit"] == l) / n) *
             (sum(1 for p in graded if p["annotator"] == l) / n) for l in labels)
    facts["annotator_graded7"] = {
        "n": n,
        "exact": sum(1 for p in graded if p["lit"] == p["annotator"]),
        "po": round(po, 3), "pe": round(pe, 3),
        "kappa": round((po - pe) / (1 - pe), 3) if pe < 1 else None,
        "all31_kappa": ann["arms"]["inscope_dual_extraction"]["kappa"],
    }

    DEST.write_text(json.dumps(facts, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[extension] wrote {DEST}")
    print("[extension] cal overlap:",
          facts["calibration_overlap"]["overlap_calibrated_ece"],
          facts["calibration_overlap"]["nonoverlap_calibrated_ece"])
    print("[extension] upgrade-only external:",
          facts["upgrade_only_policy"]["external"]["upgrade_only"]["record_accuracy"])
    print("[extension] upgrade-only internal:",
          facts["upgrade_only_policy"]["internal"]["upgrade_only"]["case_majority_accuracy"])
    print("[extension] route mismatch:",
          facts["route_mismatch"]["internal_excluding_cai_route"]["case_majority_accuracy"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
