# 修回变更记录（CHANGELOG）

> 项目约定：各文件末尾不写"修改说明"，变更统一记在这里（见 REVISION_BRIEF §5.6）。
> 本文件也是提交前给作者的对照清单底稿。数字口径只认 `CANONICAL_NUMBERS.md`。

---

## A. 2026-12-08 第一波：稿件与 Word 生成

| # | 文件 | 改了什么 | 对应意见 |
|---|---|---|---|
| A1 | `scripts/fetch_reference_meta.py`（新） | 向 Crossref / arXiv 实查 19 条被引文献的作者、卷期页，写 `outputs/paper/reference_meta.json`（19/19 成功） | R3 Minor 12 |
| A2 | `outputs/paper/reference_style.json`（新） | 刊名缩写、句首大写题名、卷期页定位、印刷年份；不含任何凭记忆填的著录项 | R3 Minor 12 |
| A3 | `scripts/assemble_manuscript.py` | 正文引用由 `[n]` 改为 Frontiers Harvard 作者-年份；参考文献表按第一作者字母序、含作者与卷期页；附录 A 标题去掉中文括注；**改为只读 `sections/`**（见 C-1） | R3 Minor 9、12 |
| A4 | `scripts/assemble_manuscript.py` | 伦理声明改为与事实一致：问卷有必填姓名栏、答复直接回传给邀请人、以 A–C 编码归档与报告、首页写明"仅用于研究·内容保密"、未取得书面知情同意、调查前未申请伦理审查；委员会认定处留单一待填位 | R3 Minor 13 |
| A5 | `outputs/paper/sections/methods.md` | §2.3/§2.4/§2.7 三处引用位置调整（避免嵌套括号）；§2.8 "anonymized"改为"reported under codes"，"instrument anonymised by design"改为如实表述；§2.9 同步 | R3 M12、Minor 13 |
| A6 | `outputs/paper/sections/results.md` | §3.7、§3.9 首句点名参考来源；§3.7 末尾加局限交叉引用；§3.9 一处"anonymised by design"同步 | R1-3、R1-12 |
| A7 | `outputs/paper/sections/discussion.md` | 删去 "were complete on real literature data… the results we ask readers to weigh first"，改为符合性测试的表述；局限 (3) 补三条可行路径 | R2-3、R3-M9、R1-11；R3-M1 |
| A8 | `outputs/tables/table1_registry.md` | 脚注改为读者可读的覆盖限制说明（473/8,246、未触达=未评估），去掉内部文件路径 | R1-10、R3-M11 |
| A9 | `outputs/tables/table2_rules.md` | 脚注去掉对审稿人编号的引用和"Columns added in revision"；补充材料编号同步 | — |
| A10 | `scripts/make_docx.py` | 表 2 带上 interaction_class / evidence_directness / route_basis，表 3 带上 Reference provenance；表下脚注全部进 Word（此前被丢弃）；Harvard 文献悬挂缩进；支持单星斜体；首页副标题改为 "Revised manuscript" | R1-3、R1-12、R2-1、R3-M5/M6/M7 |
| A11 | `scripts/gate_review_revision.py` | "新增引文"检查改为 Harvard 形式 | — |
| A12 | `scripts/build_manuscript.py`（新）、`scripts/to_pdf.sh`（新） | 一键重建：装配 → Word → 门禁 → 数字审计 → 复制到 submission；PDF 用 shell 脚本转 | — |

## B. 2026-12-08 第二波：补数据材料与上传包

| # | 文件 | 改了什么 | 对应意见 |
|---|---|---|---|
| B1 | `docs/manuscript_supplementary/*.en.md`（新 4 份） | S5 扩展检索、S6 问卷透明表、S7 方法学版本表、S5a 原始检索方案译英；数字/DOI/PMID/表格行数逐项校验一致；透明表场景列改用已核验的英文题干 | R3 Minor 9 |
| B2 | 补充材料编号 | 原为 S1、S2、S3、S8、S9 加三份未编号（S4–S7 计划过没写）→ 连续编号 S1–S8 + S5a；稿件、表 2 脚注、回复信、S3/S4 内部引用、中文稿同步 | — |
| B3 | `docs/manuscript_supplementary/table_S2_rule_evidence_map.md`（重建） | 剂量栏 16 行全部填实；新增第 3 节逐条列出 38 条引文各自的设计、人群、途径、剂量（原文转写）；更正 6 张卡片并加"Evidence check"（咖啡因阈值、Au 2016 设计、华法林说明书原文、绿茶文献不涉及 P-gp/OATP、姜黄综述不含免疫抑制剂、单宁文献不涉及螯合、银杏对照研究）；去掉对审稿人的直接称呼 | R2-1、R3-M4 |
| B4 | `outputs/s2_evidence/`（新） | 38 个来源文本文件（32 条有正文）+ `extraction.json`（133 条逐字引文）；独立复核：引文 133/133 为原文子串，重取 12 篇摘要与存档一致 | R2-1 |
| B5 | `scripts/rebuild_s2_evidence_map.py`、`scripts/build_supplementary_docx.py`（新） | S2 可重建；八份补充材料汇编为一个 Word（S1、S2 横向页），41 页 | — |
| B6 | S3、S4（`reference_standard_construction.md`、`severity_rubric.md`） | 目的段与两处正文去掉"Reviewer X asks…"式表述 | — |
| B7 | `docs/review_2026_12/RESPONSE_TO_REVIEWERS.md` | 29 处对齐终稿（S5/S6 不存在、间接证据 11→8、引文 8→12、位置栏、比例、编号、伦理段）+ R2-(1)/M4 加入取证结果；稿号改为 2038256 | 全部 |
| B8 | `scripts/build_letters_docx.py`（新）、`cover_letter_revision.en.md`（新） | 回复信与修订版投稿信的 Word/PDF | — |
| B9 | `scripts/make_tracked_changes.py`（新） | 以审稿人读到的 10-28 版为基准生成带真实修订标记的 Word | Frontiers 鼓励 |
| B10 | `docs/review_2026_12/adjudication/`（新）、`scripts/build_adjudication_kit.py`、`scripts/score_adjudication.py`（三人版重写） | 31 项盲态评分表 ×3、作者保管的答案表、7 篇病例摘要原文、评级人说明、协议、README | R2-2、R3-M2/M13 |
| B11 | `docs/review_2026_12/data_collection/ethics_application_draft_zh.md`、`clinician_credentials_message_zh.md`（新） | 伦理申请材料草案（含知情同意与追认同意模板、需作者核实的五项事实）；回访消息 | R3 Minor 13、M12 |
| B12 | `scripts/search_chinese_case_reports.py`（新）、`C4_chinese_literature_search.md`、`C4_screening_sheet.csv`、`C4_search_raw.json` | PubMed 6 组、Europe PMC 3 组检索实跑（无新的合格病例）；知网/万方/维普检索式与筛选表 | R3-M1 |
| B13 | `outputs/release/mingmu-release-v2.4/` 与 `.zip`（新） | 自包含发布目录：源码、规则、评估数据集、冻结产物、两个复算脚本、材料包；包内审计 44 项 0 偏差；未发布 | R2-7、R3-M19 |
| B14 | `reviewer_package/MANIFEST.md` 与 `scoring/` 两份脚本 | 包内脚本与项目版同步，清单的两行大小与 SHA-256 更新（25 条全部吻合） | R2-7 |
| B15 | `outputs/submission/UPLOAD_SET/`（新）、`_original_submission_2026-10-22/` | 上传包按投稿系统位置分目录并附清单；10-22 旧稿、旧投稿信、旧补充材料、旧压缩包移出上传目录 | — |
| B16 | `DELIVERY_INDEX.md`、`REVIEW_REPORT.md`（第十节）、`DATA_NEEDS_FOR_AUTHOR.md` | 更新到当前状态；更正"伦理编号必须做否则会被退"的错误表述；新增 D-1 | — |

## C. 本轮发现并修复的管线问题

- **C-1 旧分节副本覆盖**：`outputs/paper/` 根目录有一套 12-07 的旧分节副本，`assemble_manuscript.py` 原来"根目录优先"，导致当天的分节修改全部没有进稿。已改为只读 `sections/`，旧副本移到 `.tmp/stale_top_level_sections/`，全部重建。发现方式：残留检查时看到终稿里还有旧编号。
- **C-2 Word 丢列丢脚注**：`make_docx.py` 只取"核心列"并在表后第一行停下，修订新增的列和六张表的脚注在 Word 里都不存在。已修。
- **C-3 LibreOffice**：从 Python 进程内启动必崩（六种启动方式都试过），从 Git Bash 在纯 ASCII 目录加独立 profile 正常 → PDF 走 `scripts/to_pdf.sh`。
- **C-4 著录细节**：CMAJ 那条 Crossref 的 issued 是在线首发年 2012，按印刷期号记 2013；IEEE 记录里一位作者无变音符，按同一作者的 JMIR 记录补全。

## D. 最终文件上的校验（2026-12-08 最后一次重建）

- `gate_review_revision.py`：87 通过 / 0 失败
- `audit_claims_vs_artifacts.py`：44 项 / 0 偏差
- 发布目录内同一审计：44 项 / 0 偏差；清单 25 个 SHA-256 吻合
- 稿件 628 行 / 约 9,003 词 / Word 38 页；补充材料 41 页；回复信 12 页；投稿信 1 页
- 讨论节 1,146 → 1,350 词：Limitations 由五条扩到八条，Limitations 之前的叙述由 647 词压到 374 词

## E. 待作者处理（上传前）

1. 伦理委员会认定原文 → 稿件伦理声明、修订投稿信两处占位。
2. D-1：姜黄规则 A 级下调还是保留 → 回复信 R2-(1) 的二选一。
3. 三位医师资质回访（消息已拟好）；专家裁定（包已备好）——做了就交回来改稿。
4. 知网/万方/维普检索（建议 10 个工作日上限）。
5. 公开仓库：确认许可协议（MIT / CC BY 4.0 或其他）与账号后再发布。
6. 通讯作者与 ORCID 最终确认。
7. 以上任一项改动后重跑 `scripts/build_manuscript.py` 与 `bash scripts/to_pdf.sh`，再刷新 UPLOAD_SET。
