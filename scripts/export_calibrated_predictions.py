# -*- coding: utf-8 -*-
"""新9: 校准接进预测导出 —— 从 dev 预测确定性重拟合 isotonic，导出带
calibrated_confidence 字段的完整预测副本（不触碰冻结的 baseline_predictions.jsonl）。

用法: python scripts/export_calibrated_predictions.py
输出: outputs/baseline_predictions_calibrated.jsonl（10,840 行，full_system 多一列）
"""
from __future__ import annotations

import json
import sys
import io
from pathlib import Path

import numpy as np
from sklearn.isotonic import IsotonicRegression

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def main() -> int:
    dev = [json.loads(l) for l in (ROOT / "outputs/dev_calibration_predictions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    X = np.array([r["conf"] for r in dev if r["conf"] is not None and r["level"] != "error"])
    y = np.array([int(r["level"] == r["gold"]) for r in dev if r["conf"] is not None and r["level"] != "error"])
    iso = IsotonicRegression(out_of_bounds="clip")
    iso.fit(X, y)
    n_breaks = len(iso.X_thresholds_)
    print(f"[fit] isotonic on dev n={len(X)} (breakpoints={n_breaks})")

    src = ROOT / "outputs/baseline_predictions.jsonl"
    dst = ROOT / "outputs/baseline_predictions_calibrated.jsonl"
    n_out = n_cal = 0
    with src.open(encoding="utf-8") as fh, dst.open("w", encoding="utf-8") as out:
        for line in fh:
            if not line.strip():
                continue
            p = json.loads(line)
            conf = p.get("predicted_confidence")
            if p["baseline_method"] == "full_system" and conf is not None:
                p["calibrated_confidence"] = round(float(iso.predict([conf])[0]), 4)
                n_cal += 1
            else:
                p["calibrated_confidence"] = None
            out.write(json.dumps(p, ensure_ascii=False) + "\n")
            n_out += 1
    print(f"[write] {dst.name}: {n_out} rows ({n_cal} calibrated)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
