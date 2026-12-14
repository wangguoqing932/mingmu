# Methods 披露笔记（Writer 交接附件）

> 用途：Writer 阶段撰写 Methods/Limitations 时逐条摘引。每条给出可直接使用的中文与英文表述。
> 依据：指挥官残留瑕疵清单（2026-10-09）+ PLAN §5.3 + phase5_provenance.json + baseline_limitations.md。

---

## D1. 系统 v2.2 迭代披露（强制项）

**要点**：v2.2 仲裁底线是在 v2.1 结果的 FN 根因分析之后加入的系统迭代，必须如实披露。
定性：**FN 驱动的正常工程迭代**，非污点。

**中文（可直接改写）**：
> 系统迭代说明：初始版本（v2.1）评估后，漏警根因分析显示仲裁层对经患者因素升级支持的规则高危判定
> 存在系统性下调（43 例漏警中 32 例源于此——由 v2.1→v2.2 漏警集合差归因，与 fn_root_cause.csv
> 一致；老年亚组准确率仅 0.089）。据此在仲裁层引入升级硬底线
> （患者因素支持的规则 HIGH 不可降级，提示词约束与代码强制并行，规则库未改动），发布 v2.2 并全量重评。
> v2.1→v2.2（intval=一致性检验，以下为 conformance 口径）：准确率 0.780→0.923，高危敏感度 0.449→0.887，漏警率 0.186→0.047，
> 范围外拒识与阴性特异度（均 1.0）不受影响。论文报告 v2.2 结果，迭代过程如上披露。

**English**:
> System iteration. After the initial evaluation (v2.1), root-cause analysis of false negatives
> revealed that the LLM arbiter systematically downgraded rule-based HIGH verdicts that were
> supported by patient-factor escalation (32 of 43 FNs, attributed by the v2.1→v2.2 FN set
> difference and consistent with fn_root_cause.csv; accuracy 0.089 in the elderly subgroup).
> We therefore introduced an escalation floor in the arbitration layer — rule HIGH verdicts backed
> by patient factors cannot be downgraded (enforced both in the arbiter prompt and in code; the
> rule catalogue was untouched) — and re-ran the full evaluation (v2.2). Accuracy improved from
> 0.780 to 0.923 (intval = consistency test; conformance framing), high-risk sensitivity from 0.449 to 0.887, and the under-warning rate fell from
> 0.186 to 0.047, while out-of-scope rejection and negative-control specificity (both 1.0) were
> unaffected. We report v2.2 results and disclose the iteration.

**配套**：`metadata.system_version = "mingmu-screening v2.2 (arbiter escalation floor)"`（每条预测可溯源）；
provenance 见 `outputs/phase5_provenance.json`（基线 8,130 行沿用 v2.1——基线代码路径与仲裁层无关，已注记）。

---

## D2. escalation_gap 的定性：输入侧依赖，非系统缺陷（11 例 = intval 9 + inscope 2）

**要点**：这些 FN 的金标期望升级，但题干不含可物化的患者因素（仅年龄一维可提取，肾/糖等未出现）。
系统无错——是评估输入没有携带升级所需信息。
（另：intval 尚有 2 例 rule_severity_gap——带因素仍低于金标，属题库与冻结目录的严重度漂移，
作诚实 FN 报告，不适用 D2 定性。）

**中文**：
> 升级敏感度依赖前端因素采集。11 例漏警（intval 9 + inscope 2）中，规则引擎的行为正确：
> 其金标分级依赖患者因素升级，而评估条目的结构化输入仅含年龄一维可提取物（题干未陈述肾功能、
> 糖尿病等因素）。此类错误定性为评估输入侧依赖而非系统缺陷；对应的生产要求是前端完整采集
> 患者因素（年龄、肾功能、抗凝状态、糖尿病），该要求已写入系统输入契约。

**English**:
> Escalation sensitivity depends on upstream factor capture. In 11 under-warning cases
> (9 intval, 2 inscope) the rule engine behaved correctly: the reference level presumes patient-factor
> escalation, but the structured input exposed to the system carried only the extractable age factor.
> We classify these as input-side dependence of the evaluation harness rather than system errors;
> the corresponding production requirement — complete capture of patient factors (age, renal function,
> anticoagulation status, diabetes) at the front end — is part of the system's input contract.

**数据支撑**：`outputs/tables/fn_root_cause.csv` 中 15 行标记为
`reference-level artefact`（3 例 diabetes、6 例 renal、6 例 tannin/caffeine），
与 `outputs/tables/table4_failure_root_cause.md` 逐行一致；不再保留与 Table 4
相反的 `rule-level under/over-grading` 分类。

---

## D3. inscope 残留 3 例 FN（安全章素材）

姜黄×他克莫司 = rule_no_fire（注册表旗标缺口，PMID 28734960 机制不可达——目录扩展路线图）；
西柚×他克莫司 / 姜×华法林 = escalation_gap（见 D2）。全部在根因表可溯源，
安全讨论章引用 `fn_root_cause.csv` 而非转述。

---

## D4. 校准（审计三轮撤回：isotonic 修正是假象，raw ECE 为诚实数字）

**撤回声明（2026-10-09 审计三轮）**：曾尝试 dev 拟合 isotonic 并报告 intval ECE 0.521→0.027
"达标"——该映射把 4 档原始置信度压成两个近 1 常值（0.9923/1.0000），属基率常数预测器，
ECE 0.027 无信息量且摧毁排序能力，**不作为校准达标的证据**（校准产物已标注
acceptance_retracted）。指挥官判断原文采纳："这不是修好了校准，是把指标做成了没有信息量"。

**诚实现状**：raw ECE intval 0.521（record-level，论文主报口径；crosscut graded-pooled 0.502 为参考值） / dev 0.576（置信度为 4 档离散复合分，见 D10），未达标。**Writer 表述**：报告 raw ECE 并承认置信度阶梯过粗（序数质量分、非连续概率、
不作临床决策置信依据）；连续置信度重构（基于证据条数/规则数的连续打分）列为后续工作。
校准导出文件 baseline_predictions_calibrated.jsonl 仅存档，calibrated_confidence 禁用于临床。

## D5. RAG 基线语料版本声明（指向 baseline_limitations.md）

naive_rag/lightrag 数字必须伴随语料版本声明（中文题录级块）；主对比锚定 pure_llm；
禁"全面占优"措辞。F2 摘要回填后重测并更新表/图——承诺已入账
`docs/COMMITMENTS_LEDGER.md`（C1）。

---

## D6. 统计口径

 McNemar（case 级多数决，≥3/5 seed）+ 1000 次 bootstrap percentile CI + Holm 校正
（`scripts/stat_inference.py`，输出 `phase5_stat_inference.json`）。intval 三基线比较
p<10⁻⁴（Holm 后保持）；inscope n=8 无统计学效力——**Writer 表述**：inscope 作病例系列呈现，
不作显著性断言，增容至 n≥20 列为后续工作。


---

## D7. Figure 2 适配披露（executor 渲染链三项偏移，Writer 精修输入）

渲染器（medical-agent-writer build_figures.py）单 CSV 单粒度约束下的值级适配
（契约结构未改，全部记录在 contracts/figure2_performance.yaml 的 content 字段）：

1. **效率横轴 = evidence_count**（证据块命中数），非契约原设 context_chars——
   eval v2 未记录 context 字符数；如需 context 轴，Writer 阶段补采或维持现状并引用本条。
2. **效率纵轴 = exact_4_level_accuracy**，非 sens_high——sensitivity 在拒识层
   （layer1）与阴性层（negval）无定义；面板 a 森林图相应只装载分级数据集
   （intval+inscope，40 seed 行），拒识/特异度数值在 phase5_stat_inference.json。
3. **panel_b（混淆矩阵）/panel_c（泛化对比）为渲染器原生占位卡**——需 case 级/
   聚合级 CSV（单 CSV 单粒度约束），数据已在 baseline_predictions.jsonl 与
   phase5_stat_inference.json，Writer 阶段 nature-figure 精修时构建。
4. 渲染器 forest 面板存在行过滤后标签错位 bug（zip 未同步过滤）——项目侧已通过
   "sens 全定义"装载策略规避；上游 skill 修复建议已单独记录。

（2026-10-09，Phase 6 收尾轮）


---

## D8. OSF 预注册跳过（Writer 必入 Limitations）

分析方案冻结于 OSF_PREREG_DRAFT.md v1.0（本仓库 supplementary），未经第三方时间戳。
论文 Limitations 必含一句：

> EN: "The analysis plan was specified prior to evaluation and is provided in the
> supplementary materials; however, it was not entered into a third-party registry
> (e.g., OSF), so preregistration cannot be independently verified."
>
> CN: 分析方案在评估前已冻结并随补充材料提供，但未录入第三方注册库（如 OSF），
> 预注册无法被独立核验。

（作者 2026-10-08 决定跳过；PLAN §13 同源。）


---

## D9. A1 内部题库重定性（作者 2026-10-09 拍板：三选一取①）

**决策**：intval-exam-bank 降级为 **internal consistency test（设计一致性检验）**。
依据（已核实）：gold 直接取自规则严重度+升级（build_dataset_intval.py L160）；
105/233 例无证据锚定（anchor_chunk_id=None）；meta 曾写 exam_answer_key 与
构建披露"非真题"自相矛盾——三处口径已统一为 internal_consistency_test。

**Writer 措辞规则**：
1. 摘要/正文**禁止**出现 "internal validation sensitivity" 类表述；
   intval 数字一律表述为 design-conformance（"系统实现与设计意图的一致率"）：
   conformance acc 0.923 / sens 0.887（阈值是 conformance targets，非 validation claims）。
2. **敏感性分析**：128 例证据锚定子集（anchor_chunk_id 非 None）单列报告。
3. **泛化叙事主力转移**：layer1 范围外拒识 1.0（false_low=0）+ negval 特异度 1.0
   （外部真实文献）+ inscope 病例系列 0.625（n=8，如报须带 CI/规模警示）+ 专家盲评（待回）。
4. **泛化落差（A2）**：conformance→transfer 落差 sens −0.316 / acc −0.298 / 漏警 +0.328，
   已入 performance_by_dataset.csv generalization_gap 列；Discussion 如实解读
   （目录缺口 + 规模差异，见 fn_root_cause.csv）。
5. 消融（新增）：rule_only 0.927 ≈ full 0.923 —— 分级由确定性规则层承载，
   LLM 层贡献可解释性而非分级增益；kg_only 0.127 / llm_only 0.518。
   该结果与 A1 框架自洽：一致性高恰因 gold 与规则同源——已由 D9 本条披露。


---

## D10. 置信度阶梯粒度（结构性局限，isotonic 校准部分缓解）

原始置信度由规则强度(≤0.5)+一致性(≤0.2)+证据(≤0.3)复合，实测仅 4 个离散档
（intval full_system：0.0×525 / 0.4×105 / 0.6×300 / 0.8×235）。**Writer 表述**：
置信度为序数质量分而非连续概率；isotonic 校准后（dev 拟合）值域连续化但呈阶梯状
（断点数=dev 拟合自由度），导出于 baseline_predictions_calibrated.jsonl
（calibrated_confidence 字段）。如需真正的连续置信度，需重构复合公式——列为后续工作。
