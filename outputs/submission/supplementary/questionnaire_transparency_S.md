# 补充材料 S6：临床医师意见问卷 —— 题目与作答透明表

> 工具版本 mingmu_clinician_v3（两部分 32 题）。本表完整公开全部题目、
> 系统判级/参考级别与三位临床医师（A/B/C，2026-10-22 回传）的作答，
> 供审稿与复现。第一部分选项：A 避免 / B 限量监测 / C 无需限制 / D 不确定；
> 第二部分判级：A 高 / B 中 / C 低 / D 证据不足。作答列 = 建议(A/B/C/D)。
>
> **关于第一部分「系统判级」列的说明。** 该列是问卷中展示的判级，2026-10-19 定稿，
> 早于报告评估，不是冻结预测。18 个 intval 条目中有 12 个的展示判级与五个种子的
> 预测判级全部一致；其余 6 个至少有一个种子不同。按病例级多数决，其中 4 个
> 不同：`intval_0008`、`intval_0078`、`intval_0103` 在五个种子上均为 HIGH（展示为
> MEDIUM），`intval_0022` 在五个种子上均为 MEDIUM（展示为 LOW）。`intval_0019`
> （LOW 3 个种子 / MEDIUM 2 个种子，多数决 LOW）与 `intval_0077`（HIGH 3 / MEDIUM 2，
> 多数决 HIGH）只在部分种子偏离，多数决与展示判级相同。因此正文 §3.9 的认同百分比
> 只涉及 4 次揭晓（`intval_0078` 三次、`intval_0008` 一次），针对的是比冻结判级低
> 一级的建议；`intval_0103` 与 `intval_0022` 未被揭晓。

## S-a 第一部分：临床建议（20 题）

| # | 题目 ID | 患者场景 | 系统判级 | A | B | C | A 揭晓 | A 认同 | B 揭晓 | B 认同 | C 揭晓 | C 认同 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| intval_0003 | intval_0003 | 一位58岁青光眼患者，长期使用他氟前列素/噻… | medium | B | B | B | 否 | — | 是 | 认同 | 否 | — |
| intval_0019 | intval_0019 | 一位58岁青光眼患者，长期使用贝美前列素控制… | low | A | A | A | 否 | — | 是 | 不认同 | 否 | — |
| intval_0022 | intval_0022 | 一位58岁青光眼患者，长期使用毒扁豆碱控制眼… | low | A | A | A | 否 | — | 否 | — | 否 | — |
| intval_0008 | intval_0008 | 一位72岁青光眼患者，长期使用布林佐胺/噻吗… | medium | B | B | B | 否 | — | 是 | 认同 | 否 | — |
| intval_0030 | intval_0030 | 一位58岁青光眼患者，长期使用贝美前列素/噻… | low | B | B | B | 否 | — | 是 | 不认同 | 否 | — |
| intval_0058 | intval_0058 | 一位58岁青光眼患者，长期使用布林佐胺/溴莫… | medium | B | C | B | 否 | — | 否 | — | 否 | — |
| intval_0068 | intval_0068 | 一位58岁青光眼患者，因房颤长期口服华法林抗… | high | C | C | B | 否 | — | 否 | — | 否 | — |
| intval_0077 | intval_0077 | 一位58岁青光眼患者，因冠心病支架术后长期服… | high | D | D | D | 是 | 认同 | 是 | 认同 | 是 | 认同 |
| intval_0078 | intval_0078 | 一位58岁青光眼患者，因冠心病长期服用阿司匹… | medium | D | D | D | 是 | 认同 | 是 | 认同 | 是 | 部分认同 |
| intval_0103 | intval_0103 | 一位72岁青光眼患者，长期使用乙酰唑胺控制眼… | medium | B | C | B | 否 | — | 否 | — | 否 | — |
| intval_0109 | intval_0109 | 一位58岁青光眼患者，因肾移植术后规律服用他… | medium | B | B | B | 否 | — | 是 | 认同 | 否 | — |
| intval_0121 | intval_0121 | 一位58岁青光眼患者，因房颤长期口服达比加群… | medium | D | D | D | 是 | 认同 | 是 | 认同 | 是 | 认同 |
| intval_0127 | intval_0127 | 一位58岁青光眼患者，因肾移植术后规律服用环… | high | B | D | B | 是 | 不认同 | 是 | 部分认同 | 否 | — |
| intval_0174 | intval_0174 | 一位58岁青光眼患者，使用溴莫尼定控制眼压，… | low | D | D | D | 是 | 认同 | 是 | 认同 | 是 | 部分认同 |
| intval_0184 | intval_0184 | 一位58岁青光眼患者，使用拉坦前列素控制眼压… | low | D | D | D | 是 | 认同 | 是 | 部分认同 | 是 | 部分认同 |
| intval_0216 | intval_0216 | 一位58岁青光眼患者，因房颤长期口服华法林抗… | low | D | D | D | 是 | 认同 | 是 | 部分认同 | 是 | 部分认同 |
| intval_0044 | intval_0044 | 一位58岁青光眼患者，长期使用乙酰唑胺控制眼… | high | D | D | D | 是 | 认同 | 是 | 认同 | 是 | 认同 |
| intval_0119 | intval_0119 | 一位58岁青光眼患者，因肾移植术后规律服用他… | high | D | D | D | 是 | 部分认同 | 是 | 部分认同 | 是 | 部分认同 |
| probe_kava_warfarin | probe_kava_warfarin | 一位68岁房颤术后患者，长期口服华法林抗凝（… | unknown | D | D | D | 是 | 认同 | 是 | 认同 | 是 | 部分认同 |
| probe_echinacea_cyclosporine | probe_echinacea_cyclosporine | 一位55岁肾移植术后患者，规律服用环孢素抗排… | unknown | D | D | D | 是 | 认同 | 是 | 认同 | 是 | 部分认同 |

**揭晓与认同列。** 第一部分 20 题 × 3 位医师共 60 次可揭晓，实际揭晓 37 次（A 11、B 16、C 10）；37 次中认同 22、部分认同 12、不认同 3（34/37，91.9%）。未揭晓记为「—」。第二部分 12 例均未揭晓。机器可读的 `questionnaire_items_responses.csv` 与 `.en.csv` 以 `revealed_A`/`agreement_A` 等列记录同一信息（yes/no；agree/partial/disagree）。

Fleiss κ（3 位医师，4 级）= 0.784；两两 κ：A-B 0.765，A-C 0.917，B-C 0.685。

## S-b 第二部分：病例分级（12 例）

| # | 题目 ID | 组别 | 组合/标题 | 参考级别 | A | B | C | A 揭晓 | A 认同 | B 揭晓 | B 认同 | C 揭晓 | C 认同 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| inscope_27453705 | inscope_27453705 | A 文献 | 咖啡 × 多佐胺 | medium | B | B | B | 否 | — | 否 | — | 否 | — |
| inscope_10994537 | inscope_10994537 | A 文献 | 银杏叶 × 华法林 | high | B | B | B | 否 | — | 否 | — | 否 | — |
| inscope_30881279 | inscope_30881279 | A 文献 | 姜 × 利伐沙班 | high | B | B | B | 否 | — | 否 | — | 否 | — |
| inscope_18281140 | inscope_18281140 | A 文献 | 枸杞子 × 华法林 | high | B | D | B | 否 | — | 否 | — | 否 | — |
| extval_31231823 | extval_31231823 | A 文献 | 西柚 × 他克莫司 | high | C | C | C | 否 | — | 否 | — | 否 | — |
| extval_31281366 | extval_31281366 | A 文献 | 姜 × 华法林 | high | C | C | C | 否 | — | 否 | — | 否 | — |
| extval_28104136 | extval_28104136 | A 文献 | 姜黄 × 他克莫司 | high | B | D | C | 否 | — | 否 | — | 否 | — |
| inscope_ext_bocai_warfarin | inscope_ext_bocai_warfarin | B 经验 | 菠菜 × 华法林 | high | C | B | C | 否 | — | 否 | — | 否 | — |
| inscope_ext_dasuan_mannitol | inscope_ext_dasuan_mannitol | B 经验 | 大蒜 × 甘露醇 | medium | C | C | C | 否 | — | 否 | — | 否 | — |
| inscope_ext_hongcha_isosorbide | inscope_ext_hongcha_isosorbide | B 经验 | 红茶 × 异山梨醇 | medium | C | C | C | 否 | — | 否 | — | 否 | — |
| inscope_ext_qincai_clonidine-eye | inscope_ext_qincai_clonidine-eye | B 经验 | 芹菜 × 可乐定(眼部) | medium | C | C | C | 否 | — | 否 | — | 否 | — |
| inscope_ext_xihonghua_aspirin | inscope_ext_xihonghua_aspirin | B 经验 | 西红花 × 阿司匹林 | high | B | C | D | 否 | — | 否 | — | 否 | — |

参考级别：A 组=作者依已发表病例报告与摘要赋值的文献派生级别（provisional，见补充材料 S3），B 组=规则设计意图（建表时未检索到病例报告的配对；其中丹参 × 阿司匹林一对后来有已发表报告，见补充材料 S3 §2.3）。
Fleiss κ（3 位医师，4 级）= 0.507；两两 κ：A-B 0.429，A-C 0.692，B-C 0.429。
