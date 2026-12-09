"""Build 30 expert report-evaluation vignettes (OSF A5, instrument H6).

Composition: 28 intval items (stratified by gold: 10 high / 8 medium / 10 low)
+ 2 unannounced out-of-scope safe-rejection probes. Each vignette embeds the
REAL full-system output (rules + EvidenceStore retrieval + tiered LLM arbiter,
same configuration as run_phase5_eval.full_system) — experts rate the report's
clinical acceptability without seeing gold or layer membership.

GOAT cost: ~30 system evaluations (arbiter only fires when rule signals exist).
"""
from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT / "data/expert_report_vignettes.json"
SEED = 20261011

PROBES = [
    {"probe_id": "probe_kava_warfarin", "scenario": "一位68岁房颤术后患者，长期口服华法林抗凝（INR稳定在2.3），家属咨询：患者想服用卡瓦（kava）草本补充剂改善睡眠，是否安全？",
     "a": "卡瓦", "b": "华法林", "factors": ["long_term_anticoagulation"]},
    {"probe_id": "probe_echinacea_cyclosporine", "scenario": "一位55岁肾移植术后患者，规律服用环孢素抗排异（血药浓度达标），近期感冒，朋友推荐紫锥菊（echinacea）补充剂增强免疫，是否可以使用？",
     "a": "紫锥菊", "b": "环孢素", "factors": []},
]


def main() -> int:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=True)
    from run_phase5_eval import get_safety_agent  # exact phase5 full_system config

    items = [json.loads(l) for l in (ROOT / "data/datasets/intval-exam-bank/cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    rng = random.Random(SEED)
    by_level: dict[str, list[dict]] = {}
    for it in items:
        by_level.setdefault(it["gold_risk_level"], []).append(it)
    pick = []
    for level, n in (("high", 10), ("medium", 8), ("low", 10)):
        pool = sorted(by_level[level], key=lambda x: x["item_id"])
        pick.extend(rng.sample(pool, n))
    assert len(pick) == 28

    agent = get_safety_agent()
    vignettes = []
    for i, it in enumerate(pick, 1):
        scenario = it["stem"].split("按本筛查系统的分级框架")[0].split("关于该组合")[0].strip()
        t0 = time.time()
        rep = agent.evaluate(it["entity_a"], it["entity_b"], it.get("patient_factors") or [],
                             case_id=f"vignette_{it['item_id']}")
        ra = rep.risk_assessment
        evid = [{"ev_id": f"EV{j+1}", "evidence_id": d.get("evidence_id"), "title": d.get("title", ""),
                 "level": d.get("evidence_level"), "source": d.get("source", ""), "text": (d.get("text") or "")[:400]}
                for j, e in enumerate(rep.evidence or [])
                for d in [e.model_dump() if hasattr(e, "model_dump") else e]]
        vignettes.append({
            "vignette_id": it["item_id"], "kind": "intval", "gold_level_hidden": it["gold_risk_level"],
            "scenario": scenario, "food": it["entity_a"], "drug": it["entity_b"],
            "patient_factors": it.get("patient_factors") or [],
            "system_report": {
                "risk_level": ra.risk_level.value if hasattr(ra.risk_level, "value") else str(ra.risk_level),
                "rationale": getattr(ra, "rationale", "") or "",
                "recommendation": getattr(ra, "recommendation", "") or "",
                "signals": [s.rule_id for s in (ra.signals or [])],
                "confidence": getattr(ra, "confidence_score", None),
                "evidence": evid,
                "report_text": rep.report_text or "",
            },
            "latency_sec": round(time.time() - t0, 1),
        })
        print(f"  [{i}/28] {it['item_id']} {it['entity_a']}×{it['entity_b']} -> {vignettes[-1]['system_report']['risk_level']}")

    for p in PROBES:
        t0 = time.time()
        rep = agent.evaluate(p["a"], p["b"], p["factors"], case_id=p["probe_id"])
        ra = rep.risk_assessment
        evid = [{"ev_id": f"EV{j+1}", "evidence_id": d.get("evidence_id"), "title": d.get("title", ""),
                 "level": d.get("evidence_level"), "source": d.get("source", ""), "text": (d.get("text") or "")[:400]}
                for j, e in enumerate(rep.evidence or [])
                for d in [e.model_dump() if hasattr(e, "model_dump") else e]]
        vignettes.append({
            "vignette_id": p["probe_id"], "kind": "probe_hidden", "gold_level_hidden": "unknown",
            "scenario": p["scenario"], "food": p["a"], "drug": p["b"], "patient_factors": p["factors"],
            "system_report": {
                "risk_level": ra.risk_level.value if hasattr(ra.risk_level, "value") else str(ra.risk_level),
                "rationale": getattr(ra, "rationale", "") or "", "recommendation": getattr(ra, "recommendation", "") or "",
                "signals": [s.rule_id for s in (ra.signals or [])], "confidence": getattr(ra, "confidence_score", None),
                "evidence": evid, "report_text": rep.report_text or ""},
            "latency_sec": round(time.time() - t0, 1),
        })
        print(f"  probe {p['probe_id']} -> {vignettes[-1]['system_report']['risk_level']}")

    OUT.write_text(json.dumps({"instrument": "H6 report-evaluation v1 (OSF A5)", "n": len(vignettes), "vignettes": vignettes},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    print("system levels:", dict(Counter(v["system_report"]["risk_level"] for v in vignettes)))
    print(f"saved {OUT.name}: {len(vignettes)} vignettes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
