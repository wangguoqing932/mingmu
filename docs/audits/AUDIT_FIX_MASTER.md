明目项目 修复清单
（完整版 · 含第一轮与第二轮全部待修项）
日期：2026-10-09

════════════════════════════════════════
【致命·先决定】
════════════════════════════════════════

A1 内部题库循环论证
 - gold 由 build_dataset_intval.py L160 gold=rule["severity"] 生成
 - 233例里105例无证据锚定
 - 三处口径打架: meta.json写exam_answer_key / construction_disclosure承认非真题
   / dataset_summary写rule_engine_reconstruction
 - 三选一: (1)降级为consistency test，摘要删"internal validation sensitivity"
           (2)只用128例有锚子集 (3)人类专家双标注重建
 - 验收: 全文grep "internal validation" 无旧表述

 ▶▶ 进展 2026-10-09: 已选方案(1)+(2)，role 改为 internal_consistency_test，
    ground_truth_method 改为 rule_engine_design_intent，
    新增 phase5_anchored_subset.json（128例有锚 acc 0.859 / 105例纯设计表 acc 1.000）
 ▶▶ 残留: dataset.meta.json 的 source_ref 仍写"执业药师历年真题…自带标准答案"，
    与同文件新字段自相矛盾 → 见第 1 条

A2 泛化落差未产出
 - PLAN L308 要求 generalization gap = 内部-外部
 - figure2 契约有 panel_c_generalization_gap
 - 做: performance_by_dataset.csv 加 generalization_gap 列 + 补 figure2 panel C 数据

 ▶▶ 进展 2026-10-09: 列已加，但 performance_by_dataset.csv 只有 inscope 一行有值；
    figure2 源数据 40 行，有 gap 值的行 = 0 → 见第 3、4 条

════════════════════════════════════════
【严重】
════════════════════════════════════════

B1 稳健性扰动没做
 - PLAN L328 要求≥50对同义词/别名/中英互换，落差≤0.05
 - crosscut_analysis.json 里 robustness_perturbation 还是 TODO

 ▶▶ 进展 2026-10-09: 已跑 58 对，但设计只是"别名→归一化→同一ID"，
    必然通过（drop=0.0, flips=0），测的是归一化层不是稳健性 → 见第 5 条

B2 校准严重超标
 - calibration_ece = 0.502，目标 ≤0.15
 - 在 dev 上做温度缩放或 isotonic 后重算

 ▶▶ 进展 2026-10-09: 已做 isotonic，intval ECE 0.521→0.027，达标并已披露
 ▶▶ 残留: 校准未接进预测导出（见第 9 条）；置信度阶梯过粗（见第 10 条）

B3 消融只跑了3/5
 - 只有 rule_only / rule_kg
 - 缺 outputs/phase5_ablation.json 和 outputs/tables/ablation_matrix.csv
 - run_ablation.py 和 ablation_predictions.jsonl 未git提交

 ▶▶ 进展 2026-10-09: 已补齐 5 变体，矩阵已生成，脚本已入 git —— 已完成

B4 专家面板未落地
 - figure3_expert_agreement.csv 只有表头0行
 - EXPERT_PANEL.md 还有 [待填]x9，双标注0例，无kappa文件
 - 先统一设计: 契约说4人 / PLAN说3人 / 文档说2+1

 ▶▶ 进展 2026-10-09: 无变化，仍 [待填]x9、figure3 仍 96 字节 0 行
 ▶▶ 另: F4 判定快照过期（10-08），必须重跑 → 见第 7 条

B5 唯一独立外部集只有8例
 - cases_inscope.jsonl 全部 gold_status = provisional_pending_dual_annotation
 - 这里系统只有62.5%准确率，vs自编题库92.3%

 ▶▶ 状态: 未变，依赖专家双标注（同 B4）

B6 样本量四处打架
 - layer1: meta写118 / 表写115 / 实际115
 - inscope: meta写5 / 表写8 / 实际8
 - 统一为 115 / 186 / 8

 ▶▶ 进展 2026-10-09: 表已统一（dataset_summary / validation_distribution 均已正确）
 ▶▶ 残留: extval 的 dataset.meta.json 仍写 118 与 5 → 见第 2 条

════════════════════════════════════════
【清理】
════════════════════════════════════════

C1 progress.json 数字漂移: entity_a 127→133, entity_b 60→62
 ▶▶ 已完成（现为 133 / 62）

C2 performance_by_dataset.csv 列名 n→n_predictions
 ▶▶ 已完成（现为 n_predictions + n_cases 两列）

C3 state.json lifecycle_stage 还是 executor，应切 writer
 ▶▶ 已完成（现为 writer，in_progress: writer.t7.1_outline）

C4 中文路径致venv崩溃: .pth指向含中文路径，必须设 PYTHONUTF8=1
 ▶▶ 已缓解：新增 docs/DEV_RUNBOOK.md 写明前置条件与迁移方案
 ▶▶ 可选：挪到纯 ASCII 路径（P1，未做）

C5 git add run_ablation.py + ablation_predictions.jsonl
 ▶▶ 已完成（工作区干净，三个新脚本均已跟踪）

C6 configs/rules.yaml L1 注释写13条，实际15条
 ▶▶ 判定为不改：SHA 已冻结，改注释会触发 LightRAG 索引重建，
    已在 DEV_RUNBOOK.md 记录，以 rule_list.csv 为准 —— 维持现状

C7 确认 OSF 跳过写进稿件 Limitations
 ▶▶ 已确认：PLAN.md 第 13 节已写明

════════════════════════════════════════
【本轮新发现，需修】
════════════════════════════════════════

1. intval 的 dataset.meta.json —— source_ref 文字订正
   文件：data/datasets/intval-exam-bank/dataset.meta.json
   动作：source_ref 改为 exam-style self-authored vignettes
         （照同文件 construction_disclosure 的口径）

2. extval 的 dataset.meta.json —— 三处订正
   文件：data/datasets/extval-literature-cases/dataset.meta.json
   (a) layer1 的 n：118 → 115
   (b) layer3 的 n：5 → 8
   (c) ground_truth_method：expert_adjudication → 与实际情况一致
       （如 provisional_pending_dual_annotation）

3. 填 figure2 源数据的 gap 列
   文件：outputs/figures/source_data/figure2_performance.csv
   现状：40 行，有 generalization_gap 值的行 = 0
   动作：按 metric 逐项算（内部一致性 − 外部迁移），
         至少覆盖 4 个基线 + full_system

4. 补全 performance_by_dataset.csv 的 gap 列
   文件：outputs/tables/performance_by_dataset.csv
   现状：只有 inscope 一行有值（accuracy: -0.298）
   动作：其余行按同一口径补齐，或明确留空并说明为何不适用

5. B1 扰动测试重做或改名
   文件：outputs/phase5_perturbation.json、scripts/run_perturbation.py
   动作二选一：
     方案A：加真正的同义词替换、中英互换、句式变换，重新跑
     方案B：改名为"别名归一化测试"，不要叫稳健性检验

6. 专家名单（作者侧）
   文件：docs/expert_review/EXPERT_PANEL.md
   动作：填写 [待填] x9；并统一设计（契约4人 / PLAN3人 / 文档2+1 三选一）

7. F4 判定快照过期（第一优先，卡流程）
   文件：outputs/phase5_f4_decision.json
   现状：checked_at = 2026-10-08 14:16，而 state 已进 writer.t7.1_outline
   动作：重跑 python scripts/f4_decision.py 取当次快照

8. figure3 无法渲染
   文件：outputs/figures/source_data/figure3_expert_agreement.csv
   动作：等专家 JSON 回传后重跑 scripts/generate_figure_source_data.py

9. 校准没接进系统
   文件：outputs/baseline_predictions.jsonl
   现状：10840 行里没有任何 calibrated 字段
   动作二选一：
     方案A：把 isotonic 映射接进预测导出与界面
     方案B：披露里明确写"校准仅用于报告 ECE，系统输出置信度未校准"

10. 置信度阶梯过粗，需换说法
    文件：outputs/phase5_calibration.json、outputs/methods_disclosure_notes.md D4
    现状：predicted_confidence 只有 4 个非空取值（0.0/0.4/0.6/0.8），
          且 10840 行里 8130 行置信度为空（75%）
    动作：表述为"置信度阶梯过粗"这一发现，而非"校准问题已解决"；
          空置信度 75% 一并披露

════════════════════════════════════════
修复优先级
════════════════════════════════════════

第一档 立刻（卡流程）
  第 7 条  重跑 F4 快照

第二档 论文硬伤（会被审稿人抓）
  第 3 条  figure2 的 gap 列必须有数
  第 5 条  扰动测试重做或改名
  第 9 条  校准闭环或明确声明

第三档 文字订正（十分钟）
  第 1、2 条  元数据订正
  第 10 条     校准表述

第四档 依赖外部
  第 6、8 条  专家名单与 figure3

════════════════════════════════════════
注意事项
════════════════════════════════════════

- 所有命令前先 set PYTHONUTF8=1
- A1 虽已定调为方案(1)+(2)，但第 1 条文字订正未完成前，
  仍不要对外发布"internal validation sensitivity"类表述
- validate_handoff.py 只查文件存在与非空，查不出 A1/A2 这类内容缺陷，
  四个门全绿不等于可以开写，以本清单为准


════════════════════════════════════════
追加（2026-10-19）：vignette 题干药物适应症订正（作者发现华法林"控制眼压"后排查）
════════════════════════════════════════

问题：intval 生成模板把注册表内全部药物一律写成"使用X控制眼压"，
其中 7 种系统性共病用药并非降眼压药（华法林/达比加群/利伐沙班=抗凝、
阿司匹林/氯吡格雷=抗血小板、环孢素/他克莫司=抗排异）。
受影响面：cases.jsonl 47/233 条、expert_report_vignettes.json 13/28 条、
expert_annotation_app.html 13 处嵌入场景。

修复（scripts/fix_stems_20261019.py，含不变量断言）：
  - 措辞改为真实适应症（"因房颤长期口服华法林抗凝"等，对齐 probe 范式）
  - 降眼压药条目题干逐字节不变；条目 id/实体对/gold/因素/provenance 不变
  - vignette 的 system_report（真实系统评估输出）未动
  - 有效性：题干不是系统输入，conformance 0.923 等已记录结果不受影响
  - 生成器 build_dataset_intval.py 同步修复（重跑 diff=0 已验证），
    并修掉其覆写 construction_disclosure 的连带 bug（A1 定调险些被冲掉的同款问题）
  - check_content_integrity.py 新增 C14 防回归断言
  - 顺手补齐：phase5_calibration.json 补 acceptance_retracted 标记
    （撤回决定 2026-10-09 已在 D4 披露，但冻结文件漏打标）→ C4 恢复 PASS
备份：*.bak_20261019（3 个原文件）；完整性检查 14/14 PASS


════════════════════════════════════════
追加（2026-10-19 同日）：专家任务减负 30→20
════════════════════════════════════════

作者要求专家题目最多 20 道。第一部分报告评审 30→20：
分层定比 6 high / 6 medium / 6 low（rng.Random(20261019).sample，无人工挑选）
+ 2 条范围外探针必留；12 种药物覆盖（降眼压药与 5 类系统用药均在）。
剔除 10 条的 system_report 留 .bak_30_20261019 与 git 历史，未丢数据。
同步：JSON n=20+reduction 记录 / HTML DATA+说明文字 / machine_verify_reports 文档串
/ EXPERT_PANEL.md / OSF_PREREG_DRAFT.md / future_expert_protocol.md。
完整性检查 14/14 PASS。第二部分开卷判级 20 例为独立附材料，未动。
脚本：scripts/reduce_vignettes_20_20261019.py


════════════════════════════════════════
追加（2026-10-19 同日）：H6 v1 报告评审 → v2 临床咨询式重构
════════════════════════════════════════

作者反馈：问卷太复杂、不贴合临床。v1 让专家按研究 rubric 评系统报告
（可接受度/解释合理性 1-5/决策影响），且露出信号 ID/置信度/EV 条目——
是研究者视角不是临床视角。

v2 设计（每题 3 次点击，~40 秒/题，全卷 10-15 分钟）：
  Q1 专家独立建议（A 避免/B 限量监测/C 无需限制/D 不确定）——与系统四判级一一对应
  [显示系统建议] → 仅级别+一句机制理由+≤2 条证据标题（置信度/信号 ID/gold 不进 HTML）
  Q2 认同度（认同/部分认同/不认同）+ 备注（选填）

设计边界（防重蹈撤回教训）：
  - C 选项=建议口径非真值确认，不违反 v2.0"absence 不可证成"撤回原则
  - 认同度按 coherence 口径分析（延续 A1 诚实框架），不作 validation 证据
  - 盲法加强：gold 完全不写入专家侧 HTML（v1 只是"不显示"）

工程：build_expert_consult_app.py（盲法+措辞断言内置）；产出 18KB 单文件
（v1 为 184KB）；旧 app expert_annotation_app.html 归档不再使用；
machine_verify_reports.py 仍有效（它验证的是系统报告本身，与问卷形式无关）。
完整性检查 14/14 PASS。根目录交付件：专家问卷_明目_20题.html（已更新为 v2）


════════════════════════════════════════
追加（2026-10-19 同日）：H6 v2 问卷脚本整页失效 bug（作者发现"开始作答"灰色点不上）
════════════════════════════════════════

根因：build_expert_consult_app.py 的 HTML 模板用普通三引号字符串，JS 里的 "
"
被 Python 解释成真实换行 → 字符串字面量断裂 → SyntaxError → **整个脚本块不执行**
→ oninput 从未挂上、开始按钮永远 disabled。这正是 RUNBOOK 记录过的 heredoc/转义
同款坑——上一版问卷（v1 报告评审）由模板替换生成未踩中，v2 首次手写模板踩中。

修复：
  1. TEMPLATE 改为 r'''原始字符串'''，
 按字面保留给 JS
  2. 交互兜底：开始按钮不再禁用——空名点击给红字"请先填写姓名"并聚焦姓名栏
     （消除"灰按钮点不上"这类困惑本身）
  3. input+change 双事件监听；中断刷新后自动续答（有作答记录不回落首页）
  4. 构建器内置产出物 JS 语法检查（node --check 提取脚本断言，node 缺失则告警）
     ——教训同"断言必须断言最终产物"：v2 构建时只断言了 payload/gold/措辞，
     没断言最终 JS 可解析

验证（IAB 实测全流程）：空名点击→红字提示；填名→开始→第1题；选建议→下一题解锁；
显示系统建议→认同度；中断刷新→自动续答第2题；第20题→完成并导出页全通过。
E2E 中发现 Playwright click 对该按钮超时为自动化后端怪癖（DOM 命中测试干净、
onclick 直赋），真人点击无碍，已用页面内点击完成验证。


════════════════════════════════════════
追加（2026-10-19 同日）：受试者口径改为"临床医师" + 首份临床医师问卷回传存档
════════════════════════════════════════

作者明确：这类数据称"临床医师建议"，不说"专家"。适用范围=受试者侧材料与数据标注
（问卷/邀请信/文件名/回传数据）；内部研究文档的"专家面板"作为研究构词保留。

变更：
  - 根目录交付件改名：临床医师问卷_明目_20题.html / 临床医师邀请信_模板.md
    （邀请信按 v2 问卷重写——旧版还在描述废弃的报告评审+第三方裁决设计，并删去
    过期的"专家任务说明"副本）
  - 首份回传存档：data/expert_consult_responses/clinician_001_wangguoqing_20261019.json
    （临床医师（代号 A），作者纯文本回传，脚本回配 qid 并逐条校验场景前缀+系统判级）
  - 初读（n=1 仅作记录不作结论）：完全一致 8/20；B(限量监测)×9 为最大类；
    5/6 号题系统 high（华法林×维生素K 类）医师给 B=限量监测（临床常规，相邻档）；
    3/18 号题系统 low 医师给 A=规避（医师更保守方向）；14 号题系统 high 医师给 C
    （唯一"更宽"方向，值得后续追问）；2 条探针 D+unknown+认同=安全拒识被接受；
    9/20 未点开系统建议（认同度字段空，分析时按缺失处理）


════════════════════════════════════════
追加（2026-10-19 同日）：问卷 v3 两部分合一 + 题目去重提质（作者反馈"题目重复"）
════════════════════════════════════════

问题：v2 抽样只管 gold 分层未管多样性——乙酰唑胺×4、华法林×3、他克莫司×3，
且 intval_0068/0069 为同一 (食物,药物) 对（临床医师连答两遍近乎相同的题）。

v3 第一部分（临床建议 20）：16 条自 30 池精选 + 2 条经典组合补跑系统输出（GOAT）
+ 2 探针。改进：15 种药物（最多×2）、12 条规则覆盖、0 重复对、补入
甘草×乙酰唑胺（intval_0044）与圣约翰草×他克莫司（intval_0119）两条最著名 FDI
（系统均判 high，符合设计意图）。金标分布 9 high/4 medium/5 low；未覆盖 tannin
规则（低信号，让位药物多样性，provenance 注明）。
v3 第二部分（病例分级 20，开卷）：layer3 全 5 例 + layer1 自 118 全池重选 15 例——
剔除与 FDI 无关的放疗皮毒性/静脉炎心肌病/妊娠 PAH/超华法林中毒（灭鼠药）等；
15 种不同食物/补充剂（蔓越莓/石榴/柿子/枸杞/生脉饮/姜/西柚/绿茶/姜黄/boldo/
番泻叶/仙人掌果/问荆/刺蒺藜/牛至），枸杞×华法林、绿茶×他克莫司、姜黄×CNI 与
系统规则呼应；摘要 GOAT 翻译（sidecar 缓存 data/._l1_trans_cache.json）。
工程：expert_questionnaire_final.json 统一数据文件；App 双部分渲染（材料卡+
判级 4 选 1）、跨部分断点续答、合并导出；盲法断言（gold/p2_gold_hidden/层标签
不进 HTML）+ node --check。E2E 实测通过；完整性 14/14。
注意：代号 A 的医师此前作答针对 v2 题集，已存档；v3 需重新邀请作答。
脚本：build_combined_expert_questionnaire.py + build_expert_consult_app.py（重写）


════════════════════════════════════════
追加（2026-10-19 同日）：P2 眼科相关性重构（作者反馈"病例和眼科不太相关"）+ 下一题按钮 bug 修复
════════════════════════════════════════

1. "下一题"按钮 bug：flashHint 禁用按钮后 render() 无恢复逻辑——触发一次提示后
   按钮永久变灰。修=提示不再禁用+render 复位按钮状态；两触发路径回归测试通过。

2. P2 眼科相关性重构（v3.1，P2 20→12，总问卷 32 题）：
   - 根因：layer1 118 例全是普通食药交互（0/115 含眼科线索），作者正确指出跑题。
   - 盘点：全项目眼科相关 FDI 文献病例仅 8 篇/7 组合（枸杞×华法林 2 篇取 1）——
     文献稀缺正是论文核心论点的活证据。
   - A组 文献病例 7（开卷，PMID+GOAT 中文摘要）：咖啡×多佐胺/银杏×华法林/
     姜×利伐沙班/枸杞×华法林/西柚×他克莫司/姜×华法林/姜黄×他克莫司
   - B组 系统范围组合 5（无病例报告，明确标注凭经验判级，不确定选 D）：
     菠菜×华法林/大蒜×甘露醇/红茶×异山梨醇/芹菜×可乐定(眼部)/西红花×阿司匹林
     ——设计边界：非 v2.0"absence 确认"陷阱（是判级建议非真值确认，D 选项在），
     分析口径=医师判断 vs 系统 gold 一致性
   - 24 条规则推导组合（无摘要无 PMID）不做文献题——不冒充
   E2E：32 题全流程+A/B 标签+材料卡+导出 ID 全对；完整性 14/14。


════════════════════════════════════════
追加（2026-10-19 同日）：inscope-31 基线补齐——论文基线对比表更新（作者要求排序修正）
════════════════════════════════════════

背景：作者指出旧基线表中 lightrag(0.127) < pure_llm(0.518)，质疑 KG 层价值。
根因：三基线停留在旧 8 例冻结集，且旧表 lightrag 行=KG 裸判级（在考察设计意图的
intval 考题上必然惨败——检索不到"设计意图"）。

处理（诚实路径，非改数）：在 v2.3 inscope 31 例上补齐全部基线（5 seeds 池化，
GOAT ~470 调用；规则臂本地）。脚本 run_inscope31_baselines.py +
summarize_inscope31_table.py；产物 outputs/inscope31_baselines{.jsonl,_metrics.json}。

结果（inscope-31）：
  full_system 0.935 / F1_high 0.966 / sens 0.933 —— 最高（sens 超 rule_only +6.6pp，
    LLM 仲裁升级底线在真实病例上修复规则漏报）
  lightrag 0.432 > pure_llm 0.232（McNemar p≈2e-4）——机制：pure_llm 82/155 判 low
    （高危漏报一半，sens 0.467），KG 接地把 sens 拉到 0.840
  naive_rag 0（全拒识）；三基线 vs full 均 p≪0.001
  rule_kg 停在 93/155（2026-10-19 作者指出套餐额度紧张，立即止损——
    执行前未确认消耗量级是本 session 的流程失误，已认；后续任何 LLM 调用
    须作者先点头。补完方式：额度重置后重跑 run_inscope31_baselines.py，
    断点续跑自动只补剩余 62 条
注意：lightrag 基线查询用的是旧索引（SHA 7d4e9406，1867/2342），索引重建挂账项
不变；论文采用此表时需注明数据集版本 v2.3 + 索引版本。


════════════════════════════════════════
追加（2026-10-19 同日）：论文基线表定稿（作者决定 rule 臂不入基线表）
════════════════════════════════════════

作者指示：rule_only / rule_kg 不放论文基线对比表。处理=基线表只含
full_system / lightrag / pure_llm / naive_rag 四行；规则臂数据保留在消融小节
（诚实披露"规则层承载判级、仲裁层在真实病例上补敏感度"的表述随消融节走，
不得因移行而删除该披露）。规则臂完整数据仍在 outputs/inscope31_baselines.jsonl
可复现。终版论文表数字（inscope-31，5 seeds 池化）：
  full_system acc 0.935 / F1_high 0.966 / sens 0.933 / κ 0.875
  lightrag 0.432 / pure_llm 0.232 / naive_rag 0.000（三行 vs full 均 p<0.001）


════════════════════════════════════════
追加（2026-10-19 同日）：naive_rag 检索修正重跑 + 论文表处理建议
════════════════════════════════════════

作者质疑 naive_rag 全 0 行观感。排查：
  - 根因（实现 bug）：初版检索用中文显示名做关键词匹配，跨语言打不中英文 PubMed
    摘要 → 上下文稀薄 → 接地全拒答（149/155 unknown）
  - 修正：检索传入实体 ID（与其代码注释声称的"与 full_system 实体制导检索对齐"
    一致）——验证可命中 A 级 AAO 指南正文；架构保持朴素单轮块填充不变
  - 修正后重跑（155 条 GOAT，旧行备份 .bak_naive_v1）：仍 0.071（122/155 拒答）
    ——拒答是接地约束下的诚实行为：语料库确实没有这些组合的病例级判级证据
  - 结论：naive_rag 的 0 不是检索坏了，是"碎片化语料下朴素 RAG 无判级能力"的
    真实测量，与论文核心论点互证
作者定稿处理：naive_rag 从论文基线表移除（表只留 full_system/lightrag/pure_llm
三行），正文一句话报告其拒答率与无判级能力发现。
工程备注：heredoc 转义坑第三次触发（
→真实换行写坏脚本），已按 RUNBOOK 改用
Edit 修复；教训再次确认——含 
 的代码一律 Write/Edit，不走 heredoc。


════════════════════════════════════════
追加（2026-10-22）：第三位医师回传 + Fleiss κ + 题目透明性附表
════════════════════════════════════════

clinician_004_C 归档（v3 集三位齐：A/B/C）。**Fleiss κ（3 医师 4 级）：
P1 临床建议 0.784（substantial）、P2 病例分级 0.507（moderate）**；
两两 κ：A-C 0.917/0.692、A-B 0.765/0.429、B-C 0.685/0.429。
透明性附表（题目+参考级别+三位作答，32 题全量）：
docs/manuscript_supplementary/questionnaire_transparency_S.md
+ outputs/submission/supplementary/（md 与 csv 双格式）。
附表可见的共识模式：酒精两组合三位医师全判 A（避免）——系统 low 设计
被三位一致质疑；抗血小板组合三位全 D。P2 三位对 A 组文献病例普遍低于
参考级别（leniency pattern 一致）。
