# 参考级别规则化复评包：使用说明（给作者）

> 目的：回应 R2-(2)、R3-M2、R3-M13——在无外部金标准的前提下，让 7 条文献病例的暂定参考级别可复核、可重复。
> 生成脚本：`scripts/build_adjudication_kit.py`（可随时重建）；评分脚本：`scripts/score_adjudication.py`。
> 定位：独立、盲态、按规则编码证据档案（independent criteria-based review），**不是**专家权威裁定，也不是 gold standard。

## 文件

| 文件 | 给谁 | 内容 |
|---|---|---|
| `rater_1.csv` `rater_2.csv` `rater_3.csv` | 三位评级人，各一份 | 7 项盲态编码表（无现行参考级别、无系统输出、无修复案例标记） |
| `RATER_INSTRUCTIONS_zh.md` | 三位评级人 | 编码说明、决策规则摘要与两轴定义 |
| `evidence_dossiers_blinded.md` | 三位评级人 | 7 份证据档案（设计、人群、暴露、结局、时间关系、去激发/再激发、混杂因素、相互作用类别、外部锚点） |
| `case_abstracts.md` | 三位评级人（可选） | 7 篇病例报告摘要原文（PubMed efetch，2026-12-08 取） |
| `adjudication_key.csv` | **仅作者保管** | 现行暂定级别、规则编码、确定性、是否修复案例；末尾两列留给指定裁定人 |
| `adjudication_protocol_en.md` | 进补充材料 S11 §6 | 预先固定的协议（评完后把结果写进去） |
| `adjudication_result.json` | 作者 | 评分脚本的输出（评分后生成） |

## 步骤

1. 找三位评级人（眼科 1、临床药学 1、临床药理 1，均不能是作者；可以是此前顾问面板的三位，也可以新找）。
2. 各发一份评分表、`RATER_INSTRUCTIONS_zh.md` 与 `evidence_dossiers_blinded.md`；不要发 `adjudication_key.csv`。
3. 回收后把三份表放回本目录（文件名不变），运行：
   `.venv\Scripts\python.exe -X utf8 scripts\score_adjudication.py`
   输出：严重度与确定性各自的两两 Cohen κ、Fleiss κ、三人一致比例、共识分布、相对现行暂定级别改变了哪些条目、系统对共识的病例级一致率（含 Wilson 区间；完整系统多数决与规则层分别给出）。
4. 如有三人各不相同的条目：脚本会标为 `unresolved`。把该项的三条匿名编码与理由发回三位评级人做第二回合；仍不一致的，由指定裁定人在 `adjudication_key.csv` 的 `adjudicated_consensus` 列填最终级别并在 `adjudication_note` 写理由，再跑一次脚本。
5. 把结果交回来，写进 Supplement S11 §6、S3 §5、主稿 §3.9，并重算受影响的数字。

## 纪律

- 评分表回收前不要看 `adjudication_key.csv` 里的现行级别去"对答案"；三位评级人之间不讨论。
- 只评 7 条有已发表病例证据的文献病例；24 个 registry-scope 组合没有自身病例证据，不纳入本次编码（其参考本来就是规则目录严重度）。
- 结果无论朝哪边，都如实写：原数字保留，复评结果作为敏感性分析并列报告，并明确它是独立规则化复评，不是临床准确性。
