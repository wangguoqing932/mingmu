# 投稿前可复现性审计（2026-10-22）

方法：不读目录、不看摘要口径，直接拿 `outputs/`、`data/` 里的原始产物重算稿件里的每个头条数字，
再把"能重算 / 重算不出来 / 重算结果与稿件不一致"分开列。所有重算脚本：`scripts/audit_claims_vs_artifacts.py`。

一句话结论：**主结果里的大部分数字能精确重算（这很难得），但有 7 处会被审稿人抓到的硬伤，
其中 3 处是"本地材料重放不出稿件数字"级别的。**

---

## 一、能精确重算的部分（不用动）

| 稿件声明 | 重算结果 | 来源 |
|---|---|---|
| intval conformance 0.923 / 高危敏感度 0.887 / 漏警 4.7% | 0.923 / 0.887 / 4.7% | `baseline_predictions.jsonl`（233 例 case 级多数决） |
| intval 基线 12.7% / 0% | 12.9%（record 级 0.127）/ 0% | `phase5_metrics.json` |
| negval 特异度 100% / 90.8% / 99.5% | 100% / 90.8% / 99.5% | 同上 |
| 拒识层 100% / 48.5% / 89.2%（575 条预测） | 100 / 48.5 / 89.2% | 同上 |
| 外部系列 96.8%（30/31）；每轮 0.839–0.903 | 96.8%（30/31）；0.839–0.903 | `inscope31_full_multirun.jsonl` |
| 池化 0.865 / 敏感度 0.840 / F1 0.913 / κ 0.743 | 完全一致 | 同上（n=155） |
| 三个基线 0.432 / 0.232 / 0.071 | 完全一致 | `inscope31_baselines.jsonl` |
| 82 LOW / 66 拒答 / 122 拒答 | 82 / 66 / 122 | 同上 |
| McNemar p = 5.9e-14 / 2.0e-22 / 5.9e-36 | **5.92e-14 / 2.00e-22 / 5.92e-36（精确复现）** | 按 (case,seed) 配对重算 |
| 消融 rule_only 0.927 / rule_kg 0.921 / kg_only 0.127 / llm_only 0.518 | 一致 | `phase5_ablation.json`、`ablation_matrix.csv` |
| 扰动 58 例、五模板 0.948、58/58 拒识、零危险 | 一致 | `phase5_perturbation_v2.json`、`_noise_variants.json` |
| 校准 raw 0.521 → 校准后 0.036（isotonic 0.027 撤回） | 一致 | `phase5_calibration.json` + `writer/intval_calibrated_ece.json` |
| 面板：20/12 题、Fleiss κ 0.784 / 0.507、pairwise 0.429–0.692、37/60 揭示、34/37（22/12/3）、每人 1/12 精确 | **全部精确复现** | `data/expert_consult_responses/clinician_00{2,3,4}*.json` |
| 133 食物 × 62 药物、16 规则、37 引文、193 语料单元、1,867 节点/2,342 边、10,840 预测、471 对 | 全部一致 | 注册表/规则/语料/graphml/预测文件 |
| 7 条编号参考文献 | 4 条 Crossref + 3 条 arXiv（DataCite）全部解析 | Crossref / DataCite API |
| 37 条规则引文 | 26 条有 DOI，抽查 5 条标题逐字匹配 | `citation_pool.json` + Crossref |

---

## 二、硬伤（按严重度）

### P0-1 三套规则快照，31 例外部结果无法从交付规则重放

- 冻结预测 `phase5_provenance.json`：`rules_sha256_16 = 7d4e9406`
- 交付的 `configs/rules.yaml`：`a3b5847c`（16 条，含姜黄规则）
- 31 例重评 `inscope31_full_multirun_summary.json`：`rules_sha256_16 = 353431ee`
- `353431ee` **不在 git 历史里任何一版 rules.yaml 中**，也不是当前文件的 CRLF/JSON/YAML 变体哈希。

影响范围（已逐项核对，不要过度反应）：
- **不影响 intval / negval / layer1**：交付版相对预测版的唯一判级逻辑差异是新增姜黄规则
  （`a_flags: cyp3a4_inhibitor` 只挂在姜黄上），而这三层里没有任何"姜黄 × 他克莫司/环孢素"组合（重算 = 0 例）；
  其余改动只是引文 ref 字符串。所以 0.923/0.887/100%/48.5% 这些数字在交付版规则下应当不变。
- **影响 31 例外部系列**：该系列正是靠姜黄规则修好的，而它的规则快照 `353431ee` 没有归档，
  无法逐字节重放（LLM 温度 0 也无法保证逐位复现）。

后果：稿件 Methods 只写了一个 SHA（a3b5847c），读者会以为所有评分都用这一版；实际至少用了两版。

修法（任一）：
1. 找到当时的规则快照补进 `configs/history/rules_353431ee.yaml`，并在 Methods 加版本表（预测/评分/交付各一版）——成本最低；
2. 用交付版规则重跑 31 例×5 轮，用新数字替换（最干净，但需要 LLM 调用）。

### P0-2 31 例"金标准"的二次注释一致性极差，稿中只报了 8 例的子集

`outputs/writer/llm_annotator_agreement.json` 里有两个臂：

- `inscope_dual_extraction`：n = 31，**exact_agreement 0.129、κ = 0.02**
- `layer1_content_validity`：n = 61、90.2%

稿件只报了 8 例子集的 **κ = 0.385 / 6-of-8**，没有报 31 例这一臂。而 31 例正是外部验证的主体。
审稿人一旦要求"把二次注释一致性按 31 例补全"，这个数字会直接动摇外部金标准。

另外仓库里有两份互相矛盾的 31 例结果：
- `outputs/writer/inscope_final_31.json`：accuracy 0.871 / sens 0.867 / under 0.129
- `outputs/inscope31_full_multirun_summary.json`：pooled 0.865 / majority 0.968

`inscope31_full_verify.json` 自己写着"替代 inscope_v23_final.json 作为论文口径（该文件有一行不可复现）"。
也就是说，**论文口径是从一份被判定"有一行不可复现"的结果里挑出来的**，这件事没有进稿。

### P0-3 表 5 不全，而正文说"每一例未命中都在表 5"

重算 intval case 级多数决：**18 例与参考级别不一致**；`fn_root_cause.csv` 只有 **14 行**
（intval 11 + inscope 3）。缺的 7 例全是**过度报警**：

```
intval_0110 medium→high；intval_0112/0113/0114/0115/0116/0117 low→medium
```

稿件 CN §3.1 写"十七条…在表 5 中逐一解剖"，EN 版本没有这个数字，表 5 只有 14 行。
三处（正文 17 / 实际 18 / 表 14）互不相同，且漏掉的正好是假阳性方向。

### P0-4 四个数字与本地材料对不上

| 稿件 | 重算 | 说明 |
|---|---|---|
| 一般亚组 91.5% | **92.6%**（seed 级 1075 条 = 0.9256；case 级 215 例 = 0.926） | 老年亚组 88.9% 对得上 |
| "228 条无依据断言（其中 68 例为 LOW）" | 228 = HIGH+MEDIUM；LOW = 68；合计 **296** | 括号里的"其中"把两个集合写成了包含关系 |
| v2.1 "43 例假阴性，其中 32 例仲裁降级" | 备份重算：majority FN **29**，其中 pre-arbiter HIGH **23**；seed 级 146 / 116 | 43/32 在任何聚合口径下都复现不出；`methods_disclosure_notes.md` 只说"由集合差归因"，没有产物 |
| 中文稿"十七条分歧条目" | 18 例 | 且 EN 稿没有这句 |

### P0-5 证据池口径与文件不符

`data/seed/evidence_chunks.jsonl`：**225 条**，按 id/text/标题去重后仍是 225（3 组同名 AAO 块页码不同，不是重复）。
来源：**82 PMID / 51 DailyMed / 17 AAO / 62 CNKI / 13 VIP**，没有"5 条 curated"这一类。

稿件写"223 个策展块（68 PubMed、60 DailyMed、17 AAO、62 CNKI、13 VIP、5 条策展增补）"。
两组数字总和都是 225，但拆分完全不同（68/60 vs 82/51），"5 curated"在文件里不存在。

### P0-6 McNemar 的 p 值标错口径

三个 p 值与**未校正**的精确 McNemar 完全一致；按 Holm（3 个比较）校正后应为
**5.92e-14 / 4.00e-22 / 1.78e-35**。稿件正文和表注都写"Holm 校正后"。
差一个数量级以内，但属于可被逐字核对的错误。

### P0-7 §3.9 的 33/36 混了两类参考

12 个判级题 = 7 个文献病例 + 5 个 rule-derived 组合（后者参考级别就是规则级别，循环）。
重算：

- 文献项：**18/21 低于参考**，3/21 精确，0 高于
- rule-derived：**15/15 低于参考**（按构造必然偏低，不构成证据）

稿件写"33/36 (92%) 低于参考——相对已发表病例判级的系统性宽松"，把 15 条循环项算进了"published case gradings"。
建议改成"文献项 18/21（86%）低于参考；rule-derived 项因参考由规则定义，仅作描述不计入"。

---

## 三、会被审稿人问、但不算错误的点（建议改）

1. **表 5 全中文**（remediation 列），英文投稿不能这样放；表 3 有 80 行，建议移补充材料，正文留 `performance_by_dataset` 汇总。
2. **口径混用**：intval 基线 51.8% 是 record-level，系统 92.3% 是 case-level majority；§3.1 并列时没说清。建议统一到 case-level（基线 52.4%）或明确标注两栏口径。
3. 摘要 "82/155 HIGH-risk cases graded LOW"：82 是"155 条预测里判 LOW 的条数"，不是"155 个高危病例中的 82 个"。建议改为 "82 of 155 predictions graded LOW"。
4. Methods §2.8 写 "three-part instrument"，摘要与结果写 "two-part"；实际只有两部分。
5. 摘要在三名临床医师面板之后紧接 "In the absence of a formal expert panel"，容易被读成自相矛盾；建议改成 "the reference standard itself was not adjudicated by the panel"。
6. 31 例 inscope 只存在于 `outputs/writer/inscope_final_31.json`，不在 `data/datasets/`；第三方无法从数据集目录取到这批病例。建议补 `data/datasets/extval-literature-cases/cases_inscope31.jsonl` 并在 Data Availability 注明。
7. "1,780 个评估输入"没有产物；按 intval 1165 + layer1 575 + inscope 40 = 1780 能对上，但正文没写"不含 negval 930 条"，审稿人无法自行还原。
8. §3.9 把"临床医师判得比文献金标准低"解释为"医师宽松 / 这正是规则目录要补的缺口"；另一种解释是"文献金标准偏高"。没有第三方裁决时，建议只陈述现象、并列两种解释。

---

## 四、复现命令

```powershell
$env:PYTHONUTF8 = 1
python scripts/audit_claims_vs_artifacts.py   # 一、二两节的所有重算
```

---

## 五、最小修复清单（按性价比排序）

1. 补规则版本表 + 归档 `353431ee` 快照（P0-1）——纯文字 + 一个文件，成本最低；intval/negval/layer1 已核对不受影响，31 例需注明快照。
2. 表 5 补 7 例过度报警 → 18 行；CN 的"十七条"改"十八条"（P0-3）。
3. 91.5%→92.6%；228/68 改成 296（228+68）；43/32 改成"29 例（其中 23 例为仲裁降级）"或补出处（P0-4）。
4. 证据池改成 225 / 82 / 51 / 17 / 62 / 13，删"5 curated"（P0-5）。
5. p 值要么标"raw exact McNemar"，要么换成 Holm 值（P0-6）。
6. §3.9 的 33/36 拆成 18/21 + 15/15，并改措辞（P0-7）。
7. 31 例二次注释 κ=0.02 要么补进 Limitations，要么用临床面板的 12 例判级替代其"参考标准强化"的叙事（P0-2，需要你定）。


---

## 六、修复状态（2026-10-22 同日处理）

| 条目 | 状态 | 处理 |
|---|---|---|
| P0-1 三套规则快照 | 已修（已功能复核） | 快照归档于 `configs/snapshots/`，哈希与文件名一致；`scripts/verify_rule_snapshots.py` 复核：去掉 citations 后逐字段 0 差异；把三个规则文件分别喂给规则引擎跑完 31 例，353431ee 与交付版 **31/31 完全一致**，7d4e9406 只差姜黄 1 例（extval_28104136）。Methods 2.2 已写版本说明 |
| P0-2 31 例注释 κ=0.02 | 已修 | 摘要、Limitations 均写入 4/31、κ=0.02；参考级别明确标为 provisional |
| P0-3 表 5 不全 | 已修 | 表 5 重建为 **19 行**（18 层内 + 1 外部），全英文；§3.1 改为"表 5 第 1–18 行 / 第 19 行"；补上 6 例单宁过警与 1 例仲裁上抬 |
| P0-4 四个数字 | 已修 | 91.5→92.6%；228/68 → 296（228+68）；43/32 → 29/23（种子级 146 行）；CN 的"十七条"在你上一版已改成 18 条，本轮核对无误 |
| P0-5 证据池 | 已修 | 225 块、82/51/17/62/13，删去"5 curated" |
| P0-6 McNemar 标注 | 已修 | 表下 p 值明确为未校正精确值，并给出 Holm 后 5.9e-14 / 4.0e-22 / 1.8e-35 |
| P0-7 33/36 口径 | 已修 | §3.9 改为文献项 18/21（86%）+ rule-derived 15/15（明确不计为证据） |
| 面板结果 | 已按要求弱化 | 摘要删去面板数字；§3.9 标题改"探索性"，删除"substantial → 可复现构念""正是目录要闭合的缺口"等强断言；讨论限制段改为"不构成参考标准" |
| P1 表 5 中文 / 表 3 行数 / 口径混用 / 摘要措辞 / three-part | 部分 | 表 5 已英文；"three-part"→"two-part"；摘要 82/155 措辞已改；**表 3 仍 80 行、§3.1 基线口径未拆注**（见下） |

### 仍未处理（需要你决定）

1. `353431ee` 规则快照归档 + 方法学版本表（或重跑 31 例）——P0-1 的唯一残留。
2. ~~表 3 是否移入补充材料~~ —— 已完成：正文表 3 改为 16 行分层×方法汇总，80 行逐 seed 矩阵移为 Table S1（`docs/manuscript_supplementary/table_S1_per_seed_performance.md`）。
3. ~~§3.1 口径注记~~ —— 已完成：中英均注明基线为 record 级（n=1,165）、系统为 case 级（n=233，数值相同），并给出 case 级直接 LLM 基线 52.4%。
