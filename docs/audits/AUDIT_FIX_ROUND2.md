明目项目 · 复验后待修清单
日期：2026-10-09
来源：对 2026-10-09 修复提交（07dac74 / a867346）的逐项复验

════════════════════════════════════════
一、数据集元数据文字订正（零风险，建议先做）
════════════════════════════════════════

1. intval 的 dataset.meta.json
   文件：data/datasets/intval-exam-bank/dataset.meta.json
   问题：source_ref 字段仍写"执业药师资格考试历年真题…自带标准答案"
         与同一文件里刚改好的 ground_truth_method 自相矛盾
   动作：改为 exam-style self-authored vignettes
         （照 construction_disclosure 的口径写）

2. extval 的 dataset.meta.json
   文件：data/datasets/extval-literature-cases/dataset.meta.json
   问题一：layer1_out_of_scope_detection 的 n 写 118，实际 115
   问题二：layer3_in_scope_case_series 的 n 写 5，实际 8
   问题三：ground_truth_method 写 expert_adjudication，但专家从未执行
   动作：三处分别改为 115 / 8 / 与实际情况一致
         （如 provisional_pending_dual_annotation）

════════════════════════════════════════
二、泛化落差要真正算出来
════════════════════════════════════════

3. 填 figure2 源数据的 gap 列
   文件：outputs/figures/source_data/figure2_performance.csv
   现状：40 行，有 generalization_gap 值的行 = 0
   要求：figure2 契约 L63 明确从该列取数，空列导致 panel C 渲染不出
   动作：按 metric 逐项算（内部一致性 − 外部迁移）
         至少覆盖 4 个基线 + full_system

4. 补全 performance_by_dataset.csv 的 gap 列
   文件：outputs/tables/performance_by_dataset.csv
   现状：只有 inscope 一行有值（accuracy: -0.298）
   动作：其余行按同一口径补齐，或明确留空并说明为何不适用

════════════════════════════════════════
三、稳健性检验要么重做要么改名
════════════════════════════════════════

5. B1 扰动测试设计有问题
   文件：outputs/phase5_perturbation.json、scripts/run_perturbation.py
   现状：只是把输入换成注册表别名（别名→归一化→同一 ID），设计上必然通过
         结果 accuracy_drop = 0.0，n_flipped_cases = 0
   问题：测的是归一化层，不是模型对表述变化的稳健性
   动作二选一：
     方案A：加真正的同义词替换、中英互换、句式变换，重新跑
     方案B：诚实改名为"别名归一化测试"，不要叫稳健性检验

════════════════════════════════════════
四、专家面板（唯一完全没动的，且卡在关键路径）
════════════════════════════════════════

6. 专家名单
   文件：docs/expert_review/EXPERT_PANEL.md
   现状：[待填] 仍有 9 处，人选未锁定
   动作：作者侧填写，无法代做

7. F4 判定快照过期
   文件：outputs/phase5_f4_decision.json
   现状：checked_at 还是 2026-10-08 14:16，已过期一天多
         而 state.json 已进到 writer.t7.1_outline
   要求：F4 是正式触发判定，Writer 阶段开始时必须重跑取当次快照，
         不得沿用历史 JSON
   动作：重跑 python scripts/f4_decision.py

8. figure3 无法渲染
   文件：outputs/figures/source_data/figure3_expert_agreement.csv
   现状：96 字节，只有表头，0 数据行
   动作：等专家 JSON 回传后重跑 scripts/generate_figure_source_data.py

════════════════════════════════════════
五、校准结果的闭环问题
════════════════════════════════════════

9. 校准没接进系统
   文件：outputs/baseline_predictions.jsonl
   现状：10840 行里没有任何 calibrated 字段
   矛盾：论文要报 ECE 0.027，但实际预测用的还是原始置信度
   动作二选一：
     方案A：把 isotonic 映射接进预测导出与界面
     方案B：在披露里明确写"校准仅用于报告 ECE，系统输出置信度未校准"

10. 置信度阶梯过粗，需要换说法
    文件：outputs/phase5_calibration.json、outputs/methods_disclosure_notes.md D4
    现状：predicted_confidence 只有 4 个非空取值（0.0 / 0.4 / 0.6 / 0.8）
          且 10840 行里有 8130 行置信度为空（75%）
    问题：在只有 4 档的阶梯上做 isotonic，ECE 想降到多低都能做到，
          方法学上很脆
    动作：把结论表述为"置信度阶梯过粗"这一发现，
          而不是"校准问题已解决"；空置信度 75% 也要披露

════════════════════════════════════════
六、不需要改（已核实可接受）
════════════════════════════════════════

11. rules.yaml 头注释写 13 条
    理由：docs/DEV_RUNBOOK.md 已写明——SHA 已冻结，改注释会导致
          LightRAG 索引失配重建，刻意不改，以 rule_list.csv 为准
    判定：合理工程取舍，维持现状

12. OSF 未预注册
    理由：PLAN.md 第 13 节 Limitations 已写明
    判定：已到位

════════════════════════════════════════
修复优先级
════════════════════════════════════════

第一档 立刻（卡流程）
  第 7 条  重跑 F4 快照 —— state 已进 writer，这是硬要求

第二档 论文硬伤（会被审稿人抓）
  第 3 条  figure2 的 gap 列必须有数
  第 5 条  扰动测试重做或改名
  第 9 条  校准闭环或明确声明

第三档 文字订正（十分钟）
  第 1 条  intval source_ref
  第 2 条  extval 三处数字与方法
  第 10 条 校准表述

第四档 依赖外部
  第 6、8 条  专家名单与 figure3 —— 等专家，无法代做

════════════════════════════════════════
已验证通过，不用再管
════════════════════════════════════════

A1 框架降级（role / ground_truth_method / 128 例有锚子集分析）
B2 校准数值（ECE 0.521 → 0.027，已披露）
B3 消融 5 变体齐全 + ablation_matrix.csv
C1 计数 133 / 62
C3 state 已切 writer
C5 三个新脚本已入 git，工作区干净
四个 handoff 门复验全 OK
