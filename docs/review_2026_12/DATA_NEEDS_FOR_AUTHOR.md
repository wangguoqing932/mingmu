# 需要补的数据：给作者的采购清单

> 生成：2026-12-07　配套目录：`docs/review_2026_12/data_collection/`
>
> 这六项是三位审稿人要求、但**改文字无法满足**的。每项给出：审稿人原话对应、为什么必须新数据、
> 最小可行方案、成本估算、拿到后能解锁哪句话、以及不做的代价。
>
> **已经替你把表格和脚本做好了**——你只需要找到人、拿到授权、把表填回来。

---

## 总览

| 编号 | 要什么 | 最小成本 | 解锁 | 不做能否过 |
|---|---|---|---|---|
| C-1 | 专家裁定的参考标准 | 3 人 × 2 轮 | 把"provisional"变成"adjudicated"，Accuracy 从"一致性"变成"准确性" | 大概率能过（已承认），但会被追问 |
| C-2 | 医师资质信息 | 一次回访 | 消解 R3-Major 12 | 能过 |
| C-3 | 16 条规则的剂量/途径/结局 | 5–10 人日 | 消解 R2-1、R3-Major 4 | 较难，R2 已点名绿茶规则 |
| C-4 | 更大独立外部数据集 | 2–12 个月 | 消解 R3-Major 1、R1-1 | 不能，只能继续承认 |
| C-5 | 商业数据库比较 | 订阅授权 | 消解 R3-Major 17 | 能过（已承认） |
| C-6 | 伦理委员会认定（调查前未申请审查） | 1–4 周 | 把伦理声明里的待填位换成委员会原文 | **要做**：作者 2026-12-08 已决定走伦理 |

**优先级建议**：C-6（伦理，材料已备好）→ C-2（一条消息）→ C-1（裁定包已备好）→ C-3 余下的决定（D-1）→ C-4/C-5。

> **2026-12-08 更新**
> - C-1：裁定包已备好（31 项而不是 146 项——另外 115 项是范围外条目，预期答案就是 UNKNOWN，没有裁定意义）：`adjudication/` 下三份盲态评分表、评级人说明、7 篇病例摘要原文、协议、三人版打分脚本（已用合成数据跑通）。每人约 30–45 分钟。
> - C-2：回访消息已拟好：`data_collection/clinician_credentials_message_zh.md`（微信版、邮件版）。
> - C-3：剂量证据已做完——38 条引文取回 32 条原文，S2 剂量栏全部填实并逐条列出每个来源的实际内容。余下一个决定（D-1）：姜黄规则的 A 级得不到它自己引文的支持，是下调还是保留。
> - C-4：PubMed 与 Europe PMC 能查的中文文献里没有新的合格病例；知网/万方/维普检索式见 `data_collection/C4_chinese_literature_search.md`，建议设 10 个工作日上限。注意仲裁端点已退役，新病例只能评估规则层。
> - C-6：材料草案见 `data_collection/ethics_application_draft_zh.md`。下面 C-6 一节已按事实改写。

---

## C-1　专家裁定的参考标准

**审稿人原话**
- R2-(2)：*"Reference grades remain unresolved: 18/21 clinician judgments on literature items were below the assigned grades. This does not establish which assessment is correct. Independent ophthalmology/pharmacology adjudication with explicit grading criteria is needed before interpreting agreement as clinical accuracy."*
- R3-Major 2：*"...involve clinical pharmacists, ophthalmologists, clinical pharmacologists and drug information specialists to establish consensus-based interaction severity classifications."*
- R3-Major 13：*"...warrants formal expert adjudication rather than descriptive reporting alone."*

**为什么改文字不够**
现稿的参考标准是"文献派生 + 盲态 LLM 注释 + 三位医师顾问"，没有任何一方有裁定权。我们只能降低主张，不能凭空产生一份经裁定的金标准。而 18/21 的分歧恰恰说明：不裁定，就无法说系统的准确率是"准确"还是"恰好符合文献偏好"。

**最小可行方案**

| 项 | 要求 |
|---|---|
| 人数 | **3 人**（可接受）／5 人（更强）。构成：眼科 1、临床药学 1、临床药理 1；5 人时加药物信息专家、中医/中西医结合 1 |
| 流程 | 两轮独立评级 + 分歧讨论；不需 Delphi 全套 |
| 分级 | 四级（HIGH/MEDIUM/LOW/UNKNOWN），用 `severity_rubric.md` 作为评级标准 |
| 条目 | **146 项**（7 文献病例 + 24 目录对 + 115 范围外），见 `C1_reference_adjudication_sheet.csv` |
| 盲法 | 不告知系统判级（表里没有系统结果列，只有当前参考级别，可删除该列做到全盲） |
| 时间 | 每人 146 项 × 约 1.5 分钟 ≈ **3.5 小时**；两轮合计 7 小时/人 |
| 一致性目标 | 两位独立裁定者 Cohen's κ ≥ 0.6（脚本会自动算） |

**表格已备好**：`data_collection/C1_reference_adjudication_sheet.csv`
- 已填：item_id、arm、食物、药物、患者因素、PMID、文献标题、有无摘要、当前参考级别、是否修复案例
- 待填：`adj_1_grade`、`adj_1_confidence`、`adj_1_rationale`、`adj_2_grade`、`adj_2_confidence`、`adj_2_rationale`、`adj_consensus_grade`、`adj_disagreement_note`、`adjudicator_id`、`adjudication_date`

**填完跑一条命令就出数**：
```
.venv\Scripts\python.exe -X utf8 scripts/score_adjudication.py
```
自动输出：裁定者间 κ、各臂共识分布、**系统对裁定共识的准确率与 Wilson 区间**、**裁定改变了多少条现有参考级别**。

**解锁的稿句**
- 摘要与 §3.8 可把 "literature-derived, provisional" 改为 "adjudicated by an independent three-member panel (κ = X)"
- 局限 (2) 中 "No adjudicated reference standard exists" 可删除
- 可回应 R2-2：不仅报告 18/21 的分歧，还给出裁定后的正确答案

**不做的代价**：审稿人可能第二轮仍要求，但稿件已如实承认，属于可接受的保留意见。

---

## C-2　三名临床医师的资质信息

**状态：已完成（2026-12-09，作者答复）**

作者答复：三位均为**住院医师**，**不区分亚专业**，**临床工作 3 年**。已填入
`data_collection/C5_clinician_credentials_sheet.csv`（三行一致），并据此改写：

- §2.8 新增 "What the panel can and cannot establish" 段：如实写明住院医师资历、3 年经验、
  不区分亚专业，并明确指出**资历较浅本身是一项局限**，这是面板只用于建议层面认同、
  从不作为参考标准的原因
- §4 局限 (2)：括号内描述更新为 "author-referred, resident-level raters with three years'
  clinical experience, no adjudicator"
- §2.9 伦理段 + 伦理声明（中英）：由"未采集职称"改为"以汇总形式报告"
- 回复信 M12 整段重写；文末"未做项"表中该条改为"现已汇总报告"

**仍未采集**：机构类型、省份、执业认证（当年确未采集，稿件如实写 "not collected"）。

**审稿人原话**
- R3-Major 12：*"The involvement of only three clinicians recruited through author referral limits the reliability and generalizability of the expert assessment. Their professional qualifications, clinical experience, specialties, recruitment process and potential selection bias should be adequately described."*

**为什么本轮做不了**
采集时按匿名承诺**未留存任何人口学字段**。补采需重新联系三位医师并征得同意，且改变原匿名承诺的性质。

**最小可行方案**

| 项 | 要求 |
|---|---|
| 方式 | 一次微信/邮件回访，4 个字段 |
| 字段 | 职称、专科、执业年限、机构类型（三甲/二甲/其他） |
| 同意 | 明确同意以**聚合形式**报告（不点名、不指认具体医院） |
| 时间 | 1 周 |
| 成本 | 极低 |

**表格已备好**：`data_collection/C5_clinician_credentials_sheet.csv`（3 行，rater_code A/B/C 对应稿件匿名码）

**解锁的稿句**
- §2.8 可写 "three licensed clinicians (one attending ophthalmologist with 12 years' experience, one clinical pharmacist, one …)" 替代 "three licensed clinicians"
- 局限 (2) 中 "no seniority, specialty or institutional data were retained" 可删除
- 消解 R3-Major 12

**不做的代价**：可接受。这条属"描述不足"而非"结论错误"，如实承认即可。

---

## C-3　16 条规则的剂量-暴露-临床结局证据链

**审稿人原话**
- R2-(1)：*"The evidence supporting individual rules needs closer examination. For example, the green-tea transporter rule cites studies of renal protection in mice and cells, which do not directly establish its proposed clinical mechanism or severity. **Map each rule to supporting findings, doses and administration routes, and justify extrapolation to glaucoma therapy.**"*
- R3-Major 4：*"Several rules appear to extrapolate general pharmacological mechanisms to specific food-drug combinations without sufficient direct clinical evidence. The authors should critically review the clinical relevance, mechanism, severity and supporting evidence for each interaction rule."*

**为什么改文字不够**
S2 映射表已给出机制、物种、途径、外推等级 A–D，**但剂量一栏大量是 "not reported"**——因为原始文献里没报，不能编。审稿人要的是**每条规则背后的剂量证据**，这需要回到原文逐篇精读。

**最小可行方案**

| 项 | 要求 |
|---|---|
| 范围 | 16 条规则，**优先 4 条**：`green_tea_juice_pgp_oatp`（已被点名）、`caffeine_iop_monitoring`、`alcohol_iop_fluctuation`、`water_loading_iop_transient` |
| 每条要填 | 源研究是否报告剂量、剂量值与单位、给药途径、物种/人群、研究设计、样本量、结局指标、效应量、与青光眼语境的相关性、直接性判断 |
| 工作量 | 精读 2–4 篇/规则，**约 30 分钟/规则**；16 条约 **8 人日**，4 条优先约 **2 人日** |
| 人员 | 有药理/临床药学背景即可，不必是眼科专家 |

**表格已备好**：`data_collection/C3_rule_evidence_dose_sheet.csv`
- 已填：rule_id、severity、interaction_class、当前外推等级、现有引文
- 待填：`dose_reported_in_source`、`dose_value_and_unit`、`route_in_source`、`species_or_population`、`study_design`、`n_subjects`、`outcome_measured`、`effect_size`、`clinical_relevance_to_glaucoma`、`directness_judgement`、`reviewer_notes`

**解锁的稿句**
- S2 从"证据映射"升级为"剂量-暴露-结局映射"
- 绿茶规则可从 grade D 上调（若找到人源剂量证据）或**明确降级并说明**（若确实没有）
- 消解 R2-1 与 R3-Major 4 的主体

**不做的代价**：较高。绿茶规则是审稿人**点名的具体例子**，只标 grade D 而不补剂量，可能被认为"仍未回应"。

---

## C-4　更大的独立外部数据集

**审稿人原话**
- R3-Major 1：*"...only seven are published case reports, while the remaining 24 are derived from the system's own catalogue. This substantially limits the strength of external validation. **A larger, independently curated dataset is necessary to establish clinical reliability.**"*
- R1-1：*"24 of the 31 registry entries represent registry-scope pairs benchmarked against internal catalog severity rather than independent ground truth."*

**为什么本轮做不了**
已做穷尽检索：对全部 **473 个规则触发组合**做系统 PubMed 检索，只找到 **7 篇**已发表病例报告。**稀疏性在领域本身**，不是检索不力。

**四条可行路径（按性价比排序）**

| 路径 | 做法 | 时间 | 增量 | 难度 |
|---|---|---|---|---|
| **A. 药物警戒信号** | 用 FAERS 公开数据做不成比例分析（PRR/ROR），筛出"食物/草药 × 眼科药"的可疑信号对，作为**第二外部层**（信号检测一致性），不做金标准 | **2–4 周** | 数十至数百对 | 中（需 openFDA 或 FAERS 下载 + 统计脚本） |
| **B. 文献扩窗** | 扩到日/韩/德文文献、学位论文、会议摘要 | 4–6 周 | 预计 +3–10 例 | 低（人力） |
| **C. 中文文献系统检索** | CNKI/万方/维普，检索"药食同源 × 降眼压药"不良事件 | 3–4 周 | 未知（可能 +5–20 例） | 低–中（需账号） |
| **D. 前瞻性收集** | 门诊采集真实食补暴露 + 眼压/不良事件 | **≥12 个月** | 高质量但慢 | 高（需伦理 + 合作门诊） |

**建议**：先做 **A + C**（约 6 周），能同时回应 R3-Major 1 与 R1-1，且不需要伦理审批（公开数据）。

**解锁的稿句**
- 可新增 "second external layer: pharmacovigilance signal concordance (n = N pairs)"
- 局限 (2)(3) 可改写为"外部证据有限但非仅 7 例"
- 若累计到 ≥30 例独立文献病例，可做有功效的比较

**不做的代价**：不能过——但可"承认 + 说明领域稀疏已量化"，这是目前的做法。

---

## C-5　与商业相互作用数据库的比较

**状态：已完成（2026-12-09）**

已使用 Micromedex 2.0（Merative）Drug Interactions 模块，全部 31 个外部验证组合逐对查询完毕：

| 结果 | n |
|---|---|
| 双方均可判定 | 10 |
| 　其中一致 | 4（3 对同向同级，1 对同向但 Micromedex 低一档） |
| 该药在 Micromedex 无 food 维度（可乐定/甘露醇/异山梨醇） | 15 |
| 草药未收录（枸杞/丹参/当归/西红花） | 4 |
| 双方收录但该组合无记录 | 6 |
| 完全无法解析 | 2 |

**纪律执行情况**：全程未把"Micromedex 未收录"计为对方漏检；葡萄柚–他克莫司一例记录了两药查询
无结果、但药物专论 food 栏列为 Major/Good 的假阴性陷阱。

**产物**
- 补充材料 S9：`docs/manuscript_supplementary/S9_commercial_db_comparison.md`
- 逐条结果表：`data_collection/C5_commercial_db_query_sheet_filled.csv`
- 原始查询日志：`data_collection/micromedex_raw/queries_2026-12-08.jsonl`
- 分析说明：`docs/review_2026_12/C5_COMMERCIAL_DB_COMPARISON.md`

**仍未做**：Lexidrug（Lexicomp）与 Natural Medicines 无授权，未比较。稿件已如实写明。

---

## C-5（原始方案，保留备查）

**审稿人原话**
- R3-Major 17：*"Including established drug interaction resources, such as Lexidrug (Lexicomp), Micromedex and Natural Medicines, where relevant interaction coverage is available, would strengthen the clinical relevance of the comparative evaluation."*

**最小可行方案**

| 项 | 要求 |
|---|---|
| 授权 | 机构订阅或试用（**多数医学院图书馆有 Micromedex**） |
| 范围 | 只比较**双方都有收录**的组合，报告覆盖率差异 |
| 关键纪律 | **不把"对方未收录"当作对方漏检**——这是最容易犯的错，会立刻被审稿人抓住 |
| 工作量 | 133 食物 × 62 药物中可映射部分逐对查询，2–3 人周 |

**解锁的稿句**
- 可写 "of the N pairs covered by both systems, agreement was X/N"
- 局限 (8) 可删除或大幅收窄

**不做的代价**：可接受。已明确写"material gap"且不声称优于任何成熟资源。

---

## C-6　伦理委员会认定（调查前未申请审查）

**审稿人原话**
- R3-Minor 13：*"The authors should clarify the basis for ethical approval exemption and the informed consent procedure followed for the clinician advisory survey."*

**实际情况（2026-12-08 更正）**

审稿人要的是"说明豁免依据和知情同意程序"，这两点修回稿已经写了。编辑部从没有说过必须有编号；
此前"必须做，否则投稿系统会卡"是 12-07 的推断，没有依据。

真正的问题是三个事实：

1. 这次医师问卷在调查前**没有**申请伦理审查，也没有书面知情同意。
2. 按《涉及人的生命科学和医学研究伦理审查办法》（国卫科教发〔2023〕4 号）第三条第四项，
   "采用流行病学、社会学、心理学等方法收集、记录…有关人的涉及生命科学和医学问题的…信息数据"的研究
   属于适用范围；匿名和"只是问卷"说明的是风险低，对应的出路是简易审查（第三十一条）或经认定免除审查
   （第三十二条），认定权不在作者。第二十九条还规定期刊刊发时应确认研究经过伦理审查批准。
3. Frontiers 的政策是：豁免研究须在声明中写明理由，并写明"可能要求提供伦理委员会函件"。

所以稿子里原来那句"按医院制度不构成人体研究、无需伦理审批"没有依据，已改为如实陈述事实，
并留了一个待填位等委员会的原文。作者 2026-12-08 决定走伦理审查。

**怎么做**

| 项 | 要求 |
|---|---|
| 向谁申请 | 新疆医科大学第一附属医院伦理委员会（以医院自己的申请表为准） |
| 申请什么 | 一并提交：已完成的问卷（请其认定属于哪种情形）+ 拟开展的资质回访与专家裁定 |
| 材料 | `data_collection/ethics_application_draft_zh.md`（研究方案摘要、已完成的调查、知情同意书模板、追认同意书模板、附件清单） |
| 时间 | 取决于委员会；能否补办、以什么形式补办，需要问委员会办公室 |
| 拿到后 | 把认定原文替换稿件伦理声明和投稿信里的占位，重跑 `scripts/build_manuscript.py` |

**注意**：不得填写尚未签发的编号。草案里带 ⚠ 的五项事实只有你能回答，提交前请逐项核实。

## 附：已备好的工具一览

| 文件 | 用途 |
|---|---|
| `data_collection/C1_reference_adjudication_sheet.csv` | 146 项待裁定表（C-1） |
| `data_collection/C3_rule_evidence_dose_sheet.csv` | 16 条规则剂量证据表（C-3） |
| `data_collection/C5_clinician_credentials_sheet.csv` | 3 位医师资质表（C-2） |
| `scripts/score_adjudication.py` | 填完 C1 后一条命令出数（κ、准确率、Wilson、改变条数） |
| `scripts/build_data_collection_kit.py` | 重建上述表格（若条目有变化） |
| `docs/manuscript_supplementary/severity_rubric.md` | 裁定者用的评级标准（可直接发给专家） |
| `docs/manuscript_supplementary/table_S2_rule_evidence_map.md` | C-3 的起点（已有机制/途径/外推等级） |

## 附：不想做完全部时，最小可行组合

如果只有一个修回周期、资源有限：

1. **要做**：C-6（伦理委员会认定，材料已备好）
2. **强烈建议**：C-2（医师资质，一条消息，消解一条 Major）
3. **若只能再做一项**：C-3 的 4 条优先规则（R2 已点名绿茶，只承认不够）
4. **可只承认**：C-1、C-4、C-5（稿件已如实写明）

回复信已按"做与不做"两种情形写好，无论走哪条路线都不需要重写。

---

## D-1　姜黄规则的证据等级（**已决定：保留 A，2026-12-09 作者确认**）

**决定**：保留 A 级，并在 S2 与回复信中写明该等级不被其自身引文支持。作者理由：下调需改动已冻结的
规则快照，全部评估数字（155 条外部预测、10,835 条总预测）都要重跑，代价不成比例。

**落实位置（三处已自洽，无需再改）**
- `docs/manuscript_supplementary/table_S2_rule_evidence_map.md:184`：*"The grade-A label assigned in
  the shipped catalogue is not supported by this source; **the grade is retained as a catalogue
  attribute and the limitation is stated here**."*
- 回复信 R2-(1) 末句：*"We have kept the grade and state the limitation."*
- S2 汇总表仍将 `turmeric_cyp3a4_immunosuppressant` 列在 A 级（与 shipped catalogue 一致）

**未采纳的选项**：下调到 B/C——会连带改动 §2.2 "两条 D 级、八条 C–D 级"、表 2 该行、S2 汇总表与
回复信 "eight of 16"，且因规则快照变更需重跑全部评估。

**事实基础（供审稿人核查）**：`turmeric_cyp3a4_immunosuppressant` 唯一的引文（Bahramsoltani 2017 综述）
摘要列出的受影响药物是心血管药、抗抑郁药、抗凝药、抗生素、化疗药和抗组胺药，**没有免疫抑制剂**；
并写明只有一项临床试验证实了显著改变、需要更多人体研究。原文已存在 `outputs/s2_evidence/sources/`，
引文逐字核对过。

同类但不需要你决定的更正（已直接写进 S2）：绿茶规则的两篇文献不涉及 P-gp/OATP 且方向相反；
咖啡因有 180 mg 阈值；Au 2016 是病例对照研究。绿茶本来就是 D 级，其余几条不改变等级计数。
