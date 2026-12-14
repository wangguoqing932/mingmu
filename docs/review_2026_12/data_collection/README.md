# 数据采集包（Data collection kit）

> 这些表格对应 `../DATA_NEEDS_FOR_AUTHOR.md` 中需要新增数据的条目。
> 全部条目都**取自冻结产物**，不是示例行；填完即可用配套脚本出数。
>
> 生成日期：2026-12-07

---

## 文件清单

| 文件 | 对应条目 | 行数 | 谁填 | 预计工时 |
|---|---|---|---|---|
| `C1_reference_adjudication_sheet.csv` | C-1 参考标准裁定 | 146 | 3 名专家（眼科/临床药学/临床药理） | 3.5 小时/人/轮 |
| `C3_rule_evidence_dose_sheet.csv` | C-3 规则剂量证据 | 16 | 有药理背景的研究者 | 8 人日（4 条优先约 2 人日） |
| `C5_clinician_credentials_sheet.csv` | C-2 医师资质 | 3 | 作者回访 | 1 周（含等待回复） |
| `C5_commercial_db_query_sheet_filled.csv` | C-5 商业数据库比较 | 31 | **已完成 2026-12-09**（Micromedex 2.0） | — |
| `micromedex_raw/queries_2026-12-08.jsonl` | C-5 原始查询日志 | 12 条记录 | 同上 | — |

---

## C-1 怎么用

### 1. 准备材料给专家
每位专家需要：
- 本表 `C1_reference_adjudication_sheet.csv`（每人一份副本，避免互相影响）
- 评级标准：`docs/manuscript_supplementary/severity_rubric.md`
- 说明：只需填 `adj_1_*` 三列（第二位专家填 `adj_2_*` 三列）

### 2. 盲法
表里 `current_reference_level` 是**现稿的参考级别**。若要做全盲，把该列删掉再发给专家；
若希望专家知道现行分级（复审性质），保留该列。

表中**没有**系统输出列，所以不会因为知道系统判级而产生偏倚。

### 3. 需要专家填的列

| 列 | 允许值 | 说明 |
|---|---|---|
| `adj_1_grade` | HIGH / MEDIUM / LOW / UNKNOWN | 第一位独立裁定 |
| `adj_1_confidence` | HIGH / MODERATE / LOW | 对该判断的信心（不是风险级别） |
| `adj_1_rationale` | 自由文本 | 一句话理由，必须能追溯到机制或文献 |
| `adj_2_grade` / `adj_2_confidence` / `adj_2_rationale` | 同上 | 第二位独立裁定 |
| `adj_consensus_grade` | HIGH / MEDIUM / LOW / UNKNOWN | 两人分歧时，讨论后填入共识；一致时留空（脚本自动取 adj_1） |
| `adj_disagreement_note` | 自由文本 | 出现分歧时记录理由 |
| `adjudicator_id` | 代号 | 用于匿名的编号，不要填姓名 |
| `adjudication_date` | YYYY-MM-DD | |

### 4. 评完后出数
```
.venv\Scripts\python.exe -X utf8 scripts/score_adjudication.py
```
输出：
- 两位裁定者间 **Cohen's κ**
- 各臂共识分布
- **系统对裁定共识的准确率与 Wilson 95% 区间**
- **裁定改变了多少条现有参考级别**（方向：升高/降低）
- 结果写入 `C1_adjudication_result.json`

### 5. 达标线
- 两人 κ **≥ 0.6** 可用；≥ 0.7 更强
- 若 κ < 0.5，说明分级标准仍需细化——这正是 `severity_rubric.md` 要补充的地方

### 6. 填完后稿件改哪里
| 改什么 | 位置 |
|---|---|
| 摘要 "literature-derived, provisional" → "adjudicated (κ = X)" | `scripts/assemble_manuscript.py` 的 abstract 常量 |
| §2.5.1 增加裁定流程描述 | `outputs/paper/sections/methods.md` |
| §3.8 用裁定共识重算准确率 | `outputs/paper/sections/results.md` |
| 删除局限 (2) 的 "No adjudicated reference standard exists" | `outputs/paper/sections/discussion.md` |
| 更新 TRIPOD/DECIDE-AI 的 reference standard 条 | `docs/manuscript_supplementary/tripod_decide_checklist.md` |

改完务必重跑：
```
.venv\Scripts\python.exe -X utf8 scripts\assemble_manuscript.py
.venv\Scripts\python.exe -X utf8 scripts\gate_review_revision.py
.venv\Scripts\python.exe -X utf8 scripts\audit_claims_vs_artifacts.py
```

---

## C-3 怎么用

### 1. 起点
`C3_rule_evidence_dose_sheet.csv` 已填好：`rule_id`、`severity`、`interaction_class`（food-drug / food-disease）、
`current_extrapolation_grade`（A–D）、`existing_citations`。

### 2. 要填的列
回到每条规则的引文原文，逐列填：

| 列 | 说明 |
|---|---|
| `dose_reported_in_source` | yes / no / unclear —— **原文没报就填 no，不要推算** |
| `dose_value_and_unit` | 例如 "300 mg/day standardised extract"；没报填 "not reported" |
| `route_in_source` | oral / topical / IV / in vitro / not stated |
| `species_or_population` | human / mouse / rat / cell line / healthy volunteers / patients |
| `study_design` | RCT / cohort / case report / review / in vitro / animal |
| `n_subjects` | 数字；不适用填 NA |
| `outcome_measured` | 例如 "IOP change at 60 min"、"INR change"、"tacrolimus trough" |
| `effect_size` | 原文报告的数值与单位；没报填 "not reported" |
| `clinical_relevance_to_glaucoma` | 一句话：这个结局在青光眼治疗语境里意味着什么 |
| `directness_judgement` | A / B / C / D —— 可维持或修正现有等级，修正请在 notes 说明 |
| `reviewer_notes` | 任何值得写进补充材料的话 |

### 3. 优先顺序
1. `green_tea_juice_pgp_oatp` —— 审稿人点名的例子，**必须做**
2. `caffeine_iop_monitoring`、`alcohol_iop_fluctuation`、`water_loading_iop_transient` —— 三条 food-disease，最易被质疑
3. 其余 12 条

### 4. 填完后稿件改哪里
- 重写 `docs/manuscript_supplementary/table_S2_rule_evidence_map.md` 的剂量列与外推等级
- 若某规则等级改变，同步 `outputs/tables/table2_rules.md` 的 `evidence_directness` 列
- 若绿茶规则降为 D 后决定下调 severity，**必须重跑评估**——但这会改变所有报告的分数，
  不建议在本轮做；建议只更新证据等级与说明

---

## C-2（C-5 表）怎么用

### 1. 回访内容
向三位医师（匿名码 A/B/C 对应稿件）各问 4 项：
- 职称（住院/主治/副主任/主任医师）
- 专科（眼科/临床药学/其他）
- 执业年限
- 机构类型（三甲/二甲/其他）

### 2. 必须取得的同意
明确告知：这些信息将以**聚合形式**写入论文（如"three clinicians: two ophthalmologists
with 8 and 15 years' experience, one clinical pharmacist"），**不会点名、不会指认医院**。
`consent_to_report_aggregated` 列填 yes/no。

### 3. 若有人不同意
只有 1–2 人同意也可以写：
"two of the three raters consented to report aggregate qualifications: ..."。
**不得**在未获同意的情况下写具体资质。

### 4. 填完后稿件改哪里
- `outputs/paper/sections/methods.md` §2.8：把 "no seniority, specialty or institutional data
  were retained" 替换为实际描述
- `outputs/paper/sections/discussion.md` 局限 (2)：删除相应半句
- 回复信 R3-Major 12 条目改写

---

## 一条通用纪律

**任何新数据进稿前，先跑三件事**：

```
.venv\Scripts\python.exe -X utf8 scripts\assemble_manuscript.py
.venv\Scripts\python.exe -X utf8 scripts\gate_review_revision.py
.venv\Scripts\python.exe -X utf8 scripts\audit_claims_vs_artifacts.py
```

第一条重新装配主稿；第二条检查 87 项（数字口径、禁用表述、审稿覆盖）；第三条用冻结产物
复算 44 个数字。**任何一条不绿，不要往下走。**

如果新数据引入了 `CANONICAL_NUMBERS.md` 里没有的数字，需要先把它加进
`scripts/derive_canonical_numbers.py`，否则第三条会报偏差——这是故意的，防止手写数字漂移。
