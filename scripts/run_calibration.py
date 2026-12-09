# -*- coding: utf-8 -*-
"""B2 校准修正：dev 集拟合 isotonic/temperature → intval 应用 → 校准后 ECE。

设计：
  1. dev（321 例，guideline gold——与规则引擎最独立的数据集）跑 full_system × 1 seed
     → (confidence, correct) 对
  2. dev 上拟合 isotonic regression（sklearn）与 temperature scaling（可选，取优）
  3. intval 预测已有（v2.2 冻结 confidence）→ 应用校准器 → 重算 ECE
  验收：校准后 ECE 显著下降；dev in-sample ECE 一并报告

输出: outputs/phase5_calibration.json
用法: python scripts/run_calibration.py [--skip-dev-run]（dev 预测已存在时）
"""
from __future__ import annotations

import argparse
import io
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env", override=True)

DEV_OUT = ROOT / "outputs" / "dev_calibration_predictions.jsonl"
SEED = 42


def ece(pairs: list[tuple[float, int]], n_bins: int = 10) -> float:
    bins = defaultdict(list)
    for conf, correct in pairs:
        bins[min(int(conf * n_bins), n_bins - 1)].append(correct)
    total = sum(len(v) for v in bins.values())
    return sum(abs(sum(v) / len(v) - (b + 0.5) / n_bins) * len(v)
               for b, v in bins.items()) / max(total, 1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-dev-run", action="store_true")
    a = ap.parse_args()

    # ── 1. dev full_system 预测 ──
    if not a.skip_dev_run or not DEV_OUT.exists():
        from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig
        from mingmu_agent.llm_client import DualLLMClient
        from mingmu_agent.evidence_store import EvidenceStore
        from mingmu_agent.lightrag_adapter import LightRAGAdapter
        # v2.4：dev 校准预测与被报告系统一致——KG 接入（此前 use_lightrag=False）
        adapter = LightRAGAdapter(working_dir=str(ROOT / "data/processed/lightrag_index"))
        if not getattr(adapter, "available", False):
            print("[FATAL] LightRAG index unavailable — v2.4 calibration refuses to run KG-less")
            return 1
        print("[kg] LightRAG adapter available=True")
        agent = SafetyAgent(evidence_store=EvidenceStore(), lightrag=adapter,
                            llm_client=DualLLMClient.from_env(),
                            config=SafetyAgentConfig(use_lightrag=True, use_llm_arbiter=True, tiered_arbiter=True, kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl")))
        dev = [json.loads(l) for l in (ROOT / "data/datasets/dev-guideline-label/cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        done = set()
        if DEV_OUT.exists():
            done = {json.loads(l)["case_id"] for l in DEV_OUT.read_text(encoding="utf-8").splitlines() if l.strip()}
        fh = DEV_OUT.open("a", encoding="utf-8")
        t0 = time.time()
        for i, c in enumerate(dev):
            if c.get("case_id") in done:
                continue
            try:
                rep = agent.evaluate(c.get("entity_a") or "", c.get("entity_b") or "",
                                     patient_factors=c.get("patient_factors") or [],
                                     case_id=f"calib_{i}")
                rec = {"case_id": c.get("case_id"), "level": rep.risk_assessment.risk_level.value,
                       "conf": rep.risk_assessment.confidence_score,
                       "gold": c.get("gold_risk_level"), "error": None}
            except Exception as e:  # noqa: BLE001
                rec = {"case_id": c.get("case_id"), "level": "error", "conf": None,
                       "gold": c.get("gold_risk_level"), "error": str(e)[:100]}
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            if (i + 1) % 50 == 0:
                print(f"  [dev] {i+1}/{len(dev)} ({time.time()-t0:.0f}s)")
        fh.close()

    dev_rows = [json.loads(l) for l in DEV_OUT.read_text(encoding="utf-8").splitlines() if l.strip()]
    dev_pairs = [(r["conf"], int(r["level"] == r["gold"])) for r in dev_rows
                 if r["conf"] is not None and r["level"] != "error"]
    print(f"[dev] n_conf={len(dev_pairs)} raw ECE={ece(dev_pairs):.3f}")

    # ── 2. dev 拟合 isotonic ──
    try:
        from sklearn.isotonic import IsotonicRegression
        import numpy as np
        X = np.array([p[0] for p in dev_pairs])
        y = np.array([p[1] for p in dev_pairs])
        iso = IsotonicRegression(out_of_bounds="clip")
        iso.fit(X, y)
        calib_fn = ("isotonic", iso)
        has_sklearn = True
    except ImportError:
        has_sklearn = False
        # 温度缩放（logit 域 T）：置信度是 [0,1] 复合分，近似用幂温度
        best_t, best_e = 1.0, ece(dev_pairs)
        for t in [0.5, 0.7, 0.8, 0.9, 1.1, 1.2, 1.5, 2.0]:
            e = ece([(min(max(p[0] ** t, 0.0), 1.0), p[1]) for p in dev_pairs])
            if e < best_e:
                best_t, best_e = t, e
        calib_fn = ("power", best_t)
        print("[warn] sklearn 缺失，退化为幂温度缩放")

    dev_pairs_cal = ([(float(calib_fn[1].predict([p[0]])[0]), p[1]) for p in dev_pairs]
                     if has_sklearn else
                     [(min(max(p[0] ** calib_fn[1], 0.0), 1.0), p[1]) for p in dev_pairs])
    print(f"[dev] calibrated ECE={ece(dev_pairs_cal):.3f} (method={calib_fn[0]})")

    # ── 3. intval 应用 ──
    preds = [json.loads(l) for l in (ROOT / "outputs/baseline_predictions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    iv = [(p["predicted_confidence"], int(p["predicted_level"] == p["gold_level"]))
          for p in preds if p["baseline_method"] == "full_system" and p["dataset_id"] == "intval"
          and p.get("predicted_confidence") is not None]
    ece_raw = ece(iv)
    iv_cal = ([(float(calib_fn[1].predict([p[0]])[0]), p[1]) for p in iv]
              if has_sklearn else
              [(min(max(p[0] ** calib_fn[1], 0.0), 1.0), p[1]) for p in iv])
    ece_cal = ece(iv_cal)
    print(f"[intval] ECE raw={ece_raw:.3f} → calibrated={ece_cal:.3f}")

    out = {"design": "isotonic fit on dev (guideline gold, most rule-independent set) → applied to intval confidences",
           "dev_n_conf": len(dev_pairs), "dev_ece_raw": round(ece(dev_pairs), 3),
           "dev_ece_calibrated": round(ece(dev_pairs_cal), 3),
           "calibration_method": calib_fn[0],
           "intval_ece_raw": round(ece_raw, 3), "intval_ece_calibrated": round(ece_cal, 3),
           "target": "<= 0.15", "pass": ece_cal <= 0.15,
           "note": "post-hoc calibration disclosed per D4; calibrated confidences for reporting, ranking unchanged"}
    (ROOT / "outputs/phase5_calibration.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[write] outputs/phase5_calibration.json | pass={out['pass']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
