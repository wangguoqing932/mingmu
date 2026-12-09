# 承诺台账（Commitments Ledger）

> 性质：已对指挥官/审稿人作出、且有明确触发条件的待办承诺。Writer 交稿前必须逐条核销或如实披露未核销状态。
> 核销方式：在条目下补"核销记录：日期 + 证据路径"。

---

## C1. F2 摘要回填 → naive_rag / lightrag 重测并更新表格 ⏳ 未核销

- **承诺原文**："F2 摘要回填后需重测并更新表格"（见 `outputs/baseline_limitations.md` §5 第 4 条）
- **背景**：naive_rag 全 unknown 根因 = 中文语料块为题录级（正文仅标题）。回填摘要后该基线数字必变。
- **范围**：66 个薄块（CNKI 62 + VIP 13 中的题录级子集）；PubMed/DailyMed/guideline 块不受影响。
- **触发条件**：F2 回填合并进 `data/processed/` 语料并重建 EvidenceStore 语料指纹后。
- **重测范围**：`run_phase5_eval.py --full --methods naive_rag --resume`（备份→剔除→追加范式）+
  lightrag 同法；随后 `generate_tables.py` + `generate_figure_source_data.py` 重生成；
  `baseline_limitations.md` 更新语料版本声明与数字。
- **论文义务**：若交稿时未回填，语料版本声明（D5）必须出现在 Methods；若已回填，表/图/正文数字同步更新。
- **渲染依赖（2026-10-21 更新）**：专家面板路线已退役——figure3 现为 demo case（真实数据），
  专家一致性图契约与空 CSV 已删除，稿中 §2.7/§4 以"无专家通道 + 盲态跨厂商 LLM 注释者"披露。
  现为 5 图 × 4 格式 = 20/20 真实文件，无挂账。
- **登记日期**：2026-10-09

## C2. inscope 增容 n=8 → n≥20 ✅ 数量已核销 / ⏳ 金标未核销

> 2026-10-21 复验：inscope 已扩至 **31 例**（`outputs/inscope31_*.jsonl`，五轮独立评估），
> 数量承诺达成；但参考级别仍为文献衍生 + 单 LLM 注释者（`provisional_pending_dual_annotation`），
> 双标注金标未完成，稿中已按 provisional 披露。

- **承诺**：D6 统计口径——inscope 病例系列无统计效力，增容列后续工作。
- **触发条件**：新域内病例经金标流程（双标注+裁决）确认后并入 `cases_inscope.jsonl`，
  重跑 full_system inscope 臂并重算 McNemar。
- **登记日期**：2026-10-09

## C3. ECE 校准 ⏳ 改判：isotonic 尝试已撤回，连续置信度重构为正式账项

- **历史**：dev 拟合 isotonic 曾报 intval ECE 0.521→0.027"达标"——审计三轮识破：
  4 档输入被压成两个近 1 常值（基率常数预测器），ECE 无信息量、排序被摧毁，
  **acceptance 已撤回**（outputs/phase5_calibration.json acceptance_retracted=true；D4 重写）。
- **现状**：raw ECE intval 0.521 / dev 0.576 为诚实数字；校准导出文件仅存档
  （calibrated_confidence 禁用于临床，见 D4/D10）。
- **真正的核销路径（C3'）**：重构置信度为连续量（基于证据条数/规则数/严重度的
  连续打分公式），重新走 dev 拟合→intval 应用的校准链，ECE ≤0.15 且保留排序能力。
- **登记**：2026-10-09（改判）

## C8. 归一化安全修复（v2.2.1）✅ 已核销 + 后续观察

- **审计三轮新5 臂B 发现**：包含式兜底（双向子串无最小长度）把"山"静默解析成山药
  （错实体→无旗标→LOW 假安心），58 例字符噪声臂 1 例危险失败。
- **修复**：normalize._resolve 兜底改"官方名完整出现于查询"或"查询为官方名 ≥2 字前缀"；
  1,780 个评估输入新旧差分 = 0（冻结评估零污染，风险面仅生产输入）；
  4 个回归测试固化（tests/test_normalize.py）。
- **核销记录**：2026-10-09 commit 5dcf125（normalize v2.2.1 + 4 回归测试 24/24）+ daacc80（噪声三变体扩充 transposition/tradsimp/space_inject 全部危险=0）。扰动 v2 双臂验收详见 outputs/phase5_perturbation_v2.json 与 phase5_perturbation_noise_variants.json。

## C9. 扰动 v2 双臂（替换 v1 同义反复设计）⏳ 验收中

- v1"别名→归一化→同 ID"被审计识破为必然通过；v2 = 模板复述臂（落差 ≤0.05）+
  字符噪声臂（危险失败=0）。脚本 scripts/run_perturbation_v2.py。
- 初轮：臂A PASS（0.948=原臂）；臂B 经 normalize 修复后重跑中。
- **核销记录**：2026-10-09 commit 5dcf125/daacc80——臂A 5 模板落差 0.000、臂B 58/58 拒识危险=0、噪声三变体危险=0，overall PASS。
- **登记**：2026-10-09

## C4. 专家面板（作者侧，非实现项）⏳ 等作者

- EXPERT_PANEL.md 填 2 标注者 + 1 裁决者 → 发 `expert_annotation_app.html` → 回传 JSON →
  `f4_decision.py` 重跑（Branch B→A 翻转）→ figure3 数据回填 → Writer 换用 A 分支叙事。
- **登记日期**：2026-10-09

---

## 核销纪律备注（审计五轮）

- 2026-10-09 的"自查扫"（commit c9c6775）是数字漂移类的**主动清扫**，
  **不构成** C1（F2 回填重测）或 C2（inscope 增容）的核销——两项仍 ⏳ 等触发条件。
- 已核销：C3' 撤回改判（见 C3）、C8 归一化安全修复、C9 扰动 v2 双臂。
- 待核销：C1、C2、C4（作者）、C5（inscope CI 警示入稿时核销）、C3'（连续置信度重构）。

---

## 口径更正（审计六轮，2026-10-09）

- commit 6803163 提交信息中 "3-source cross-verified" 系口径夸大：8 条引用实际均为
  **双源核验**（符合池 policy 的 ≥2 源），无第三源。arXiv 系三条（lightrag/deepseek/
  calibration）的双源为 OpenAlex + arXiv API（官方账本），如需更强独立佐证可补
  Semantic Scholar/DBLP——挂为 C3' 附带项。
- 正确口径以 outputs/paper/citation_pool.json 的 sources 字段为准。

## C10. 独立 LLM 注释者协议（无专家强化）⏳ 挂起——等智谱 key

- **渠道变更（作者 2026-10-09 决定）**：Command Code 套餐取消（网关永久失效），
  LLM 主通道切换智谱 GLM-5.3-flash（bigmodel OpenAI 兼容端点）。
  llm_client 已支持（_ensure_v1 多厂商版本兼容），.env 模板行已加，待作者填 key。
- **意外收益**：C10 注释者 = GLM，系统 = DeepSeek 构建 → 真**跨厂商**独立注释，
  原设计"同模型家族"弱点消失。
- **冻结评估不受影响**：v2.2 全部结果为 DeepSeek-v4.1-flash 仲裁产出，论文照实
  披露；规则层无 LLM（消融 rule_only≈full），通道切换不改变已发表数字的效力。

- **内容**：摘要盲态 LLM 注释（69 例：inscope 8 + layer1 可查询 61），目的=
  文献衍生参考标准的双独立提取强化（inscope κ）+ 拒识层内容效度证明。
- **状态**：脚本就绪（run_llm_annotator_agreement.py，含重试与双路径），首次运行
  69/69 网关连接失败（api.commandcode.ai 宕机，2026-10-09 深夜；Crossref/NCBI 正常，
  为网关单侧问题）。**待网关恢复重跑**（预计 2-3 分钟）。
- **进展（2026-10-09 深夜）**：作者确认 Command Code 取消 → 智谱 GLM-5.3-flash 移植
  （睛明 .env 的 HUANYU_BULK_* 配置搬运；llm_client _ensure_v1 多厂商版本兼容 +
  SDK→urllib TLS 降级；清理 .env 残留旧网关值——主通道 403 根因）。GLM 通道全通
  （链路/仲裁链双验证），注释者协议重跑中——**现为真跨厂商**（GLM 注释 vs DeepSeek
  构建系统）。
- **核销记录**：2026-10-09 commit 86fb112——GLM 注释者 69/69 完成（1007s）。
  结果：inscope 双独立提取精确一致 6/8 + 保守相邻 2/8（零反向，κ=0.385 带小样本
  caveat）；layer1 内容效度 86.9%（53/61）。已汇入论文 EN+CN（Methods 3.8 /
  Results 3.8 / Discussion 限制 2）。
- **登记**：2026-10-09
- **登记**：2026-10-09

---

## 核销记录（审计九轮，2026-10-09）

### C10 ✅ 已核销——独立 LLM 注释者协议已执行并入稿

- 智谱 key 已配置（`b1534e5` 通道打通 + 注释者重跑）；GLM-5.3-flash 与 DeepSeek 管线
  **跨厂商真独立**（原"同模型家族"弱点消除）。
- 结果：69 例盲态注释（inscope 8 + layer1 可查询 61）——inscope 双提取精确一致 6/8、
  相邻档 2（保守方向，零过度升级反转），**raw κ=0.385**（小样本/流行率约束已注明）；
  拒识层内容效度：注释者在 86.9% 摘要中识别出记录在案的相互作用——证明 100% UNKNOWN
  拒识是注册表范围决策而非空转。
- 已入稿：manuscript §2.7（方法）/§3.8（结果，诚实口径）；
  数据：`outputs/writer/llm_annotator_agreement.json` + `llm_annotator_predictions.jsonl`。
- 措辞纪律：全稿零 expert-validated 断言（C8 面已验）；专家协议标注"已备好待执行"。

## C11. LightRAG 索引缓建（已知、已披露）⏳ pre-submission 处理

- v2.3 新增姜黄规则（rules SHA a3b5847c）后**有意缓建**索引：v2.3 全部计分只用
  EvidenceStore（不依赖索引）；消融证明 rule_only≈full（KG 对判级零贡献）；
  索引消费者仅 Chat 演示页与 lightrag 基线（已披露语料受限）。
- 处置：phase3 门已重过（citations_verified=true，a3b5847c）；索引增量插入
  （~1 证据单元）与 KG 增强验证排在 pre-submission（原 ee2f664 预订）。
- freshness 门将持续显示 index-sha 滞后 = **有意识延迟**，非遗忘。
