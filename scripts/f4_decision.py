# -*- coding: utf-8 -*-
"""F4 专家盲评叙事分支的正式触发判定 —— outputs/phase5_f4_decision.json。

判定规则（确定性，可复核）:
  Branch A（专家收敛叙事）需同时满足:
    R1 EXPERT_PANEL.md 人选锁定（2 标注者 + 1 裁决者，无 [待填] 残留）
    R2 outputs/expert_review/ 收到 >=2 份标注结果 JSON（命名 expert_A_result*.json / expert_B_result*.json）
    R3 结果文件含 kappa 字段且 >= 0.7（分歧已送裁决者 C 处理或有裁决记录）
  否则 Branch B（病例系列叙事）:
    inscope/layer1 数字以"文献衍生标签、待专家确认"呈现；
    论文 limitation 增补：专家面板未完成，系统分级未经验证者校准。

Writer 消费方式：读 decision 字段——
  A → Results 报告 κ 与专家一致率，inscope gold 可称"专家确认"
  B → Results 措辞 "literature-derived labels (pending expert confirmation)"，
      Discussion limitation 引用本 JSON 的 checked_at 快照

用法: python scripts/f4_decision.py
"""
from __future__ import annotations

import io
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
PANEL = ROOT / "docs/expert_review/EXPERT_PANEL.md"
RESULTS_DIR = ROOT / "outputs/expert_review"
OUT = ROOT / "outputs/phase5_f4_decision.json"


def main() -> int:
    checks: dict = {}

    # R1 人选锁定
    r1 = {"passed": False, "detail": ""}
    if PANEL.exists():
        text = PANEL.read_text(encoding="utf-8")
        n_tbd = text.count("[待填]")
        roster_done = n_tbd == 0
        r1 = {"passed": roster_done,
              "detail": f"EXPERT_PANEL.md 残留 [待填] × {n_tbd}" if not roster_done else "人选已锁定"}
    else:
        r1 = {"passed": False, "detail": "EXPERT_PANEL.md 不存在"}
    checks["R1_roster_locked"] = r1

    # R2 双标注结果
    a_files = sorted(RESULTS_DIR.glob("expert_A_result*.json")) if RESULTS_DIR.exists() else []
    b_files = sorted(RESULTS_DIR.glob("expert_B_result*.json")) if RESULTS_DIR.exists() else []
    checks["R2_dual_annotation"] = {
        "passed": len(a_files) >= 1 and len(b_files) >= 1,
        "detail": f"expert_A: {len(a_files)} 份, expert_B: {len(b_files)} 份 (需各>=1)"}

    # R3 kappa
    kappas = []
    for f in a_files + b_files:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            if isinstance(d.get("kappa"), (int, float)):
                kappas.append(float(d["kappa"]))
        except Exception:  # noqa: BLE001
            pass
    checks["R3_kappa_ge_0.7"] = {
        "passed": bool(kappas) and min(kappas) >= 0.7,
        "detail": f"kappa={kappas}" if kappas else "无含 kappa 字段的结果文件"}

    branch = "A_expert_converged" if all(c["passed"] for c in checks.values()) else "B_case_series_pending_experts"

    decision = {
        "decision": branch,
        "checked_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "checks": checks,
        "writer_consequences": {
            "A_expert_converged": "Results 报告 Cohen κ 与 A/B 一致率；inscope gold 可表述为 expert-confirmed；"
                                  "layer1 拒识层获专家佐证样本",
            "B_case_series_pending_experts": "inscope/layer1 标签表述为 literature-derived (pending expert "
                                             "confirmation)；Discussion limitation 记录专家面板未完成；"
                                             "禁止出现 expert-validated/expert-converged 措辞",
        },
        "narrative_rule": "本判定为正式触发判定：Writer 阶段开始时必须重跑本脚本取当次快照，"
                          "不得沿用历史 JSON；判定可在专家结果补交后由 B 翻转为 A（重跑即可）。",
    }
    OUT.write_text(json.dumps(decision, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[F4 decision] {branch}")
    for k, v in checks.items():
        print(f"  {k}: {'PASS' if v['passed'] else 'FAIL'} — {v['detail']}")
    print(f"[write] {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
