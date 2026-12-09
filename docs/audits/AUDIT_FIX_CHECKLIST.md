# 明目项目 · 审核修复清单

> 审核日期：2026-10-09
> 被审对象：medical-agent 三技能流水线（planner → executor → writer），当前 `lifecycle_stage: executor`
> 前置：所有命令需先 `set PYTHONUTF8=1`（原因见 C4）
> 原则：**A1 未定调前，不要动 A2 之后的任何数字统计** —— 否则全部返工

---

## 速览表

| # | 级别 | 问题 | 动作 | 关键文件 | 验收标准 |
|---|---|---|---|---|---|
| A1 | 🔴致命 | 内部题库 gold 由引擎 `severity` 生成 → 循环论证 | 降级为 consistency test，或只取 128 例有锚子集 | `scripts/build_dataset_intval.py`、`data/datasets/intval-exam-bank/dataset.meta.json`、`outputs/tables/dataset_summary.csv` | 摘要/论文不再出现 "internal validation sensitivity"；三处口径统一 |
| A2 | 🔴致命 | generalization gap 全程未产出 | 生成落差表 + figure2 panel C 源数据 | `outputs/tables/performance_by_dataset.csv`、`outputs/figures/source_data/figure2_performance.csv` | 新列 `generalization_gap` 存在且可追溯计算 |
| B1 | 🟠严重 | 稳健性扰动未做 | 建 ≥50 对扰动样本并重测 | `outputs/crosscut_analysis.json` | `robustness_perturbation` 不再是 TODO，落差 ≤0.05 已报告 |
| B2 | 🟠严重 | ECE = 0.502（目标 ≤0.15） | 在 dev 上做 temperature scaling / isotonic | `outputs/crosscut_analysis.json`、`docs/COMMITMENTS_LEDGER.md` C3 | ECE ≤0.15 或正式声明不发布置信度 |
| B3 | 🟠严重 | 消融仅 3/5，矩阵文件缺失，代码未提交 | 补跑剩余变体 + 生成矩阵 + git add | `outputs/ablation_predictions.jsonl`、`outputs/phase5_ablation.json`、`outputs/tables/ablation_matrix.csv`、`scripts/run_ablation.py` | 5 变体齐全；两文件纳入版本控制 |
| B4 | 🟠严重 | 专家面板未落地，figure3 空表 | 锁名单 → 双标注 → 出 κ | `docs/expert_review/EXPERT_PANEL.md`、`outputs/figures/source_data/figure3_expert_agreement.csv` | `[待填]` 清零；κ 文件生成；figure3 有数据行 |
| B5 | 🟠严重 | 唯一独立外部集仅 8 例，gold 全 provisional | 双标注（2+1 裁决）落定 gold | `data/datasets/extval-literature-cases/cases_inscope.jsonl` | `gold_status` 不再含 `provisional_pending` |
| B6 | 🟠严重 | 三层样本量四处打架；专家设计三份文档不一致 | 统一为 115/186/8，并统一专家人数 | `dataset.meta.json`、`outputs/tables/dataset_summary.csv`、`outputs/tables/validation_distribution.csv` | 四处数字一致；专家设计唯一化 |
| C1 | 🟡中 | `progress.json` 数字漂移（60/127 vs 62/133） | 改回真实值 | `.executor/progress.json` | 与 CSV 实测一致 |
| C2 | 🟡中 | 5× 单位陷阱（`n=1165` = 233×5） | 列名改 `n_predictions` | `outputs/tables/performance_by_dataset.csv` | 无歧义；`dataset_summary` 保留 n_cases |
| C3 | 🟡中 | state 仍 executor，但有论文级产物 | 切 stage + 修 `in_progress` | `.medical-agent/state.json`、`.executor/progress.json` | `lifecycle_stage: writer` |
| C4 | 🟡中 | 中文路径致 venv GBK 崩溃 | 挪 ASCII 路径或写死 `PYTHONUTF8=1` | `.venv/.../__editable__*.pth`、`README.md` | 裸跑 `python` 不崩 |
| C5 | 🟡中 | 2 个文件未提交 | `git add` | `scripts/run_ablation.py`、`outputs/ablation_predictions.jsonl` | `git status` 干净 |
| C6 | 🟡中 | `rules.yaml` 头注释写 13 条（实际 15） | 改注释 | `configs/rules.yaml` L1 | 数字正确 |
| C7 | 🟡中 | OSF 跳过需进 Limitations | 确认 Writer 写入 | `PLAN.md` L633 | 稿件 Limitations 有该句 |

---

## 阶段一 · 定调（先做，决定论文能否成立）

### ☐ A1 内部验证集循环论证

**背景证据**
- `scripts/build_dataset_intval.py` L160 `gold = rule["severity"]`、L170 升格逻辑 → 答案键由引擎自身字段机械生成
- 233 例中 **105 例无任何 evidence anchor**（`anchor_chunk_id: None`，provenance 自认 `rules.yaml@phase1-draft`）
- gold 分布 {high 53, medium 53, low 127} 与 full_system 预测分布逐格吻合
- 三处口径打架：`dataset.meta.json` 写 `exam_answer_key` / "执业药师历年真题"；`construction_disclosure` 承认 "NOT real licensure exam items"；`dataset_summary.csv` 写 `rule_engine_reconstruction(216/233 verified)`

**决定一个方向**
- [ ] **方案①（推荐，最省）**：intval 正名 `consistency test`，摘要/标题删除 "internal validation sensitivity" 表述
- [ ] **方案②**：仅用 128 例有 A/B 级证据锚定的子集承载灵敏度，并披露 105 例无锚
- [ ] **方案③（最强，最贵）**：人类专家双标注重建答案键

**同时修三处打架的口径**
- [ ] `dataset.meta.json`：`ground_truth_method` 与 `source_ref` 改为与事实一致
- [ ] `dataset_summary.csv`：口径同源
- [ ] 全文删除 "执业药师历年真题/自带标准答案" 类表述

**验收**：全文 grep `internal validation` 无残留旧表述；三处口径一致。

---

### ☐ A2 补 generalization gap

- [ ] `outputs/tables/performance_by_dataset.csv` 增加 `generalization_gap` 列
- [ ] figure2 源数据补 panel C 数据行
- [ ] 契约 `outputs/figures/contracts/figure2_performance.yaml` 的 `panel_c_generalization_gap` 有对应数据

**验收命令**
```
python -c "import csv;r=list(csv.DictReader(open('outputs/figures/source_data/figure2_performance.csv',encoding='utf-8')));print([k for k in r[0]])"
```
出现 gap 相关列即通过。

---

## 阶段二 · 补齐欠账（Executor 侧）

### ☐ B1 稳健性扰动

- [ ] 构造 ≥50 对同义词/别名/中英互换扰动样本
- [ ] 重测 4-level accuracy，报告前后落差
- [ ] `outputs/crosscut_analysis.json` 替换 `robustness_perturbation` 字段

**验收**：落差 ≤0.05，字段不再是 TODO。

### ☐ B2 置信度校准

- [ ] 在 **dev** 集上拟合 temperature scaling 或 isotonic
- [ ] 重算 ECE
- [ ] 更新 `docs/COMMITMENTS_LEDGER.md` C3 状态

**验收**：ECE ≤0.15；否则正式声明"本系统不发布置信度"并在稿件中删去相关表述。

### ☐ B3 消融补全 + 提交

- [ ] 补齐剩余消融变体（当前仅 `rule_only` / `rule_kg`）
- [ ] 生成 `outputs/phase5_ablation.json`
- [ ] 生成 `outputs/tables/ablation_matrix.csv`
- [ ] `git add scripts/run_ablation.py outputs/ablation_predictions.jsonl`

**验收**：5 变体齐全；`git status` 无未跟踪的相关文件。

---

## 阶段三 · 专家与标注（最长周期，尽早启动）

### ☐ B4 专家面板落地

- [ ] **先统一设计**（当前契约说 4 人 / PLAN 说 3 人 / `EXPERT_PANEL.md` 说 2+1 → 三选一）
- [ ] 锁定名单，清空 `EXPERT_PANEL.md` 全部 `[待填]`（当前 9 处）
- [ ] 发出 `docs/expert_review/expert_annotation_app.html` 并回收 JSON
- [ ] 计算 Cohen κ（≥0.7）、Fleiss κ、Gwet AC1
- [ ] 重跑 `python scripts/generate_figure_source_data.py` 回填 figure3

**验收命令**
```
python -c "print(sum(1 for _ in open('outputs/figures/source_data/figure3_expert_agreement.csv',encoding='utf-8'))-1)"
```
输出 >0 即通过（当前为 0）。

### ☐ B5 + B6 标注落定与口径统一

- [ ] inscope / layer1 双标注（2 人独立 + 第 3 人裁决）
- [ ] `provisional_pending_dual_annotation` 全部消除
- [ ] 三层样本量统一为 **115 / 186 / 8**
- [ ] `dataset.meta.json` 的 `structure.layer3.n` 由 5 改 8
- [ ] `ground_truth_method: expert_adjudication` 与实际一致

**验收**：四处（meta / dataset_summary / validation_distribution / 实际行数）数字一致。

---

## 阶段四 · 卫生清理（可并行，约 30 分钟）

- [ ] **C1** `.executor/progress.json`：`entity_a_count` 127 → **133**，`entity_b_count` 60 → **62**
- [ ] **C2** `outputs/tables/performance_by_dataset.csv` 列名 `n` → `n_predictions`
- [ ] **C3** `.medical-agent/state.json`：`lifecycle_stage` → `writer`；`progress.json` 补 `in_progress`
- [ ] **C4** 二选一：项目移至纯 ASCII 路径 **或** 在 `README.md` 写明 `PYTHONUTF8=1` 前置条件
- [ ] **C5** 提交 `scripts/run_ablation.py` + `outputs/ablation_predictions.jsonl`
- [ ] **C6** `configs/rules.yaml` L1 注释 13 条 → **15 条**
- [ ] **C7** 确认 OSF 跳过写进稿件 Limitations

---

## 阶段五 · 重新过门

- [ ] `python <skills>\medical-agent\scripts\validate_handoff.py --project-root . --transition executor-to-writer`
- [ ] 重跑 `python scripts/f4_decision.py` 取当次快照（**注意**：F4 为正式触发判定，Writer 开始时必须重跑，不得沿用历史 JSON）
- [ ] 确认 `figure3` 与 `figure2 panel C` 均有数据后，再进入 Writer

---

## 关键提醒

`validate_handoff.py` **只检查文件存在与非空**，不会发现 A1/A2 这类内容缺陷。四个门全绿不代表可以开写——请以本清单的验收标准为准，不要以门禁绿灯为准。

---

## 附：已核实通过项（无需修改）

- 四个 handoff 门实测全部 PASS：`planner-to-executor` / `executor-phase3-to-phase4` / `executor-phase6-to-writer` / `executor-to-writer`
- `rules.yaml` sha256 实测 `7d4e9406cb2b9362858aee5f3eb450dc4a9b607b9f49530af15ba2bcb096dad9`，与引文报告、frozen 值三方一致；26 verified + 11 report_ok，0 retracted / 0 single_source
- 5 seeds × 4 baselines 结构完整（10840 行，schema 一致）
- `docs/ETHICS.md` 等伦理文档齐备
- 数据事故已如实记录于 `outputs/DATA_INCIDENT_2026-10-09.md`
