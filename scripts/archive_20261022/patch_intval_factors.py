# -*- coding: utf-8 -*-
"""intval 题库 patient_factors 物化（幂等）。

缺陷：build_dataset_intval.py 生成的题干含"72岁"等患者信息，但从未物化为
patient_factors 字段——评估装配时 factors=[]，升级因子永不生效，
gold=high（依赖 elderly 升级）的题目系统必错。

修复：从题干确定性提取（仅年龄一维，题干无其他因素关键词，已扫描确认）：
  年龄 >= 65 → elderly_65_plus
记录 factor_provenance 供审计。gold 不动。
"""
from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
PATH = ROOT / "data/datasets/intval-exam-bank/cases.jsonl"


def main() -> int:
    cases = [json.loads(l) for l in PATH.read_text(encoding="utf-8").splitlines() if l.strip()]
    n_patched = 0
    dist = Counter()
    for c in cases:
        if c.get("factor_provenance") == "stem_age_extraction":
            dist[tuple(c.get("patient_factors") or [])] += 1
            continue
        m = re.search(r"(\d+)岁", c.get("stem") or "")
        factors = []
        if m and int(m.group(1)) >= 65:
            factors = ["elderly_65_plus"]
        c["patient_factors"] = factors
        c["factor_provenance"] = "stem_age_extraction"
        dist[tuple(factors)] += 1
        n_patched += 1

    PATH.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases), encoding="utf-8")
    print(f"[patch] {n_patched}/{len(cases)} patched")
    for k, v in dist.items():
        print(f"  factors={list(k) if k else '[]'}: {v}")
    n_elderly = sum(v for k, v in dist.items() if "elderly_65_plus" in k)
    print(f"[check] elderly_65_plus: {n_elderly} items (gold=high n=53, 预期大部分来自 72 岁升级或 high 规则)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
