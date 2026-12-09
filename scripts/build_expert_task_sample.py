"""Build the stratified expert annotation sample (309 -> 95) with bilingual fields.

Design (documented in OSF_PREREG_DRAFT.md amendment A1, before signature):
  - layer3: all 5 cases (gold verification, most critical)
  - layer1: 118 -> 30, stratified by source_pool (proportional)
  - negval: 186 -> 60, stratified by negative_design (40 no-flag + 20 flagged-no-hit)
  - English abstracts (layer1/layer3) get machine-translated Chinese summaries
    via the project GOAT channel; negval pairs get English gloss from registry aliases.
  - Full sets remain machine-verified; expert QC is the sampled subset.

Usage:
  python scripts/build_expert_task_sample.py            # sample + gloss (no LLM)
  python scripts/build_expert_task_sample.py --translate # + LLM translation (GOAT)
  python scripts/build_expert_task_sample.py --build-app # rebuild the HTML app
"""
from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261008
SEED_TRIM = 20261009
N_LAYER1, N_NEGVAL = 30, 60
TRIM_L1_QUOTA = {"food_diet_drug": 3, "herb_drug": 4, "supplement_anticoag": 6, "supplement_immunosuppressant": 2}
TRIM_NV_QUOTA = {"plain": 20, "flagged-no-hit": 10}
MIN_L1_QUOTA = {"food_diet_drug": 2, "herb_drug": 3, "supplement_anticoag": 3, "supplement_immunosuppressant": 2}
MIN_NV_QUOTA = {"plain": 10, "flagged-no-hit": 10}  # informative stratum kept COMPLETE
SEED_FINAL = 20261010
TASKS_PATH = ROOT / "data/expert_annotation_tasks.json"
OUT_PATH = ROOT / "data/expert_annotation_tasks_sample.json"
TEMPLATE_V3 = ROOT / "docs/expert_review/template_v3.html"
APP = ROOT / "docs/expert_review/expert_annotation_app.html"
VIGNETTES = ROOT / "data/expert_report_vignettes.json"


def load_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def stratified_sample(items: list[dict], strata_key, quota: dict[str, int]) -> list[dict]:
    rng = random.Random(SEED)
    out: list[dict] = []
    pools: dict[str, list[dict]] = {}
    for it in sorted(items, key=lambda x: x["case_id"]):
        pools.setdefault(strata_key(it), []).append(it)
    for stratum, n in quota.items():
        pool = pools.get(stratum, [])
        if len(pool) < n:
            raise SystemExit(f"stratum {stratum}: need {n}, have {len(pool)}")
        out.extend(rng.sample(pool, n))
    return out


def build_sample() -> dict:
    tasks = load_json(TASKS_PATH)
    cases = {c["case_id"]: c for c in (
        json.loads(l) for l in (ROOT / "data/datasets/extval-literature-cases/cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
    negval = {c["case_id"]: c for c in (
        json.loads(l) for l in (ROOT / "data/datasets/extval-literature-cases/negval.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
    reg_a = {r["primary_name"]: r for r in __import__("csv").DictReader(
        (ROOT / "data/seed/entities_a.csv").read_text(encoding="utf-8").splitlines())}
    reg_b = {r["generic_name"]: r for r in __import__("csv").DictReader(
        (ROOT / "data/seed/entities_b.csv").read_text(encoding="utf-8").splitlines())}

    # layer1: 30 stratified by source_pool (proportional 28:30:48:12 -> 7:8:12:3)
    l1_quota = {"food_diet_drug": 7, "herb_drug": 8, "supplement_anticoag": 12, "supplement_immunosuppressant": 3}
    l1 = stratified_sample(tasks["layer1_sample"], lambda t: cases[t["case_id"]].get("source_pool", "?"), l1_quota)
    for t in l1:
        t["source_pool"] = cases[t["case_id"]].get("source_pool", "?")
        t["task_kind"] = "extraction_qc"

    # negval: 60 stratified by negative_design (40 plain + 20 flagged-no-hit)
    nv_quota = {"plain": 40, "flagged-no-hit": 20}
    nv = stratified_sample(tasks["negval_sample"], lambda t: negval[t["case_id"]].get("negative_design", "plain"), nv_quota)
    for t in nv:
        src = negval[t["case_id"]]
        t["negative_design"] = src.get("negative_design", "?")
        t["task_kind"] = "tn_confirmation"
        # English gloss from registry aliases (deterministic, no LLM)
        ra, rb = reg_a.get(t["food"], {}), reg_b.get(t["drug"], {})
        t["food_en"] = (ra.get("aliases") or "").split(";")[0].strip() or t["food"]
        t["drug_en"] = (rb.get("aliases") or "").split(";")[0].strip() or t["drug"]

    out = {
        "expert_info": {},
        "sampling": {
            "seed": SEED,
            "design": "layer3 all 5; layer1 30/118 stratified by source_pool (7/8/12/3); negval 60/186 stratified by negative_design (40/20)",
            "note": "full sets machine-verified; expert QC on stratified samples (OSF amendment A1, pre-signature)",
        },
        "layer3": tasks["layer3"],
        "layer1_sample": l1,
        "negval_sample": nv,
    }
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"sample written: layer3={len(out['layer3'])} layer1={len(l1)} negval={len(nv)} total={5+len(l1)+len(nv)}")
    return out


def translate(data: dict) -> None:
    """GOAT-channel Chinese summaries for English abstracts (layer1+layer3)."""
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=True)
    from mingmu_agent.llm_client import from_env_dual
    llm = from_env_dual()
    todo = [t for t in data["layer1_sample"] + data["layer3"] if not t.get("abstract_zh")]
    print(f"translating {len(todo)} abstracts (GOAT channel)...")
    for i, t in enumerate(todo, 1):
        for attempt in range(3):
            try:
                resp = llm.complete(
                    prompt=t["abstract"][:4000],
                    system="你是药学文献翻译。将英文病例摘要/文本翻译为简体中文，保留剂量、数值、专业术语准确；输出仅译文，不加评论。")
                t["abstract_zh"] = resp.text.strip()
                t["translation_note"] = "机翻仅供辅助，以英文原文为准"
                break
            except Exception as exc:  # noqa: BLE001
                if attempt == 2:
                    print(f"  FAIL {t['case_id']}: {exc}")
                time.sleep(2 ** attempt)
        if i % 10 == 0:
            print(f"  {i}/{len(todo)}")
            OUT_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    OUT_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    done = sum(1 for t in data["layer1_sample"] + data["layer3"] if t.get("abstract_zh"))
    print(f"translation done: {done}/{len(data['layer1_sample']) + len(data['layer3'])}")


def trim_to_50(data: dict) -> dict:
    """Nested subsample of the 95 -> 50 (layer3 all 5 + layer1 15 + negval 30).

    Keeps translations automatically (subsample of the translated pool).
    Design: layer1 3/4/6/2 (proportional with min-2 floor), negval 20/10 (2:1).
    """
    l1 = stratified_sample(data["layer1_sample"], lambda t: t["source_pool"], TRIM_L1_QUOTA)
    nv = stratified_sample(data["negval_sample"], lambda t: t["negative_design"], TRIM_NV_QUOTA)
    data["layer1_sample"] = l1
    data["negval_sample"] = nv
    data["sampling"] = {
        "seed_chain": f"full 309 -> 95 (seed {SEED}) -> 50 (seed {SEED_TRIM}, nested)",
        "design": "layer3 all 5; layer1 15/118 stratified by source_pool (3/4/6/2); negval 30/186 stratified by negative_design (20/10)",
        "note": "expert QC = gold-quality gate on stratified sample; full sets machine-verified (OSF amendments A1/A2)",
    }
    OUT_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"trimmed: layer3={len(data['layer3'])} layer1={len(l1)} negval={len(nv)} total={5 + len(l1) + len(nv)}")
    return data


def trim_to_min(data: dict) -> dict:
    """Nested subsample of the 50 -> 35 (information-minimal design).

    layer3 all 5; layer1 10 spot-check (pools 2/3/3/2); negval 20 with the
    INFORMATIVE stratum (flagged-no-hit) kept complete at 10 + 10 plain spot.
    Rationale: expert labor concentrates where machine judgment is fallible;
    H1/H2 metrics score on full machine gold and are unaffected (OSF A3).
    """
    l1 = stratified_sample(data["layer1_sample"], lambda t: t["source_pool"], MIN_L1_QUOTA)
    nv = stratified_sample(data["negval_sample"], lambda t: t["negative_design"], MIN_NV_QUOTA)
    data["layer1_sample"] = l1
    data["negval_sample"] = nv
    data["sampling"] = {
        "seed_chain": f"full 309 -> 95 ({SEED}) -> 50 ({SEED_TRIM}) -> 35 ({SEED}, nested)",
        "design": "layer3 all 5; layer1 10 spot-check (2/3/3/2); negval 20 = informative stratum complete (flagged-no-hit 10) + plain spot 10",
        "note": "information-minimal: expert labor on disagreement-prone cases; H1/H2 score on full machine gold (OSF A3)",
    }
    OUT_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"min-sample: layer3={len(data['layer3'])} layer1={len(l1)} negval={len(nv)} total={5 + len(l1) + len(nv)}")
    return data


def cap_negval_one_per_drug(data: dict) -> None:
    """Coverage cap: at most 1 case per drug in the negval sample (re-draw duplicates)."""
    rng = random.Random(SEED_FINAL)
    task_pool = {t["case_id"]: t for t in load_json(TASKS_PATH)["negval_sample"]}
    negval = {c["case_id"]: c for c in (
        json.loads(l) for l in (ROOT / "data/datasets/extval-literature-cases/negval.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
    group = data["negval_sample"]
    seen: dict[str, int] = {}
    for t in group:
        seen[t["drug"]] = seen.get(t["drug"], 0) + 1
    used = set(seen)
    for i, t in enumerate(group):
        if t["drug"] in seen and seen[t["drug"]] > 1:
            stratum = t["negative_design"]
            cand = [task_pool[cid] for cid in sorted(task_pool)
                    if task_pool[cid]["drug"] not in used
                    and negval[cid].get("negative_design") == stratum]
            rng.shuffle(cand)
            repl = cand[0]
            group[i] = {"case_id": repl["case_id"], "food": repl["food"], "drug": repl["drug"],
                        "negative_design": stratum, "task_kind": "tn_confirmation",
                        "food_en": t.get("food_en", ""), "drug_en": t.get("drug_en", "")}
            seen[t["drug"]] -= 1
            seen[repl["drug"]] = seen.get(repl["drug"], 0) + 1
            used.add(repl["drug"])


def finalize(data: dict, prev_translations: dict[str, str]) -> dict:
    """Final v2.0: restore A2's 50, drug-coverage cap, salvage translations, blind shuffle."""
    trim_to_50(data)
    cap_negval_one_per_drug(data)
    # salvage translations from the previous (35/95) file
    for t in data["layer1_sample"] + data["layer3"]:
        if t["case_id"] in prev_translations:
            t["abstract_zh"] = prev_translations[t["case_id"]]
            t["translation_note"] = "机翻仅供辅助，以英文原文为准"
    translate(data)
    # blind presentation: single shuffled list, layer kept in metadata only
    cases = data["layer3"] + data["layer1_sample"] + data["negval_sample"]
    random.Random(SEED_FINAL).shuffle(cases)
    data["cases_blinded"] = cases
    data["sampling"] = {
        "seed_chain": f"full 309 -> 95 ({SEED}) -> 50 ({SEED_TRIM}) -> final ({SEED_FINAL})",
        "design": "layer3 all 5; layer1 15/118 stratified (3/4/6/2); negval 30/186 stratified (20/10) with 1-case-per-drug coverage cap",
        "presentation": "blinded: layer labels & expected behavior hidden from expert UI; randomized order; layer preserved in export for layer-wise analysis",
        "note": "H1/H2 metrics score on full machine gold; expert set = gold-quality gate (OSF A4)",
    }
    OUT_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"final: layer3={len(data['layer3'])} layer1={len(data['layer1_sample'])} negval={len(data['negval_sample'])} total={len(cases)}")
    return data


def build_app_v3(pairs: dict) -> None:
    """v3.0 two-section app: 30 report reviews (A) + 20 open-book pair judgments (B).

    Section B excludes negval TN-confirmations (cancelled per OSF A5 —
    absence-of-interaction is not answerable by clinical judgment).
    """
    vign = load_json(VIGNETTES)["vignettes"]
    pair_list = [c for c in pairs.get("cases_blinded", []) if c.get("task_kind") != "tn_confirmation"]
    payload = json.dumps({"vignettes": vign, "pairs": pair_list}, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE_V3.read_text(encoding="utf-8").replace("__DATA__", payload)
    APP.write_text(html, encoding="utf-8")
    print(f"app v3.0 rebuilt: {APP.name} ({APP.stat().st_size // 1024} KB) — A={len(vign)} reports + B={len(pair_list)} pairs")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "--sample"
    if mode == "--sample":
        build_sample()
    elif mode == "--translate":
        translate(load_json(OUT_PATH))
    elif mode == "--trim":
        trim_to_50(load_json(OUT_PATH))
    elif mode == "--min":
        trim_to_min(load_json(OUT_PATH))
    elif mode == "--final":
        prev = {}
        if OUT_PATH.exists():
            old = load_json(OUT_PATH)
            prev = {t["case_id"]: t["abstract_zh"] for t in old.get("layer1_sample", []) + old.get("layer3", []) if t.get("abstract_zh")}
        finalize(build_sample(), prev)
    elif mode == "--build-app":
        build_app_v3(load_json(OUT_PATH))
    elif mode == "--build-app-v3":
        build_app_v3(load_json(OUT_PATH))
    elif mode == "--all":
        d = build_sample()
        translate(d)
        trim_to_50(d)
        build_app_v3(d)
    else:
        raise SystemExit(__doc__)
