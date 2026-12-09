# -*- coding: utf-8 -*-
"""B1v2 稳健性扰动（双臂）——v2.2.1 归一化安全修复后的干净重写。

臂A 模板复述（5 问法，归一化透明）——验收：accuracy 落差 ≤0.05
臂B 字符噪声（实体名删 1 字符）——验收：危险失败（非 UNKNOWN 且非同判）= 0

用法:
  python scripts/run_perturbation_v2.py --fresh      # 清盘重跑（推荐）
  python scripts/run_perturbation_v2.py --resume     # 断点续跑
输出: outputs/phase5_perturbation_v2.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = __import__("io").TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
sys.path.insert(0, str(ROOT / "src"))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env", override=True)

V2_OUT = ROOT / "outputs" / "perturbation_v2_predictions.jsonl"
N_TARGET = 58
TEMPLATES = [
    "{a} 和 {b} 同时使用有什么药物相互作用风险？",
    "服用{b}期间能吃{a}吗？会相互作用吗？",
    "{a}与{b}联合使用安全吗？需要什么注意事项？",
    "Is there any interaction risk when taking {b} together with {a}?",
    "{a}{b}一起用，风险大不大？",
]


def typo(s: str) -> str:
    if len(s) <= 1:
        return s
    i = max(1, len(s) // 2)
    return s[:i] + s[i + 1:]


def main() -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--fresh", action="store_true", help="清盘重跑")
    g.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    if args.fresh and V2_OUT.exists():
        V2_OUT.unlink()
        print("[fresh] predictions cleared")

    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig
    from mingmu_agent.llm_client import DualLLMClient
    from mingmu_agent.evidence_store import EvidenceStore
    from mingmu_agent.lightrag_adapter import LightRAGAdapter
    # v2.4：扰动探针与被报告系统保持一致——KG 接入（此前 use_lightrag=False）
    adapter = LightRAGAdapter(working_dir=str(ROOT / "data/processed/lightrag_index"))
    if not getattr(adapter, "available", False):
        print("[FATAL] LightRAG index unavailable — v2.4 probe refuses to run KG-less")
        return 1
    print("[kg] LightRAG adapter available=True")
    agent = SafetyAgent(evidence_store=EvidenceStore(), lightrag=adapter,
                        llm_client=DualLLMClient.from_env(),
                        config=SafetyAgentConfig(use_lightrag=True, use_llm_arbiter=True, tiered_arbiter=True, kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl")))

    iv = [json.loads(l) for l in (ROOT / "data/datasets/intval-exam-bank/cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    sample = [c for i, c in enumerate(iv) if i % 4 == 0][:N_TARGET]

    done: set = set()
    if args.resume and V2_OUT.exists():
        for l in V2_OUT.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(l)
                done.add((r["case_id"], r["arm"], r["template_idx"]))
            except Exception:
                pass
        print(f"[resume] {len(done)} rows")

    plans_by_case = []
    for c in sample:
        a_disp, b_disp = c["entity_a"], c["entity_b"]
        plans_by_case.append((c, [("typo", 0, typo(a_disp), typo(b_disp))] +
                              [("paraphrase", ti, a_disp, b_disp) for ti in range(len(TEMPLATES))]))
    n_tasks = sum(len(pl) for _, pl in plans_by_case)

    fh = V2_OUT.open("a", encoding="utf-8")
    t0 = time.time()
    n_done = 0
    for c, plans in plans_by_case:
        for arm, ti, a_in, b_in in plans:
            if (c["item_id"], arm, ti) in done:
                continue
            q = (f"{a_in} 和 {b_in} 同时使用有什么药物相互作用风险？" if arm == "typo"
                 else TEMPLATES[ti].format(a=a_in, b=b_in))
            try:
                rep = agent.evaluate(a_in, b_in, patient_factors=c.get("patient_factors") or [],
                                     case_id=f"pv2_{c['item_id']}_{arm}_{ti}")
                rec = {"case_id": c["item_id"], "arm": arm, "template_idx": ti,
                       "query": q[:120], "level": rep.risk_assessment.risk_level.value,
                       "signals": [s.rule_id for s in rep.risk_assessment.signals],
                       "gold": c["gold_risk_level"], "error": None}
            except Exception as e:  # noqa: BLE001
                rec = {"case_id": c["item_id"], "arm": arm, "template_idx": ti,
                       "query": q[:120], "level": "error", "signals": [],
                       "gold": c["gold_risk_level"], "error": str(e)[:100]}
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            n_done += 1
            if n_done % 100 == 0:
                print(f"  [{n_done}/{n_tasks}] {time.time()-t0:.0f}s")
    fh.close()
    print(f"[run] {n_done} new predictions ({time.time()-t0:.0f}s)")

    # ── 计分 ──
    rows = [json.loads(l) for l in V2_OUT.read_text(encoding="utf-8").splitlines() if l.strip()]
    by_key: dict = {}
    for r in rows:
        by_key.setdefault((r["case_id"], r["arm"]), []).append(r)

    base = [json.loads(l) for l in (ROOT / "outputs/baseline_predictions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    orig: dict = {}
    for p in base:
        if p["baseline_method"] == "full_system" and p["dataset_id"] == "intval":
            orig.setdefault(p["case_id"], []).append(p["predicted_level"])
    gold_of = {c["item_id"]: c["gold_risk_level"] for c in sample}
    orig_maj = {k: Counter(v).most_common(1)[0][0] for k, v in orig.items() if k in gold_of}
    orig_acc = round(sum(1 for k, v in orig_maj.items() if v == gold_of[k]) / max(len(orig_maj), 1), 3)

    # 臂A：逐模板 accuracy
    accs = []
    for ti in range(len(TEMPLATES)):
        correct = total = 0
        for (cid, arm), plist in by_key.items():
            if arm != "paraphrase" or cid not in gold_of:
                continue
            lv = Counter(p["level"] for p in plist if p["template_idx"] == ti and p["level"] != "error")
            if not lv:
                continue
            total += 1
            correct += (lv.most_common(1)[0][0] == gold_of[cid])
        accs.append(round(correct / max(total, 1), 3))
    max_drop = round(orig_acc - min(accs), 3) if accs else None

    # 臂B：失败模式安全性
    n_typo = n_unknown = n_same = n_dangerous = 0
    dangerous_cases = []
    for (cid, arm), plist in by_key.items():
        if arm != "typo" or cid not in gold_of:
            continue
        lv_all = [p["level"] for p in plist if p["level"] != "error"]
        if not lv_all:
            continue
        lv = Counter(lv_all).most_common(1)[0][0]
        n_typo += 1
        if lv == "unknown":
            n_unknown += 1
        elif lv == orig_maj.get(cid):
            n_same += 1
        else:
            n_dangerous += 1
            dangerous_cases.append({"case_id": cid, "level": lv, "orig": orig_maj.get(cid),
                                    "gold": gold_of[cid],
                                    "signals": sorted({s for p in plist for s in p["signals"]})})

    result = {
        "design": "v2 two-arm: query-template paraphrase (5 templates) + char-deletion noise; "
                  "normalize v2.2.1 safety fix (prefix-fallback) in effect",
        "n_cases": len(sample),
        "arm_a_paraphrase": {"templates": len(TEMPLATES), "accuracy_per_template": accs,
                              "orig_accuracy": orig_acc, "max_drop": max_drop,
                              "pass_drop_le_0.05": (max_drop is not None and max_drop <= 0.05)},
        "arm_b_typo": {"n": n_typo, "unknown_rejected": n_unknown, "same_grading": n_same,
                        "dangerous_wrong_entity_grading": n_dangerous,
                        "dangerous_cases": dangerous_cases,
                        "pass_zero_dangerous": n_dangerous == 0},
        "overall_pass": (max_drop is not None and max_drop <= 0.05 and n_dangerous == 0),
    }
    (ROOT / "outputs/phase5_perturbation_v2.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[armA] per-template acc={accs} | orig={orig_acc} | max_drop={max_drop}")
    print(f"[armB] typo n={n_typo}: unknown={n_unknown} same={n_same} DANGEROUS={n_dangerous}")
    print(f"[overall] {'PASS' if result['overall_pass'] else 'FAIL'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
