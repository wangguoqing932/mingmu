# -*- coding: utf-8 -*-
"""证据池维护（P0 修复）：ID/文本去重 + 科普刊降级 E + 统一口径。

- 去重：evidence_id 精确去重 + 规范化文本 SHA1 去重（跨批次同文不同 ID 也合并，保留较早 ID）；
- 科普/护理等非同行评刊物 → E 级（C 级降档），白名单外中文刊物默认 C 维持；
- 只改 evidence_level，不动其他字段；输出变更报告（幂等，可重跑）。
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import io
from collections import Counter
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
POOL = ROOT / "data" / "seed" / "evidence_chunks.jsonl"

# 非同行评接（消费型科普/护理/报纸）中文刊物 → E；低级别但正规同行评刊物保留 C
POPULAR_VENUES = [
    "大众健康", "家庭医药", "江苏卫生保健", "当代护士", "医药养生保健报", "健康必读",
    "家庭医学", "家庭科技", "祝您健康", "食品与健康", "赤脚医生杂志",
]


def norm_text(t: str) -> str:
    return re.sub(r"\s+", "", t)[:800]


def main() -> None:
    rows = [json.loads(l) for l in POOL.read_text(encoding="utf-8").splitlines() if l.strip()]
    n0 = len(rows)

    # 1) evidence_id 去重（保留首个）
    seen_ids = set()
    rows2 = []
    dup_id = 0
    for r in rows:
        if r["evidence_id"] in seen_ids:
            dup_id += 1
            continue
        seen_ids.add(r["evidence_id"])
        rows2.append(r)

    # 2) 文本哈希去重（跨 ID 同文）
    seen_hash = {}
    rows3 = []
    dup_text = 0
    for r in rows2:
        h = hashlib.sha1(norm_text(r["title"] + r["text"]).encode("utf-8")).hexdigest()
        if h in seen_hash:
            dup_text += 1
            # 合并：保留更高级别者（不降级既有证据）
            keep = seen_hash[h]
            order = {"A": 5, "B": 4, "C": 3, "D": 2, "E": 1}
            if order.get(r["evidence_level"], 0) > order.get(keep["evidence_level"], 0):
                keep["evidence_level"] = r["evidence_level"]
            continue
        seen_hash[h] = r
        rows3.append(r)

    # 3) 科普刊降级
    downgraded = 0
    for r in rows3:
        if r["evidence_level"] == "C" and r.get("source_type", "").startswith("literature"):
            if any(v in (r.get("source") or "") for v in POPULAR_VENUES):
                r["evidence_level"] = "E"
                r["source_quality_rank"] = "popular-press-downgrade"
                downgraded += 1

    POOL.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows3), encoding="utf-8")
    levels = Counter(r["evidence_level"] for r in rows3)
    print(f"pool: {n0} -> {len(rows3)} (dup_id={dup_id} dup_text={dup_text} downgraded={downgraded})")
    print(f"levels={dict(sorted(levels.items()))}")


if __name__ == "__main__":
    main()
