# -*- coding: utf-8 -*-
"""审计九轮补丁（r9）：组装 strip 规则 + Informed Consent 术语。逐项落盘并验证。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

# ── 1. assemble_manuscript.py：strip 草稿标题行 ──
p1 = "scripts/assemble_manuscript.py"
s = open(p1, encoding="utf-8").read()
old1 = '''def strip_draft_notes(text: str) -> str:
    """去除草稿期备注块（文件顶部 > 引用策略/数字来源纪律 等）与小节尾注。"""
    lines = text.splitlines()
    out, in_tail = [], False
    for i, l in enumerate(lines):
        if l.startswith("> ") and i < 6:  # 顶部备注块
            continue
        out.append(l)
    t = "\\n".join(out)'''
new1 = '''def strip_draft_notes(text: str) -> str:
    """去除草稿期备注块（文件顶部 > 引用策略/数字来源纪律 等）、草稿标题行与小节尾注。"""
    lines = text.splitlines()
    out = []
    for i, l in enumerate(lines):
        if l.startswith("> ") and i < 6:  # 顶部备注块
            continue
        if re.match(r"^# .*(提交稿|提交物)", l):  # 分节文件的草稿标题行（防泄漏为一级头）
            continue
        out.append(l)
    t = "\\n".join(out)'''
if old1 in s:
    s = s.replace(old1, new1)
    open(p1, "w", encoding="utf-8").write(s)
    print("[P1] assemble strip 规则已写入")
elif "提交稿|提交物" in s:
    print("[P1] 已生效，跳过")
else:
    raise AssertionError("P1 anchor missing and not applied")

# ── 2. methods.md：Informed Consent 术语大写 ──
p2 = "outputs/paper/methods.md"
s2 = open(p2, encoding="utf-8").read()
old2 = "the expert panel receives anonymized system outputs under the prepared informed-consent\nand ethics documentation"
new2 = "the expert panel receives anonymized system outputs under the prepared Informed Consent\nand ethics documentation"
if old2 in s2:
    s2 = s2.replace(old2, new2)
    open(p2, "w", encoding="utf-8").write(s2)
    print("[P2] Informed Consent 术语已写入")
elif "Informed Consent and ethics documentation" in s2:
    print("[P2] 已生效，跳过")
else:
    raise AssertionError("P2 anchor missing and not applied")

# ── 验证 ──
import re
s_check = open(p1, encoding="utf-8").read()
assert 're.match(r"^# .*(提交稿|提交物)"' in s_check, "P1 落盘验证失败"
assert "Informed Consent" in open(p2, encoding="utf-8").read(), "P2 落盘验证失败"
print("[verify] 两处补丁均已在磁盘上")
