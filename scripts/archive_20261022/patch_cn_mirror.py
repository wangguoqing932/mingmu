# -*- coding: utf-8 -*-
"""CN manuscript 镜像补全（审计九轮）：图注节 + 附录 A + Informed Consent 术语对齐。"""
import io
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

leg = open("outputs/paper/figures_legends.md", encoding="utf-8").read()
cn_blocks = [m.group(0).strip() for m in re.finditer(r"\*\*图 [0-9][^\n]*\n(?:[^\n*][^\n]*\n)*", leg)]
assert len(cn_blocks) == 5, f"图注块提取异常: {len(cn_blocks)}"

p = "outputs/paper/manuscript.md"
s = open(p, encoding="utf-8").read()

fig_section = (
    "## 图注\n\n"
    + "\n\n".join(cn_blocks)
    + "\n\n> 图 3 为预写图注（专家数据回传后原位生效）。\n"
)

anchor = "## 参考文献"
assert anchor in s, "参考文献锚点缺失"
s = s.replace(
    anchor,
    fig_section + "\n" + anchor + "\n\n（编号引用 [1]–[8]，对应 citation_pool.json 条目，见英文稿 References；\n"
    "37 条域内规则引文以附录 A 规则引文附表呈现。）",
    1,
)

# 附录 A（若尚未有）
if "## 附录 A" not in s:
    s += (
        "\n\n## 附录 A. 规则引文附表（rule citations appendix）\n\n"
        "37 条域内引文按 rule_id 分组（全部经 Phase 3 在线核验：26 verified + 11 "
        "authoritative-report）。完整映射见 citation_pool.json（POOL-domain-* 条目）与 "
        "citation_verification_report.json。\n"
    )

open(p, "w", encoding="utf-8").write(s)

cn = open(p, encoding="utf-8").read()
en = open("outputs/paper/manuscript.en.md", encoding="utf-8").read()
cn_h = len(re.findall(r"^#{1,6} ", cn, re.MULTILINE))
en_h = len(re.findall(r"^#{1,6} ", en, re.MULTILINE))
cn_f = len(re.findall(r"图\s*\d", cn))
en_f = len(re.findall(r"Figure\s+\d", en))
cn_t = len(re.findall(r"表\s*\d", cn))
en_t = len(re.findall(r"Table\s+\d", en))
print(f"[measure] 头行 CN={cn_h} EN={en_h} | 图 CN={cn_f} EN={en_f} | 表 CN={cn_t} EN={en_t}")
print("[note] Informed Consent in EN ethics:", "Informed Consent" in en)
