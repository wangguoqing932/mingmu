# 明目（mingmu）食物-药物相互作用 (FDI) 可解释筛查：药食同源食物及常见风险食物 × 眼科降眼压药物 Agent — 完整执行方案

> **项目代号**：mingmu / 明目
> **方法学骨架来源**：TongYuan (FDI screening, *Nutrients* submission) — 80% 代码复用
> **创建日期**：2026-10-06
> **目标期刊**（一志愿）：*Journal of Medical Internet Research (IF 3-5 档候选, Phase 3 后可调)*；备选：*Frontiers in Pharmacology*, *Pharmaceuticals*, *International Journal of Medical Informatics*
> **预计工作量**：16 周（含数据构建、验证、写作）
> **当前状态**：📋 规划中（PLAN.md 由 medical-agent-planner 生成，等待 coding agent 启动 Phase 0）

---

## 0. 文档使用说明

本文档是 **从零到投稿** 的执行蓝图。每个任务都给出：
- **执行内容**：做什么
- **验收标准（verify）**：怎样算完成
- **Subagent 策略**：是否并行、用哪类 subagent
- **依赖任务**：必须先完成哪些前置

> **执行入口**：按 §9 任务清单顺序执行。Phase 0 全部顺序执行（小任务），Phase 1 启动 3 个并行 Explore subagent（entities_a / entities_b / evidence），完成后 Claude 整合 → Phase 2 顺序 → Phase 3 单 Agent → Phase 4 并行启动 3 个 Explore subagent → Phase 5 由 Claude 主导 → Phase 6 单 Agent → Phase 7 由 Claude + 用户协作 → Phase 8 投稿。

---

## §X. Literature Landscape & Feasibility (Phase 2 输出)

> 本节由 medical-agent-planner Phase 2 (online validation) 生成。如未填写，coding agent 应先与用户确认 Phase 2 是否完成。

### X.1 研究前景（Research Prospect）

- **方向**：食物-药物相互作用 (FDI) 可解释筛查：药食同源食物及常见风险食物 × 眼科降眼压药物
- **PubMed 计量（2026-10-06 直连实测，NCBI api_key）**：
  - 领域活跃度（近5年）：青光眼×药物治疗 **4994 篇**（vs AMD 2645 / 糖网 1138）——三候选方向中最活跃
  - 方向对比（近5年病×食物/营养交互直接文献）：青光眼 13 / AMD 51 / 糖网 56 —— 青光眼侧空白最大
  - 机制热点：咖啡因×青光眼×眼压 34 篇/5y；甘草×眼压/低钾 177 篇（全时段）
- **方法学近邻**：KG-DFI (2026, Comput Struct Biotechnol J, KG 嵌入预测 DFI，黑盒无解释)；DrugAgent (2025, arXiv, DDI multi-agent LLM)；中国儿科合理用药智能决策系统 (2026, Front Pediatr)
- **判定**：**strong**（领域最活跃 + 垂直域空白 = 首创性窗口期）

### X.2 数据可及性（Data Availability）

| 数据源 | 类型 | 覆盖实体 | 可访问性 | 备注 |
|---|---|---|---|---|
| 卫健委药食同源目录（4批106种，2002/2019/2020/2024-08）[confirmed_public] | 名录 | 实体A | 公开下载 | 2024-08 第四批新增地黄/麦冬/天冬/化橘红 |
| FDA DailyMed [confirmed_public] | 说明书 | 实体B | 公开 API | food/dietary 章节结构化可得 |
| DrugBank 开放数据 [confirmed_public] | 交互数据库 | both | 公开下载 | |
| PubMed E-utilities [confirmed_public_key_available] | 文献 | both | 公开 API（直连已验证，含 NCBI_API_KEY） | 无需代理 |
| AAO PPP 青光眼指南 [confirmed_public_proxy_path] | 指南 | 实体B | 免费 PDF（代理通道 2026-09-27 验证可用） | 代理使用需作者批准 |
| 执业药师历年真题 [feasible_pending_license_check] | 题库 | both | 公开真题汇编 | 仅提取交互知识点，非原题照搬 |
| 机制文献池（黄酮-OCT1/MATE1 系列 2024 等）| 文献 | both | 公开 API | 规则 R10/R11 素材 |

**综合判定**：**strong**（全部公开渠道；PubMed 直连稳定）

### X.5 验证数据集可及性（Dataset Availability, v3.0）

| 数据集 ID | 角色 | 来源 | 目标规模 | 金标准方式 | 独立性轴 | 可及性判定 |
|---|---|---|---|---|---|---|
| dev-guideline-label | development | FDA DailyMed 青光眼药物说明书 food/dietary 章节 + AAO PPP Primary Open-Angle Glaucoma (最新版) + 中国青光眼指南 + 机制文献池 (咖啡因×眼压/甘草×低钾/黄酮×CYP/OCT) — 与规则库同步构建 | 400 | label_guideline | source | **feasible**（说明书+指南全公开；机制文献池 177+34 篇已计量验证） |
| intval-exam-bank | internal_consistency_test | 自编 exam-style 病例（非真题，版权约束——构建披露）；gold 取自规则严重度+升级（A1 2026-10-09 降级为一致性检验） | 233 | design_intent | source | **feasible_reduced**（公开真题可得但需知识点化改写；Executor Phase 2 复核许可边界） |
| extval-literature-cases | external_validation | PubMed case reports 2016-2026 三池合并去重（食物/饮食×药物 case reports 32 + 草药×西药 85 + 补充剂×抗凝 105 ≈ 200 候选，Phase 2 计量已验证），目标筛入 100+ 例；通用长尾病例按 D 决策（2026-10-08）用作范围外拒识行为测试层（期望 UNKNOWN、误 LOW=0 硬约束），域内分级由题库（powered 灵敏度，自编披露）+ 域内病例系列（n=5）+ 专家盲评承担 | 100 | expert_adjudication | source | **feasible**（三池 ≈200 候选 > 100 目标；另有青光眼/眼压×病例报告池 478 篇可作补充筛选） |

**硬性要求（v3.0）**：≥2 个启用数据集判定为 feasible / feasible_reduced —— ✅ 三个数据集全部达标。

### X.3 同类工作对比（Prior Art）

| 系统 | 年份 | 期刊/来源 | 实体覆盖 | 机制覆盖 | 验证 | 本项目填补的空白 |
|---|---|---|---|---|---|---|
| TongYuan（通用 FDI 筛查） | 已有 | 中文系统 | 通用食物×药物 | PK/PD/理化 | 文献+临床 | 无眼科垂直域；本项目以眼科机制库+专域验证差异化 |
| KG-DFI (PMID 42614428, DOI 10.34133/csbj.0205) | 2026 | Comput Struct Biotechnol J | 通用 DFI | KG 嵌入（黑盒） | 计算基准 | 无可解释规则、无病例/专家验证、非筛查系统形态 |
| DrugAgent | 2025 | arXiv | DDI（非FDI） | multi-agent LLM | 计算基准 | 实体对不同；无临床数据集验证 |
| 儿科合理用药智能决策系统 (DOI 10.3389/fped.2026.1736268) | 2026 | Front Pediatr | 儿科用药 | 规则+数据库 | 系统应用 | 疾病域不同（儿科 vs 眼科）；形态同构参照 |
| **FDI×眼科/青光眼系统** | — | — | — | — | — | **PubMed 全时段 = 0 竞品（唯一命中 PMID 29638078 为关键词撞车的药学服务论文，非系统）** |
| 课题组前作「睛明」(jingming, E:\medical agent) | 2026 | 投稿中 (JAMA Ophthalmology) | 疾病×操作/药物（围手术期禁忌） | 规则+KG+LLM | 多数据集+专家 | 实体对、机制库、数据集均不同；显式引用转为系列工作叙事 |

**判定**：**clear_gap**（垂直域零竞品 + 最近邻均为可解释性/实体对不同的工作）

### X.4 期刊适配（Journal Fit）

| 期刊 | IF 档 | 适配判定 | 近 24 月类似文章 |
|---|---|---|---|
| Journal of Medical Internet Research | 3-5 | fit（医学信息学 CDS 主阵地） | LLM+KG 临床决策支持类 2025-2026 持续发表 |
| Frontiers in Pharmacology | 3-5 | fit | DFI/药物相互作用方法学文章稳定产出 |
| Pharmaceuticals | 3-5 | fit | 药物安全与交互筛选系统 |
| Computational and Structural Biotechnology Journal | 3-5 | fit | KG-DFI (2026) 直接发表记录 |

**投稿策略**：一志愿 JMIR（突出两层验证与临床转化）；若评审认为域太窄，降档转 Frontiers in Pharmacology 或 Comput Struct Biotechnol J（KG-DFI 直接发表地，DOI 10.34133/csbj.0205；儿科决策系统 Front Pediatr DOI 10.3389/fped.2026.1736268 佐证同构系统可发 3-5 档）。终审在 Writer Phase 7_9 用 journal-matchmaker 校准。

---

## 1. 项目定位与差异化

### 1.1 一句话定位

**明目 是elderly的食物-药物相互作用 (FDI) 可解释筛查：药食同源食物及常见风险食物 × 眼科降眼压药物决策支持系统**：通过pharmacokinetic, pharmacodynamic, physicochemical, physiological_iop_electrolyte机制规则 + 图组织证据检索，在 106+ 药食同源食物及常见风险食物 × 60+ 眼科降眼压及相关专科药物 的所有组合上，提供可追溯、可解释的安全性/推荐性分级报告。

### 1.2 与参考项目的差异（防 Salami-Slicing）

| 维度 | 参考项目 | 本项目 |
|---|---|---|
| 实体 A | food | 药食同源食物及常见风险食物 |
| 实体 B | drug | 眼科降眼压及相关专科药物 |
| 相互作用类型 | FDI | pharmacokinetic, pharmacodynamic, physicochemical, physiological_iop_electrolyte |
| 规则数 | 15 | 12 |
| 数据源 | FDA + USDA + LiverTox | 卫健委药食同源目录 (4批106种) [confirmed_public], FDA DailyMed 说明书 [confirmed_public], DrugBank 开放数据 [confirmed_public], PubMed E-utilities (含 NCBI_API_KEY) [confirmed_public_key_available] |
| 文化/临床故事 | 药食同源 + 全球化营养学 | 首创性：首个眼科/青光眼垂直域食物-药物相互作用可解释筛查系统（PubMed 全时段 FDI×眼科系统=0 竞品已验证）；三层外部验证（115 例范围外拒识安全行为 + 186 例 label-absence 阴性特异度 + 8 例域内病例系列）；powered 灵敏度由内部题库承担（自编性质披露）；专家盲评；每条结论规则+KG+文献三重溯源 |
| 目标期刊 | Nutrients | Journal of Medical Internet Research (IF 3-5 档候选, Phase 3 后可调) |
| 患者人群 | general + high-risk subgroups | renal_impairment, anticoagulated, diabetic |

**审稿人最可能问的差异化问题**：与已有食物-药物相互作用 (FDI) 可解释筛查：药食同源食物及常见风险食物 × 眼科降眼压药物工作有何不同？ → 答案：首创性：首个眼科/青光眼垂直域食物-药物相互作用可解释筛查系统（PubMed 全时段 FDI×眼科系统=0 竞品已验证）；三层外部验证（115 例范围外拒识安全行为 + 186 例 label-absence 阴性特异度 + 8 例域内病例系列）；powered 灵敏度由内部题库承担（自编性质披露）；专家盲评；每条结论规则+KG+文献三重溯源

### 1.3 核心创新点（Highlights 草案）

1. 首个针对该 A×B 组合的系统化筛查工具
2. 12+ 条确定性规则，覆盖多类机制
3. 规则 + 图检索的混合架构，可解释、非黑箱
4. 首创性：首个眼科/青光眼垂直域食物-药物相互作用可解释筛查系统（PubMed 全时段 FDI×眼科系统=0 竞品已验证）；三层外部验证（115 例范围外拒识安全行为 + 186 例 label-absence 阴性特异度 + 8 例域内病例系列）；powered 灵敏度由内部题库承担（自编性质披露）；专家盲评；每条结论规则+KG+文献三重溯源
5. 多数据集验证（开发 → 内部验证 → 外部验证 + 泛化落差，v3.0）

---

## 2. 方法学设计

### 2.1 整体架构（复用 TongYuan 流水线）

```
用户输入（药食同源食物及常见风险食物 + 眼科降眼压及相关专科药物 + 患者因素）
  → 实体归一化（normalize.py）
  → 规则引擎风险评估（risk_rules.py + rules.yaml）
  → LightRAG 图组织证据检索（lightrag_adapter.py）
  → 证据压缩（top-k + 字符上限）
  → 结构化安全报告生成（report.py）
  → 验证 / 专家盲评导出
```

### 2.2 与 TongYuan 代码复用率

| 模块 | TongYuan 源文件 | 复用程度 | 修改要点 |
|---|---|---|---|
| 数据模型 | `schemas.py` | 90% | `Food` → `Food`；字段定制 |
| 归一化 | `normalize.py` | 80% | 扩展别名表 |
| 规则引擎 | `risk_rules.py` | 95% | YAML 配置不同，逻辑零改动 |
| Evidence Store | `evidence_store.py` | 85% | 同 TongYuan |
| LightRAG Adapter | `lightrag_adapter.py` | 95% | 仅索引内容不同 |
| Naive RAG | `naive_rag.py` | 95% | 同上 |
| Safety Agent | `safety_agent.py` | 85% | 入口字段重命名 |
| 报告生成 | `report.py` | 80% | 提示词模板改写 |
| Streamlit | `streamlit_app.py` | 70% | UI 文案、导航 |

**总复用率：约 80%。新增工作集中在：数据构建、规则 YAML、UI 调整、论文写作。**

---

## 3. 知识库构建计划

### 3.1 EntityA 实体注册表（目标 106+ 条）

**结构**（`data/seed/entities_a.csv`）：

```csv
food_id,food_name,aliases,category,active_mechanisms,flags,evidence_sources


```

**实体来源**：

| 类别 | 数量 | 数据源 |
|---|---:|---|
| 主名录 | 106 | 国家卫健委《按照传统既是食品又是中药材的物质目录》四批合计 106 种 (2002/2019/2020/2024-08 批次) + 常见风险食物扩展集 (西柚/酒精/咖啡因/富维K/富钾/酪胺等 ~20 种) |
| 补充名录 | — | TBD |
| **合计目标** | **≥ 106** | — |

**字段标准**：`flags` 命名遵循 snake_case，从 `domain_playbooks.md` 对应 playbook 的 flag catalog 选取。

### 3.2 EntityB 实体注册表（目标 60+ 条）

（同上结构，`data/seed/entities_b.csv`）

### 3.3 Evidence Base（目标 250+ 条）

**结构**（`data/seed/evidence_chunks.jsonl`）：复用 TongYuan `EvidenceChunk` schema。

**来源优先级**：
1. **Level A**（最高）：监管标签（FDA / NMPA）
2. **Level B**：LiverTox / NCCIH / EFSA
3. **Level C**：PubMed RCT 与系统综述
4. **Level D**：体外 PK 研究
5. **Level E**：病例报告

**PubMed 检索词模板**：
- `("{{direction_keyword_en}" OR variants) AND (warfarin, statin, ...)`
- 中文文献：CNKI / 万方（手工补 20–30 篇）

---

## 4. 规则引擎设计（13 条核心 + 3 条扩展 = 15 条规则[12 活跃+2 预留+1 新激活R11]…Phase 3 定稿；扩展序：R15 SJW/R16 银杏/R17 piperine）

> 风格与 TongYuan `configs/rules.yaml` 完全一致（`entity_a_flags` / `entity_b_flags` YAML），引擎代码零改动。
> 每条规则的 PM 级引文（PMID/说明书 SET ID）由 Executor Phase 3 按下表"证据基础"逐条落实并写入 `docs/rule_rationale.md`。

### 4.1 规则列表（Phase 3 推荐，Executor 逐条配引文）

| # | 规则 ID | 严重度 | 机制 | 触发条件 | 证据基础（Phase 2 计量） |
|---:|---|---|---|---|---|
| 1 | `caffeine_iop_monitoring` | medium | pharmacodynamic | a: caffeine_xanthine × b: any_iop_lowering | 34 篇/5y（咖啡因一过性升眼压，可拮抗降眼压监测） |
| 2 | `glycyrrhizin_hypokalemia_cai` | high | pharmacodynamic | a: glycyrrhizin_licorice × b: carbonic_anhydrase_inhibitor | 177 篇（甘草假性醛固酮→低钾 × CAI 排钾叠加） |
| 3 | `grapefruit_cyp3a4_oral_bb` | medium | pharmacokinetic | a: flavonoid_cyp3a4_inhibitor_grapefruit × b: oral_beta_blocker | 说明书（口服β阻滞剂首过代谢）+ 机制文献 |
| 4 | `alcohol_iop_fluctuation` | low | pharmacodynamic | a: alcohol × b: any_iop_lowering | 综述+观察性文献（眼压波动） |
| 5 | `water_loading_iop_transient` | low | physiological_iop | a: hyperosmotic_load × b: glaucoma_monitoring | 水负荷试验文献（短时升眼压） |
| 6 | `oxalate_stone_risk_cai` | medium | physiological_electrolyte | a: high_oxalate_food × b: carbonic_anhydrase_inhibitor | CAI 尿枸橼酸降低/结石风险文献（老年+肾亚组升级） |
| 7 | `vitamin_k_warfarin_surgery` | high | pharmacodynamic | a: high_vitamin_k × b: anticoagulant_context（滤过手术语境） | 经典拮抗 + 围手术期出血管理 |
| 8 | `antiplatelet_herb_bleeding` | high | pharmacodynamic | a: circulation_activating_herb（当归等）× b: antiplatelet_anticoagulant | 草药×抗凝病例池 85 + 补充剂×抗凝 105 篇 |
| 9 | `hypotensive_food_additive` | medium | pharmacodynamic | a: hypotensive_food（大蒜素等）× b: systemic_hypotensive_relevance | 老年体位性低血压/跌倒文献 |
| 10 | `tannin_chelation_oral` | low | physicochemical | a: tannin_rich（浓茶）× b: oral_absorption_sensitive | 螯合吸收经典机制 |
| 11 | `green_tea_juice_pgp_oatp` | medium | pharmacokinetic | a: pgp_oatp_modulating_food × b: immunosuppressant_context | 病例池实证（绿茶×他克莫司、西柚汁×他克莫司 2026） |
| 12 | `tyramine_maoi_context` | medium | pharmacodynamic | a: tyramine_rich × b: maoi_context（合并用药语境） | 经典高血压危象规则保留 |
| 13 | `patient_factor_escalation` | — | escalation | 老年≥65 / 肾功能不全 / 长期抗凝 / 糖尿病 → 上述信号升级 | 人群定义（老年为主 + 三亚组） |
| 14† | `sjw_cyp3a4_pgp_induction` | high | pharmacokinetic_cyp3a4_induction | entity_a: sjw_cyp3a4_pgp_inducer × entity_b: immunosuppressant_context | hyperforin 强诱导 CYP3A4/P-gp → 移植排斥病例（F5-B 扩展，2026-10-08） |
| 15† | `ginkgo_anticoag_bleeding` | medium | pharmacodynamic_bleeding | entity_a: ginkgo_leaf_antiplatelet × entity_b: antiplatelet/anticoagulant | 银杏内酯 PAF 拮抗 + 出血风险综合分析（F5-B 扩展，2026-10-08） |
| 16† | `piperine_pgp_cyp3a4_inhibition` | high | pharmacokinetic_transporter | entity_a: piperine_pgp_cyp3a4_inhibitor（黑胡椒/荜茇）× entity_b: immunosuppressant_context | 胡椒碱抑制 CYP3A4/P-gp → NTI 免疫抑制剂暴露升高（F5-B 续，2026-10-08；教科书级 bioenhancer 缺口补齐） |

> † 第 14/15 行为 F5-B 经典补充剂扩展（作者 2026-10-08 批准）：注册表 +6 补充剂食物 +2 免疫抑制共病药（环孢素/他克莫司，NTI），激活原休眠规则 R11；丹参入册自动激活第 8 行。患者因素升级（第 13 行）内嵌于各规则字段。current rules.yaml = 14 条显式规则（SHA 见 outputs/citation_verification_report.json）。

（完整规则落 `configs/rules.yaml`；机制论证与逐条引文落 `docs/rule_rationale.md`）

### 4.2 患者因素升级规则

- `elderly`（≥65）：所有 high 信号维持、medium 升一级评估；跌倒/体位性低血压语境强化（R9）
- `renal_impairment`：R2/R6（低钾、结石）升级为 high；CAI 禁忌语境核查
- `anticoagulated`：R7/R8 升级为 high；滤过手术前停药/饮食管理语境强化
- `diabetic`：R2（甘草升血糖/血压）语境强化；高渗负荷 R5 与血糖管理交叉提示

### 4.3 规则 YAML 示例

见 `configs/rules.yaml`（骨架已生成，Executor Phase 3 按上表填充 13 条 + risk_levels 块）。

---

## 5. 基线对比设计（顶刊标准：强基线 + 消融 + 推断统计）

完全复用 TongYuan `run_baselines.py` 的四档对照，并按顶刊审稿标准加强为"**4 基线 + 5 消融 + 推断检验**"：

### 5.1 四档基线（防"稻草人"质疑：LLM 基线必须用一线模型）

| 方法 ID | 描述 | 顶刊级加强 |
|---|---|---|
| `pure_llm` | 无检索，直接问 LLM | **双模型**：deepseek-v4.1-flash（主力）+ GLM-5.3-flash（交叉验证，睛明已验证可用）；统一标准化 prompt、温度 0 |
| `naive_rag` | 关键词检索 + LLM | 报告检索词构造，避免人为弱化 |
| `lightrag` | LightRAG 图索引（无规则） | 与完整系统同一语料库构建，公平对比 |
| `mingmu` | **完整系统**：规则 + LightRAG + 报告 | — |

### 5.2 组件消融（ablation，顶刊审稿人必问）

| 消融配置 | 目的 |
|---|---|
| rule_only | 规则引擎单独贡献 |
| kg_only | 图检索单独贡献 |
| llm_only | LLM 仲裁单独贡献 |
| rule+kg | 无 LLM 仲裁 |
| full | 完整系统（对照） |

### 5.3 核心对比指标（5 项 + 统计检验）

1. High-risk sensitivity
2. High-risk specificity
3. F1
4. Exact 4-level accuracy
5. Cohen's κ

**推断统计（非仅点估计）**：系统 vs 各基线用 **McNemar 检验**（配对分类）；所有指标报 **95% bootstrap CI（1000 次重采样）**；多重比较用 Holm 校正。检索效率指标：context char count、evidence chunks retrieved、expert Likert。

---

## 6. 验证设计（数据集中心，v3.0 · 四阶段）

详见 medical-agent-planner `references/validation_design.md`。

### 6.0 验证数据集（作者已勾选，≥2）

| 数据集 ID | 角色 | 来源类型 | 来源 | 目标规模 | 金标准方式 | 独立性轴 |
|---|---|---|---|---|---|---|
| dev-guideline-label | development | guideline | FDA DailyMed 青光眼药物说明书 food/dietary 章节 + AAO PPP Primary Open-Angle Glaucoma (最新版) + 中国青光眼指南 + 机制文献池 (咖啡因×眼压/甘草×低钾/黄酮×CYP/OCT) — 与规则库同步构建 | 400 | label_guideline | source |
| intval-exam-bank | internal_consistency_test | exam_bank | 执业药师资格考试历年真题 (饮食指导/用药教育章节) + USMLE-style 青光眼药理 MCQ，自带标准答案 | 200 | exam_answer_key | source |
| extval-literature-cases | external_validation | literature | PubMed case reports 2016-2026 三池合并去重（食物/饮食×药物 case reports 32 + 草药×西药 85 + 补充剂×抗凝 105 ≈ 200 候选，Phase 2 计量已验证），目标筛入 100+ 例；通用长尾病例按 D 决策（2026-10-08）用作范围外拒识行为测试层（期望 UNKNOWN、误 LOW=0 硬约束），域内分级由题库（powered 灵敏度，自编披露）+ 域内病例系列（n=5）+ 专家盲评承担 | 100 | expert_adjudication | source |

构建位置：`data/datasets/<id>/cases.jsonl`（schema 见 `assets/directory_scaffold.md`，provenance 必填）。

### Phase 1：规则一致性测试（数据集：dev-guideline-label，n = 400）

**验收**：完整系统在 cases 上达成 100% 一致。

### Phase 2：内部验证（数据集：intval-exam-bank，n = 200）

**分配**：High 80 / Medium 60 / Low 50 / Unknown 10

**题库纪律**：题目按难度与考点分层抽样；去除与规则库直接同源的条目（防止规则"背题"）；记录题目知识点 → 规则 ID 映射供误分归因。

**验收**：sens ≥ 0.70，spec ≥ 0.60，4-level ≥ 0.50。

### Phase 3：外部验证（数据集：extval-literature-cases，n = 100，冲刺 150）

**数据渗漏协议（顶刊级关键项）**：
- **去自渗漏**：外部病例的源文献 PMID 必须与证据语料库/LightRAG 索引去重——病例本身及其衍生综述不得进入系统知识库；
- **知识截止锚定**：记录系统知识库构建日期，外部病例仅使用该日期前发表者，或分组报告"截止前/后"敏感性分析。

**金标准升级（双标注 + 裁决）**：每例由 2 名标注者独立标注（1 名眼科/药学专家 + 1 名研究者），不一致病例由第 3 名专家裁决；报告标注者间一致性（Cohen κ，目标 ≥ 0.7）。

**样本量精度声明**：n=100 时 sens/spec 95% CI 半宽约 ±0.07–0.09（p≈0.85 处）；冲刺 150 例收窄至 ±0.06。若病例池不足以支撑，在论文中报告 precision-based 解释框架。

**验收**：sens ≥ 0.70，spec ≥ 0.80；**并报告泛化落差 generalization gap = 内部指标 − 外部指标**（高危敏感度 gap ≤ 0.10 为优，> 0.10 触发 triage）；按严重度等级报告混淆矩阵。

### Phase 4：盲法专家评估（顶刊级升级：30 例 × 3 专家 + 系统对照 + 决策影响子研究）

原模板（8 例 × 3 专家）对顶刊过薄，升级为三层：

1. **系统 vs 专家对照**：30 例分层抽样的病例小品（vignette，覆盖 13 条规则与各严重度），3 名专家独立盲评；以专家小组共识为参照标准，报告**系统 sens/spec vs 单专家 sens/spec 分布**（系统能否达到或超越单专家水平是顶刊级命题）；一致性用 Fleiss κ 与 **Gwet's AC1**（κ 边际偏倚稳健替代）双报告。
2. **报告可用性**：每例 Likert 5 分（机制可读性/建议可执行性/证据充分性）+ 自由文本。
3. **决策影响子研究（睛明同源设计，轻量版）**：对系统与专家不一致的病例，专家在**看系统报告前/后**两次给出处置建议，测量建议改变率与采纳率（change + acceptability）。此子研究为专家志愿者 + 病例小品，无患者数据，伦理上按豁免类处理（在 ETHICS.md 声明）。

**验收**：系统-专家 κ ≥ 0.6；Fleiss κ ≥ 0.6；≥80% 系统建议被专家评为"可接受或以上"。

### Phase 5（横切分析，贯穿 Phase 2–4；顶刊审稿标配）

| 分析 | 内容 | 验收/报告方式 |
|---|---|---|
| 校准度 | confidence_score vs 正确率：校准曲线 + ECE | 报告 ECE ≤ 0.15；校准图进附录 |
| 安全性（FN 深挖） | 所有 high-risk 假阴性逐例根因归因（规则缺失/检索缺失/仲裁错误/金标准争议） | FN 根因表进正文；"安全优先"叙事 |
| 报警负担 | 每百次筛查触发报警数、over-alert 率、number-needed-to-review | CDS 临床落地可行性论证 |
| 亚组公平性 | 老年≥65 / 肾功能不全 / 抗凝 / 糖尿病 亚组 sens/spec | 亚组表；无显著落差声明或讨论 |
| 稳健性 | 同义词/别名/中英互换扰动样本（≥50 对）重测 | 扰动前后 4-level accuracy 落差 ≤ 0.05 |

**报告规范与预注册（顶刊门槛项）**：
- 按 **TRIPOD-AI + DECIDE-AI** 检查清单组织报告（Writer 阶段逐项核对，清单存 `docs/`）；
- 外部验证分析方案在揭盲前于 **OSF 预注册**（指标、验收线、亚组定义冻结）；
- 代码与可公开数据（去版权题库后的用例）投稿时存 Zenodo 获取 DOI；FAIR 清单由 `nature-data` 技能产出。

---

## 7. 项目结构

```
<project_root>/
├── README.md
├── PLAN.md                         # 本文档
├── pyproject.toml
├── .gitignore
├── .env.example
├── .planner.config.json            # Phase 1 调研输出（scaffold 已生成）
│
├── src/mingmu_agent/           # 核心包
│   ├── __init__.py
│   ├── schemas.py
│   ├── normalize.py
│   ├── risk_rules.py
│   ├── evidence_store.py
│   ├── lightrag_adapter.py
│   ├── naive_rag.py
│   ├── llm_client.py
│   ├── safety_agent.py
│   └── report.py
│
├── configs/
│   ├── rules.yaml                  # 规则配置
│   ├── prompts.yaml
│   └── settings.example.yaml
│
├── data/
│   ├── raw/
│   ├── seed/
│   │   ├── entities_a.csv
│   │   ├── entities_b.csv
│   │   ├── evidence_chunks.jsonl
│   │   ├── interactions_gold.jsonl（deferred：金标准交互对由 dev-guideline-label cases 承担）
│   │   └── interactions_layer1_literature.jsonl
│   └── processed/lightrag_index/
│
├── scripts/
│   ├── build_entity_a_registry.py
│   ├── build_entity_b_registry.py
│   ├── fetch_pubmed.py
│   ├── build_evidence_base.py
│   ├── build_lightrag_index.py
│   ├── generate_cases.py
│   ├── run_baselines.py
│   ├── run_multiseed.py
│   ├── evaluate.py
│   ├── generate_paper_figures.py
│   ├── generate_paper_tables.py
│   └── run_demo_cases.py
│
├── app/streamlit_app.py
│
├── tests/
│   ├── test_normalize.py
│   ├── test_risk_rules.py
│   ├── test_evidence_store.py
│   └── test_integration.py
│
├── outputs/
│   ├── figures/
│   ├── tables/
│   ├── paper/
│   └── baseline_predictions.jsonl
│
└── docs/
    ├── data_sources.md
    └── rule_rationale.md
```

---

## 8. 数据源清单（带访问方法）

> 详见 §X.2 数据可及性表的填充版本。每条数据源记录：类型、用途、访问方式、国内镜像、备选。

| 数据源 | 类型 | 用途 | 访问方式 | 国内镜像 |
|---|---|---|---|---|
| TBD | ... | ... | ... | ... |

---

## 9. 详细任务清单（可执行块）

> 每个 Phase 内的任务尽可能并行；Phase 之间一般有依赖。

### Phase 0：项目初始化（预计 0.5 天）

- [ ] **T0.1** 在 `<project_root>` 初始化 git 仓库
  - verify: `git status` 显示 main 分支
- [ ] **T0.2** 编写 `pyproject.toml`、`.gitignore`、`.env.example`、`README.md`（scaffold 已生成骨架）
  - verify: `pip install -e .` 成功
- [ ] **T0.3** 按 methodology_skeleton 契约**全新重写** 8 个模块（零迁移、零前作内容，作者 2026-10-06 选定）：
    risk_rules / normalize / evidence_store / naive_rag / safety_agent / report + llm_client（LLMConfig/DualLLMClient 契约）+ schemas 扩展
    - verify: pytest 全绿（含域词零残留断言）+ streamlit 全部依赖符号可导入
  - verify: `python -c "import mingmu_agent"` 不报错
- [ ] **T0.4** 运行 `pytest` 确认基线测试通过
  - verify: 所有测试通过

### Phase 1：知识库构建（预计 1.5–2 周，**最大瓶颈**）

**并行 Subagent 任务**：

- [ ] **T1.1** 构建 `data/seed/entities_a.csv`（106+ 条）
  - **Subagent A1（Explore）**：调研 国家卫健委《按照传统既是食品又是中药材的物质目录》四批合计 106 种 (2002/2019/2020/2024-08 批次) + 常见风险食物扩展集 (西柚/酒精/咖啡因/富维K/富钾/酪胺等 ~20 种)
  - **Subagent A2（Explore）**：调研 TBD
  - **Subagent A3（编码）**：合并为 CSV，手工标注 flags
  - verify: `wc -l data/seed/entities_a.csv ≥ 106`

- [ ] **T1.2** 构建 `data/seed/entities_b.csv`（60+ 条）
  - 同 T1.1 模式

- [ ] **T1.3** 构建 `data/seed/evidence_chunks.jsonl`（250+ 条证据）
  - **Subagent C1（Explore）**：PubMed E-utilities 检索
  - **Subagent C2（Explore）**：FDA DailyMed 抓取
  - **Subagent C3（Explore）**：LiverTox / NCCIH 抓取
  - verify: 证据级别分布合理；至少 50 条 Level A/B

### Phase 2：规则引擎（预计 3 天）

- [ ] **T2.1** 编写 `configs/rules.yaml`（**13 条规则**（PLAN §4.1）+ 4 条患者因素升级（§4.2））
  - **Subagent D（Explore）**：为每条规则检索 2–3 篇 PubMed 支持文献（含 PMID）
  - verify: YAML 合法；每条规则至少有 1 篇文献支持（PMID 落 `citations` 字段）
- [ ] **T2.2** 运行规则引擎单元测试
  - verify: `pytest tests/test_risk_rules.py` 通过
- [ ] **T2.3** 编写 `docs/rule_rationale.md`
  - verify: 文档完整覆盖 13 条规则 + 升级因子，含证据分级（A–E）

### Phase 3：检索与基线（预计 1 周）

- [ ] **T3.1** 构建 LightRAG 索引（191 单元，语料 `data/processed/lightrag_corpus.jsonl`）
  - verify（量化 QA 验收线，全过才算完工）:
    1. `data/processed/lightrag_index/` 含完整 KV stores，且 `degraded_mode` 无降级标记（progress 显式 false）；
    2. 实体/关系数量级基线：参照冒烟（8 单元 → 40 实体/40 关系），全量 191 单元预期实体 ≥ 600、关系 ≥ 300（数量级骤降即停机排查，不得静默验收）；
    3. 抽样 grounding ≥ 5 查询（咖啡因×噻吗洛尔、甘草×乙酰唑胺、圣约翰草×环孢素、银杏×华法林、浓茶×乙酰唑胺），逐一核对命中证据块；
    4. 幂等性测试：重复插入同批语料，实体数不翻倍（防重复构建）；
    5. `check_index_freshness.py` 转 FRESH（对 rules SHA `6f42b0c2…` 及之后版本）；
    6. 查询模式约定：Chat 问答 = hybrid；筛查管线证据 = EvidenceStore（关键词层）——naive/local/global 模式仅用于 Phase 5 基线对比，不做日常问答。
- [ ] **T3.2** 实现四档基线
  - verify: 四种方法在 5 个示例 case 上都能输出报告
- [ ] **T3.3** Naive RAG 测试
  - verify: 经典 high-risk case 能召回关键证据

### Phase 4：验证集构建（预计 1.5 周）

- [ ] **T4.1** dev-guideline-label（n≈400）：说明书 food 章节 + 指南 + 机制文献 → 与规则同步枚举生成 cases
  - verify: 每例 provenance（PMID/SET ID/指南条目）非空
- [ ] **T4.2** intval-exam-bank（n≈200）：真题知识点化改写 + 难度/考点分层抽样；去除与规则直接同源条目；记录题目→规则 ID 映射
- [ ] **T4.3** extval-literature-cases（n=100，冲刺 150）：三病例池去重筛入
  - **渗漏协议**：源文献 PMID 与证据语料/LightRAG 索引去重（去自渗漏）；按知识库构建日期标注知识截止轴
  - **双标注**：2 人独立标注 + 第 3 人裁决，报告 Cohen κ（≥0.7）
- [ ] **T4.4** Phase 4 专家盲评包导出：30 例分层 vignette（覆盖 13 规则×严重度）+ 盲评表 + 决策影响前后测表（报告前/后两次处置建议）
- [ ] **T4.5** OSF 预注册：冻结外部验证指标、验收线、亚组定义（揭盲前完成）
  - verify: OSF registration DOI/链接写入 `.executor/progress.json`

### Phase 5：评估与论文图（预计 1.5 周）

- [ ] **T5.1** 运行 `scripts/evaluate.py`，输出性能矩阵（4 基线 + 5 消融 × 3 数据集）
- [ ] **T5.2** 推断统计：McNemar（系统 vs 各基线，Holm 校正）+ 95% bootstrap CI（1000 次）
- [ ] **T5.3** 横切分析（PLAN §6 Phase 5）：校准（ECE）/ FN 根因表 / 报警负担 / 四亚组公平性 / 同义词扰动稳健性
- [ ] **T5.4** 生成论文图（架构、性能、检索效率、专家一致性、Demo、推理轨迹）
  - **调用 `nature-figure` skill**，按 **`outputs/figures/contracts/figure{1-5}_*.yaml`** 中的 contract 生成。Contract 由 scaffold 自动 emit（Python backend，NMI pastel palette，600 dpi，SVG+PDF+TIFF+PNG，可编辑文本）。
  - **5 张标准图**：
    - Figure 1 — 系统架构（`schematic_led_composite`）
    - Figure 2 — 性能多 seed（`quantitative_grid`，forest + 混淆矩阵 + metric bar + 效率散点）
    - Figure 3 — 专家一致性（`quantitative_grid`，Fleiss κ + system-vs-expert heatmap + Likert）
    - Figure 4 — Demo case 报告（`image_plate_plus_quant`，input + rules + evidence pyramid + traceability）
    - Figure 5 — 推理轨迹（`schematic_led_composite`，swim-lane + latency + KG path network）
  - 每张图必须附 `outputs/figures/source_data/figure{N}_*.csv`（YAML contract 中已声明 schema）
  - 后端锁定 **Python**（matplotlib + seaborn + networkx），不混用 R
  - 配色锁定 **NMI pastel**（色盲安全，CMYK 友好）
  - verify: `ls outputs/figures/figure{1-5}_*.{svg,pdf,tiff,png}` 共 20 个文件
- [ ] **T5.5** 生成论文表（注册表、规则、性能（含 CI）、消融、横切分析、验证分布）

### Phase 6：交互式界面（预计 2–3 天）

- [ ] **T6.1** 复用并改写 TongYuan `streamlit_app.py`
  - verify: `streamlit run app/streamlit_app.py` 启动；demo case 返回正确报告

### Phase 7：论文写作（预计 2–3 周）

> **Nature skill 编排**：本阶段大量调用 `nature-*` skill 完成 Nature 风格稿件生产。

- [ ] **T7.1** 论文大纲（IMRaD）—— 用 `nature-writing` 选定 article architecture
- [ ] **T7.2** Methods —— 用 `nature-writing` 起草，复用 TongYuan 方法节，按域改写
- [ ] **T7.3** Results（基于 Phase 5 数据）—— 用 `nature-writing` evidence ladder
- [ ] **T7.4** Introduction —— 用 `nature-citation` 给段落补 CNS 引用 backbone；用 `nature-reader` 深读 3–5 篇 cornerstone 引用做中英对照
- [ ] **T7.5** Discussion —— 用 `nature-writing` 中心贡献 + 证据意义 + 与前人关系 + 限制 + 未来
- [ ] **T7.6** 每节定稿后用 `nature-polishing` 润色（含中文初稿翻译）
- [ ] **T7.7** Data Availability 节用 `nature-data` 起草（GitHub + Zenodo + 数据源 + LLM provider）
- [ ] **T7.8** Highlights + Graphical Abstract + Cover Letter
- [ ] **T7.9** Supplementary
- [ ] **T7.10** **TRIPOD-AI + DECIDE-AI 检查清单逐项核对**（对照 §6 报告规范），清单存 `docs/reporting_checklist.md`
  - verify: 清单每条标注页码/章节号；不适用项写明理由

### Phase 8：投稿准备（预计 3–5 天）

- [ ] **T8.1** 按目标期刊格式调整
- [ ] **T8.2** 参考文献整理（Vancouver / Harvard / MDPI）—— 用 `nature-academic-search` 验证 DOI 和元数据
- [ ] **T8.3** GitHub 仓库整理 + Zenodo DOI
- [ ] **T8.4** Cover letter + CRediT + 数据可用性声明（T7.7 已起草）

### Phase 9：修回（投稿后，预计 1–4 周，按 major/minor revision 决定）

> **Nature skill 编排**：用 `nature-response` 处理 editor decision letter。

- [ ] **T9.1** 解析 editor decision letter + reviewer comments，建立 R1.1/R1.2/R2.1 编号
- [ ] **T9.2** 用 `nature-response` 起草逐点回复（response strategy + tracker table + draft letter）
- [ ] **T9.3** 按回复信承诺修改 manuscript，记录 line/figure/table 变更
- [ ] **T9.4** 补做 reviewer 要求的实验/分析（如适用）；不能做的标 `AUTHOR_INPUT_NEEDED`
- [ ] **T9.5** 重投 + 更新 cover letter

### Phase 10（可选）：会议汇报

- [ ] **T10.1** 用 `nature-paper2ppt` 把 manuscript 转成中文 PPTX（12–16 页，16:9）
- [ ] **T10.2** QA report + asset manifest

---

## 10. Subagent 并行策略

### 10.1 Subagent 类型选择

| 任务 | Subagent 类型 | 数量 | 并行度 |
|---|---|---:|---|
| 文献调研（数据库/监管源/政策） | `Explore` | 4–6 | 高 |
| 数据抓取与整合 | `Explore` + 编码 | 2–3 | 中 |
| 代码迁移与改写 | 默认（编码） | 1 | 低（顺序） |
| 规则依据文献检索 | `Explore` | 1 | 中 |
| 验证用例构建 | `Explore` | 3 | 高 |
| 论文章节撰写 | 默认 | 1（顺序） | 低 |

### 10.2 关键并行机会

**机会 1：知识库三件套同时构建**（Phase 1）
**机会 2：四档基线 + 评估流水线**（Phase 3 完成后）
**机会 3：论文章节并行初稿**（Phase 5 完成后）

---

## 11. 时间线（16 周 + 缓冲，对齐顶刊级设计）

| 周 | 主要工作 |
|---:|---|
| 1 | Phase 0 + Phase 1 启动（实体名录 + 证据语料） |
| 2 | Phase 1 完成 + Phase 2 规则（13 条 + 升级因子，逐条 PMID） |
| 3 | Phase 3 检索与基线（4 基线 + 5 消融框架搭好） |
| 4 | Phase 4 验证集：dev 400 + intval 200；**确定双标注 2+1 人选**；OSF 预注册起草 |
| 5 | Phase 4 续：外部病例三池筛入 + 去渗漏 + **分批双标注**；OSF 注册提交（揭盲前） |
| 6 | Phase 5 评估：性能矩阵 + 推断统计 + 横切分析（校准/FN 根因/报警负担/亚组/稳健性） |
| 7 | Phase 5 续出图 + **Phase 4 专家盲评窗口（30 例 × 3 专家，异步两轮 + 决策影响子研究）** |
| 8 | Phase 6 Streamlit（医生端 + 患者端双模式） |
| 9–12 | Phase 7 论文写作（TRIPOD-AI/DECIDE-AI 清单同步核对） |
| 13 | Phase 8 投稿准备（Zenodo DOI + 报告清单终核） |
| 14–16 | 内审 + 润色 + 投稿 |
| 17+ | 审稿周期（乐观 3–6 个月出首轮意见） |

**关键路径**：Phase 1（数据）→ Phase 3（检索）→ Phase 5（评估）→ Phase 7（写作）。
**异步任务**：外部病例双标注（第 5 周起分批 25 例/批）与专家盲评（第 7 周窗口）——专家档期应提前 2 周锁定。

---

## 12. 目标期刊与投稿策略（设计对齐顶刊，落点弹性）

> **设计哲学（作者 2026-10-06 指示）**：IF 3-5 是落点区间，不是设计标准。研究设计全环节（强基线、消融、双标注金标准、预注册、TRIPOD-AI/DECIDE-AI、决策影响子研究）按 **npj Digital Medicine / Ophthalmology 级**审稿标准构建——降档投稿时是"降维打击"，结果突出时保留上探空间。课题组前作「睛明」即以 JAMA Ophthalmology 标准设计并投稿，本项目沿用该工作方式。

### 12.1 一志愿：*Journal of Medical Internet Research*

**适配理由**：
- 医学信息学 CDS 主阵地，接受"方法学 + 决策支持系统"全栈叙事（系统 + 两层验证 + 决策影响）
- TRIPOD-AI/DECIDE-AI 报告规范在 JMIR 体系接受度高
- 本项目两层验证设计（100+ 文献病例泛化 + 专域盲评）在 JMIR 属超配

### 12.2 备选与上探

| 梯队 | 期刊 | 触发条件 | 风险 |
|---|---|---|---|
| 上探（结果突出时） | npj Digital Medicine / JAMA Ophthalmology (Letters) | sens/spec ≥ 0.85/0.85 + 泛化 gap ≤ 0.05 + 决策影响改变率 > 60% | 审稿周期长；需零瑕疵的渗漏控制 |
| 平档 | Frontiers in Pharmacology | 常规结果 | 方法学深度要求略低 |
| 平档 | Computational and Structural Biotechnol J | KG/规则贡献为主叙事时 | KG-DFI (10.34133/csbj.0205) 发表地，可比性强 |
| 兜底 | Pharmaceuticals | 时间压力时 | — |

### 12.3 投稿顺序策略

1. 结果达标上探线 → npj Digital Medicine（或以 Correspondence 形式快速进 JAMA Ophthalmology）
2. 常规结果 → JMIR → 若 reject 转 Frontiers in Pharmacology
3. 若再 reject → Pharmaceuticals 兜底
4. 终审校准在 Writer Phase 7_9 由 `journal-matchmaker` 依成稿质量执行

**Special Issue 关注**：留意 JMIR/Frontiers 的 LLM-in-healthcare、medication safety 专刊征稿

---

## 13. 风险与缓解

> **Limitation 披露**：分析方案未正式预注册（OSF skipped per author decision 2026-10-08）。验收线在设计阶段冻结（docs/expert_review/OSF_PREREG_DRAFT.md v1.0）但未经第三方时间戳确认。论文 Limitations 章节须如实披露。

| 风险 | 概率 | 缓解 |
|---|---|---|
| 主名录数据获取难 | 中 | 多源核对（监管公告 + 已发表论文） |
| 外部病例池筛入不足 100 例 | 中 | 三池合计 ≈200 候选已验证；可扩检索窗或纳入青光眼/眼压×AE 池（478 篇）补充；precision-based 解释框架兜底 |
| 双标注 + 裁决排期拖长 | 中 | 标注者 2+1 早在 Executor Phase 1 即确定；分批送标（每批 25 例） |
| 专家盲评协调难（30 例×3 专家×两轮） | 中 | 复用既有专家网络；vignette 异步在线填写；单次 45 分钟内 |
| 顶刊级设计超配导致 16 周排期紧张 | 中 | 任务已重排（Executor Phase 4/5 各 +0.5 周）；消融与横切分析脚本与评估同批跑；必要时决策影响子研究降为探索性分析 |
| 与已有工作重复（含前作睛明） | 低 | Introduction 显式边界声明（实体对/机制库/数据集均不同）；引用睛明为系列前作 |
| PubMed 检索召回率低 | 低 | 与文献管理员合作；中英文双查 |
| LightRAG 索引内存不足 | 低 | 复用 TongYuan 索引配置；分批构建 |
| Command Code 网关不稳 | 低 | 双兜底：DeepSeek 官方 key + bigmodel glm-5.3-flash（睛明验证路径）；LLM 仅仲裁不判死 |

---

## 14. 执行入口

**Claude 开始执行时的标准流程**：

```
1. 读取本 PLAN.md（已完成）
2. 检查 git status & 当前文件树
3. 按 Phase 顺序执行（见 §0 与 §9）
4. 每完成一个 Phase 更新 TodoWrite
5. 关键节点（如数据构建完成、评估完成）通知用户确认
```

**Claude 启动命令**（用户在与 Claude 的下一轮对话时使用）：

> 请按 `<project_root>/PLAN.md` 执行 Phase 0，然后启动 Phase 1 的三个并行 subagent。

或更精细：

> 请执行 `<project_root>/PLAN.md` 的 T0.1–T0.4，verify 全部通过后停下来等我审查。

---

## 15. 附录：关键文件草稿

### 15.1 `pyproject.toml`

见 scaffold 生成的实际文件。

### 15.2 实体清单采样（写入 README）

（待 Phase 1 完成后填充）

### 15.3 论文标题（候选）

1. 明目: a rule-based decision support framework for 食物-药物相互作用 (FDI) 可解释筛查：药食同源食物及常见风险食物 × 眼科降眼压药物 screening
2. Development and validation of a knowledge-graph-augmented 食物-药物相互作用 (FDI) 可解释筛查：药食同源食物及常见风险食物 × 眼科降眼压药物 screening system
3. A pharmacological rule-based clinical decision support system for 食物-药物相互作用 (FDI) 可解释筛查：药食同源食物及常见风险食物 × 眼科降眼压药物

---

**PLAN.md v1.0 — 2026-10-06**（由 medical-agent-planner skill 生成）

---

## 16. 执行日志 / Progress Log

| 日期 | 事件 | 操作者 |
|---|---|---|
| 2026-10-06 | PLAN.md v1.0 创建，项目立项 | medical-agent-planner skill |
