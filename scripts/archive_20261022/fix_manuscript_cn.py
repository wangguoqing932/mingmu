# -*- coding: utf-8 -*-
"""Writer fix-up: align the Chinese manuscript with the v2.4 artefacts and the EN version."""
from __future__ import annotations

import json
from pathlib import Path

P = Path("outputs/paper")
p = P / "manuscript.md"
t = p.read_text(encoding="utf-8")


def sub(old: str, new: str, label: str) -> None:
    global t
    assert old in t, f"{label}: pattern not found"
    t = t.replace(old, new, 1)
    print(f"[ok] {label}")


# 1) stray citation on a general background sentence
sub("被家人、药店和网络建议日常摄入 [1]。", "被家人、药店和网络建议日常摄入。", "intro stray [1]")

# 2) rule / citation counts
sub("十五条规则（13 活跃 + 2 预留）覆盖药代动力学", "十六条规则覆盖药代动力学", "rule count")
sub("（共 36 条引文；DOI/PMID/setid 机器核验", "（共 37 条引文；DOI/PMID/setid 机器核验", "citation count")

# 3) frozen-rule SHA statement
sub("""规则文件内容冻结（SHA-256 7d4e9406…）；任何改动
触发强制的重新验证与索引重建链。""",
    """规则文件内容冻结（SHA-256 a3b5847c…，即随代码交付的 v2.3 目录快照）；任何
改动触发强制的重新验证与索引重建链。知识图谱索引按 v2.2 规则快照（SHA-256
7d4e9406…）构建；v2.3 新增目录条目不参与计分评估，列入限制。""",
    "rule SHA")

# 4) citation renumbering to match the 7-item reference list (same order as EN)
sub("LightRAG [8]", "LightRAG [1]", "ref LightRAG")
sub("DeepSeek-v4.1 [9]", "DeepSeek-v4.1 [2]", "ref DeepSeek")
sub("McNemar\n检验 [4]", "McNemar\n检验 [3]", "ref McNemar")
sub("TRIPOD+AI [6] 与 DECIDE-AI [7]", "TRIPOD+AI [4] 与 DECIDE-AI [5]", "ref TRIPOD/DECIDE")
sub("评分者间一致性以 Cohen's κ [3] 量化", "评分者间一致性以 Cohen's κ [7] 量化", "ref kappa (methods)")
sub("（ECE，\n10 桶）[5]", "（ECE，\n10 桶）[6]", "ref ECE")
sub("一致性以 Cohen's κ [4] 量化", "一致性以 Cohen's κ [7] 量化", "ref kappa (2.7)")

# 5) section 3.5 -> v2.4 gap with the v2.2 value as history
sub("""从一致性检验迁移到外部病例系列（n = 8）时，判级性能下降：敏感度 −0.316、
准确率 −0.298、漏警 +0.328。失败根因表将外部未命中归因于两个机制：(i) 目录
缺口——如姜黄 × 他克莫司：姜黄素的 CYP3A4/P-糖蛋白证据（PMID 28734960）存在于
注册表机制备注中，但旗标目录没有让规则引擎触发的通路，因而规则不触发、系统回答
LOW（假安心）；(ii) 规模——8 项给出宽置信区间，我们报告而非隐藏。落差是路线图
条目（目录扩展），不是隐藏缺陷；每一例未命中都在表 5 中附修复方向逐一解剖。""",
    """从一致性检验迁移到外部病例系列时，判级性能小幅下降。v2.2 的 8 例系列上落差为
敏感度 −0.316、准确率 −0.298、漏警 +0.328；系列扩至 31 例（五轮独立评估、池化
n = 155）后，落差收窄为敏感度 −0.047、精确准确率 −0.058、漏警 +0.088（图 2c）——
即 v2.2 的落差主要由单一目录缺口驱动，而非系统性迁移失败。失败根因表将外部未命中
归因于两个机制：(i) 目录缺口——如姜黄 × 他克莫司：姜黄素的 CYP3A4/P-糖蛋白证据
（PMID 28734960）存在于注册表机制备注中，但旗标目录没有让规则引擎触发的通路，
因而规则不触发、系统回答 LOW（假安心）；该缺口已在 v2.3 以两个旗标加一条规则
修复；(ii) 规模——v2.2 的 8 项给出宽置信区间，故系列扩至 31 例，剩余宽度如实报告。
落差是路线图条目（目录扩展），不是隐藏缺陷；每一例未命中都在表 5 中附修复方向
逐一解剖。""",
    "section 3.5 gap")

# 6) Figure 5 sentence in 3.8
sub("基线失败的模式具有诊断意义。",
    """图 5 以判定级别构成呈现同一对比：完整系统从不输出 UNKNOWN、从不给出假 HIGH；
直接 LLM 把 155 条中的 82 条判为 LOW（假安心）；图谱检索拒答 66 条、朴素块检索
拒答 122 条。

基线失败的模式具有诊断意义。""",
    "figure 5 sentence")

# 7) duplicate 图注 heading + placeholder line
sub("""## 图注

（见图注文件 figures_legends.md——中英对照五图。）

## 图注""", "## 图注", "duplicate legends heading")

# 8) Figure 5 legend (after the Figure 4 legend block)
anchor = """**图 4. Demo 案例三层推理轨迹。**步骤 1 规则引擎（旗标命中→触发规则+升级后级别）；
步骤 2 检索（top-5 证据块等级分布+图谱增强）；步骤 3 仲裁（仲裁前级别→仲裁判定→
硬底线事件→终级）——即图 1B 概括的审计链。"""
assert anchor in t, "figure 4 legend anchor not found"
t = t.replace(anchor, anchor + """

**图 5. 各方法在外部病例系列上的失败形态：判定级别构成。**每法一条水平堆叠柱；
分段为 155 条池化预测（31 例 × 5 轮）中 HIGH/MEDIUM/LOW/UNKNOWN 的占比。该系列参考
级别为 75 条 HIGH 与 80 条 MEDIUM。完整系统停留在分级层（63 HIGH、83 MEDIUM、9 LOW、
0 UNKNOWN），且从不给出假 HIGH；直接 LLM 给出 82 条 LOW（假安心）；图谱 RAG 在 155
条中拒答 66 条，朴素块检索拒答 122 条。各法占比合计为 1.00。""", 1)
print("[ok] figure 5 legend")

# 9) Appendix A (real citation table, same source as the EN appendix)
pool = json.loads((P / "citation_pool.json").read_text(encoding="utf-8"))
entries = [e for e in pool["entries"] if str(e.get("section", "")).startswith("3.2/rules/")]
by_rule: dict[str, list[dict]] = {}
for e in entries:
    by_rule.setdefault(str(e["section"]).split("/rules/", 1)[1], []).append(e)
rows = ["", "## 附录 A. 规则引文附表", "",
        f"> {len(entries)} 条规则级引文，覆盖 {len(by_rule)} 条规则；全部经在线多源核验"
        f"（每条 ≥2 个独立来源，0 条撤稿）。机器可读版本见 `citation_pool.json`。", "",
        "| 规则 | 引文 | 年份 | 标识 | 来源数 |", "|---|---|---|---|---|"]
for rule in sorted(by_rule):
    for e in by_rule[rule]:
        ident = e.get("doi") or e.get("pmid") or e.get("url") or ""
        ident = f"DOI {ident}" if e.get("doi") else (f"PMID {ident}" if e.get("pmid") else ident)
        title = (e.get("title") or "").replace("|", "/")
        if len(title) > 80:
            title = title[:77] + "..."
        rows.append(f"| `{rule}` | {title} | {e.get('year') or ''} | {ident} | "
                    f"{len(e.get('sources') or [])} |")
t = t.rstrip() + "\n" + "\n".join(rows) + "\n"
print(f"[ok] appendix A ({len(entries)} rows)")

p.write_text(t, encoding="utf-8")
print("manuscript.md rewritten")
