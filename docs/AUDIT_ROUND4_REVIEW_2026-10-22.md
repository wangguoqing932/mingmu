# 第四轮独立再审计（2026-10-22）

审计对象：`outputs/paper/manuscript.en.md`（主稿）、`manuscript.md`（中文稿）、表 1–6/Table S1、图 1–5 及
`outputs/figures/source_data/`、`outputs/*.json` 冻结产物、`data/datasets/**`、`outputs/submission/**` 投稿包。

方法与限制：
- 不读上一轮结论、不按摘要自证，直接拿数据文件对稿件。
- 本会话 PowerShell 持续以 `[exit code: 3221225794]` 退出（0xC0000142，DLL 初始化失败），
  **无法运行 python/audit 脚本**。所有数字核对均以"读产物 + 手算"完成（混淆矩阵、F1、κ、百分比、
  合计项均已手算复核），未重跑任何 LLM 调用。

一句话结论：**"GLM 说没问题"不成立。** 本轮在数据文件里挖到 1 个致命问题、5 个重大、
一批次要/口径问题——它们几乎全都藏在数据与打包文件里，只读稿件的审阅者看不到。

---

## 一、致命（P0）：所谓"31 例外部文献病例"，有 24 例的参考级别就是规则自己的严重度

**证据链**

1. `data/datasets/extval-literature-cases/cases_inscope.jsonl`，第 8–31 行共 24 例
   （`inscope_ext_*`），每条 provenance 形如：

   ```json
   "provenance": {"source": "pubmed_systematic_search", "search_date": "2026-10-09",
                  "rule_id": ["antiplatelet_herb_bleeding"], "severity": "high",
                  "pmid_evidence": [42893458, 42889100, 42889084]}
   ```

   而 `gold_risk_level` **逐条等于** `severity`（rules.yaml 里该规则的严重度）。也就是说：
   参考标签 = 规则输出，规则引擎在这 24 例上必然全对。

2. 挂上去的 PMID 是同一组三篇**主题完全无关**的论文，被复制到 20 例上：
   - 42893458 *Perception and practice of herbal medicine use among people living with HIV…（乌干达）*
   - 42889100 *Harmonizing Vietnamese traditional and western medicine…*
   - 42889084 *Endophytic actinomycetes…（抗肿瘤）*

   另有 7 例 `pmid_evidence` 干脆是空数组（如 `inscope_ext_dasuan_clonidine-eye`）。
   即"literature-derived reference level"在这 24 例上没有文献支撑。

3. `data/datasets/extval-literature-cases/dataset.meta.json` 第 41 行自述：
   `"31 unique cases after deduplication (8 original + 23 systematic PubMed expansion…)"`；
   同文件 `layer3_in_scope_case_series.n = 8`。真实文献病例只有 7 例有 PMID
   （27453705 / 10994537 / 30881279 / 18281140 / 31231823 / 31281366 / 28104136）。

4. 稿件与这条事实直接冲突（全部写成"文献衍生"）：
   - 摘要：`31 systematically selected literature cases`
   - §2.5 L184：`31 unique literature cases with literature-derived reference levels (derived from the source case reports…)`
   - §3.8 L433：`assembled by systematic PubMed search across all 471 rule-firing food×drug combinations`
   - §4 Limitations L613/L620：`systematically selected from 471 rule-firing pairs` / `agreement with a literature-derived … standard`
   - κ=0.02、24/31 UNKNOWN 被解释为"abstract text insufficient"——实际是这 24 例**根本没有摘要**。

**为什么这是致命的**

- 稿件把"内部一致性检验"批评为设计自证（§2.5/§3.1/§4.1），却又在"外部验证"里重建了同一套循环，
  且没有披露。
- 被这条支撑的结论全部失效或需重写：
  - 摘要/§3.8 的 **96.8%（30/31）**、**高危敏感度 15/15**、F1 0.951、κ 0.783；
  - §3.5 **"transfer gap 已闭合并反转"**（+0.189/+0.092）——因为外部标签 77% 是规则自己的输出；
  - §4 "external series no longer trails the internal test; it exceeds it"。
- 一旦审稿人索要病例清单（Data availability 声称数据集随补充材料），
  24 例重复的三篇无关 PMID + "severity == gold" 会立刻暴露，性质接近数据完整性问题，不是"表述不严"。

**修法（按代价排序）**

1. **最小诚实版**：把 31 例拆成"7 例文献病例 + 24 例 registry-scope pairs（规则衍生标签）"；
   96.8% 只能报 7 例（太少，不能作 headline）；外部判级主张撤下，改由 §3.2/§3.3 的安全行为
   （这两层是真实文献，见下）承担主结论；§3.5 整节删除或改写为"无法评估迁移落差"。
2. **补齐版**：用修正后的检索式重新抽取真实病例替换这 24 例，重跑 5 轮，重算全部数字与图 2/3/5。
   （现有 `outputs/writer/inscope_search_full.log` 显示检索本身跑通了 473 对，但选例时把
   "命中数>0"当成了"有病例"，PMID 取的是查询返回的无关条目。）
3. **不可接受的版本**：保留 96.8% 而只加一句"provisional"。循环标签无法用"临时性"豁免。

---

## 二、重大（P1）

### P1-1 摘要里 96.8% 与基线 43.2/23.2/7.1 不是同一口径

- 系统 96.8% = **case 级多数决**（31 例 ×5 轮取多数）；三个基线 43.2 / 23.2 / 7.1 = **pooled 逐条**（n=155）。
- 同一段里比大小，等于用"多数决后的系统"打"每一条的基线"。表 5 与 §3.8 表格里系统是 0.884（pooled），
  正文却在 headline 处换成 0.968。
- 修法：要么全部用 pooled（0.884 vs 0.432/0.232/0.071），要么给基线也算 case 级多数决再并列。

### P1-2 McNemar 的 n=155 不独立，且三处 p 值互相对不上

- 31 例 ×5 轮 = 155 条配对观测，同一病例的 5 次预测高度相关；精确 McNemar 按独立对计算，
  p 值被严重高估（1e-18 ~ 1e-38 在 31 个病例上不可能达到）。应改为病例级检验（n=31）
  或 cluster bootstrap。
- 数值自相矛盾：
  - 正文 §3.8 L447：Holm 后 `9.9×10⁻¹⁸, 4.1×10⁻²⁹, 7.1×10⁻³⁸`；
  - 同节表格 L454–456：`p = 9.9×10⁻¹⁸, 2.1×10⁻²⁹, 2.4×10⁻³⁸`（表注说是未校正值）；
  - 若表内为 raw，则 Holm=3×raw 应为 `3.0×10⁻¹⁷, 6.3×10⁻²⁹, 7.2×10⁻³⁸`——第一项就对不上；
  - `outputs/phase5_stat_inference.json` 里 6 个比较的 `mcnemar_p` **全是 `0.0`**（下溢），
    即稿件里的 p 值没有任何冻结产物支撑。

### P1-3 投稿包 Highlights 写着与正文相反的结论

`outputs/submission/highlights.md` L9–11：

> "The deterministic rule layer alone matches the full system (92.7% vs **92.3%** conformance;
> sensitivity **0.887 both**)"

而正文 §3.4/§4 的核心论点是：规则层 92.7% **高于**完整系统 87.6%，敏感度 0.887 vs **0.811**，
"±1 走廊让内部一致性掉了 5.1 分"。92.3%/0.887-both 是 v2.2 旧数。这是投稿包里最容易被编辑读到的一页。

### P1-4 稿件缺 Funding / COI / Keywords / Data availability 章节，但 checklist 标 PASS

- `manuscript.en.md` 与 `manuscript.md` 全文检索：无 `Funding`、无 `Conflict/competing interests`、
  无 `Keywords`、无独立 Data availability 段（仅 §2.9 一句仓库描述）。
- `outputs/submission/submission_checklist.md` L22–23 却写 "Funding | none to declare (stated in manuscript) | PASS"、
  "Conflicts of interest | none to declare (stated in manuscript) | PASS"——事实上稿件里没有这两句。
- 绝大多数期刊会在技术审查阶段直接退回。

### P1-5 三名临床医师面板没有伦理审批/豁免说明

- §2.9 只写"voluntary participation … no identifying information retained"，没有 IRB 批准号、
  也没有"经机构判定豁免"的表述；`docs/ETHICS.md` 仍是带 `[TODO]` 的模板（无委员会、无 PI、无审批日期）。
- 三名持照医师完成问卷属于人类受试者研究，即使匿名，多数期刊要求豁免/批准声明。
- 建议：补一句"the institutional review board determined the clinician survey exempt (or approved, No. …)"，
  并把 `docs/Manuscript_Ethics_Statement.md` 与实际一致化。

### P1-6 中文稿与英文稿不同步（附录 A、图 1 图注）

- 中文 `manuscript.md` L551：`37 条规则级引文，覆盖 15 条规则`，表内 37 行——**缺姜黄规则那一行**；
  英文附录是 38 行 / 16 规则。
- 中文图 1 图注 L464：`16 规则、37 引文`；英文 L689 是 38。
- 中文正文 §2.2（L84）自己写的是 38——同一份中文稿内部就打架。
- 中文附录里 SJW 2017 的来源数仍是 3，英文写 2（引文池改动未同步）。

---

## 三、次要 / 需澄清（P2）

| # | 问题 | 证据 |
|---|---|---|
| 1 | 注释者"never higher"与自己的逐条记录矛盾：`inscope_27453705`（lit medium）被判 **high** | `llm_annotator_agreement.json` L10–14 vs 正文 L503–504 |
| 2 | 拒识层内容效度：正文 86.9%（53/61）vs JSON **0.902（55/61）**；运行日志写的是 53/61 | `annotator_run.log` L5 vs `llm_annotator_agreement.json` L169–170 |
| 3 | 表 2 脚注 "37 条（26 多源 + 11 权威）"，但逐规则 citation_count 合计 **38**（含姜黄 1） | `table2_rules.md` L22 |
| 4 | 表 5/表 6 的 intval 全系统准确率是 **0.862（record 级）**，正文 headline 0.876（case 多数决）；表注未标口径 | `table5_performance.md` L5、`table6_ablation.md` L13 |
| 5 | 归档产物仍是 v2.2：`crosscut_analysis.json` ECE 0.521、FN 11/3、亚组 88.9%/91.5%、inscope n=40；`phase5_anchored_subset.json` 0.859（正文 77.3%） | 两文件 |
| 6 | 自检脚本已失效：`audit_claims_vs_artifacts.py` 仍在断言 0.865/0.840/0.913/0.743、0.839–0.903、5.9e-14/2.0e-22/5.9e-36、223 块、10,840 行、ECE 0.521→0.036、κ=0.385/6-of-8 | L141–146、173、184–187、194、211、219 |
| 7 | §3.7 "applied … to the evaluation set (n = 233, five seeds pooled)" 与产物 `intval_n: 1165` 表述冲突 | `phase5_calibration_v24.json` L11–12 |
| 8 | 参考文献 [2] 题名是 **DeepSeek-V3** Technical Report，正文模型是 **DeepSeek-v4.1**（§2.3/§2.4 两处引用） | 正文 L133、L151 |
| 9 | Data availability 称"derived datasets … included as machine-readable tables with the supplementary material"，但 `outputs/submission/supplementary/` 下无任何病例/预测文件 | `data_availability.md` L13–15 |
| 10 | "471 rule-firing combinations" vs 检索日志 "473 对" | `inscope_search_full.log` L1 |
| 11 | 外部系列含 1 例早产新生儿（`inscope_27453705`），与 §4 "pediatric populations 不支持外推" 自相矛盾 | `cases_inscope.jsonl` L1 |
| 12 | §2.9 "10,835 rows"，`REPRODUCIBILITY.md` 仍写 10,840 | 两处 |

---

## 四、复核通过（这些是真的没问题，不用再动）

| 项目 | 稿件 | 产物/手算 |
|---|---|---|
| intval 一致性 | 0.876（CI 0.833–0.914）/ 0.811（0.698–0.906）/ 6.4% | `phase5_stat_inference.json` 完全一致；15/233=6.4% |
| intval 逐 seed | 0.850–0.876，record 0.862 | `figure2_performance.csv`：0.8498–0.8755，均值 0.8618 |
| 29 例错误拆分 | 15 漏警（6 仲裁降级+3 饮水+6 草酸）+14 过警（6 单宁+5 酒精+1 含糖饮料+2 葡萄柚） | `table4_failure_root_cause.md` 逐行数，完全吻合 |
| 拒识层 | 575 条、100%/48.5%/89.2%/94.6%；296=228+68；62=57+5；31=30+1 | `phase5_metrics.json` |
| 阴性对照 | 930 条、1.000/0.908/0.995/1.000；86 次报警、16/186 | 同上 |
| 消融 | 0.927/0.887；rule+KG 同值；KG 0.127；LLM 0.518；full 0.862 | `phase5_ablation.json` |
| 图 2b | 对角 137/155（68/7/69/11） | `figure2_confusion.csv` |
| F1 0.951 与 κ 0.783 | — | 用混淆矩阵手算：P=68/68、R=68/75→F1=0.951；pe=0.4653→κ=0.783（数值对，只是无产物） |
| 图 3 | 59/65、70/90、6 降、11 降、9 升；26/155=16.8%；每轮 4/7/6/4/5 | 两个 CSV |
| 图 5 | 68/76/11/0；63/12/14/66；10/17/6/122；35/38/82/0 | `figure5_failure_modes.csv` |
| 规模数 | 133=106+27、62、38 类、16 规则、38 引文、1,867/2,342、1,895=1165+575+155 | 注册表/规则/图 1 SVG |
| 图件 | 5 图四格式、无占位壳、F1 内写 "38 citations" | 逐图目检 |

说明：7 条编号参考文献均为真实可解析文献（DOI 形式正确，上一轮已 Crossref/DataCite 复核；本轮未逐条重跑）。
唯一内容问题是 [2] 的版本与正文模型不符（见 P2-8）。

---

## 五、建议动作顺序（给作者）

1. **先定 P0 走向**（拆开报 7 例 / 补 24 例真病例重跑）。这一步决定后面所有数字，别先改文字。
2. 若走"拆分"：删 §3.5 与摘要外部判级句，表 5/6 的 inscope 行改口径说明；重写 Limitations (2)。
3. 统一聚合口径（P1-1），并把 McNemar 改为病例级或 cluster（P1-2），重算 p 并落到 `phase5_stat_inference.json`。
4. 重写 Highlights（P1-3）；补 Funding/COI/Keywords/Data availability（P1-4）；补伦理豁免句（P1-5）。
5. 中文稿附录 A 从 `configs/rules.yaml` 重新生成（P1-6），同步图注。
6. 清掉/重跑陈旧产物（P2-5/6/7），让 `audit_claims_vs_artifacts.py` 重新能 PASS——否则"可复现"只是口号。

---

## 六、处理结果（2026-10-22 同日执行，作者选 A：诚实拆分）

**先说为什么没有按"重抽 24 例真病例 + 重跑五轮"执行**：

1. 用修正后的检索式（英文实体名 + `case reports[pt]` 过滤）跑完 24 对，**23 对零篇病例报告**；
   全系列只有姜 × 华法林有 2 篇（其中 1 篇已在现有 7 例里）。咖啡/红茶/绿茶 × 可乐定、
   大蒜 × 可乐定、芹菜/洋葱 × 甘露醇等组合，连相互作用文献都接近 0。领域内不存在 24 例真病例。
2. 冻结结果使用的 DeepSeek-v4.1-flash（Command Code 网关）现返回 **403 已停用**；唯一可用
   通道是 GLM-5.3-flash（与注释者同款）。换模型重跑等于换系统，且会摧毁"跨厂商独立注释"设计。

因此按作者选择的 A 方案执行，全部数字**从冻结预测重算**（无新 LLM 调用）：

| 审计项 | 处理 | 证据 |
|---|---|---|
| P0 24/31 循环标签 | 31 项拆为 7 例文献 + 24 对注册表范围；摘要/§2.5/§3.5/§3.8/§4/限制/图注/表 3/5/6 与中文稿全部改写 | `outputs/inscope_split_metrics.json`；`scripts/rebuild_inscope_split_v25.py` |
| P1-1 口径混用 | 撤下 96.8% headline；改报 7 例 7/7（0.914）、24 对 23/24（0.875）、池化 0.884（明确标注为混合系列描述） | 同上 |
| P1-2 McNemar | 改为 case 级 n=31 精确检验：3.0×10⁻⁵ / 2.4×10⁻⁷ / 7.5×10⁻⁹；删除 case×seed 口径 | 同上 |
| P1-3 Highlights | 重写，删 92.3%/0.887-both | `outputs/submission/highlights.md` |
| P1-4 声明缺失 | 新增 Keywords 与 `## Declarations`（伦理/知情/数据可得/资助/COI/AI/贡献） | `scripts/assemble_manuscript.py` |
| P1-5 伦理 | 重写 `docs/Manuscript_Ethics_Statement.{md,en.md}`；批件号留 `[AUTHOR TO COMPLETE]` | 两文件 |
| P1-6 中英不同步 | 中文附录补姜黄行（38 条/16 规则）、图 1 注 38、§3.5/§3.8/讨论/图注全部重写 | `outputs/paper/manuscript.md` |
| P2-1 never higher | 改为"4 精确 / 2 低一档 / 1 高一档" | 稿 + JSON |
| P2-2 86.9 vs 0.902 | JSON 改为 53/61=0.869 并注明日志来源 | `outputs/writer/llm_annotator_agreement.json` |
| P2-3 表 2 脚注 | 37→38（27+11） | `outputs/tables/table2_rules.md` |
| P2-4 表 5/6 口径 | 表 5/6 的 inscope 行拆为文献/注册表两块并加注 | 两表 |
| P2-5 陈旧产物 | `crosscut_analysis.json`、`phase5_anchored_subset.json` 从冻结预测重算（ECE 0.680/0.082；锚定 case 级 0.773） | `scripts/rebuild_crosscut_v24.py` |
| P2-6 自检脚本 | 重写 `scripts/audit_claims_vs_artifacts.py`；44 项检查 0 DIFF | 运行记录 |
| P2-7 §3.7 口径 | 保留 record 级表述（与产物一致） | — |
| P2-8 [2] 版本 | Methods 注明 V3 报告是该专有模型族最接近的可引文献 | §2.4 |
| P2-9 数据可得 | 删除"数据集随补充材料"的错误表述 | `data_availability.md` + Declarations |
| P2-10 471/473 | 统一为 473 | 全稿 |
| P2-11 新生儿病例 | §3.8 不再把注册表范围条目称作文献病例；儿童外推边界维持原样 | §3.8/§4 |
| P2-12 10,835/10,840 | 清单生成器改为 10,835 | `REPRODUCIBILITY.md` |

图件：图 2c 原"迁移落差"面板不可解释，已重渲为"两个外部子集准确率"分组柱；图 4 标签改为
"External series (7 literature + 24 registry-scope)"；图 2/4 四格式重出，投稿包与 docx 重生成。

仍未关闭（作者动作）：伦理认定编号、作者/ORCID/CRediT、目标期刊、Zenodo 公开存档。
