# -*- coding: utf-8 -*-
"""CN 手稿引用转换：[POOL-x] → 与 EN 一致的编号引用，重建参考文献节。

读取 citation_order.json（EN 首次出现顺序）→ CN 的 [POOL-*] 标记替换为 [n]；
参考文献节重建为与 EN 相同的编号列表。断言：CN 转换后无 [POOL- 残留。
"""
from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
P = ROOT / "outputs/paper"

order = json.loads((P / "citation_order.json").read_text(encoding="utf-8"))
pool = {e["pool_id"]: e for e in json.loads((P / "citation_pool.json").read_text(encoding="utf-8"))["entries"]}

p = P / "manuscript.md"
s = p.read_text(encoding="utf-8")


def repl(m: re.Match) -> str:
    nums = []
    for pid in m.group(1).split(","):
        key = "POOL-" + pid.strip().removeprefix("POOL-")
        n = order.get(key)
        if n is None:
            raise KeyError(f"CN 引用 {key} 不在 citation_order（EN 组装未含该条）")
        nums.append(f"[{n}]")
    return "".join(nums)


s2 = re.sub(r"\[POOL-([a-z0-9-]+(?:\s*,\s*POOL-[a-z0-9-]+)*)\]", repl, s)
residue = s2.count("[POOL-")
assert residue == 0, f"CN 仍有 {residue} 个 [POOL- 残留"

# 重建参考文献节（与 EN References 同序）
refs = ["## 参考文献", ""]
for pid, n in sorted(order.items(), key=lambda kv: kv[1]):
    e = pool[pid]
    bits = [e.get("title") or "(untitled)"]
    if e.get("venue"):
        bits.append(e["venue"])
    if e.get("year"):
        bits.append(str(e["year"]))
    ident = (f"DOI {e['doi']}" if e.get("doi") else
             (f"PMID {e['pmid']}" if e.get("pmid") else e.get("url") or ""))
    bits.append(ident)
    refs.append(f"[{n}] {'；'.join(b for b in bits if b)}.")

# 替换旧参考文献节（从 ## 参考文献 到文件尾或下一 ## 前的旧注释块）
start = s2.index("## 参考文献")
s2 = s2[:start] + "\n".join(refs) + "\n"

p.write_text(s2, encoding="utf-8")
print(f"[convert] CN 引用已转编号（池条目 {len(order)}），[POOL- 残留 0；参考文献节重建")
