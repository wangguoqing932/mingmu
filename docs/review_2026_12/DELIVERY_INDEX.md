# 修回稿交付索引（2026-12-08 更新）

> 上一次更新是 12-07。本轮做了四件事：把"报告写已解决、成稿没到位"的残留补齐；
> 把能做的补数据做掉（剂量证据、材料包自包含化）；备好需要人做的材料（裁定、回访、伦理）；
> 组好上传包。两条确定性校验在最终文件上重跑：**修订校验 87 通过 / 0 失败**、**数字审计 44 项 / 0 偏差**。

## 一、先看这三份

| 文件 | 用途 |
|---|---|
| [UPLOAD_SET/README.md](D:\Desktop\medical agent搭建\outputs\submission\UPLOAD_SET\README.md) | **上传包**：每个文件传到投稿系统的哪个位置，以及上传前必须处理的 3 处占位 |
| [CHANGELOG.md](D:\Desktop\medical agent搭建\docs\review_2026_12\CHANGELOG.md) | 本轮改了什么、为什么、对应哪条意见（提交前的对照清单底稿） |
| [DATA_NEEDS_FOR_AUTHOR.md](D:\Desktop\medical agent搭建\docs\review_2026_12\DATA_NEEDS_FOR_AUTHOR.md) | 需要你决定或本人去做的事 |

## 二、上传包里有什么

| 文件 | 说明 |
|---|---|
| [英文修回稿 Word](D:\Desktop\medical agent搭建\outputs\submission\UPLOAD_SET\01_Manuscript\manuscript_en.docx) | 38 页；参考文献为 Harvard 格式（作者、年、卷期页齐全）；表 2/3 带新增列，六张表都带脚注 |
| [英文修回稿 PDF](D:\Desktop\medical agent搭建\outputs\submission\UPLOAD_SET\01_Manuscript\manuscript_en.pdf) | 同一 Word 转出 |
| [补充材料汇编](D:\Desktop\medical agent搭建\outputs\submission\UPLOAD_SET\03_Supplementary\supplementary_material_en.docx) | S1–S9（含 S5a、S9 Micromedex 比较），10 份，全英文 |
| [审稿人材料包](D:\Desktop\medical agent搭建\outputs\submission\UPLOAD_SET\03_Supplementary\mingmu-release-v2.4.zip) | 自包含、可在包内复算（审计 44 项 0 偏差） |
| [点对点回复信](D:\Desktop\medical agent搭建\outputs\submission\UPLOAD_SET\04_Response\response_to_reviewers.docx) | 47 条，已与终稿逐条对齐 |
| [修订版投稿信](D:\Desktop\medical agent搭建\outputs\submission\UPLOAD_SET\04_Response\cover_letter_revision.docx) | 1 页 |
| [带修订标记版](D:\Desktop\medical agent搭建\outputs\submission\UPLOAD_SET\05_Tracked_changes\manuscript_en_tracked_changes.docx) | 相对审稿人读到的 10-28 版 |

五张图在 UPLOAD_SET/02_Figures（TIFF，图内带 Figure N 角标）。

## 三、本轮做了什么

**稿件与回复信**
- 参考文献：19 条全部实查（Crossref / arXiv），正文引用改为 Harvard 作者-年份，列表按字母序。
- 伦理声明改为与事实一致：问卷有必填姓名栏、答复回传给邀请人、以 A–C 编码报告、首页告知内容、
  未取得书面知情同意、调查前未申请伦理审查；委员会认定处留一个待填位。
- 讨论开头 "were complete on real literature data" 残留句改掉；§3.7、§3.9 首句点名参考来源；
  表 1 脚注、§3.7 局限交叉引用补上。
- Word 生成脚本此前丢弃了表 2/表 3 的新增列和全部表下脚注，已修。
- 回复信 29 处对齐终稿（去掉不存在的 S5/S6、间接证据 11→8、引文 8→12、位置栏、比例、编号），
  并加入剂量取证的结果。

**补数据**
- 规则剂量证据：38 条引文取回 32 条原文（19 摘要、8 全文、5 说明书；6 条 AAO 指南页无法机器获取）。
  133 条逐字引文全部通过原文比对；我另从 PubMed 重取 12 篇摘要与存档逐字比对，完全一致。
  S2 的剂量栏 16 行全部填实，并新增一节逐条列出每个来源实际写了什么。
- 审稿人材料包做成自包含：两个复算脚本在包内运行，审计 44 项 0 偏差，与项目内数字逐字节一致。

**需要人做的材料（已备好）**
- 专家裁定包：31 项盲态评分表 ×3、评级人说明、7 篇病例摘要原文、协议、三人版打分脚本（已用合成数据跑通）。
- 伦理申请材料草案（中文）；医师资质回访消息（微信版和邮件版）。
- 中文文献病例检索：PubMed 与 Europe PMC 能查的范围内没有新的合格病例；知网/万方/维普检索式已写好。
- 可发布目录 `outputs/release/mingmu-release-v2.4/`（未发布，待你确认许可与账号）。

## 四、取证中发现、需要你决定的事

重读原文后发现现行稿里有几处说得比原文强：
- 姜黄规则标的是 A 级，但它引用的综述摘要列出的受影响药物里没有免疫抑制剂，且写明只有一项临床试验。
- 绿茶规则引用的两篇文献都不涉及 P-gp/OATP，方向是保护性的，动物实验还是注射给药。
- 咖啡因其实有阈值（>180 mg），原卡写"无阈值"；Au 2016 是病例对照研究而不是病例系列。
前两条卡片里已如实记录，证据等级没有擅自改动——改不改由你定（见 DATA_NEEDS 的 D-1）。

## 五、重建命令

```
.venv\Scripts\python.exe -X utf8 scripts/build_manuscript.py     # 装配 → Word → 门禁 → 数字审计
bash scripts/to_pdf.sh                                           # 稿件 PDF
python -X utf8 scripts/build_supplementary_docx.py               # 补充材料汇编（系统 python）
bash scripts/to_pdf.sh supplementary_material_en
python -X utf8 scripts/build_letters_docx.py                     # 回复信 + 投稿信
bash scripts/to_pdf.sh response_to_reviewers cover_letter_revision
python -X utf8 scripts/make_tracked_changes.py                   # 带修订标记版
```

## 六、本轮踩到的两个坑（已修，记下备查）

- `outputs/paper/` 根目录下有一套 12-07 的旧分节副本，装配脚本"根目录优先"，导致当天的分节修改没有进稿。
  脚本已改为只读 `sections/`，旧副本移到 `.tmp/stale_top_level_sections/`。
- LibreOffice 从 Python 进程内启动必崩，PDF 一律走 `scripts/to_pdf.sh`。
