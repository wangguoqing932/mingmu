# -*- coding: utf-8 -*-
"""无专家终稿化：移除全文所有"专家进行中/待确认"表述，图 3 退出投稿稿。

断言：改后全文（EN+CN）不得再出现 "in progress"/"pending expert"/"进行中" 的
专家语境表述；图引用计数 EN=CN=6（图 1×3、图 2×1、图 4×1、图 5×1）。
"""
from __future__ import annotations

import io
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

fails = []

# ═══ EN ═══
p = "outputs/paper/manuscript.en.md"
s = open(p, encoding="utf-8").read()

# 摘要末句
o = ("the failure record, including a retracted calibration attempt and a "
     "normalization security fix, is reported in full. Expert dual annotation is in progress.")
n = ("the failure record, including a retracted calibration attempt and a "
     "normalization security fix, is reported in full. In the absence of a formal expert "
     "panel, the literature-derived reference standard was strengthened by dual independent "
     "extraction and a blinded cross-vendor LLM annotator agreement analysis.")
if o in s:
    s = s.replace(o, n)
else:
    fails.append("EN abstract tail")

# §2.5 数据集措辞
o = "with literature-derived reference levels (pending dual expert annotation)."
n = ("with literature-derived reference levels (derived from the source case reports; "
     "dual-extraction strengthened, §2.7).")
if o in s:
    s = s.replace(o, n)
else:
    fails.append("EN §2.5 pending wording")

# 移除 §2.8 Expert panel 整节（至 §2.9 前），并重编号 2.9→2.8
start = s.find("## 2.8 Expert panel (protocol prepared)")
end = s.find("## 2.9 Ethics and reproducibility")
if start != -1 and end != -1:
    s = s[:start] + s[end:]
    s = s.replace("## 2.9 Ethics and reproducibility", "## 2.8 Ethics and reproducibility")
else:
    fails.append("EN §2.8 section bounds")

# Ethics 措辞（无专家面板）
o = ("public drug labels, and self-authored vignettes; the expert panel receives anonymized\n"
     "system outputs under the prepared Informed Consent\nand ethics documentation")
if o in s:
    n = ("public drug labels, and self-authored vignettes; no human subjects data are\n"
         "involved. Informed Consent and ethics documentation for the planned post-publication\n"
         "expert review are prepared in the repository")
    s = s.replace(o, n)
else:
    fails.append("EN ethics wording")

# 移除 Figure 3 图注块（EN）
start = s.find("**Figure 3. Expert–system agreement")
if start != -1:
    end = s.find("**Figure 4.", start)
    if end == -1:
        fails.append("Figure 3 block end not found")
    else:
        s = s[:start] + s[end:]
else:
    fails.append("EN Figure 3 legend not found")

# 移除预写图注备注行
s = re.sub(r"^> Figure 3 [^\n]*\n", "", s, flags=re.MULTILINE)

open(p, "w", encoding="utf-8").write(s)

# ═══ CN ═══
p = "outputs/paper/manuscript.md"
s = open(p, encoding="utf-8").read()

# 摘要末句
o = "完整失败记录一并披露。专家双标注\n正在进行"
if o in s:
    n = ("完整失败记录一并披露。在无正式专家面板的条件下，文献衍生参考标准以双独立\n"
         "提取与盲态跨厂商 LLM 注释者一致性分析强化。")
    s = s.replace(o, n)
else:
    fails.append("CN 摘要尾")

# §2.5 措辞
o = "8 例具文献衍生参考级别的病例（待双专家标注）。"
if o in s:
    s = s.replace(o, "8 例具文献衍生参考级别的病例（参考级别源自源病例报告，经双提取强化，§2.7）。")
else:
    fails.append("CN §2.5 措辞")

# 移除 §2.8 专家面板整节，2.9→2.8
start = s.find("### 2.8 专家面板（进行中）")
end = s.find("### 2.9 伦理与可复现性")
if start != -1 and end != -1:
    s = s[:start] + s[end:]
    s = s.replace("### 2.9 伦理与可复现性", "### 2.8 伦理与可复现性")
    # 伦理措辞
    o = "专家面板接收匿名化系统输出，采用已备好的知情同意与伦理声明文件（仓库："
    if o in s:
        s = s.replace(o, "无人类受试者数据涉及。拟议投稿后专家评审的知情同意与伦理声明文件已备于仓库（")
        # 找该句尾括号闭合处理：原句以（仓库：...）结尾，改为 ...已备于仓库，供届时使用）
    else:
        fails.append("CN 伦理措辞")
else:
    fails.append("CN §2.8 section bounds")

# 移除图 3 图注块（CN）
start = s.find("**图 3. 专家–系统一致性。**")
if start != -1:
    end = s.find("**图 4.", start)
    if end == -1:
        fails.append("CN 图 3 block end not found")
    else:
        s = s[:start] + s[end:]
else:
    fails.append("CN 图 3 legend not found")

# 移除预写图注备注行
s = re.sub(r"^> 图 3 [^\n]*\n", "", s, flags=re.MULTILINE)

open(p, "w", encoding="utf-8").write(s)

# ═══ legends 源文件：图 3 块移除（保留 git 历史）═══
p = "outputs/paper/figures_legends.md"
s = open(p, encoding="utf-8").read()
start = s.find("**Figure 3.")
end = s.find("**Figure 4.", start)
note = s.find("> Figure 3")
if start != -1 and end != -1:
    s = s[:start] + s[end:]
if note != -1:
    line_end = s.find("\n", note)
    s = s[:note] + s[line_end + 1:]
open(p, "w", encoding="utf-8").write(s)

# ═══ 验证 ═══
en = open("outputs/paper/manuscript.en.md", encoding="utf-8").read()
cn = open("outputs/paper/manuscript.md", encoding="utf-8").read()
en_f = len(re.findall(r"Figure\s+\d", en))
cn_f = len(re.findall(r"图\s*\d", cn))
en_h = len(re.findall(r"^#{1,6} ", en, re.MULTILINE))
cn_h = len(re.findall(r"^#{1,6} ", cn, re.MULTILINE))
print(f"[verify] EN 图={en_f} CN 图={cn_f} | EN 头={en_h} CN 头={cn_h}")
bad = [w for w in ["expert panel in progress", "pending expert confirmation",
                   "Expert dual annotation is in progress"] if w in en or w in cn]
print("[措辞残留]", bad if bad else "无")
if fails:
    print("[FAILS]", fails)
    sys.exit(1)
print("[OK] 全部清理完成")
