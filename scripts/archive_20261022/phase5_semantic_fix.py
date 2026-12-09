# -*- coding: utf-8 -*-
"""Phase 5 语义字段修复（幂等，审查员 D3 项配套）。

① layer1 cases.jsonl: gold_risk_level → literature_claimed_level
   （拒识层的 gold 是 UNKNOWN/拒识，'high' 是文献声称级别，
    保留原名会诱导 metrics 脚本算出错误的准确率）
② inscope 原生 5 例: 补 expected_behavior=graded
③ 终态打印（供审查复核）

可重复运行：每步先检查条件，已修复则跳过。
"""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
EXT = ROOT / "data/datasets/extval-literature-cases"


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def main() -> int:
    # ── ① layer1: gold_risk_level → literature_claimed_level ──
    cases = load_jsonl(EXT / "cases.jsonl")
    n_renamed = 0
    for c in cases:
        if "gold_risk_level" in c:
            c["literature_claimed_level"] = c.pop("gold_risk_level")
            n_renamed += 1
    if n_renamed:
        write_jsonl(EXT / "cases.jsonl", cases)
    print(f"[1] layer1 gold_risk_level→literature_claimed_level: {n_renamed}/{len(cases)} renamed")

    # ── ② inscope: 补 expected_behavior ──
    ins = load_jsonl(EXT / "cases_inscope.jsonl")
    n_patched = 0
    for c in ins:
        if not c.get("expected_behavior"):
            c["expected_behavior"] = "graded"
            c.setdefault("scope_layer", "in_scope_positive")
            n_patched += 1
    if n_patched:
        write_jsonl(EXT / "cases_inscope.jsonl", ins)
    print(f"[2] inscope expected_behavior=graded: {n_patched}/{len(ins)} patched")

    # ── ③ 终态 ──
    from collections import Counter
    cases = load_jsonl(EXT / "cases.jsonl")
    ins = load_jsonl(EXT / "cases_inscope.jsonl")
    print(f"\n[layer1] n={len(cases)} expected_behavior={dict(Counter(c.get('expected_behavior') for c in cases))}")
    print(f"         literature_claimed_level={dict(Counter(str(c.get('literature_claimed_level')) for c in cases))}")
    print(f"         residual gold_risk_level={sum(1 for c in cases if 'gold_risk_level' in c)}")
    print(f"[inscope] n={len(ins)} gold={dict(Counter(str(c.get('gold_risk_level')) for c in ins))} "
          f"expected={dict(Counter(str(c.get('expected_behavior')) for c in ins))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
