# 上传包（UPLOAD_SET）——逐项对照 Frontiers 投稿系统的位置

> 生成：2026-12-08。本目录只放要上传的文件；10 月 22 日的原稿文件已移到
> `../_original_submission_2026-10-22/`，不会被误传。
> **上传前有 3 处占位必须先处理，见文末。**

## 文件与去向

| 目录 | 文件 | 在 Frontiers 里的位置 | 说明 |
|---|---|---|---|
| 01_Manuscript | `manuscript_en.docx` | Manuscript（Word） | 修回稿，38 页等效；含 5 图、6 表及表下脚注、Harvard 参考文献 |
| 01_Manuscript | `manuscript_en.pdf` | Manuscript（PDF） | 由同一 Word 转出，38 页 |
| 02_Figures | `figure1_architecture.tiff` … `figure5_failure_modes.tiff` | Figures 1→5 | 600 dpi LZW，图内已带 "Figure N" 角标；**按 1→5 的顺序逐个上传** |
| 03_Supplementary | `supplementary_material_en.docx` | Supplementary / Data Sheet | S1–S8 汇编（含 S5a），41 页 |
| 03_Supplementary | `supplementary_material_en.pdf` | 仅自己核对用 | 可不上传 |
| 03_Supplementary | `mingmu-release-v2.4.zip` | Data Sheet（审稿人材料包） | 自包含：规则、提示词、冻结预测、评分脚本、评估数据集、清单（SHA-256）；脚本在包内可复算，审计 44 项 0 偏差 |
| 04_Response | `response_to_reviewers.docx` | Author response / Review Forum | 47 条点对点回复，12 页 |
| 04_Response | `cover_letter_revision.docx` | Cover letter | 修订版投稿信，1 页 |
| 05_Tracked_changes | `manuscript_en_tracked_changes.docx` | Track-changes 版（Frontiers 鼓励提供） | 相对审稿人读到的 10-28 版；接受全部修订即得 01 里的 Word |

PDF 版的两封信也在 04_Response，仅供自己核对。

## 上传前必须处理的占位（3 处）

1. **稿件伦理声明**（`manuscript_en.docx` 的 Ethics statement）：方括号
   "[Determination of the Ethics Committee … to be inserted verbatim once issued.]" ——
   等伦理委员会认定下来，把原文填进去。
2. **修订投稿信**（`cover_letter_revision.docx`）：同一处认定编号。
3. **回复信 R2-(1)**：〔作者决定后二选一〕——姜黄规则的证据等级是下调还是保留。

三处都在源文件里改，然后重跑（见 `docs/review_2026_12/DELIVERY_INDEX.md` 的重建命令）；
不要直接改 docx。

## 顺序建议

伦理认定到手 → 三位医师资质回访 → 专家裁定（如做）→ 我据结果改稿并重跑校验 →
你审阅对照清单 → 你说"投" → 走 Review Forum 2038256 上传。
