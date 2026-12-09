# 明目论文大纲（T7.1）— IMRaD + 证据映射 + 措辞约束

> 状态：Branch B（F4 快照 2026-10-09，专家结果回传后由 f4_decision 翻转 A 局部升级）
> 数字来源纪律：全部数字引自冻结产物（phase5_metrics / stat_inference / ablation /
> perturbation_v2 / noise_variants / fn_root_cause / provenance），禁用临时输出。
> 措辞纪律：D9（禁 internal validation sensitivity 表述；intval=conformance）+ D4（校准撤回）+ D5（语料版本）。

---

## 0 标题（三选一，A1 后调整措辞）

1. **Mingmu: an explainable rule-based decision support system for food–drug interaction
   screening in glaucoma pharmacotherapy — development and a four-semantics safety-focused literature-based evaluation**
   （主打安全拒识+特异度的外部验证；consistency test 不进标题）
2. Development and consistency-based evaluation of a knowledge-graph-augmented explainable
   screening system for herb–drug interactions in ophthalmic practice
3. A three-layer clinical decision support system for food–eye-drop interactions:
   deterministic rules, knowledge-graph retrieval, and LLM arbitration

## 1 Abstract（~250 词骨架）

- **Background**：青光眼局部用药终身治疗 × 药食同源饮食文化 → FDI 询问无系统化工具；
  LLM 直接回答存在幻觉与不可溯源（层1 基线证据：pure_llm 无依据断言 228 次）。
- **Methods**：三层架构（15 规则引擎 + LightRAG 1867/2342 图 + LLM 仲裁，v2.2 升级硬底线）；
  四层验证设计（一致性检验 233 / 范围外拒识 115 / 阴性对照 186 / 域内病例系列 8）。
- **Results**（全部带语义标签）：范围外拒识 **100%**（false-LOW=0）；阴性特异度 **100%**；
  一致性 conformance **0.923**（锚定子集 0.859）；病例系列 0.625（n=8，CI 警示）；
  消融 rule_only 0.927≈full 0.923；扰动落差 0.000（模板）/危险 0（字符噪声×4 类）。
- **Conclusions**：确定性规则层承载分级、全链路可溯源的架构在安全关键指标上全项达标；
  LLM 层贡献可解释性而非分级增益；专家双标注进行中（Branch B 措辞）。

## 2 Introduction（~800 词，7_6 门）

1. 青光眼用药终身性 × 药食同源补剂消费率 → 未满足需求
2. 现有 FDI 工具缺口：通用型不覆盖眼科局部用药；LLM 端到端不可溯源
3. 首创性声明（PubMed 全时段 FDI×眼科系统=0 已核验）
4. 贡献四条（PLAN §14.4，A1 措辞已修正）

## 3 Methods（~2000 词，7_5 门；细节源=methods_disclosure_notes D1–D10）

| 小节 | 内容 | 证据指针 |
|---|---|---|
| 3.1 系统架构 | 三层流水线 + 图1；v2.2 迭代披露（D1：FN 驱动工程迭代） | provenance.json |
| 3.2 规则引擎 | 15 规则/4 升级因子/36 引文，SHA 冻土 | rule_list.csv |
| 3.3 知识图谱 | 193 语料单元→1867/2342 graphml；grounding 5/5 | phase4_build_result |
| 3.4 仲裁层 | ±1 级 + v2.2 升级硬底线（提示词+代码双强制） | safety_agent.py L55/L165 |
| 3.5 数据集 | 四层设计 + A1 一致性定性 + 128 锚定子集 | 各 dataset.meta.json |
| 3.6 基线与消融 | 4 基线 + 5 消融；查询对齐（实体词）；语料版本声明（D5） | ablation_matrix.csv |
| 3.7 统计 | McNemar/Holm/bootstrap + 归一化安全修复（v2.2.1） | stat_inference.json |
| 3.8 伦理与专家 | 双盲标注设计；C4 pending 声明 | EXPERT_PANEL.md |

## 4 Results（~1500 词，7_4 门；只引冻结数字）

| 小节 | 数字 | 图表 |
|---|---|---|
| 4.1 一致性检验 | conformance 0.923 [0.888,0.953]；锚定子集 0.859 vs 无锚 1.000（自证披露） | 表 perf_by_dataset |
| 4.2 范围外拒识（安全主指标） | UNKNOWN 率 1.0，false-LOW=0（575/575）；基线对照 pure_llm 0.485 | 图2 panel_a |
| 4.3 阴性特异度 | 1.0（vs pure_llm 0.908） | 同上 |
| 4.4 消融 | rule_only 0.927 ≈ full 0.923；kg_only 0.127；llm_only 0.518 | 表 ablation_matrix |
| 4.5 泛化落差 | conformance→transfer：sens −0.316 / acc −0.298（gap 列+FN 根因表归因） | fn_root_cause.csv |
| 4.6 稳健性与安全 | 扰动 v2 双臂 PASS + 噪声 3 变体危险=0；归一化 v2.2.1 修复案例 | perturbation_v2.json |
| 4.7 校准（诚实节） | raw ECE 0.521 未达标；isotonic 尝试撤回（D4）；置信度 4 档局限（D10） | phase5_calibration.json |
| 4.8 病例系列 | inscope 0.625（n=8，CI 警示）；姜黄×他克莫司 rule_no_fire 案例解剖 | 表 fn_root_cause |

## 5 Discussion（~1200 词，7_7 门）

1. 主发现：安全关键行为（拒识/阴性）全项达标 + 可解释性架构
2. 与前人关系：通用 FDI 工具 / LLM 端到端 / 睛明前作差异化
3. FN 驱动迭代作为工程方法学叙事（D1）
4. 限制（逐条）：ECE 未解决（D4）/inscope n=8（D6）/语料题录级（D5）/
   输入侧因素依赖（D2）/扰动覆盖范围（噪声类型）/专家进行中（D9）
5. 未来：目录扩展路线图（姜黄案例）+ inscope 增容 + 连续置信度

## 6 图表清单

- 图1 架构 ✅ / 图2 性能（panel_b/c Writer 精修）✅ / 图3 专家一致性 ⏳C4 /
  图4 Demo 案例 ✅ / 图5 推理轨迹 ✅
- 表：一致性检验、拒识与特异性、消融、FN 根因（精选）、泛化落差

## 7 Branch B 措辞红线（写作时全程生效）

- ❌ internal validation sensitivity / expert-validated / expert-converged / calibrated ECE 达标
- ✅ design-conformance / safety-focused external validation / literature-derived labels
  (pending expert confirmation) / raw ECE 未解决（D4）
- 翻转条件：C4 专家回传 → f4_decision Branch A → 局部升级重写（结构不变）
