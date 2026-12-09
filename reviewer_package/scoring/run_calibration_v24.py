# -*- coding: utf-8 -*-
"""v2.4 六特征交叉验证 logistic 校准（重实现；原 1cff8eb 只入了产物没入脚本）。

设计（与论文 §2.6/§3.7 表述一致）:
  1. dev（321 例 guideline gold，与规则引擎最独立）v2.4 full_system × seed 42
     → (confidence, correct, 6 特征)
  2. dev 上 5 折交叉验证 logistic（特征连续——绕开 4 档离散置信阶梯的
     常数预测器退化，即被撤回的 isotonic 的根因）
  3. 全 dev 拟合 → 应用到 intval（conf/correct 取自主评估 5 seeds 池化，
     特征由确定性管线提取——证据/规则/因素均与仲裁无关）
  4. raw ECE 与 calibrated ECE 均如实报告；模型存档并标注临床禁用

特征（连续）: n_evidence, evidence_quality, n_sources, n_rules, sev_max, pf_count
输出: outputs/phase5_calibration_v24.json
      outputs/writer/dev_calibration_features_v24.json
      outputs/writer/calibration_model_v24.pkl
用法: python scripts/run_calibration_v24.py [--workers 6] [--skip-dev-run]
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import pickle
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env", override=True)

DEV_OUT = ROOT / "outputs" / "dev_calibration_predictions_v24.jsonl"
FEAT_OUT = ROOT / "outputs" / "writer" / "dev_calibration_features_v24.json"
OUT_JSON = ROOT / "outputs" / "phase5_calibration_v24.json"
SEED = 42

GRADE_W = {"A": 1.0, "B": 0.8, "C": 0.6, "D": 0.4, "E": 0.2}
SEV_W = {"high": 1.0, "medium": 0.6, "low": 0.3}


def ece(pairs: list[tuple[float, int]], n_bins: int = 10) -> float:
    bins = defaultdict(list)
    for conf, correct in pairs:
        b = min(int(conf * n_bins), n_bins - 1)
        bins[b].append(correct)
    total = sum(len(v) for v in bins.values())
    return sum(abs(sum(v) / len(v) - (b + 0.5) / n_bins) * len(v)
               for b, v in bins.items()) / max(total, 1)


def extract_features(report) -> dict:
    """六特征：全部来自证据/规则/患者因素，与仲裁输出无关（确定性可重放）。"""
    ev = report.evidence or []
    sigs = report.risk_assessment.signals or []
    grades = [GRADE_W.get((e.evidence_level or "E").upper(), 0.2) for e in ev]
    return {
        "n_evidence": len(ev),
        "evidence_quality": round(sum(grades) / len(grades), 3) if grades else 0.0,
        "n_sources": len({e.source for e in ev}),
        "n_rules": len(sigs),
        "sev_max": max((SEV_W.get(s.risk_level.value, 0.3) for s in sigs), default=0.0),
        "pf_count": len(report.patient_factors or []),
    }


def _read(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def build_shared(workers_note: str = ""):
    from mingmu_agent.evidence_store import EvidenceStore
    from mingmu_agent.lightrag_adapter import LightRAGAdapter
    from mingmu_agent.llm_client import DualLLMClient
    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig
    adapter = LightRAGAdapter(working_dir=str(ROOT / "data/processed/lightrag_index"))
    if not getattr(adapter, "available", False):
        print("[FATAL] LightRAG index unavailable — v2.4 calibration refuses to run KG-less")
        sys.exit(1)
    print(f"[kg] LightRAG adapter available=True {workers_note}")
    agent = SafetyAgent(
        evidence_store=EvidenceStore(), lightrag=adapter,
        llm_client=DualLLMClient.from_env(),
        config=SafetyAgentConfig(use_lightrag=True, use_llm_arbiter=True, tiered_arbiter=True,
                                 kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl")))
    return agent


def run_dev(agent, workers: int) -> None:
    from mingmu_agent.llm_client import DualLLMClient  # noqa: F401 (agent 已带 llm)
    dev = _read(ROOT / "data/datasets/dev-guideline-label/cases.jsonl")
    done = {r["case_id"] for r in _read(DEV_OUT)} if DEV_OUT.exists() else set()
    todo = [c for c in dev if c.get("case_id") not in done]
    print(f"[dev] {len(dev)} cases, todo={len(todo)}")
    fh = DEV_OUT.open("a", encoding="utf-8")
    lock = __import__("threading").Lock()
    n_done = 0
    t0 = time.time()

    def one(c: dict) -> dict:
        rep = agent.evaluate(c.get("entity_a") or "", c.get("entity_b") or "",
                             patient_factors=c.get("patient_factors") or [],
                             case_id=f"calib_{c.get('case_id')}")
        feats = extract_features(rep)
        return {"case_id": c.get("case_id"),
                "level": rep.risk_assessment.risk_level.value,
                "conf": rep.risk_assessment.confidence_score,
                "gold": c.get("gold_risk_level"),
                "correct": int(rep.risk_assessment.risk_level.value == c.get("gold_risk_level")),
                **feats, "error": None}

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(one, c): c for c in todo}
        for f in as_completed(futs):
            try:
                rec = f.result()
            except Exception as e:  # noqa: BLE001
                rec = {"case_id": futs[f].get("case_id"), "level": "error", "conf": None,
                       "gold": futs[f].get("gold_risk_level"), "correct": None,
                       "error": str(e)[:120]}
            with lock:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fh.flush()
                n_done += 1
                if n_done % 50 == 0:
                    print(f"  [dev] {n_done}/{len(todo)} ({time.time()-t0:.0f}s)")
    fh.close()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-dev-run", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()

    agent = build_shared()
    if not a.skip_dev_run or not DEV_OUT.exists():
        run_dev(agent, a.workers)

    # ── dev 特征表 ──
    dev_rows = [r for r in _read(DEV_OUT) if r.get("conf") is not None and r.get("level") != "error"]
    FEAT_OUT.write_text(json.dumps(dev_rows, ensure_ascii=False, indent=1), encoding="utf-8")
    dev_pairs = [(r["conf"], int(r["correct"])) for r in dev_rows]
    print(f"[dev] n={len(dev_pairs)} raw ECE={ece(dev_pairs):.3f}")

    # ── 交叉验证 logistic ──
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold
    from sklearn.metrics import log_loss, roc_auc_score

    FEATS = ["n_evidence", "evidence_quality", "n_sources", "n_rules", "sev_max", "pf_count"]
    X = np.array([[r[f] for f in FEATS] for r in dev_rows], dtype=float)
    y = np.array([int(r["correct"]) for r in dev_rows], dtype=int)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof = np.zeros(len(y))
    for tr, te in cv.split(X, y):
        m = LogisticRegression(max_iter=1000).fit(X[tr], y[tr])
        oof[te] = m.predict_proba(X[te])[:, 1]
    cv_logloss = log_loss(y, oof)
    try:
        cv_auc = roc_auc_score(y, oof)
    except ValueError:
        cv_auc = None
    print(f"[dev] 5-fold CV logloss={cv_logloss:.3f} auc={cv_auc if cv_auc is None else round(cv_auc, 3)}")

    model = LogisticRegression(max_iter=1000).fit(X, y)
    (ROOT / "outputs/writer").mkdir(exist_ok=True)
    with (ROOT / "outputs/writer/calibration_model_v24.pkl").open("wb") as fh:
        pickle.dump({"model": model, "features": FEATS, "version": "v2.4-kg-integrated",
                     "clinical_use": "PROHIBITED — reporting/archive only"}, fh)

    # ── 应用到 intval：特征（确定性提取）× 主评估 5 seeds 池化 ──
    from mingmu_agent.evidence_store import EvidenceStore
    from mingmu_agent.lightrag_adapter import LightRAGAdapter
    from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig
    det_agent = SafetyAgent(
        evidence_store=EvidenceStore(), lightrag=agent.lightrag, llm_client=None,
        config=SafetyAgentConfig(use_lightrag=True, use_llm_arbiter=False, tiered_arbiter=True,
                                 kg_cache_path=str(ROOT / "data/processed/kg_query_cache.jsonl")))
    iv_cases = _read(ROOT / "data/datasets/intval-exam-bank/cases.jsonl")
    feat_by_case = {}
    for c in iv_cases:
        cid = c.get("case_id") or c.get("item_id")
        rep = det_agent.evaluate(c.get("entity_a") or "", c.get("entity_b") or "",
                                 patient_factors=c.get("patient_factors") or [],
                                 case_id=f"feat_{cid}")
        feat_by_case[cid] = extract_features(rep)
    print(f"[intval] features extracted for {len(feat_by_case)} cases")

    preds = _read(ROOT / "outputs/baseline_predictions.jsonl")
    iv_pairs = []
    for p in preds:
        if p.get("baseline_method") != "full_system" or p.get("dataset_id") != "intval":
            continue
        if p.get("predicted_confidence") is None or p.get("predicted_level") == "error":
            continue
        ft = feat_by_case.get(p.get("case_id"))
        if ft is None:
            continue
        iv_pairs.append((p["predicted_confidence"],
                         int(p["predicted_level"] == p["gold_level"]),
                         [ft[f] for f in FEATS]))
    ece_raw = ece([(c, k) for c, k, _ in iv_pairs])
    cal = model.predict_proba(np.array([f for _, _, f in iv_pairs], dtype=float))[:, 1]
    ece_cal = ece([(float(p), k) for p, (_, k, _) in zip(cal, iv_pairs)])
    print(f"[intval] n={len(iv_pairs)} ECE raw={ece_raw:.3f} -> LR calibrated={ece_cal:.3f}")

    out = {
        "design": "v2.4 six-feature cross-validated logistic calibration (dev 321 fitted, intval applied, no leakage)",
        "system_version": "mingmu-screening v2.4 (KG-integrated retrieval + arbiter escalation floor)",
        "dev_n": len(dev_pairs), "dev_ece_raw": round(ece(dev_pairs), 3),
        "cv": {"folds": 5, "logloss": round(float(cv_logloss), 4),
               "auc": None if cv_auc is None else round(float(cv_auc), 4)},
        "intval_n": len(iv_pairs), "intval_ece_raw": round(ece_raw, 3),
        "intval_ece_calibrated": round(ece_cal, 3),
        "target": "<= 0.15", "pass": bool(ece_cal <= 0.15),
        "note": "isotonic 前作已撤回（常数预测器伪影）；logistic 特征为连续证据/规则量，绕开 4 档离散阶梯。"
                "模型仅存档报告用，临床禁用。",
    }
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[write] {OUT_JSON.name} | pass={out['pass']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
