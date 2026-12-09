# 修订基线（所有改写子代理必读）

> 本文件是**唯一**改写依据。任何与本文件冲突的既有文字，一律以本文件为准。
> 数字的唯一来源：`docs/review_2026_12/CANONICAL_NUMBERS.md`（及同名 .json）。
> **CANONICAL_NUMBERS.md 之外不得新增任何经验数字。**

---

## 0. 本轮改写的三句话总纲

1. **降框架**：从"外部验证"降为"preliminary safety-focused evaluation + 组件/一致性测试"。
2. **就地披露**：每张表、每节结果旁边写清"这个参考值是什么、不能支持什么"。
3. **主动认账**：无法补的数据（专家裁定、独立队列、商业数据库、医师资质、伦理批号）逐条写明"未做、为什么、影响什么"。

---

## 1. 必须逐字使用的关键措辞

| 场景 | 用 | 不用 |
|---|---|---|
| 31 项中的 24 项 | `catalogue-consistency pairs (catalogue-derived reference, not externally verified)` | external validation |
| 7 例文献 | `literature-derived case series (n = 7), provisional reference` | validated cohort |
| 阴性对照特异度 | `specificity 1.00 by construction (zero rule signals in all 930 predictions)` | perfect specificity |
| 拒识层 | `component (conformance) test of the scope gate` | external validation of safety |
| 校准 | `archived for reporting only; not deployed and not used in any clinical decision` | improved calibration |
| 仲裁器 | `a bounded ±1 revision authority; it does not recompute the rule-derived grade` | explanatory rather than decisive / never deciding |
| 结论强度 | `within the evaluated layers` / `in this evaluation` | complete safety behaviour / zero false reassurance |
| 基线比较 | `under asymmetric benchmarking: the rule layer holds catalogue severity, retrieval sees only a bibliographic-level corpus` | baseline underperformance |

**全文禁用词（gate 会检查）**：
`complete safety behaviour`、`complete safety`、`zero false reassurance`、`never deciding`、
`explanatory rather than decisive`、`external validation`、`coarse four-level ordinal`、
`beats every baseline`

---

## 2. 必须写入的六组新数字（全部来自 CANONICAL_NUMBERS）

### 2.1 外部系列三视图（含 Wilson 区间，替代退化 bootstrap）

| 子集 | 预测 | 正确 | 准确率 | 病例多数决 | Wilson 95% |
|---|---|---|---|---|---|
| 7 例文献 | 35 | 32 | 0.914 | 7/7 | 0.646–1.000 |
| 6 例（剔除姜黄） | 30 | 27 | 0.900 | 6/6 | 0.610–1.000 |
| 24 对目录 | 120 | 105 | 0.875 | 23/24 | 0.798–0.993 |
| 31 项混合 | 155 | 137 | 0.884 | 30/31 | 0.838–0.994 |

漏警：7 例 **3/35（0.086）**；6 例 3/30（0.100）；24 对 15/120（0.125）；31 项 18/155（0.116）。
**禁止出现 "one under-warning … 0.086"。**

### 2.2 仲裁器净效应（相对规则层）——这是 R2-5 / R3-M10 的核心证据

| 子集 | 改动 | 有益 | 有害 | 转移分布 |
|---|---|---|---|---|
| 7 例文献 | 11 | 9 | 2 | medium→high 9、high→medium 1、medium→low 1 |
| 24 对目录 | 15 | **0** | **15** | high→medium 5、medium→low 10 |
| 31 项合计 | 26 | 9 | 17 | high→medium 6、medium→high 9、medium→low 11 |

必须写出：**在 24 对目录一致性对上，仲裁的 15 次改动全部有害**（因为参考就是目录）。
由此得出的立场（必须写入 §3.4、§4、§5 与摘要一句）：
规则层是**可部署默认配置**；仲裁器是**已评估但当前证据不足以证明净收益的可选层**。

### 2.3 判级与检索解耦（R1-9）

- `rule_only` 输出 == `level_before_arbiter`：**155/155**（全量外部预测，逐条相同）
- 图检索配额为空（kg=0）：55 条预测，准确率 0.855
- 图检索填满 2 槽：100 条预测，准确率 0.900
- kg=0 时仲裁仍改动 8 条 → **说明仲裁可动作，但规则判级不依赖图**
- 代码层事实：`assess(signals, evidence)` 的 `risk_level` 只由 signals 决定，evidence 只进 `confidence`

### 2.4 覆盖率（R2-4 / R3-M11）

- 食物/草药 133 条，**35 条**有机制旗标（26.3%）；药物 62 条，62 条有旗标
- 16 条规则可触达 **473 / 8,246** 个注册表内组合（5.7%）
- 未触达组合 = 引擎零信号 = LOW 且 confidence 0 → **这是"未评估"，不是"已评估为低风险"**

### 2.5 校准（R1-6/7/8）

- 原始 ECE（10 桶，中点约定）= **0.680**
- 置信度是**连续量**：19 个不同取值，范围 0.000–0.477（不是四档序数）
- **ECE 分解**：置信度为 0 的 525 条预测准确率 1.000，贡献 **69.2%** 的 ECE；
  剔除后 ECE = **0.458**
- 存档逻辑回归 0.082：**仅报告用，未部署**
- isotonic 撤回原因：在离散置信度上退化为两个近 1 常数（常数预测器伪影），ECE 0.027 无信息量

### 2.6 医师面板敏感性分析（R2-2 / R3-M13）

- 7 条文献项 × 3 医师 = 21 次判断：恰等 **3**、低于文献级 **18**、高于 **0**
- 若以医师多数判断为参考，系统在 7 条文献项上吻合 **1/7**（1 项并列）
- 三医师对多数项目判断为 LOW/MEDIUM，而文献级为 HIGH → 分歧是双向可能，不能裁定谁对
- 三名医师**未留存职称、年限、专科、机构**（按匿名承诺），只能写"three licensed clinicians"

### 2.7 已发现的事实性错误（必须改）

| 位置 | 现文 | 应为 |
|---|---|---|
| §3.8 | `one under-warning in 35 predictions (0.086)` | `three under-warnings in 35 predictions (0.086)` |
| §3.1 | `All 29 discordant items … in Table 4` | 表 4 共 30 行 = 29 条 intval + 1 条 registry-scope |
| §3.7 / 局限 | `coarse four-level ordinal` | 连续量 0.000–0.477，19 个取值 |
| §3.8 / 图 3 注 | `0.807–0.935` | **0.806–0.935** |
| 关键词 | `external validation` | 删除 |
| §3.2 | `this is the external validation of the system's safety behaviour` | `a component (conformance) test of the scope gate` |
| TRIPOD 附表 | ECE 0.521 | 0.680（0.521 是 v2.3 旧值） |

---

## 3. 各文件改写任务

### 3.1 `scripts/assemble_manuscript.py`（题名 + 摘要 + 声明 + 结论）

**题名**（替换 `title` 常量）：
```
Mingmu: a rule-based food–drug interaction screening prototype for glaucoma pharmacotherapy — a preliminary safety-focused evaluation
```

**关键词**：删 `external validation`，加 `catalogue conformance`、`reference standard`。

**摘要**（≤350 词，Frontiers 限内）。必须做到：
- Results 分三句，显式命名**三类证据**：internal consistency（设计符合性）、
  catalogue conformance（目录符合性）、literature-derived case series（唯一外部证据，n=7）
- 校准只写"archived for reporting only; not deployed"，**不把 0.082 当成绩**
- 结论首句用 `research prototype`，末句写"no comparative claim is supported"
- 不出现禁用词

**结论**（替换 `CONCLUSIONS` 常量）：
必须包含：prototype 定位；两层安全行为限定在已评估数据集；7 例不足以支撑比较；
规则层为可部署默认、仲裁器为可选层；三项未完成（专家裁定、独立队列、商业数据库比较）。

**声明**：
- Ethics：写清豁免依据 = 无患者数据 + 匿名专业判断调查，非人体受试者研究；
  批号写 `[institutional determination reference to be inserted by the authors]`
- Data availability：改写为"frozen artefacts supplied as a reviewer package (`reviewer_package/`)；
  代码与数据随稿提供；公开仓库将在录用后建立"

### 3.2 `outputs/paper/sections/introduction.md`

- 新增一段 **FDI/HDI 与药物警戒背景**，用已核验引文（Crossref 已验，见 §4）
- 新颖性检索改写为**多库**结果（PubMed + Europe PMC + Crossref），指向
  `search_protocol_expanded.md`，并把结论降为"we found no ophthalmology-specialised
  FDI screening system in these databases as of 2026-12-06"
- 删"no prior … system"这类绝对断言，改"we did not identify"
- 最后一段重述贡献时，把"external validation"换成"a four-semantics evaluation design，
  其中只有 7 例构成文献派生证据"

### 3.3 `outputs/paper/sections/methods.md`

新增/改写：

- **§2.2 末段：Grading/provenance boundary（R1-10）**
  规则层决定 level；证据层只决定 rationale/evidence 与 confidence。
  给出 473/8,246、35/133、以及"未触达 = LOW + confidence 0 = 未评估"。
  加 **Route discipline（R3-M5）**：`grapefruit_cyp3a4_oral_bb` 只在 **oral** β 阻滞剂上触发，
  在局部 β 阻滞剂上休眠；`tannin_chelation_oral` 要求 `oral_absorption_sensitive`；
  因此本系统**没有**把口服 PK 外推到局部滴眼液。
  加 **Interaction class（R3-M6）**：3/16 条规则（caffeine / alcohol / water loading）
  属 `food–disease (IOP)` 生理效应，不是食物-药物相互作用，保留但显式分类。

- **§2.3：decoupling 段（R1-9）**
  写 `assess()` 的判级输入只有 signals；证据只进 confidence；
  写 155/155 与 kg=0 / kg=2 的准确率对比；写旧图索引与题录级中文块只影响证据呈现（R2-7）。

- **§2.4：仲裁器描述改写（R2-5）**
  删"explanatory rather than decisive"。改为：仲裁器持有**有界的 ±1 修订权**；
  它不重算规则判级，但可以修订最终输出级别；给出 26/155 与 helps/harms 的位置提示
  （详细数字放 §3.4）。

- **新增 §2.5.1：Reference standard: construction and uncertainty（R1-2）**
  三级来源：literature-derived（7）/ catalogue-derived（24）/ label-absence（186）/
  expected-UNKNOWN（115）。每级写清标签语义、可支持什么、不可支持什么。
  不确定性：Wilson 区间、κ、注释者不一致计数；明确"no adjudicated reference standard exists"。

- **§2.6：统计段**
  bootstrap 改为"Wilson score intervals for small-sample proportions; bootstrap retained for
  case-level comparisons where n permits"。

- **§2.8：医师面板（R3-M12）**
  写清：无职称/年限/专科/机构留存（按匿名设计）；作者推荐 = 便利样本，选择偏倚未知；
  仅三名；探索性；不构成参考标准裁定。

### 3.4 `outputs/paper/sections/results.md`

- **§3.1**：29 → "29 intval discordances；连同 1 条 registry-scope，Table 4 共 30 行"
- **§3.2**：删"external validation"；改为 component test；加"a system answering UNKNOWN
  unconditionally would score identically"
- **§3.3**：加 `by construction (930/930 zero rule signals)`；加"absence of a label statement
  is not evidence of absence"（R3-M8）；加"un-flagged in-registry pairs return LOW with
  confidence 0, which means unevaluated, not low-risk"（R2-4）
- **§3.4**：重写为**仲裁器净效应**小节：intval −6.5 点、lit7 +2 例（helps 9 / harms 2）、
  reg24 −1 例（helps 0 / harms 15）；写明"rule-only 是可部署默认配置"（R2-5 / R3-M10）；
  加解耦段（155/155、kg=0 0.855 / kg=2 0.900）
- **§3.5**：7 例 + 6 例（剔除姜黄）双报；Wilson 区间；姜黄标为 development/remediation case
- **§3.7**：ECE 0.680 → 分解（0 置信度 525 条准确率 1.00、占 69.2%；剔除后 0.458）；
  置信度为连续量 19 取值 0.000–0.477；isotonic 撤回原因；**首末各一次**"not deployed,
  not used in any clinical decision"（R1-6/7/8）
- **§3.8**：三处数字修正；Wilson 区间；arbiter 净效应；fairness caveat（asymmetric
  benchmarking，R1-5）；catalogue-derived 标注（R1-3）
- **§3.9**：加敏感性分析段（医师多数为参考 → 1/7）；写明分歧不能裁定
- 每节末加一句 `Limitation (see §4).` 短句，指向对应局限编号（R1-12）

### 3.5 `outputs/paper/sections/discussion.md`

- 删重复：7/7 不可检验只讲一次；"mixing constructed pairs"只讲一次。目标减 20% 篇幅（R3-minor10）
- 新增/改写四条局限：
  - coverage（473/8,246、35/133、未触达=未评估）
  - arbiter（净效应为负于目录一致性，立场：rule-only 默认）
  - commercial resources（无授权，无法与 Lexicomp/Micromedex/Natural Medicines 比较）（R3-M17）
  - panel（3 人、作者推荐、无资质信息、未裁定）
- 保留并强化"no adjudicated reference standard""no independent external cohort"
- 删"complete safety behaviour"等
- Generalizability boundaries 段保留但前置到局限之后，措辞降为"the evidence base defines a
  narrow scope; nothing here supports extension to…"

### 3.6 `outputs/paper/figure_legends.md` + 图件

- 图内加 `Figure N` 角标（five svg/png/pdf/tiff 重渲染）
- 图注首行必须是 `**Figure N. …**`，并在图注末加"Mapping: file figureN_*.{svg,pdf,png,tiff} = Figure N"
- 图 2c / 图 5 注加 `catalogue-derived reference` 标注
- 图 3 注把 `0.807` 改 `0.806`

### 3.7 表格

- `outputs/tables/table2_rules.md`：加三列 `interaction_class`（food–drug / food–disease）、
  `evidence_directness`（direct / indirect / mechanistic）、`route_basis`
- `outputs/tables/table3_validation.md`：加 `Reference provenance` 列；
  7 例中姜黄标 `remediation case (development)`；加脚注 `catalogue-derived, not externally verified`
- `outputs/tables/table4_failure_root_cause.md`：标题与脚注写明 30 行 = 29 intval + 1 registry
- `outputs/tables/table5_performance.md`：每行加 †/‡ 标注参考来源；脚注定义；
  加 Wilson 区间列（小样本层）
- `outputs/tables/table6_ablation.md`：脚注写明"catalogue-consistency conformance test,
  not comparative efficacy"；加 rule-only vs full 对照说明

### 3.8 补充材料（新建）

- `docs/manuscript_supplementary/table_S2_rule_evidence_map.md`（R2-1/R3-M4/M5/M7）：
  16 行 × [rule_id, mechanism claim, direct evidence, species/route, dose if reported,
  ophthalmic applicability, extrapolation grade A–D, gap]
  **绿茶规则必须显式标为 indirect（murine/cell），外推等级 D**
- `docs/manuscript_supplementary/severity_rubric.md`（R3-M7/minor4）：
  HIGH/MEDIUM/LOW/UNKNOWN 操作性定义；六要素映射；患者因素升级表；
  "severity ≠ evidence strength" 声明
- `docs/manuscript_supplementary/reference_standard_construction.md`（R1-2）：
  三级来源、逐条 31 项来源表、不确定性度量、DECIDE-AI 对齐说明
- `docs/manuscript_supplementary/search_protocol_expanded.md`（R3-M18）：
  PubMed + Europe PMC + Crossref 检索式、命中数、日期、逐条判定
- `docs/manuscript_supplementary/questionnaire_items_responses.en.csv`（R3-minor9）
- `reviewer_package/`（R2-7/R3-M19）：rules、prompts、predictions、scoring、cases、MANIFEST.md

### 3.9 `docs/manuscript_supplementary/tripod_decide_checklist.md`

- ECE 0.521 → 0.680（并注 0.521 为 v2.3 历史值）
- 补 DECIDE-AI 条目：reference standard、uncertainty、fairness、human-AI interaction 的实际状态

### 3.10 中文稿 `outputs/paper/manuscript.md`

跟上英文稿的全部事实性修改（数字、措辞、局限）。**不要求逐字对应，但不得与英文稿冲突。**

---

## 4. 已核验可用的新增引文（Crossref 已确认，可直接引用）

| 编号占位 | 文献 | DOI |
|---|---|---|
| POOL-fdi-mech | Mechanisms underlying food–drug interactions: inhibition of intestinal metabolism and transport. Pharmacol Ther. 2012;136:186-201 | 10.1016/j.pharmthera.2012.08.001 |
| POOL-grapefruit-cmaj | Grapefruit–medication interactions: forbidden fruit or avoidable consequences? CMAJ. 2013;185:309-316 | 10.1503/cmaj.120951 |
| POOL-hdi-overview | Interactions between herbal medicines and prescribed drugs: an updated systematic review. Drugs. 2009;69:1777-1798 | 10.2165/11317010-000000000-00000 |
| POOL-hdi-sr | Herb–drug interactions: an overview of systematic reviews. Br J Clin Pharmacol. 2013;75:603-618 | 10.1111/j.1365-2125.2012.04350.x |
| POOL-alert-override | Overriding of drug safety alerts in computerized physician order entry. JAMIA. 2006;13:138-147 | 10.1197/jamia.M1809 |
| POOL-cds-ten | Ten commandments for effective clinical decision support. JAMIA. 2003;10:523-530 | 10.1197/jamia.M1370 |
| POOL-cds-bmj | Improving clinical practice using clinical decision support systems: a systematic review. BMJ. 2005;330:765 | 10.1136/bmj.38398.500764.8F |
| POOL-cds-npj | An overview of clinical decision support systems: benefits, risks, and strategies for success. npj Digit Med. 2020;3:17 | 10.1038/s41746-020-0221-y |

**注意**：`10.5001/omj.2011.19` 与 `10.1007/s40266-017-0452-5` 核验失败/不对靶，**不得使用**。

引用编号由 `assemble_manuscript.py` 按首次出现顺序自动分配，正文用 `[POOL-xxx]` 标记。

---

## 5. 改写纪律

1. **不改冻结产物**：`outputs/*.jsonl`、`outputs/*.json`（除 `outputs/tables/*`、`outputs/paper/*`）
   一律只读不写。
2. **不重新跑实验**：网关已退役，无法重跑 LLM。所有数字必须来自现有冻结产物。
3. **不虚构引文**：只用 §4 表内已核验的，或稿件内已有的 7 条。
4. **不加新主张**：只允许"降级、限定、标注、承认"四类改动。
5. **保留结构**：分节文件名与一级/二级标题层级不变（`assemble_manuscript.py` 依赖它们）。
6. 每改完一个文件，在文件末尾**不要**加"修改说明"——变更记录统一放
   `docs/review_2026_12/CHANGELOG.md`（由主控写）。
