# 专家裁定包：使用说明（给作者）

> 目的：回应 R2-(2)、R3-M2、R3-M13——参考级别需要独立专家按明确标准裁定。
> 生成脚本：`scripts/build_adjudication_kit.py`（可随时重建）；评分脚本：`scripts/score_adjudication.py`。

## 文件

| 文件 | 给谁 | 内容 |
|---|---|---|
| `rater_1.csv` `rater_2.csv` `rater_3.csv` | 三位评级人，各一份 | 31 项盲态评分表（不含现行参考级别、系统输出、修复案例标记） |
| `RATER_INSTRUCTIONS_zh.md` | 三位评级人 | 评级说明与四级定义 |
| `case_abstracts.md` | 三位评级人 | 7 篇病例报告摘要原文（PubMed efetch，2026-12-08 取） |
| `adjudication_key.csv` | **仅作者保管** | 现行参考级别、来源、是否修复案例；末尾两列留给指定裁定人处理三人分歧的条目 |
| `adjudication_protocol_en.md` | 进补充材料 S3 | 预先固定的协议（评完后把结果写进去） |
| `adjudication_result.json` | 作者 | 评分脚本的输出（评分后生成） |

## 步骤

1. 等伦理委员会给出认定，把编号填进 `RATER_INSTRUCTIONS_zh.md` 顶部的〔认定编号待填〕。
2. 找三位评级人（眼科 1、临床药学 1、临床药理 1，都不能是作者），各发一份评分表、说明和摘要文件。
3. 回收后把三份表放回本目录（文件名不变），运行：
   `.venv\Scripts\python.exe -X utf8 scripts\score_adjudication.py`
   输出：两两 Cohen κ、Fleiss κ、三人一致比例、各子集共识分布、相对现行参考级别改变了哪些条目、
   系统对裁定共识的病例级一致率（含 Wilson 区间；完整系统多数决与规则层分别给出）。
4. 如有三人各不相同的条目：脚本会标为 `unresolved`。把该项的三条匿名判断与理由发给三位评级人
   做第二回合；仍不一致的，由指定裁定人在 `adjudication_key.csv` 的 `adjudicated_consensus`
   列填最终级别并在 `adjudication_note` 写理由，再跑一次脚本。
5. 把结果交回来，我据此写进 §2.5.1、§3.8、§3.9 和补充材料 S3，并重算所有受影响的数字。

## 纪律

- 评分表回收前不要看 `adjudication_key.csv` 里的现行参考级别去"对答案"；三位评级人之间不讨论。
- 裁定结果无论朝哪边，都如实写：原数字保留，裁定后的数字作为敏感性分析并列报告。
