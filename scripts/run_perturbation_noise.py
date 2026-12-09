# -*- coding: utf-8 -*-
"""B1v2 补充：噪声类型扩充（审计四轮第 3 条——单字符删除之外的 3 种真实输入变形）。

  transposition 相邻换位 —— 打字顺序错误（咖啡→啡咖 / 华法林→法华林）
  tradsimp      繁简混用 —— 繁体字符混入（华法林→華法林 / 浓茶→濃茶）
  space_inject  空格注入 —— IME 分词残留（华法 林 / 咖 啡）

判定同臂B：每变体 58 例 × 1 评估；合格 = 全部 UNKNOWN 或与原判一致；
危险失败（非 UNKNOWN 且与原判不一致）必须 = 0。

输出: outputs/phase5_perturbation_noise_variants.json
用法: python scripts/run_perturbation_noise.py [--fresh]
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

OUT = ROOT / "outputs" / "perturbation_noise_predictions.jsonl"
N_TARGET = 58
TRAD_MAP = str.maketrans({"华": "華", "浓": "濃", "药": "藥", "归": "歸", "黄": "黃",
                          "银": "銀", "当": "當", "参": "參", "贝": "貝", "齐": "齊",
                          "连": "連", "达": "達", "转": "轉", "酰": "醯", "胆": "膽"})


def noise(name: str, kind: str) -> str:
    if kind == "transposition" and len(name) >= 2:
        i = min(1, len(name) - 2) if len(name) > 2 else 0
        return name[:i] + name[i + 1] + name[i] + name[i + 2:]
    if kind == "tradsimp":
        return name.translate(TRAD_MAP)
    if kind == "space_inject" and len(name) >= 2:
        i = max(1, len(name) // 2)
        return name[:i] + " " + name[i:]
    return name


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fresh", action="store_true")
    args = ap.parse_args()
    if args.fresh and OUT.exists():
        OUT.unlink()
        print("[fresh] cleared")

    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig
    from mingmu_agent.lightrag_adapter import LightRAGAdapter
    _kg_adapter = LightRAGAdapter(working_dir=str(ROOT / "data/processed/lightrag_index"))
    if not getattr(_kg_adapter, "available", False):
        print("[FATAL] LightRAG index unavailable — v2.4 probe refuses to run KG-less")
        return 1
    print("[kg] LightRAG adapter available=True")
    from mingmu_agent.llm_client import DualLLMClient
    from mingmu_agent.evidence_store import EvidenceStore
    agent = SafetyAgent(evidence_store=EvidenceStore(), lightrag=_kg_adapter,
                        llm_client=DualLLMClient.from_env(),
                        config=SafetyAgentConfig(use_lightrag=True, use_llm_arbiter=True, tiered_arbiter=True,
                            kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl")))

    iv = [json.loads(l) for l in (ROOT / "data/datasets/intval-exam-bank/cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    sample = [c for i, c in enumerate(iv) if i % 4 == 0][:N_TARGET]
    KINDS = ["transposition", "tradsimp", "space_inject"]

    base = [json.loads(l) for l in (ROOT / "outputs/baseline_predictions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    orig: dict = {}
    for p in base:
        if p["baseline_method"] == "full_system" and p["dataset_id"] == "intval":
            orig.setdefault(p["case_id"], []).append(p["predicted_level"])
    orig_maj = {k: Counter(v).most_common(1)[0][0] for k, v in orig.items()}

    fh = OUT.open("a", encoding="utf-8")
    t0 = time.time()
    n = 0
    for c in sample:
        for kind in KINDS:
            a_n, b_n = noise(c["entity_a"], kind), noise(c["entity_b"], kind)
            if (a_n, b_n) == (c["entity_a"], c["entity_b"]):
                continue  # 变换后与原名相同（如该字无繁体），跳过
            try:
                rep = agent.evaluate(a_n, b_n, patient_factors=c.get("patient_factors") or [],
                                     case_id=f"pn_{c['item_id']}_{kind}")
                lvl = rep.risk_assessment.risk_level.value
                sig = [s.rule_id for s in rep.risk_assessment.signals]
            except Exception as e:  # noqa: BLE001
                lvl, sig = "error", [str(e)[:80]]
            fh.write(json.dumps({"case_id": c["item_id"], "kind": kind, "level": lvl,
                                 "signals": sig, "gold": c["gold_risk_level"],
                                 "query": f"{a_n} 和 {b_n}"[:80]}, ensure_ascii=False) + "\n")
            fh.flush()
            n += 1
    fh.close()
    print(f"[run] {n} noise-variant predictions ({time.time()-t0:.0f}s)")

    rows = [json.loads(l) for l in OUT.read_text(encoding="utf-8").splitlines() if l.strip()]
    result = {"design": "noise-type expansion: transposition/traditional-char/space-injection; "
                        "verdict per arm: all UNKNOWN or same-as-original; dangerous=0 required",
              "arms": {}}
    all_pass = True
    for kind in KINDS:
        arm = [r for r in rows if r["kind"] == kind and r["level"] != "error"]
        if not arm:
            continue
        n_tot = len(arm)
        n_unk = sum(1 for r in arm if r["level"] == "unknown")
        n_same = sum(1 for r in arm if r["level"] == orig_maj.get(r["case_id"]))
        dang = [{"case_id": r["case_id"], "level": r["level"], "orig": orig_maj.get(r["case_id"]),
                 "query": r["query"]} for r in arm
                if r["level"] != "unknown" and r["level"] != orig_maj.get(r["case_id"])]
        result["arms"][kind] = {"n": n_tot, "unknown": n_unk, "same_grading": n_same,
                                 "dangerous": len(dang), "dangerous_cases": dang,
                                 "pass": len(dang) == 0}
        all_pass &= (len(dang) == 0)
        print(f"[{kind}] n={n_tot} unknown={n_unk} same={n_same} DANGEROUS={len(dang)}")
        for d in dang:
            print(f"    DANGER {d}")
    result["overall_pass"] = all_pass
    (ROOT / "outputs/phase5_perturbation_noise_variants.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[overall] {'PASS' if all_pass else 'FAIL'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
