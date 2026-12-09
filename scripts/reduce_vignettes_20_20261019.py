# -*- coding: utf-8 -*-
"""2026-10-19 专家任务减负：第一部分 30 份报告评审 → 20 份（作者要求"最多 20 道"）。

抽样：分层定比 6 high / 6 medium / 6 low（自 28 条 intval，rng.sample 种子 20261019）
+ 2 条范围外探针（安全拒识检验，必留）= 20。方法与原构建器一致（seeded random
sample，无人工挑选）。

同步修改：
  1. data/expert_report_vignettes.json —— n=20 + reduction 记录（30 条全量留备份）
  2. docs/expert_review/expert_annotation_app.html —— DATA 块替换 + 说明文字题数
  3. machine_verify_reports.py 文档字符串（代码用 len() 动态，无需改逻辑）

被剔除 10 条的 system_report（真实系统评估输出）保留在 .bak 与 git 历史，未丢数据。
"""
from __future__ import annotations

import json
import random
import re
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261019


def main() -> int:
    # ---- 1. JSON 分层抽样 -------------------------------------------------- #
    p = ROOT / "data/expert_report_vignettes.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    vigs = data["vignettes"]
    assert len(vigs) == 30, f"expected 30 vignettes, got {len(vigs)}"
    probes = [v for v in vigs if v.get("kind") != "intval"]
    intval = [v for v in vigs if v.get("kind") == "intval"]
    assert len(probes) == 2 and len(intval) == 28

    by_level: dict[str, list] = {}
    for v in intval:
        by_level.setdefault(v["gold_level_hidden"], []).append(v)
    rng = random.Random(SEED)
    keep = list(probes)
    for level, k in (("high", 6), ("medium", 6), ("low", 6)):
        pool = sorted(by_level[level], key=lambda x: x["vignette_id"])
        assert len(pool) >= k, f"{level}: {len(pool)} < {k}"
        keep.extend(rng.sample(pool, k))
    assert len(keep) == 20

    dropped_ids = sorted(set(v["vignette_id"] for v in vigs) -
                         set(v["vignette_id"] for v in keep))
    drug_cov = Counter(v["drug"] for v in keep)
    level_cov = Counter(v["gold_level_hidden"] for v in keep)
    print(f"保留 20 条: gold={dict(level_cov)}")
    print(f"药物覆盖: {dict(drug_cov)}")
    print(f"剔除 {len(dropped_ids)} 条: {dropped_ids}")

    shutil.copy2(p, p.with_suffix(".json.bak_30_20261019"))
    data["n"] = 20
    data["reduction"] = {
        "date": "2026-10-19",
        "reason": "作者要求专家负担最多 20 道（30→20）",
        "method": f"分层定比 6/6/6 + 2 探针；rng.Random({SEED}).sample，无人工挑选",
        "dropped_vignette_ids": dropped_ids,
        "full_set_backup": "expert_report_vignettes.json.bak_30_20261019",
    }
    keep.sort(key=lambda v: (v.get("kind") != "intval", v["vignette_id"]))
    data["vignettes"] = keep
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("[1/2] expert_report_vignettes.json: 30 → 20")

    # ---- 2. HTML：DATA 块 + 说明文字 ---------------------------------------- #
    h = ROOT / "docs/expert_review/expert_annotation_app.html"
    html = h.read_text(encoding="utf-8")
    shutil.copy2(h, h.with_suffix(".html.bak_30_20261019"))

    payload = json.dumps({"vignettes": keep}, ensure_ascii=False)
    start = html.find("const DATA = ")
    assert start >= 0, "DATA anchor not found"
    seg = html[start:start + 400000]
    m = re.search(r"\};\s*\n", seg)
    assert m, "DATA end not found"
    end = start + m.end()
    html = html[:start] + "const DATA = " + payload + ";\n" + html[end:]
    n_sub = 0
    for old, new in [("第一部分（30 份）", "第一部分（20 份）"),
                     ("// 30 report reviews", "// 20 report reviews")]:
        c = html.count(old)
        assert c == 1, f"expected 1 occurrence of {old!r}, got {c}"
        html = html.replace(old, new)
        n_sub += c
    h.write_text(html, encoding="utf-8")
    print(f"[2/2] expert_annotation_app.html: DATA 替换 + {n_sub} 处题数文字")

    # ---- 3. 复核 ------------------------------------------------------------- #
    chk = json.loads((ROOT / "data/expert_report_vignettes.json").read_text(encoding="utf-8"))
    assert chk["n"] == 20 and len(chk["vignettes"]) == 20
    html2 = h.read_text(encoding="utf-8")
    m2 = re.search(r"const DATA = (\{.*?\});\s*\n", html2, re.S)
    data2 = json.loads(m2.group(1))
    assert len(data2["vignettes"]) == 20
    assert html2.count("vignette_id") - 2 == 20, "HTML payload count mismatch"
    print("复核: JSON=20, HTML DATA=20 — 一致")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
