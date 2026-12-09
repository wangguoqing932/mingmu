# -*- coding: utf-8 -*-
"""CN manuscript 重建 v2（幂等：已建则拒跑，防双插入）。

前置：manuscript.md = bf61608 完好中文全文（引用已转编号）。
步骤：§2.7 注释者小节插入（原 2.7/2.8 顺延）→ 图注节 → 附录 A → 断言（与 EN 对齐）。
断言不过则退出码 1 且不落盘（先算后写）。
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

p = P / "manuscript.md"
s = p.read_text(encoding="utf-8")

if "2.7 LLM 注释者一致性" in s:
    print("[abort] 检测到已构建痕迹（图注/附录/注释者小节）——为防双插入拒绝执行；"
          "如需重建请先 git checkout bf61608 -- outputs/paper/manuscript.md")
    sys.exit(2)

order = json.loads((P / "citation_order.json").read_text(encoding="utf-8"))
pool = {e["pool_id"]: e for e in json.loads((P / "citation_pool.json").read_text(encoding="utf-8"))["entries"]}
en = (P / "manuscript.en.md").read_text(encoding="utf-8")

# ── 1. §2.7 注释者小节（原 2.7 专家面板→2.8、2.8 伦理→2.9）──
o = "### 2.7 专家面板（进行中）"
n = """### 2.7 LLM 注释者一致性（参考标准强化，无专家通道）

由于食物×眼科滴眼液交叉领域的知识碎片化——受邀验证专家自述无法凭记忆为这些
组合判级——文献衍生参考标准以双独立提取设计强化：第二 LLM（GLM-5.3-flash，智谱；
与系统的 DeepSeek 仲裁器**不同厂商**）担任盲态注释者，仅见病例摘要——不见注册表、
流水线或系统输出——为每例记录的相互作用判级（69 例：8 例病例系列 + 61 例可查询
拒识层条目）。该注释者与筛查流水线不共享任何组件。

### 2.8 专家面板（进行中）"""
assert o in s, "2.7 锚点缺失"
s = s.replace(o, n, 1)
s = s.replace("### 2.8 伦理与可复现性", "### 2.9 伦理与可复现性")

# ── 2. 图注节（5 中文块 + 预写图注备注）──
leg = (ROOT / "outputs/paper/figure_legends.md").read_text(encoding="utf-8")
cn_blocks = [m.group(0).strip() for m in re.finditer(r"\*\*图 [0-9][^\n]*\n(?:[^\n*][^\n]*\n)*", leg)]
assert len(cn_blocks) == 5, f"图注块 {len(cn_blocks)} != 5"
fig_section = "## 图注\n\n" + "\n\n".join(cn_blocks) + "\n\n> 图 3 为预写图注（专家数据回传后原位生效）。\n"

# ── 3. 参考文献（编号重建，与 EN 同序）──
refs = ["## 参考文献", ""]
for pid, n_num in sorted(order.items(), key=lambda kv: kv[1]):
    e = pool[pid]
    bits = [e.get("title") or "(untitled)"]
    if e.get("venue"):
        bits.append(e["venue"])
    if e.get("year"):
        bits.append(str(e["year"]))
    ident = (f"DOI {e['doi']}" if e.get("doi") else
             (f"PMID {e['pmid']}" if e.get("pmid") else e.get("url") or ""))
    bits.append(ident)
    refs.append(f"[{n_num}] {'；'.join(b for b in bits if b)}.")
refs_block = "\n".join(refs)

start = s.index("## 参考文献")
s = s[:start] + refs_block + "\n"

# ── 4. 图注插到参考文献之前 ──
s = s.replace("## 参考文献", fig_section + "\n## 参考文献", 1)

# ── 5. 附录 A ──
s += ("\n\n## 附录 A. 规则引文附表（rule citations appendix）\n\n"
      "37 条域内引文按 rule_id 分组（全部经 Phase 3 在线核验：26 verified + 11 "
      "authoritative-report）。完整映射见 citation_pool.json（POOL-domain-* 条目）与 "
      "citation_verification_report.json。\n")

# ── 断言（先算后写）──
cn_h = len(re.findall(r"^#{1,6} ", s, re.MULTILINE))
en_h = len(re.findall(r"^#{1,6} ", en, re.MULTILINE))
cn_f = len(re.findall(r"图\s*\d", s))
en_f = len(re.findall(r"Figure\s+\d", en))
cn_t = len(re.findall(r"表\s*\d", s))
en_t = len(re.findall(r"Table\s+\d", en))
print(f"[measure] 头行 CN={cn_h}/EN={en_h} | 图 CN={cn_f}/EN={en_f} | 表 CN={cn_t}/EN={en_t} | "
      f"[POOL-={s.count('[POOL-')}] 提交稿={s.count('提交稿')}")
ok = (cn_h == en_h and cn_f == en_f and cn_t == en_t
      and "[POOL-" not in s and "提交稿" not in s)
if cn_h != en_h:
    cn_hs = re.findall(r"^#{1,6} .*", s, re.MULTILINE)
    en_hs = re.findall(r"^#{1,6} .*", en, re.MULTILINE)
    print("[CN 头行]")
    for h in cn_hs:
        print("  ", h[:70])
    print("[EN 头行]")
    for h in en_hs:
        print("  ", h[:70])
if not ok:
    print("[FAIL] 断言未满足——未落盘")
    sys.exit(1)
p.write_text(s, encoding="utf-8")
print("[PASS] 全部断言满足，已落盘")
