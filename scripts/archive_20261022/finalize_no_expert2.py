# -*- coding: utf-8 -*-
"""无专家终稿化（分节文件正源版）——methods.md 的三处 EN 编辑 + CN 残留清理。"""
import io
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
fails = []

# ═══ methods.md（EN 正源）═══
p = "outputs/paper/methods.md"
s = open(p, encoding="utf-8").read()

o = "with literature-derived reference levels (pending dual expert annotation)."
n = ("with literature-derived reference levels (derived from the source case reports; "
     "dual-extraction strengthened, §2.7).")
if o in s:
    s = s.replace(o, n)
else:
    fails.append("methods §2.5 pending")

start = s.find("## 2.8 Expert panel (protocol prepared)")
end = s.find("## 2.9 Ethics and reproducibility")
if start != -1 and end != -1:
    s = s[:start] + s[end:]
    s = s.replace("## 2.9 Ethics and reproducibility", "## 2.8 Ethics and reproducibility")
else:
    fails.append("methods §2.8 bounds")

o = ("public drug labels, and self-authored vignettes; the expert panel receives anonymized")
if o in s:
    n = ("public drug labels, and self-authored vignettes. Informed Consent and ethics "
         "documentation for the planned post-publication expert review are prepared in the repository")
    s = s.replace(o, n)
else:
    fails.append("methods ethics")

open(p, "w", encoding="utf-8").write(s)

# ═══ assemble 脚本：摘要末句（正源在 abstract 变量）═══
p = "scripts/assemble_manuscript.py"
s = open(p, encoding="utf-8").read()
o = ("the failure record, including a retracted calibration attempt and a "
     "normalization security fix, is reported in full. Expert dual annotation is in progress.")
n = ("the failure record, including a retracted calibration attempt and a "
     "normalization security fix, is reported in full. In the absence of a formal expert "
     "panel, the literature-derived reference standard was strengthened by dual independent "
     "extraction and a blinded cross-vendor LLM annotator agreement analysis.")
if o in s:
    s = s.replace(o, n)
    open(p, "w", encoding="utf-8").write(s)
    print("[abstract 正源] 已更新")
else:
    fails.append("assemble abstract tail")

# ═══ CN manuscript.md：剩余 1 处 "进行中" ═══
p = "outputs/paper/manuscript.md"
s = open(p, encoding="utf-8").read()
for i, line in enumerate(s.splitlines(), 1):
    if "进行中" in line or "in progress" in line:
        print(f"CN L{i}: {line[:90]}")

if fails:
    print("[FAILS]", fails)
    sys.exit(1)
print("[OK] 分节正源已更新")
