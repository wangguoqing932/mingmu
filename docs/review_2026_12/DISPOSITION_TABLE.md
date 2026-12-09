# 审稿意见逐条处置表（2026-12-06）

> 依据：`docs/review_2026_12/REVIEWER_POINTS.md`（意见原文）
> 处置分类：
> - **A｜改文字即可**：数据已有，改写/加注/加限制语
> - **B｜需新增数据或材料（本轮可做）**：可从冻结产物复算、或可新建补充材料
> - **C｜需新增数据但本轮无法完成**：需新实验/新专家/新语料，须在稿件中明确列为未完成
> - **D｜不能修改，承认局限**：结构性缺陷，只能在稿件中如实披露
>
> 每条给出：现状证据 → 处置 → 落点（文件/节/表/图）

---

## 一、总计

| 类别 | 条数 | 说明 |
|---|---|---|
| A 改文字 | 22 | 全部本轮完成 |
| B 需补数据（本轮可做） | 13 | 从冻结产物复算或新建补充材料，全部本轮完成 |
| C 需补数据（本轮做不了） | 5 | 列入"新增数据需求清单"，稿件中明确标注未完成 |
| D 承认局限 | 7 | 改写为限定表述并在结果旁就地披露 |

---

## 二、Reviewer 1（12 条）

### R1-1　"external validation" 框架（24/31 是注册表范围对）
- 现状：题目已改为中性表述（"rule-based food–drug interaction screening in glaucoma"），无 "external validation"；但**关键词仍含 "external validation"**（manuscript.en.md:16），摘要末句"complete safety behaviour on real literature data"过强。
- 处置：**A**。删关键词 external validation（改 "catalogue conformance"）；摘要与结论把"external series"统一改为"external in-registry series (7 literature cases + 24 catalogue-consistency pairs)"。
- 落点：Abstract、Keywords、§5 Conclusions、题名保持不变。

### R1-2　参考标准的构建与不确定性未在方法中说明（DECIDE-AI）
- 现状：参考标准构建散落在 §2.5/§2.7/§3.8，未集中；不确定性只有 7/7 退化区间一句。
- 处置：**B**。新增 §2.5.1 "Reference standard: construction and uncertainty"（三级来源分级、每级标签语义、不确定性度量：Wilson 区间 + 一致性 κ + 注释者不一致计数），并新增补充材料 **S3 参考标准构建与不确定性**（逐条 31 项的来源类型/证据强度/是否可外部核验）。
- 落点：Methods 新小节、Table 3 增列、Supp S3。

### R1-3　3.7–3.9、表 3、表 5 需标注 "catalogue-derived reference, not externally verified"
- 现状：表 3 有 role 列但无显式标注语；表 5 只在脚注提一句。
- 处置：**A+B**。表 3 增 "Reference provenance" 列（literature-derived / catalogue-derived / label-absence / expected-UNKNOWN）；表 5 每个 layer 行加 † ‡ 标记并在脚注定义；§3.7–3.9 每段首句点明该节参考来源。
- 落点：table3_validation.md、table5_performance.md、Results 3.7–3.9。

### R1-4　中文语料仅题录级，限制了检索型基线的可比性
- 现状：§2.3 有一句"Chinese-language records are bibliographic-level (titles; abstract backfill pending)"；§3.4/3.8 对比基线时未再提醒。
- 处置：**A**。§2.3 扩写为明确计数（62 CNKI + 13 VIP = 75/225 块 = 33.3% 为题录级，其中正文=标题重复两遍），并在 §3.4、§3.8 每次给基线数字处加同句提醒。
- 落点：Methods 2.3、Results 3.4/3.8、Table 5 脚注、Figure 2/5 图注。

### R1-5　§3.8 需明示"检索基线偏低是语料约束，不是方法劣势"
- 现状：无此句。
- 处置：**A**。在 §3.8 registry-scope 段与文献病例段各加一句 fairness caveat，明确"asymmetric benchmarking"（规则层与检索层信息集不同：规则层直接持有目录严重度，检索层只能从题录级语料中读）。
- 落点：Results 3.8、Discussion 局限 (3)。

### R1-6　不得把 0.082 ECE 当作运行性改进写进摘要
- 现状：摘要写 "Raw calibration error was 0.680 and fell to 0.082 after cross-validated logistic recalibration."——确实像改进。
- 处置：**A**。摘要改为"reporting-only recalibration of an archived model; not deployed"，并移出 Results 主句改为括注；摘要不再出现 0.082 作为成绩。
- 落点：Abstract、§3.7、§4 局限 (4)、Conclusions。

### R1-7　说明 isotonic 撤回原因与 0.680 的成因（粗四档序数）
- 现状：§3.7 有一句"isotonic collapsed the four-level confidence ladder into two near-unity constants"；**但"粗四档"表述与代码不符**。
- 核查结果：置信度实为**连续值**（`risk_rules.assess` 五因子连续加权，`SEVERITY_STRENGTH` 0.5/0.3/0.1 × 因子和），实测 19 个不同取值、范围 0.000–0.477，**不是四档序数**。
- 处置：**A（改错）**。删"coarse four-level ordinal"，改为"a continuous but ceiling-limited score (observed range 0.00–0.48, because severity strength caps the product)"；并给出 ECE 分解证据：bin0（conf≈0.016，n=630）贡献 0.489/0.686 = 71% 的 ECE，根因是**零信号对的置信度恒为 0 而该子集准确率 1.00**（525 条 intval 无信号项全部正确），即 ECE 主要由"无信号对被迫带 0 置信度"这一构造导致，而非概率尺度失真。
- 落点：§3.7 重写、局限 (4)、Supp S4 校准说明。

### R1-8　明确"校準未部署、未用于临床决策"
- 现状：§3.7 末句"both exports are archived with a clinical-use prohibition"；摘要未提。
- 处置：**A**。§3.7 首句与末句各加一次；摘要加半句；§4 结局段再加一次。
- 落点：Abstract、3.7、4。

### R1-9　量化/描述"分级与检索解耦"如何使图检索故障不影响判级
- 现状：只有一句定性"graph retrieval supplies evidence text rather than grades"。
- 核查结果（本轮新增计算）：155 条外部预测中，`rule level == level_before_arbiter` **155/155**；图检索配额为空（kg=0）的 55 条预测准确率 0.855，填满 2 槽的 100 条为 0.900；kg=0 子集中仍有 8 条被仲裁改动，说明**仲裁仍可动作，但规则判级不依赖图**。
- 处置：**B（新增数据，已算）**。§2.3 与 §3.4 各加一段量化说明：规则分级函数不接收检索结果作为输入（代码层：`assess(signals, evidence)` 的 `risk_level` 只由 signals 决定，evidence 只进 `confidence`），并给出上述 155/155 与 0.855/0.900 数字；补充材料 S5 给出解耦的代码级证据（函数签名与字段依赖）。
- 落点：Methods 2.3、Results 3.4、Supp S5。

### R1-10　16 条规则层与 225 条证据块的边界
- 现状：§2.2/§2.3 分别描述，无显式边界陈述；无"规则可覆盖多少组合"的量。
- 核查结果（本轮新增计算）：规则可触达 **473/8,246** 个注册表内组合（5.7%）；无规则触达的 7,773 对在系统内恒为 LOW 且置信度 0。
- 处置：**B（新增数据，已算）**。新增 §2.2 末段"Grading/provenance boundary"：规则层决定 level（16 规则 × 473 可触达组合），证据层只决定 rationale/evidence 与 confidence；给出 473/8,246 与"未触达组合 = 引擎零信号 = LOW + confidence 0（不是'已评估为安全'）"。并在 §3.3 阴性对照处点明 186 条阴性对照 **全部 930 条预测均为引擎零信号**，故特异度 1.00 是构造性结果。
- 落点：Methods 2.2、Results 3.3、Table 1 脚注、Supp S2。

### R1-11　摘要/结论的泛化表述与结果范围不匹配
- 现状：摘要末"gave complete safety behaviour on real literature data"；结论"was complete on two independent literature layers"。
- 处置：**A**。改为"within the evaluated layers"；结论删"complete"，改"no out-of-scope gradings and no alerts on the 186 matched negative controls in this evaluation"。
- 落点：Abstract、Conclusions、Discussion 首段。

### R1-12　局限须就地出现在对应表格与结果解读旁
- 现状：局限集中在 §4 一段。
- 处置：**A**。在 Table 3/5/6 脚注、Figure 2/3/5 图注、§3.1/3.3/3.7/3.8 段末各加"Limitation (cross-ref §4)"短句。
- 落点：三张表 + 三张图注 + 四节。

---

## 三、Reviewer 2（8 条）

### R2-1　逐条规则的证据需细查（绿茶转运体规则引的是小鼠/细胞肾脏保护研究）
- 核查结果：附录 A 中 `green_tea_juice_pgp_oatp` 两条引文确为 (a) "Antiproteinuric Effects of Green Tea Extract on Tacrolimus-Induced Nephrotoxicity in **Mice**"（Transplant Proc 2015）、(b) "Protective effect of green tea extract and tea polyphenols against FK506-induced cytotoxicity"（**细胞**，Basic Clin Pharmacol Toxicol 2006）。两条都不是转运体机制或临床严重度证据。规则严重度为 medium，该规则在当前注册表下有 6 个可触达组合（3 食物 × 2 药物）；**在 31 项外部系列中触发 1 例**——西柚 × 他克莫司（PMID 31231823），5 个种子全部触发，判级前 MEDIUM、仲裁升至 HIGH（2026-12-09 更正；旧稿曾误记为“0 次触发”）。
- 处置：**B（本轮可做的部分）+ D（不能做的部分）**。
  - B：新建补充材料 **S2 规则-证据映射表**：16 条规则 × (机制主张 / 直接证据类型 / 物种与给药途径 / 剂量 / 是否眼科给药 / 外推等级 / 缺口)；对绿茶规则**显式降级**为"mechanistic, indirect (murine/cell), extrapolation not established"，并把规则严重度依据改写为"P-gp/OATP 调节的一般机制 + 免疫抑制剂 NTI 语境"，不再声称肾脏保护研究支持其临床机制。
  - D：无法补做的是"逐条规则的剂量-暴露-临床结局"证据链——需要系统性剂量-反应文献综述与专家评级，列入新增数据清单（C-1）。
- 落点：Supp S2（新）、Table 2 增 "evidence_directness" 列、§2.2、§4 局限。

### R2-2　参考级别未定论（18/21 临床判断低于所赋级别）
- 核查结果：18/21 与稿件一致（§3.9）。三名医师 vs 文献级：3 exact、18 below、0 above。
- 处置：**A + D**。§3.9 明确写"the disagreement does not adjudicate which side is correct"（已有），加强为：给出"若以医师判断为准，系统在 21 条文献项上的准确率会降到 X"的**敏感性分析**（可算），并把"独立眼科/药理仲裁"列入 C-2。
- 落点：§3.9 增敏感性分析段、Supp S6（医师判断作为替代参考的敏感性分析）。

### R2-3　7 例证据有限；姜黄-他克莫司属修复案例；需区间；"complete safety behaviour" 不成立
- 核查结果：7/7 的 bootstrap 区间退化 [1,1]；Wilson 95% CI 为 0.646–1.000（7/7），6 例剔除姜黄后为 6/6，Wilson 0.610–1.000。剔除姜黄后 30 条预测准确率 0.900、under-warning 3/30 (0.100)。
- 处置：**B（补区间与剔除分析）+ A（改措辞）**。
  - B：全部小样本比例改用 **Wilson 区间**（替代退化的 bootstrap），新增"excluding the remediation case"分析（6/6，0.900，3/30）。
  - A：全文删除 "complete safety behaviour"（摘要、§3.2、§4、§5 共 4 处），改为"no out-of-scope grading in the 115-case rejection layer"。
- 落点：Abstract、3.2、3.5、3.8、4、5、Supp S3。

### R2-4　35/133 有机制旗标；未挂旗组合如何与真正低风险区分
- 核查结果：35/133 食物有 flags（26.3%）；62/62 药物有 flags；规则可触达 473/8,246 对（5.7%）。
- 处置：**B（量化）+ D（承认）**。§2.2/§3.3 明确"未挂旗 = 未编码机制 = 系统返回 LOW 且 confidence 0，这不是'已评估为低风险'，而是'未评估'"；在报告层（`report.py`）已有"范围外条目"警示，但**注册表内未挂旗对没有对等警示**——这是一个真实缺陷，处置为：**在稿件中如实披露**，并把"为未挂旗对增加'未评估'标签"列入本轮**代码改动**（见 B-1）。
- 落点：Methods 2.2、Results 3.3、§4 局限、Supp S2、代码改动。

### R2-5　LLM 改动 26/155（含 11 条 MEDIUM→LOW），与"explanatory not decisive"矛盾
- 核查结果：26/155 改动 = helps 9 / harms 17；分解：(medium→low) 11、(medium→high) 9、(high→medium) 6；lit7 中 helps 9 harms 2，reg24 中 helps 0 harms 15。
- 处置：**B（新增分解数据）+ A（改写架构表述）**。
  - A：删"never deciding"/"explanatory rather than decisive"，改为"the arbiter holds a bounded ±1 revision authority; grading authority (the rule-derived level) is never recomputed from evidence, but the emitted level can be revised by one grade"。
  - B：在 §3.4/§3.8 给出 helps/harms 分解（本轮已算），并明确"在 24 条目录一致性对上，仲裁的 15 次改动全部为 harm（因为参考即目录），这也是我们不以该子集论证仲裁价值的原因"。
- 落点：Abstract、§1、§2.4、§3.4、§3.8、§4、Figure 3 图注。

### R2-6　目录派生目标天然偏向有规则的方法；拒识测试偏向有注册表门的方法；应保留为一致性/组件测试
- 处置：**A**。在 §2.5、§3.4、§3.8 与 Table 6 脚注统一措辞："catalogue-consistency test (conformance), not comparative efficacy"；删去任何"comparative clinical safety"表述（核查：现稿无此直接表述，但 §3.3/§3.2 的"simultaneously achieves"句需软化）。
- 落点：§2.5、§3.2、§3.3、§3.8、Table 6 脚注。

### R2-7　需审稿人可访问的冻结产物（规则/病例来源/提示词/预测/评分代码 + 版本清单）；旧图索引与题录级中文记录对仲裁证据的影响
- 处置：**B**。新建 `reviewer_package/`：
  - `rules/rules.yaml`（+ 两个快照）、`rules/rule_citations.csv`
  - `prompts/arbiter_system.txt`、`prompts/arbiter_user_template.txt`、`prompts/annotator_system.txt`
  - `predictions/`（inscope31_full_multirun.jsonl、inscope31_baselines.jsonl、baseline_predictions.jsonl）
  - `scoring/`（本次一致性审计脚本 + 指标脚本）
  - `cases/`（31 项 + 115 + 186 的脱敏清单含 PMID）
  - `MANIFEST.md`（版本表 + SHA-256 + 复现命令）
  - 明确"旧图索引（v2.2 快照构建）与题录级中文块"对仲裁上下文的影响：图块只进证据槽、不入判级（155/155 证据）。
- 落点：新目录 + Supp S7 + Data availability 改写。

### R2-8　报告不一致：0.086 与"one"矛盾；表 4 30 行 vs 正文 29；五张图号与图注不符
- 核查结果（本轮逐项复算）：
  - **0.086 = 3/35，不是 1/35**。正文"one under-warning in 35 predictions (0.086)"是错的：35 条预测中有 3 条 under-warning（`inscope_27453705` seed42 medium→low；`inscope_10994537` seed456 high→medium；`inscope_30881279` seed1024 high→medium）。内部一致性层的 6.4% = 15/233 正确。
  - **表 4 = 30 行**：intval 29 行 + registry-scope 1 行；正文"All 29 discordant items … are dissected in Table 4"与表 4 的 30 行不符——正确表述应为"29 intval discordances + the 1 registry-scope discordance = 30 rows"。
  - **图号**：图像内部**无 Figure N 标签**（SVG 文本提取确认），编号只存在于图注与文件名；投稿系统 DisplaySequence 曾错位（历史记录）。处置：在图内加 "Figure N" 角标，并给出一一映射表。
- 落点：§3.8 数字修正、Table 4 标题与脚注、五张图加角标、Figure legends 增映射表。

---

## 四、Reviewer 3（Major 1–13,17–20；Minor 1,2,3,4,8,9,10,12,13,15）

### M1　31 项中仅 7 例文献、24 项目录派生，外部验证强度不足；需更大独立数据集
- 处置：**A（改框架）+ D（承认）**。全文已按 7+24 分报；进一步把"external validation"从关键词删除，摘要明确"no independent external validation cohort exists; the 7-case series is reported as a case series"。更大数据集列 C-3（需新建独立队列）。
- 落点：Abstract、Keywords、§3.5、§4 局限 (2)、§5。

### M2　参考标准未经多学科专家小组独立验证
- 处置：**D**。无法完成（需真实专家小组 + 伦理 + 时间）。稿件改写为"the reference standard is provisional and has not been adjudicated by a multidisciplinary panel; we report it as such and do not interpret agreement as clinical accuracy"。
- 落点：§2.5.1、§2.7、§3.9、§4 局限 (2)、Supp S3 首段。

### M3　姜黄-他克莫司应归为开发/修复案例而非独立验证
- 核查结果：剔除后 6/6、30 条预测 0.900、under 3/30。
- 处置：**B（新增剔除分析）+ A（改分类）**。§3.8 明确"development case (used for remediation), reported as part of the failure record, excluded from the independent subset in the sensitivity analysis"。
- 落点：§3.5、§3.8、Table 3 增 "remediation case" 标记、Supp S3。

### M4　多条规则把一般药理机制外推到具体食物-药物组合
- 处置：**B（S2 映射表）+ D**。同 R2-1；S2 为 16 条规则逐条给出"直接证据 / 间接证据 / 外推等级(A–D)"。
- 落点：Supp S2、Table 2 增列、§2.2。

### M5　局部眼科与全身给药需区分；口服 PK/PD 不能自动外推到局部
- 核查结果：注册表已有给药途径语义：`beta_blocker_topical_systemic_absorption`、`carbonic_anhydrase_inhibitor (口服/IV)`、`oral_absorption_sensitive`、`osmotic_agent (IV/口服)`。但稿件未系统说明外推规则。
- 处置：**B（新增机制外推规则表）+ A**。S2 增"route_basis"列：每条规则标注其给药途径前提（如 `grapefruit_cyp3a4_oral_bb` 明确要求 **oral** β-blocker，故在局部 β 阻滞剂上**休眠**——这正好是审稿人担心的外推，系统实际未做）；`tannin_chelation_oral` 要求 `oral_absorption_sensitive`。§2.2 增一段"Route discipline"。
- 落点：Methods 2.2、Supp S2。

### M6　咖啡因/酒精/快速饮水可能反映食物-疾病（升眼压）而非食物-药物相互作用
- 核查结果：`caffeine_iop_monitoring`、`alcohol_iop_fluctuation`、`water_loading_iop_transient` 三条规则 risk_type 均为 `pharmacodynamic_iop` / `physiological_iop`，机制是"干扰降眼压疗效监测/评估"，本质是**食物对眼压这一疾病终点的生理效应**，不是与药物的 PK/PD 相互作用。
- 处置：**A（改分类）+ B（新增规则类型标注）**。Table 2 增 `interaction_class` 列：`food–drug` vs `food–disease (IOP)`；正文明确 3/16 条属后者，并说明保留理由（在筛查语境下仍需提示，但不声称药物相互作用）与局限（不能与真正 FDI 同等看待）。
- 落点：Table 2、Methods 2.2、Supp S2、§4 局限。

### M7　HIGH/MEDIUM/LOW/UNKNOWN 判级标准需澄清；严重度应与证据强度分离
- 核查结果：现规则严重度是**专家设定的固定值**（rules.yaml `severity`），证据只影响 confidence，不影响 level——即"严重度与证据强度已分离"。但稿件未说明判级标准（临床后果/发生概率/证据质量/剂量/疗程/患者因素六要素）。
- 处置：**B（新补充材料）+ A**。新建 **S8 严重度分级细则**：给出 HIGH/MEDIUM/LOW/UNKNOWN 的操作性定义、六要素如何映射、患者因素升级表、以及"严重度 ≠ 证据强度"的显式声明；Table 2 增 "severity_basis" 列。
- 落点：Supp S8（新）、Methods 2.2、Table 2、Minor 4。

### M8　说明书无相互作用不等于无相互作用；100% 特异度需谨慎
- 处置：**A**。§3.3 增句："absence of a label statement is not evidence of absence; the 186 negative controls are label-absence matched and therefore test alert discipline, not pharmacological safety."
- 落点：§3.3、Table 5 脚注、§4 局限。

### M9　100% 拒识只证明规则合规；"complete safety behaviour"/"zero false reassurance" 应限定在已评估数据集
- 处置：**A**。全文替换（4 处），改为"within the 115-case rejection layer, no out-of-scope query received a graded answer"。
- 落点：Abstract、§3.2、§4、§5。

### M10　规则引擎内部一致性(92.7%)与高危敏感度(88.7%)都高于完整系统(87.6%/81.1%)，需更强理由允许 LLM 改判
- 核查结果：intval rule_only 0.927/0.887 vs full 0.862/0.811（Table 6）；外部 lit7 rule_only 5/7 vs full 7/7（helps 9 harms 2）；reg24 rule_only 24/24 vs full 23/24（harms 15）。
- 处置：**B（权衡分析）+ A（承认）**。新增 §3.4 段落给出"arbiter net effect"三行表：intval −6.5 点、lit7 +2 例（n=7 不可检验）、reg24 −1 例（15 次改动全为 harm）。结论改为："on the present evidence the arbiter's net effect is negative on catalogue-consistent grading and unresolvable on literature cases; we therefore report the rule-only configuration as the deployable default and the arbiter as an optional, evaluated-but-not-justified layer"——**这是一个重要立场转变**，需在 §4 与 §5 同步。
- 落点：§3.4、§3.8、§4、§5、Table 6 增 rule-only vs full 对照行、Abstract（一句）。

### M11　133 食物仅 35 挂旗、16 条规则，覆盖不足的临床含义
- 核查结果：473/8,246（5.7%）组合可触达；未触达 = LOW + confidence 0。
- 处置：**B（量化）+ A（讨论）**。§4 局限新增一条"coverage"：给出 5.7%、35/133、以及"未触达 ≠ 低风险"的明确定义；§3.3 同步。
- 落点：§3.3、§4 局限、Table 1 脚注、Supp S2。

### M12　仅 3 名医师、作者推荐招募；资质/经验/专科/招募/选择偏倚需说明
- 核查结果：`data/expert_consult_responses/*.json` 中仅存 "name/role: 临床医师"，**无职称、年限、专科、机构**；provenance 为"作者纯文本回传"。
- 处置：**A（如实披露）+ C（无法补）**。§2.8 明确写出："no demographic, seniority, specialty or institutional data were retained by design (anonymity), so we cannot characterise the panel beyond 'three licensed clinicians'; recruitment was by author referral, a convenience sample with unknown selection bias." 并把"补采资质信息"列入 C-4（需重新征询，涉及匿名承诺变更）。
- 落点：§2.8、§3.9、§4 局限 (2)、Supp S6。

### M13　18/21 低于文献级，需正式专家裁定而非描述性报告
- 处置：同 R2-2。**A（敏感性分析）+ D（承认无裁定）**。
- 落点：§3.9、Supp S6。

### M17　应与 Lexidrug/Micromedex/Natural Medicines 等成熟资源比较
- 处置：**B（部分完成，2026-12-09 更新）**。已使用 Micromedex 2.0 对全部 31 个外部验证组合逐对查询；其中 9 对双方均可判定，一致 3/9。其余 22 对是覆盖事实（15 对该药在 Micromedex 无 food 维度、5 对草药未收录、2 对不可解析），不作为分歧计入。Lexidrug/Lexicomp 与 Natural Medicines 仍无访问。
- 稿件处置：**A**——§4 局限 (8) 改为如实报告部分比较及其局限，仍写"material gap in establishing comparative clinical value"且不声称优于任何成熟资源；新增补充材料 S9 给出 31 对逐条结果与可比性分类。
- 落点：§4 局限 (8)、§5、回复信 M17、补充材料 S9、C5 结果表与原始查询日志。

### M18　新颖性检索仅 PubMed，需扩展数据库与术语
- 处置：**B（本轮可做，已验证连通性）**。扩检 Europe PMC + Crossref + PubMed，术语扩为 food-drug/herb-drug/dietary supplement-drug/ocular/ophthalmic/glaucoma/CDS；结果写入 **S9 扩展检索方案**（含检索式、命中数、日期、逐条判定）。
- 落点：Supp S9（新）、§1 改写、Supp search_protocol.md 更新。

### M19　无公开仓库 + 网关退役，影响可复现；需提供源码/规则/数据/提示词/冻结预测
- 处置：**B**。同 R2-7，`reviewer_package/` + MANIFEST。仓库仍不公开（作者未授权），但包内提供全部关键产物；Data availability 改写为"frozen artefacts supplied as a reviewer package; a public deposit will follow acceptance"。
- 落点：reviewer_package/、Data availability、Supp S7。

### M20　应定位为初步研究原型而非已验证临床工具
- 处置：**A**。题名加 "a preliminary evaluation"（或副标题），摘要/结论首末句改为 "research prototype"。
- 落点：题名、Abstract、§5。

### Minor 1　题名改为 "preliminary safety-focused evaluation"
- 处置：**A**。题名改为："Mingmu: a rule-based food–drug interaction screening prototype for glaucoma pharmacotherapy — a preliminary safety-focused evaluation"。
- 落点：题名（sections 与 assemble_manuscript.py 的 title 常量、docx 生成）。

### Minor 2　摘要区分内部一致性 / 目录符合性 / 独立外部验证
- 处置：**A**。摘要 Results 改为三分句结构，显式命名三类证据。
- 落点：Abstract。

### Minor 3　引言补 FDI/HDI/临床药学/药物警戒文献
- 处置：**B（已用 Crossref 核验 8 条候选）**。新增 5–7 条经核验的引文（food-drug mechanisms、grapefruit clinical、herb-drug SR、CDS alert override、CDS success factors），扩写引言第一段与新增一段"clinical pharmacy & pharmacovigilance context"。
- 落点：§1、References、citation_pool.json。

### Minor 4　定义严重度类别与患者因素升级理由
- 处置：**B**。同 M7（S8）。
- 落点：Supp S8、Methods 2.2。

### Minor 8　TRIPOD+AI 补充材料与正文 ECE 不一致
- 核查结果：`tripod_decide_checklist.md` 写 "ECE 0.521 reported as unresolved"，正文写 0.680/0.082。**确为不一致**（0.521 是 v2.3 旧值）。
- 处置：**A（改错）**。补充材料更新为 0.680（raw）/0.082（archived recalibration），并注明 0.521 为 v2.3 历史值、已废弃。
- 落点：tripod_decide_checklist.md、Supp。

### Minor 9　补充材料中文内容需译英
- 核查结果：`questionnaire_items_responses.csv` 的 `group_or_scenario` 列为中文题干；`questionnaire_transparency_S.md` 含中文；附录 A 表头有中文"（规则引文附表）"。
- 处置：**B**。问卷条目译英（新增 `questionnaire_items_responses.en.csv`，保留原文件为原始记录）；transparency 文件出英文本；附录 A 表头去中文。
- 落点：outputs/submission/supplementary/*、Appendix A、Supp。

### Minor 10　讨论冗长重复，需精简
- 处置：**A**。§4 由 5 个加粗小节压到 4 个，删重复的"7/7 不可检验"三次复述（保留一次 + 交叉引用），目标减 20%。
- 落点：§4。

### Minor 12　参考文献完整性/准确性/格式
- 核查结果：现 7 条，全部有 DOI；[3] McNemar 1947 的 DOI 10.1007/bf02295996 需复核大小写格式。新增引文将全部经 Crossref 核验。
- 处置：**B**。逐条 Crossref 复核 + 新增引文核验 + 统一格式（Vancouver-ish，与 Frontiers 要求一致）。
- 落点：References。

### Minor 13　伦理豁免依据与知情同意程序
- 核查结果：`docs/Manuscript_Ethics_Statement.en.md` 明确"determination no. [AUTHOR TO COMPLETE]"——**批件号仍缺**。
- 处置：**A（写清依据）+ C（批件号需作者提供）**。§Ethics 写清：(i) 无患者数据；(ii) 医师问卷为匿名专业判断调查、非人体受试者研究；(iii) 依机构政策豁免；(iv) 参与即知情（口头告知 + 自愿提交，无书面同意，因不留可识别信息）。批件号列为待作者补填（C-6）。
- 落点：Ethics statement、回复信。

### Minor 15　结论避免夸大
- 处置：**A**。同 R1-11/M20。
- 落点：§5。

---

## 五、需新增数据但本轮无法完成（须在稿件中明确列为未完成）

| 编号 | 需求 | 来源意见 | 为何本轮做不了 | 稿件处置 |
|---|---|---|---|---|
| C-1 | 逐条规则的剂量-暴露-临床结局证据链（系统综述 + 专家评级） | R2-1, R3-M4 | 需 16 条规则各做一次聚焦系统综述（含剂量/给药途径/人群），工作量与研究周期不允许 | S2 给出"直接证据/间接证据/外推等级"，明确标注 11/16 条仅有间接证据 |
| C-2 | 独立眼科+药理多学科专家裁定参考标准（含明确评级标准、κ≥0.7） | R2-2, R3-M2/M13 | 需伦理审批、专家招募与报酬、双轮 Delphi，非本轮可完成 | §2.5.1/§4 明确"no adjudicated reference standard exists" |
| C-3 | 更大独立外部数据集（非目录派生） | R3-M1 | 需新建独立队列（前瞻或外部登记数据），无数据源授权 | §3.5/§4 明确"no independent external cohort; 7 cases only" |
| C-4 | 三名医师的资质/年限/专科/机构信息 | R3-M12 | 采集时按匿名承诺未留存，补采需重新征询且可能违反原匿名约定 | §2.8 如实披露"not retained by design"，列为 limitation |
| C-5 | 与 Lexicomp/Micromedex/Natural Medicines 的系统比较 | R3-M17 | **已部分完成（2026-12-09）**：Micromedex 已可访问并查完 31 对；9 对可比、3/9 一致；其余 22 对为覆盖缺口。Lexicomp/Natural Medicines 仍无访问 | §4 如实报告部分比较，仍标 material gap，不声称优于任何成熟资源；新增 S9 |
| C-6 | 伦理豁免批件号 | R3-minor13 | 需作者向机构申请出具 | Ethics 节保留依据说明，批件号标 [to be inserted by authors] |

> 注：C-1/C-2/C-3 是审稿人最核心的三项要求，本轮只能"如实承认 + 缩小主张"，不能"补做"。

---

## 六、必须修改的事实性错误（本轮自查发现，非审稿人指出）

| # | 错误 | 证据 | 修正 |
|---|---|---|---|
| E-1 | §3.8 "one under-warning in 35 predictions (0.086)" | 实为 3/35 = 0.086 | 改为 "three under-warnings in 35 predictions (0.086)" |
| E-2 | §3.1 "All 29 discordant items … in Table 4" | 表 4 有 30 行（29 intval + 1 registry） | 改为 "29 intval discordances plus the single registry-scope discordance (30 rows)" |
| E-3 | §3.7 "coarse four-level ordinal" 置信度 | 代码为连续五因子加权，实测 19 个取值 0.000–0.477 | 改为连续但上限受限（0–0.48） |
| E-4 | TRIPOD 附表 ECE 0.521 | 与正文 0.680 不一致（0.521 为 v2.3 旧值） | 更新为 0.680 / 0.082 |
| E-5 | 关键词 "external validation" | 与全文框架矛盾 | 删除 |
| E-6 | §3.2 "Together with the negative controls, this is the external validation of the system's safety behaviour" | 拒识层非外部验证 | 改为 "a component (conformance) test of the scope gate" |
| E-7 | 阴性对照特异度 1.00 未说明 | 930/930 预测均为引擎零信号（构造性） | 明确"by construction (zero rule signals)" |
| E-8 | 图内无 Figure 编号 | SVG 文本提取无 "Figure N" | 图内加角标 + 图注映射表 |
