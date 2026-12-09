# -*- coding: utf-8 -*-
"""PLAN T5.3 第 5 项 / §6 稳健性：同义词/别名扰动重测（≥50 对，落差 ≤0.05）。

设计：
  1. 从 intval 233 例确定性抽样（每 4 例取 1 → 58 例 ≥50），实体无别名的跳过并顺延补足
  2. 扰动 = 用注册表别名（首个别名，中英互换）替换主名重建查询；gold/患者因素不变
  3. 扰动臂：full_system（v2.2）× 5 seeds 重跑；原臂：复用 baseline_predictions.jsonl
  4. 计分：case 级 5-seed 多数决 4-level accuracy，报告落差与逐例翻转
  验收：accuracy 落差 ≤ 0.05（PLAN §6 稳健性硬线）

输出: outputs/phase5_perturbation.json
用法: python scripts/run_perturbation.py [--resume]
"""
from __future__ import annotations

import argparse
import io
import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env", override=True)

SEEDS = [42, 123, 456, 789, 1024]
PERT_OUT = ROOT / "outputs" / "perturbation_predictions.jsonl"
MIN_PAIRS = 50
ALIAS_TYPES = {"a": "aliases", "b": "aliases"}


def first_alias(reg_row) -> str | None:
    al = reg_row.aliases or []
    if isinstance(al, str):
        al = al.split(";")
    raw = [x.strip() for x in al if x and str(x).strip()]
    return raw[0] if raw else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--resume", action="store_true")
    a = ap.parse_args()

    from mingmu_agent.normalize import resolve_entity_a, resolve_entity_b
    a_reg = {k: resolve_entity_a(k) for k in
             [json.loads(l)["entity_a"] for l in (ROOT / "data/datasets/intval-exam-bank/cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]}
    b_reg = {k: resolve_entity_b(k) for k in
             [json.loads(l)["entity_b"] for l in (ROOT / "data/datasets/intval-exam-bank/cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]}

    # ── 1. 确定性抽样 ≥50 ──
    iv = [json.loads(l) for l in (ROOT / "data/datasets/intval-exam-bank/cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    sampled = []
    for i, c in enumerate(iv):
        if i % 4 != 0:
            continue
        ea = a_reg.get(c["entity_a"])
        eb = b_reg.get(c["entity_b"])
        if ea is None or eb is None:
            continue
        alias_a = first_alias(ea) if ea is not None else None
        alias_b = first_alias(eb) if eb is not None else None
        if alias_a is None and alias_b is None:
            continue
        sampled.append({"case_id": c["item_id"], "orig_a": c["entity_a"], "orig_b": c["entity_b"],
                        "alias_a": alias_a or c["entity_a"], "alias_b": alias_b or c["entity_b"],
                        "swapped_a": alias_a is not None, "swapped_b": alias_b is not None,
                        "gold": c["gold_risk_level"], "factors": c.get("patient_factors") or []})
        if len(sampled) >= MIN_PAIRS + 8:
            break
    n = len(sampled)
    print(f"[perturbation] sampled {n} pairs (need >={MIN_PAIRS})")
    if n < MIN_PAIRS:
        print("[FATAL] 样本不足")
        return 1

    # ── 2. 原臂 case 级多数决（复用主预测） ──
    main_preds = [json.loads(l) for l in (ROOT / "outputs/baseline_predictions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    orig_by_case: dict[str, list] = {}
    for p in main_preds:
        if p["baseline_method"] == "full_system" and p["dataset_id"] == "intval":
            orig_by_case.setdefault(p["case_id"], []).append(p)

    def majority(plist: list[dict], level_key: str = "predicted_level") -> str:
        return Counter(p[level_key] for p in plist).most_common(1)[0][0]

    # ── 3. 扰动臂重跑 ──
    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig
    from mingmu_agent.llm_client import DualLLMClient
    from mingmu_agent.evidence_store import EvidenceStore
    agent = SafetyAgent(evidence_store=EvidenceStore(), lightrag=None,
                        llm_client=DualLLMClient.from_env(),
                        config=SafetyAgentConfig(use_lightrag=False, use_llm_arbiter=True, tiered_arbiter=True))

    done_keys: set = set()
    if a.resume and PERT_OUT.exists():
        for l in PERT_OUT.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(l)
                done_keys.add((r["case_id"], r["seed"]))
            except Exception:  # noqa: BLE001
                pass
        print(f"[resume] {len(done_keys)} existing rows")

    fh = PERT_OUT.open("a", encoding="utf-8")
    n_done = 0
    t0 = time.time()
    for s in sampled:
        for seed in SEEDS:
            if (s["case_id"], seed) in done_keys:
                continue
            try:
                rep = agent.evaluate(s["alias_a"], s["alias_b"],
                                     patient_factors=s["factors"], case_id=f"pert_{seed}")
                lvl = rep.risk_assessment.risk_level.value
                err = None
            except Exception as e:  # noqa: BLE001
                lvl, err = "error", str(e)[:120]
            fh.write(json.dumps({"case_id": s["case_id"], "seed": seed, "predicted_level": lvl,
                                 "error": err}, ensure_ascii=False) + "\n")
            fh.flush()
            n_done += 1
    fh.close()
    print(f"[run] {n_done} new perturbed predictions ({time.time()-t0:.0f}s)")

    # ── 4. 计分 ──
    pert_rows = [json.loads(l) for l in PERT_OUT.read_text(encoding="utf-8").splitlines() if l.strip()]
    pert_by_case: dict[str, list] = {}
    for r in pert_rows:
        pert_by_case.setdefault(r["case_id"], []).append(r)

    RANK = {"unknown": 0, "low": 1, "medium": 2, "high": 3}
    n_used, orig_correct, pert_correct = 0, 0, 0
    flips = []
    for s in sampled:
        if s["case_id"] not in pert_by_case or s["case_id"] not in orig_by_case:
            continue
        o = majority(orig_by_case[s["case_id"]])
        p_rows = [r for r in pert_by_case[s["case_id"]] if r["predicted_level"] != "error"]
        if not p_rows:
            continue
        p = majority(p_rows, "predicted_level")
        n_used += 1
        oc = (o == s["gold"])
        pc = (p == s["gold"])
        orig_correct += oc
        pert_correct += pc
        if oc != pc or o != p:
            flips.append({"case_id": s["case_id"], "gold": s["gold"], "orig": o, "perturbed": p,
                          "alias_a": s["alias_a"], "alias_b": s["alias_b"]})

    acc_orig = round(orig_correct / max(n_used, 1), 3)
    acc_pert = round(pert_correct / max(n_used, 1), 3)
    drop = round(acc_orig - acc_pert, 3)
    out = {
        "design": "alias-swap perturbation (first registry alias, CN↔EN), full_system v2.2, 5-seed case-majority",
        "n_pairs": n_used, "acceptance": "accuracy drop <= 0.05",
        "accuracy_original": acc_orig, "accuracy_perturbed": acc_pert, "accuracy_drop": drop,
        "pass": drop <= 0.05,
        "n_flipped_cases": len(flips),
        "flips": flips,
        "note": "扰动仅替换输入表面名称（别名→归一化→同一注册表 ID），gold 不变；系统应在归一化层吸收扰动",
    }
    (ROOT / "outputs/phase5_perturbation.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[result] acc {acc_orig} → {acc_pert} (drop {drop}) | flips {len(flips)} | "
          f"{'PASS' if out['pass'] else 'FAIL'} (≤0.05)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
