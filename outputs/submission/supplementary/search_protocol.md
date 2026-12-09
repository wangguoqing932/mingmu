# 补充材料 S5a. 原始检索方案（v2.4，仅 PubMed）

执行日期：2026-10-09 ｜ 数据库：PubMed (NLM E-utilities) ｜ 全时段（无年份限制）

| # | 检索式 | 命中数 |
|---|---|---|
| Q1 | `(("food-drug interactions"[tiab] OR "herb-drug interactions"[tiab] OR "food drug interaction"[tiab]) AND (ophthalmic[tiab] OR ophthalmology[tiab] OR glaucoma[tiab] OR "intraocular pressure"[tiab] OR "eye drops"[tiab])` | 0 |
| Q2 | `("food-drug interactions"[MeSH] AND glaucoma[MeSH])` | 0 |
| Q3 | `(("decision support system"[tiab] OR "clinical decision support"[tiab]) AND ("food-drug"[tiab] OR "herb-drug"[tiab]) AND (screening[tiab] OR ophthalm*[tiab]))` | 1 |

## 筛选结论

对 Q1/Q2 命中记录的题目/摘要逐条人工复核（执行记录见审计归档）：均为
(a) 通用 FDI 数据库或知识图谱研究（不针对眼科局部用药、无可解释筛查决策支持）；
(b) 单一草药-眼科药相互作用的基础/病例报告（非筛查系统）；或
(c) 青光眼药物治疗综述（不含 FDI 筛查工具）。
唯一贴近的 Q3 命中（PMID 42536629, PLoS One 2026）研究的是"草药使用披露与数据库
潜在相互作用标记"的横向流行病学（不针对眼科局部用药、非可解释筛查决策支持系统）。
**未发现任何针对眼科/青光眼局部用药的可解释 FDI 筛查决策支持系统**——
支撑正文新颖性声明。检索式与命中数随投稿日期更新重跑。
