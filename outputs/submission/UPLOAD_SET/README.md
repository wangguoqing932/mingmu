# 上传包（UPLOAD_SET）——逐项对照 Frontiers 投稿系统的位置

> 生成：2026-12-11（分诊修正后重建）。本目录只放要上传的文件；10 月 22 日的原稿文件已移到
> `../_original_submission_2026-10-22/`，不会被误传。

## 文件与去向

| 目录 | 文件 | 在 Frontiers 里的位置 | 说明 |
|---|---|---|---|
| 01_Manuscript | `manuscript_en.docx` | Manuscript（Word） | 修回稿，45 页（NEJM 版式）；6 图、5 表（按首引顺序编号 1–5，均为独立文件；2026-12-13 由 8 张合并而来）及表注、Lancet 编号式参考文献 41 条（正文上标数字） |
| 01_Manuscript | `manuscript_en.pdf` | Manuscript（PDF） | 由同一 Word 转出，45 页 |
| 02_Figures | `figure1_architecture.tiff` … `figure6_failure_modes.tiff` | Figures 1→6 | 600 dpi LZW，图号由图注承载（图内无角标）；文件名已按首引顺序重排：1 architecture、2 worked_example、3 evaluation_design、4 arbiter_behaviour、5 performance、6 failure_modes；**按 1→6 的顺序逐个上传** |
| 03_Supplementary | `supplementary_material_en.docx` | Supplementary / Data Sheet | S1–S11 汇编（含 S5a、S10 FAERS 扫描、S11 七例证据档案、外部锚点、三角化与错分敏感性） |
| 03_Supplementary | `supplementary_material_en.pdf` | 仅自己核对用 | 可不上传 |
| 03_Supplementary | `mingmu-release-artefacts-2026-12-10.zip` | Data Sheet（审稿人材料包） | 自包含：规则、提示词、冻结预测（含 robustness/perturbation 四件）、评分脚本、评估数据集、清单（SHA-256）；含离线 demo（`scripts/demo_case.py --example`，无需 API key）；代码 MIT、数据/文档 CC BY 4.0；规则、预测、评分脚本与数据集由仓库工作树构建（包内 `MANIFEST.md` 列 SHA-256） |
| 04_Response | `response_to_reviewers.docx` | Author response / Review Forum | 47 条点对点回复，21 页，已与终稿逐条对齐 |
| 04_Response | `cover_letter_revision.docx` | Cover letter | 修订版投稿信，1 页 |
| 05_Tracked_changes | `manuscript_en_tracked_changes.docx` | Track-changes 版（Frontiers 鼓励提供） | 相对审稿人读到的 10-28 版；修订文字与删除线均为**红色**；接受全部修订后与 01 的 Word 逐段一致（已程序核对，`verify_tracked_equals_final.py` exit 0）；66 页 |
| 05_Tracked_changes | `manuscript_en_redline.docx` | **红标版**（所有新增/改动文字印成红色，删除内容不显示） | 与 01 内容一致（79,924 字符、47 页），便于一眼看出改了什么 |

PDF 版的两封信也在 04_Response，仅供自己核对。

**许可**：代码 MIT（`LICENSE`），数据、冻结产物与文档 CC BY 4.0（`LICENSE-DATA`）；发布包根目录含 `PROVENANCE.md`（规则版本映射、排除项与校验命令）。

## 上传前仍需作者处理的（**已无占位符**）

1. **逐条过目逻辑整改的对照清单**：`docs/review_2026_12/LOGIC_FIX_2026-12-09.md`。
   第七节列了需要你确认或决定的事项（伦理声明原文与措辞、仲裁器厂商、那一例病例的去留、
   仓库与许可、若干“已披露但可再进一步”的选项）。
2. **公开仓库**：在未登录浏览器里确认 GitHub 仓库公开、`PROVENANCE.md` 在库内且内容覆盖
   回复信所列的三条（S7 commit 映射、TIFF 排除原因、未删节问卷排除原因）。
3. **许可条款**：已落地为代码 MIT（`LICENSE`）、数据/文档 CC BY 4.0（`LICENSE-DATA`）；发布包与 `PROVENANCE.md` 已同步，无需再定。
4. 以上任一项改动后：按 `docs/review_2026_12/DELIVERY_INDEX.md` 的重建命令重跑，再刷新本目录。

> 原 README 列的 3 处占位（伦理委员会认定原文、姜黄规则 A 级去留、修订投稿信同一处）
> 已按作者 2026-12-09 的决定落地，现在不再有占位符。

## 顺序建议

作者过目对照清单 → 处理仍需作者的事项 →（如需改稿）重跑重建 → 作者明确说“投” →
走 Review Forum 2038256 上传。
