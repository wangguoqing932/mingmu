# AUDIT_FIX_MASTER — 明目项目投稿前整改总表

- 最后更新：2026-10-21
- 作用：这是项目内唯一一份"审到哪里、改到哪一步"的清单。此前 AGENTS.md 引用的
  本文件曾缺失，现按仓库事实重建。
- 判定口径：**FIXED** = 已在仓库产物中改完并可复验；**OPEN** = 仍需作者动作或
  外部条件，未改完；**DISCLOSED** = 不修，但已在稿中如实披露。

---

## 1. 生命周期与账本

| # | 问题 | 状态 | 证据 / 位置 |
|---|---|---|---|
| S1 | 主控 `state.json` 掉回 `executor`，`completed` 无 writer 阶段，`artifacts` 为空串 → `/medical-agent resume` 会路由到执行阶段 | FIXED | `.medical-agent/state.json`（stage=writer，in_progress=writer.t7_1_awaiting_author_confirmation，blocked=t7_9） |
| S2 | 7_1–7_7 于 2026-10-09 同一天"批量预授权"确认，违反逐节停顿 | FIXED（重开） | `.writer/progress.json`：7_1/7_2/7_4/7_5/7_6/7_7/7_8 = awaiting_author_confirmation |
| S3 | 7_9 从未执行，`outputs/submission/` 为空 | FIXED（预生成，门未开） | `outputs/submission/`（含 zip）；`author_gate.py status` 中 7_9 仍 pending |
| S4 | 7_8 于 10-19 提交后稿件又改 3 次，账本未更新 | FIXED | 7_8 已 reject → submit，artifact 指向当前 `outputs/paper/manuscript.md` |

## 2. 图与表（writer 7_1）

| # | 问题 | 状态 | 证据 / 位置 |
|---|---|---|---|
| F1 | 规格路径 QC 报告为 FAIL（figure5 无 source_data；T3 五个数据集 cases.jsonl 全缺），门却停在 confirmed | FIXED | `outputs/paper/figure_table_qc_report.md` = PASS（2026-10-21） |
| F2 | figure2 panel b/c 为占位文字（"missing heatmap cols"/"group col(s) missing"），直接印在图上 | FIXED | `figure2_confusion.csv` + `figure2_generalization_gap.csv`；重新渲染 `outputs/figures/figure2_performance.*` |
| F3 | figure2 外部数据是 v2.2 8 例层（full_system 0.571，低于 lightrag 0.857），与 §3.8 的 31 例结论相反 | FIXED | `scripts/rebuild_figure2_data.py`；现为 31 例 × 5 轮：sens 0.840 / acc 0.865 |
| F4 | 图号漂移：契约 F3=专家一致性（从未渲染），实渲染 F3=demo、F4/F5 同为 reasoning trace（重复，F5 无源数据） | FIXED | `figure3_expert_agreement.yaml/.csv`、重复 `figure5_reasoning_trace.*` 已删除；契约改为 F1–F5 与论文一致 |
| F5 | 论文只有 4 图，契约要求 5 图，F1 检查需要 ≥5 份契约 | FIXED | 新增 `figure5_failure_modes.yaml`（判定级别构成，真实数据 `figure5_failure_modes.csv`） |
| F6 | 面板 d "检索效率"底数与 4000 token 参考线单位不符，图例与参考线文字重叠 | FIXED | 面板 d 改为"跨轮四级准确率（均值±SD）"，参考线移除 |
| F7 | 表 5 被正文引用两次但不存在 | FIXED | `outputs/tables/table5_failure_root_cause.md`（14 行，来自 `fn_root_cause.csv`） |
| F8 | `dataset_summary.csv` 缺 `n_cases` 列且用层名而非 config 数据集 id，T3 无法通过 | FIXED | 改为 3 个 config 数据集 + `n_cases`，与 `data/datasets/*/cases.jsonl` 行数一致 |
| F9 | table3/table4 的 inscope 仍是 v2.2 8 例（n=8、7 HIGH/1 MEDIUM），与 §3.8 的 31 例冲突 | FIXED | `scripts/rebuild_tables_v24.py`：performance_matrix 20 行 inscope 重算，validation_distribution = 15 HIGH / 16 MEDIUM |
| F10 | `rule_list.csv` / 表 2 缺姜黄规则（15 行 vs 规则文件 16 条） | FIXED | 由 `configs/rules.yaml` 重新生成，16 行 / 37 条引文 |

## 3. 稿件文本（writer 7_2 / 7_4–7_8）
| F11 | **figure1 / figure3 / figure4 全是占位壳**：图上直接印着 `[panel_x: plot_type='' not auto-rendered]` / `missing stacked_bar cols`，5 张图当时只有 2 张是真图 | FIXED | `scripts/draw_schematics.py` 重画 F1（三层架构+追溯契约）与 F3（案例审计链）；F4 改为评估设计两面板（真实数据） |
| F12 | figure4 原为"推理轨迹"，与 F3 案例重复且无数据 | FIXED | 删除 `figure4_reasoning_trace.yaml/.csv` 与旧渲染；新 `figure4_evaluation_design.yaml`：各层病例数 + 分级构成 |
| F13 | 契约仍描述 A/B 多面板，与实际出图不符 | FIXED | F1/F3 契约重写为单面板 schematic，标注 `rendered_by: scripts/draw_schematics.py` |
| F14 | 投稿包残留旧 `figure4_reasoning_trace.*`（改名后未清目录） | FIXED | 打包脚本改为先清空 figures/tables/supplementary 再复制，zip 内恰为 5 图 × 3 格式 |

| # | 问题 | 状态 | 证据 / 位置 |
|---|---|---|---|
| M1 | 中文稿正文用了 `[8]`（LightRAG）、`[9]`（DeepSeek），参考文献表只有 7 条；`[1]/[3]/[4]/[5]/[6]` 与列表错位 2–3 位 | FIXED | `outputs/paper/manuscript.md`：正文只出现 [1]–[7]，与 7 条列表逐一对应 |
| M2 | 中文稿 `## 图注` 出现两次，中间夹占位行"（见图注文件 figures_legends.md——中英对照五图。）"，实际只有 4 条图注 | FIXED | 重复标题与占位行删除；现为 5 条图注 |
| M3 | 中文 §2.2"十五条规则（13 活跃 + 2 预留）/36 条引文"与摘要"16 条规则/37 条引文"矛盾 | FIXED | 统一为"十六条规则 / 37 条引文" |
| M4 | §3.5 用 v2.2 的 8 例落差（−0.316/−0.298/+0.328）当作当前结论，与 §3.8 的 31 例系列冲突 | FIXED | 改为 v2.4 落差（−0.047/−0.058/+0.088）+ 保留 v2.2 历史值；中英同步 |
| M5 | 方法学写"规则文件冻结 SHA-256 7d4e9406"，交付的 `rules.yaml` 实际是 a3b5847c；索引按旧快照构建 | FIXED | 改为 a3b5847c 并说明索引按 v2.2 快照构建、v2.3 条目不参与计分（中英 §2.2） |
| M6 | Appendix A 只有一行"完整映射表随补充材料发布"，补充材料不存在 | FIXED | 正文附录 + `outputs/submission/supplementary/S1_rule_citation_appendix.md`，37 条规则引文逐条 DOI/PMID |
| M7 | 两套同名章节文件（根目录 10-21 / `sections/` 10-19），规格脚本读 `sections/` 会校验旧版 | FIXED | 章节统一迁入 `outputs/paper/sections/`，`assemble_manuscript.py` 读取该目录 |
| M8 | 图注文件名为 `figures_legends.md`，与规格/打包脚本的 `figure_legends.md` 不一致 | FIXED | 重命名为 `figure_legends.md` |
| M9 | EN 摘要说校准"unresolved"，与方法/结果（0.036 通过）矛盾 | FIXED | 摘要改为"raw 0.521 如实报告 + 交叉验证校准 0.036" |
| M10 | EN 3.7 标题仍写 "reported as unresolved" | FIXED | 改为 "raw value reported; cross-validated correction passes" |

## 4. 投稿包（writer 7_9）

| # | 问题 | 状态 | 证据 / 位置 |
|---|---|---|---|
| P1 | 7_9 未执行、无期刊指南快照 | FIXED（期刊中立） | 作者确认"不一定投这个刊"，包改为期刊无关：快照写明"未锁定期刊"+ 4 个候选与适配理由；JMIR 抓取失败过程仍留档 |
| P2 | 无 cover letter / highlights / data availability / 检查表 | FIXED | `outputs/submission/{cover_letter,highlights,data_availability,submission_checklist}.md` |
| P3 | 图表未随包 | FIXED | `outputs/submission/figures/`（5 图 × pdf/svg/png）、`tables/`（表 1–5） |
| P4 | 包未压缩、无大小/字数核对 | FIXED | `submission_pkg.zip`（约 0.8 MB）；checklist 记录摘要 366 词 / 正文 5070 词 / 5 图 / 5 表 / 7 refs |

## 5. 仍未关闭（OPEN，需作者或外部条件）

| # | 事项 | 状态 | 说明 |
|---|---|---|---|
| O1 | 7_1–7_8 作者逐节确认 | FIXED（2026-10-22） | 作者已逐节确认 t7_1–t7_9（v2.4 全量重跑后），`author_gate` 全 confirmed；当日重审修复轮后 7_4/7_5/7_8/7_9 回炉待重确认（见 history） |
| O2 | 目标期刊未定 + 其官方要求未核 | OPEN | 作者决定期刊可变；包内候选 4 个（JMIR / CSBJ / Front Pharmacol / IJMI），作者另有意向 JAMIA 待并入候选。选定后需按该刊核对摘要上限、参考文献体例、图表上限、是否要 Key Points |
| O3 | 专家面板（原 B4/B5，30 例 × 3 专家、Gwet AC1） | DISCLOSED | 专家未锁定，改为盲态跨厂商 LLM 注释者；不可复现的 6/8 与 κ=0.385 已于 2026-10-22 定稿轮删除，现口径=31 例臂 4/31（κ=0.02，24/31 UNKNOWN）+ 三医师探索性面板（建议级一致率）；§2.7/§4 已披露 |
| O4 | 31 例外部系列的双标注金标准 | DISCLOSED | 现为文献衍生 + 单 LLM 注释者，`gold_status=provisional_pending_dual_annotation` |
| O5 | OSF 预注册 | DISCLOSED | 作者决定跳过（2026-10-08），分析计划冻结在 `docs/expert_review/OSF_PREREG_DRAFT.md` 但无第三方时间戳；§4 限制已写 |
| O6 | LightRAG 索引未随规则快照重建 | DISCLOSED | 索引建于 7d4e9406 快照，v2.4 全量重跑未重建（版本表已绑定披露：图检索供给证据文本而非判级）；v2.4 检索集成修复后全部四层重跑 |
| O7 | `manuscript_cn.docx/.html`、`manuscript_en.docx` 旧版 | FIXED（2026-10-22） | 已用 pandoc 从现行主稿重导出；英文 HTML 不随包（docx + md），目标刊要求时再补 |
| O8 | 作者信息、ORCID、ICMJE 表单 | OPEN | 仓库不含作者元数据，只能投稿系统内填 |

## 6. 复验命令

```powershell
$env:PYTHONUTF8 = 1
$W = "$env:USERPROFILE\.dsh\skills"

# 图/表 QC（规格路径报告）
python "$W\medical-agent-writer\scripts\verify_figures_tables.py" --project-root .

# 作者门流水线
python "$W\medical-agent-writer\scripts\author_gate.py" --project-root . status

# 主控状态（应为 Stage: writer）
python "$W\medical-agent\scripts\status.py" --project-root .

# 可重放生成器
python scripts/rebuild_figure2_data.py         # 图 2/5 源数据
python scripts/build_figures_local.py --project-root . --only figure2_performance,figure4_evaluation_design,figure5_failure_modes
python scripts/draw_schematics.py              # 图 1/3 示意图
python scripts/rebuild_tables_v24.py           # 表 3/4
python scripts/build_submission_pkg_local.py   # 投稿包
```


---

## 7. 第三轮：投稿前可复现性审计（2026-10-22）

方法：用 `scripts/audit_claims_vs_artifacts.py` 从冻结产物重算全部头条数字，逐条比对稿件。
完整报告见 `docs/PRE_SUBMISSION_REPRO_AUDIT_2026-10-22.md`。

| # | 问题 | 状态 | 证据 |
|---|---|---|---|
| R1 | 三套规则快照（预测 7d4e9406 / 交付 a3b5847c / 31 例 353431ee） | FIXED | 两版快照已入 git 并核对哈希；`scripts/verify_rule_snapshots.py`：字段级 0 差异、31 例规则层 353431ee 与交付版 31/31 一致、7d4e9406 仅差姜黄 1 例；Methods 2.2 有版本说明 |
| R2 | 31 例二次注释 κ=0.02 未披露 | FIXED | 摘要 + Limitations 写入 4/31、κ=0.02 |
| R3 | 表 5 只有 14 行，正文说"每一例" | FIXED | 重建为 19 行（18 层内 + 1 外部），全英文 |
| R4 | 一般亚组 91.5%（实为 92.6%）；228/68 误为包含关系；43/32 不可复现 | FIXED | 中英均改为 92.6%、296（228+68）、29/23（种子级 146） |
| R5 | 证据池 223 / 68·60·5 curated（实为 225 / 82·51·17·62·13） | FIXED | Methods 2.3 中英同步 |
| R6 | McNemar p 标"Holm 校正"但数值是未校正 | FIXED | 表下注明未校正，并给 Holm 值 5.9e-14 / 4.0e-22 / 1.8e-35 |
| R7 | §3.9 的 33/36 混入 rule-derived 循环项 | FIXED | 改为文献项 18/21（86%）+ rule-derived 15/15 不计为证据 |
| R8 | 临床面板结论过强 | FIXED（按要求弱化） | §3.9 标"探索性"，删去"可复现构念""闭合缺口"等断言；摘要删去面板数字 |
| R9 | 表 5 中文、three-part、82/155 措辞、表 3 行数、口径混用 | FIXED | 表 5 全英文；three-part→two-part；82/155→"82 of 155 predictions"；表 3 精简为 16 行、80 行移 Table S1；§3.1 增加 record/case 级注记（直接 LLM 52.4%） |


---

## 8. 图件视觉重做（2026-10-22）

按"顶级期刊审美 + 全文配色统一"重做全部 5 图，渲染入口 `scripts/figures_v2.py`，配色与导出集中在
`scripts/figstyle_mm.py`。

| 元素 | 旧 | 新 |
|---|---|---|
| 方法色 | 各图自发（蓝/绿/红/灰） | 单一蓝色梯度 + 中性灰：Full system `#173F5F` → Graph RAG `#3E7CA6` → Keyword RAG `#9CC3D8` → Direct LLM `#C3C7CC` |
| 严重度色 | 红/黄/绿/灰 各自定义 | 统一 ordinal：HIGH `#A23B33`、MEDIUM `#D9A441`、LOW `#6F9E8E`、UNKNOWN `#D8D8D8` |
| 层色（示意图） | 三种淡色各自定义 | `#E8EEF5` / `#E7F0EC` / `#F6EEDF`，F1 与 F3 共用 |
| F1 架构 | 大留白、方框过高 | 180×64 mm 紧凑版，5 阶段 + 检索组，底部图例单行 |
| F2 | 森林图 + matplotlib 默认配色 | 点图（均值±SD）、混淆矩阵（含计数/百分比）、哑铃图（intval vs inscope）、逐轮散点（菱形=均值） |
| F3 | 方框链条 | 步骤编号用层色圆标，紧凑 180×50 mm |
| F4 | 默认横向柱 + 堆叠 | 统一蓝色主色 + 严重度堆叠，柱端数值标注 |
| F5 | 堆叠柱 | 严重度配色 + 段内百分比（≥7%） |
| 导出 | 每图 1 英寸白边 | 0.02 in 边距，600 dpi，SVG/PDF/TIFF/PNG |

契约文件 `outputs/figures/contracts/*.yaml` 的 `color_palette` 已同步为新色值；图注中 panel d 的
"bars = mean ± SD" 已改为"grey dots = individual runs, diamond = mean"（中英同步）。


### 8.1 与 skill 图件规范的对照（2026-10-22 复核）

| 规范要求（medical-agent-writer / planner figure contract） | 状态 | 证据 |
|---|---|---|
| 5 份 figure contract，含 figure_number / panels / source_data / export | PASS | `outputs/figures/contracts/*.yaml`，5 份，panel id 与 source CSV 全在 |
| 出版图由 writer 侧渲染器在 7_6 生成，共享 `figure_style.py` 核心 | **有意的项目 override** | 渲染入口为 `scripts/figures_v2.py`，仍调用 `figure_style.apply_publication_style()` 与 `save_pub_figure()`；契约新增 `renderer:` 字段声明该入口 |
| SVG/PDF/TIFF/PNG 四格式 | PASS | 5 图 × 4 格式 |
| 600 dpi | PASS | PNG 元数据 599.9988 |
| 文本可编辑（svg.fonttype=none / pdf.fonttype=42） | PASS | SVG 含 21–89 个 `<text>` 节点；rcParams 两项已核 |
| SVG 纯矢量（无位图） | PASS（本轮修复） | 5 份 SVG 均无 `<image>`；原 figure2 的 colorbar 是内嵌 PNG，已改为手绘矢量色条 |
| 字体 Arial | PASS | 系统 Arial 存在，SVG font-family 以 Arial 开头 |
| 契约锁样式（颜色/版式由 contract 驱动） | **部分** | 颜色在 `scripts/figstyle_mm.py`（`PALETTE_VERSION = "mingmu-1"`），契约的 `color_palette` 已同步为同值但渲染器不读取；已在文件头声明为项目级 override |
| 复现命令指向真实渲染入口 | PASS（本轮修复） | `REPRODUCIBILITY.md` 改为 `python scripts/figures_v2.py`（原为已废弃的 `build_figures_local.py`） |
| 契约 `plot_type` 与实际图型一致 | PASS（本轮修复） | panel c `grouped_bar → dumbbell`、panel d `forest → strip`；F1/F3 `rendered_by` 改指 `figures_v2.py` |

结论：输出级硬性要求全部满足；唯一的规范偏离是"渲染器不走 build_figures.py、颜色不读契约"，
这是为了让 5 图共享一套自定义视觉语言而做的项目级选择，已在契约与复现文档中显式登记。
若后续要与 skill 主渲染器合流，需要把 `dumbbell` / `strip` / `schematic` 三种 plot_type 注册进
`build_figures.py` 并把 `PALETTE_VERSION` 的色板 port 进 `figure_style.py`（会影响其他项目，需同步 bump schema）。


### 8.2 逐图 / 逐表对照 skill 规范（2026-10-22 第二轮）

| 检查项（规范来源） | 结果 |
|---|---|
| 5 份契约通过 `figure_contract.schema.json` 校验（required / enum / additionalProperties:false） | PASS（此前 5 份全部因自定义 `renderer:` 键失败，已移除该键） |
| 每图 4 格式、600 dpi、SVG 纯矢量、文本可编辑 | PASS（5/5） |
| 图注结构：结论式标题 → 概述 → 逐面板 → Statistics → Abbreviations（figlegend_playbook） | PASS（5/5；此前 5 份全缺 Statistics/Abbreviations，F1/F5 无面板描述，F3 未标数据集） |
| 图注数字与 source_data 一致（playbook 硬规则 2） | PASS（F2 134/155 与落差、F3 60/65·78/90·5·9·3·每轮 3,3,4,3,4、F4 321/233/186/115/31、F5 63/83/9/0·82·66·122） |
| 落差符号约定 | 修正：CSV 原为 intval−inscope（+0.047），正文写作 −0.047；现统一为 inscope−intval（负值=下降），图注/契约同步 |
| 表 1–6 有标题、无中文、被正文引用 | PASS（此前 T1 含中文、T4 无标题、T6 不存在） |
| 表引用顺序（首次出现 1→6） | PASS（此前顺序 2,1,3,5,4；已重排为 1,2,3,4,5,6） |
| 每表与源 CSV 对账 | PASS（T1 133/35·62/62；T2 16 规则 37 引文；T3 321/233/186/115/31；T4 19 行；T5 16 行；T6 10 行；S1 80 行=矩阵） |
| 表 6 消融表 | 新增（正文 §3.4 早已引用"表 4"，但此前不存在该表） |
| "14 个药物类别" | 修正为 38 个类别标签（`entities_b.csv` 实际值；14 无出处） |
| 表 1 注册表构成 "106+21" | 修正为 106+27（合计 133；原拆分只到 127） |

表号最终映射：1 注册表覆盖、2 规则目录、3 标签分布、4 失败根因、5 分层性能、6 组件消融；Table S1 为逐 seed 矩阵。


---

## 9. 内部自相矛盾逐条修复（2026-10-22 第三轮）

外部审计列出 8 条必须修 + 4 条建议。逐条核实后：**7 条必须修（第 5 条已在上一轮修好），3 条建议属事实错误也一并修**。

| # | 问题 | 核实 | 处理 |
|---|---|---|---|
| 1 | §3.7 只写 isotonic 撤回、无 logistic 0.036，与摘要/中文稿矛盾 | 属实（EN §3.7、§2.6 尾、Limitations (4) 三处） | 英文 §3.7 移植 logistic 段；§2.6 尾与 Limitations (4) 改为“isotonic 撤回→6 特征 logistic 0.036，仅报告归档” |
| 2 | §1 “external case series (8 items)” 为 v2.2 残留 | 属实 | 改 31 items |
| 3 | 4/31（κ=0.02）无方法学出处 | 属实；工件 n=31、exact 0.129、κ=0.02，注释者 24/31 答 UNKNOWN | §2.7 增加扩展臂段落（n=31、同一盲态注释者、4/31、24/31 UNKNOWN 因摘要不足）；§3.8/§4 同步 |
| 4 | §2.2 “v2.3 条目不参与计分”与 353431ee 含姜黄规则矛盾 | 属实 | 改写为版本对应：§3.1–3.3 用 15 条 7d4e9406；§3.8 用 16 条 353431ee；索引未重建 |
| 5 | 图 2c 符号与正文/图注相反 | **上一轮已修**（CSV=inscope−intval，图内标注 −0.047/−0.058/+0.088，图注/契约同步） | 复核通过，无需再改 |
| 6 | §3.6 “1,780 inputs” 不可重算 | 属实；现布局 1165+575+155=**1,895** | 中英均改为 1,895 条评估预测 |
| 7 | Appendix A 与交付规则不同步（15 规则/多 sjw 2017/缺姜黄） | 属实（pool 15 规则 37 条，yaml 16 规则 37 条） | **定稿：恢复 SJW 2017（Crossref+PubMed 双源核验）**；rules.yaml 回到 16 规则 / 38 引文，附录重建为 38 行；SHA 由 a3b5847c → 9ea0bd41 |
| 8 | H1 是 AAO 引文碎片 | 属实（附录循环变量 `title` 覆盖了稿件标题） | 修复变量遮蔽；H1 恢复为 “Mingmu: …” |

建议项同步处理：

| 建议 | 核实 | 处理 |
|---|---|---|
| §3.3 “90.8%（17/186 cases）” 口径混用 | record 90.75%（86/930）、case 91.4%（16/186） | 改为 “90.8% of predictions (86/930; 16/186 cases, 91.4%)” |
| §3.1 “(see §2.3)” / §3.8 “(§2.3)” 交叉引用错 | 属实 | 改为 §2.6 / §2.2 |
| §2.5(iv) “n = 61” 位置歧义 | 属实（61 属拒识层注释，已移到 §2.7） | §2.5 删除该从句，§2.7 说明 61 条及其 1 条剔除 |
| 规则单独 vs 全系统的池化口径风险 | 属实（rule_only 池化 0.935 > full 0.865；多数决 0.968、敏感度 14/15 vs 13/15） | §3.8 增加主动框定段（中英） |

仍未决（需作者）：

1. ~~6/8、κ=0.385 的可复现性~~ —— **已定稿：删去 6/8/κ=0.385，只报可复现的 4/31（κ=0.02）与 24/31 UNKNOWN**；摘要、§3.8、§4、中文稿全部同步。
2. ~~SJW 引文清池~~ —— **已定稿：恢复 SJW 2017**（DOI 10.1080/17425255.2017.1378342 / PMID 28885074，Crossref+PubMed 双源核验）。rules.yaml 引文数回到 38，与两版快照一致；SHA 更新为 9ea0bd41。
3. **作者/单位/通信作者/关键词**：仓库内无作者元数据，H1 已恢复标题但作者信息仍缺。

---

## 10. v2.5 外部系列整改（2026-10-22 第四轮审计后）

触发：第四轮独立再审计发现"31 例外部系列"中 24 例的参考级别即规则自身严重度，
且所挂 PMID 为三篇无关文献（详见 `docs/AUDIT_ROUND4_REVIEW_2026-10-22.md`）。

| # | 问题 | 状态 | 处理 |
|---|---|---|---|
| V1 | 24/31 外部条目为规则衍生标签，却被写成 literature-derived | FIXED | 全部拆分为"7 例已发表病例报告 + 24 对注册表范围组合"，中英摘要/§2.5/§3.5/§3.8/§4/限制/图注/表 3/5/6 同步 |
| V2 | 96.8%、15/15、43.2/23.2/7.1 的比较口径混用（多数决 vs 池化） | FIXED | 撤下 96.8% headline；改报 7 例 7/7（0.914）、24 对 23/24（0.875）、池化 0.884 并标注为混合系列描述 |
| V3 | McNemar 按 155 条 case×seed 配对（不独立），p 值 1e-38 不可信 | FIXED | 改为 case 级（n=31）精确 McNemar：3.0e-5 / 2.4e-7 / 7.5e-9；`phase5_stat_inference.json` 的 0.0 记录问题由 `scripts/audit_claims_vs_artifacts.py` 重算覆盖 |
| V4 | 自检脚本仍断言 v2.2 旧数（必 FAIL） | FIXED | 重写 `scripts/audit_claims_vs_artifacts.py`，44 项检查全 PASS |
| V5 | `crosscut_analysis.json` / `phase5_anchored_subset.json` 为 v2.2 旧口径 | FIXED | 由 `scripts/rebuild_crosscut_v24.py` 从冻结预测重算（ECE 0.680/0.082；锚定 case 级 0.773） |
| V6 | 注释者 JSON 与运行日志不一致（55/61 vs 53/61），且"never higher"与逐条记录矛盾 | FIXED | JSON 改为 55/61=0.902（按交付 predictions 重算：50 high + 5 medium），并记录 4 精确 / 2 低一档 / 1 高一档；旧 53/61=0.869 只来自 annotator_run.log |
| V7 | Highlights 写 92.3%/0.887 both，与正文 87.6%/0.811 相反 | FIXED | 重写 Highlights |
| V8 | 稿件缺 Funding / COI / Keywords / Data availability | FIXED | 新增 `## Declarations` 与 Keywords；checklist 同步 |
| V9 | 医师面板无伦理表述；伦理声明文档仍是"回顾性病历"规划模板 | FIXED（待作者补号） | 重写 `docs/Manuscript_Ethics_Statement.{md,en.md}`；稿件 Declarations 留 `[AUTHOR TO COMPLETE]` 批件号 |
| V10 | 中文稿附录 A 缺姜黄行（37 条/15 规则）、图 1 注 37 引文 | FIXED | 中文改为 38 条/16 规则并补行；中英图 1 注一致 |
| V11 | 图 2c 为"迁移落差"面板，拆分后不可解释 | FIXED | 重新渲染为"两个外部子集的准确率"分组柱；图 2/4 四格式重出 |
| V12 | Data availability 声称数据集随补充材料，实际没有 | FIXED | 改为"随归档快照、按需提供" |
| V13 | 471 vs 473 组合数；[2] DeepSeek-V3 报告对应 v4.1 | FIXED | 统一 473；Methods 注明 V3 报告为该专有模型族最接近的可引文献 |

仍未关闭：作者/单位/ORCID/CRediT、伦理认定编号、目标期刊选择、Zenodo 公开存档。

---

## 11. v2.6 篇幅精简（2026-10-22）

触发：作者指出全文过长。根因不是 skill 写错，而是 medical-agent-writer 只在 7_9 按**目标期刊**
抓取字数上限校验，本项目期刊始终未定（O2），因此从未受约束；审计轮次又持续加披露。

| 章节 | 精简前 | 精简后 | 处理 |
|---|---|---|---|
| Introduction | 673 | 483 | 删重复铺垫，保留检索证据与三个 LLM 失败数字 |
| Methods | 2,190 | 1,494 | 版本链、快照、仲裁历史各压缩为一句；2.7/2.8/2.9 收紧 |
| Results | 3,095 | 2,100 | 重写为"问题→结果→含义"；错误分类移入表 4；§3.8 从 1,193 降到 831 |
| Discussion | 1,502 | 1,184 | 合并重复论证；限制 5 条压缩但保留全部披露 |
| 正文合计 | 7,460 | 5,285 | −29% |
| 全稿（含声明/图注/附录） | 10,053 | 7,945 | — |

所有数字、口径与披露均保留（关键数字逐项 grep 校验无缺失）；Word 版同步重出：英文 30 页、
中文 28 页，仍保持一页一图、一页一表。中文稿同幅压缩（原 27.3k 字符 → 23.1k）。
