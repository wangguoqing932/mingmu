# 补充材料 S5. 扩展新颖性检索方案与结果

**执行日期**：2026-12-06　**执行人**：作者（脚本 `scripts/novelty_search.py`，原始输出 `novelty_search_raw.json`）

> 本文件替换 v2.4 稿中仅检索 PubMed 的做法，回应审稿意见：新颖性检索需覆盖更多数据库、
> 更多术语（含草药资源与已有临床决策支持系统），再作结论。

---

## 1. 为什么改

初稿的新颖性主张基于单一 PubMed 检索（三族检索式，2026-10-09 执行）。该检索足以显示
"没有眼科专科的 FDI 筛查系统"，但不足以支持更宽的"此前无此类系统"。扩展检索的实际结果
证实了这一保留：**草药-药物相互作用（HDI）的临床决策支持系统确实已有发表**，只是不含
眼科给药途径。因此本文的新颖性主张被收窄（见第 4 节）。

---

## 2. 检索式与命中数

### 2.1 PubMed (NLM E-utilities)，全时段，2026-12-06

| # | 检索式 | 命中 |
|---|---|---|
| P1 | `("food-drug interactions"[tiab] OR "herb-drug interactions"[tiab] OR "food drug interaction"[tiab] OR "dietary supplement-drug"[tiab]) AND (ophthalmic[tiab] OR ophthalmology[tiab] OR glaucoma[tiab] OR "intraocular pressure"[tiab] OR "eye drops"[tiab])` | **0** |
| P2 | `("food-drug interactions"[MeSH] AND glaucoma[MeSH])` | **0** |
| P3 | `("decision support system"[tiab] OR "clinical decision support"[tiab]) AND ("food-drug"[tiab] OR "herb-drug"[tiab] OR "food drug"[tiab]) AND (screening[tiab] OR ophthalm*[tiab])` | **1** |

P3 唯一命中：PMID 42536629（草药使用披露与数据库标记相互作用的横断面研究，非眼科专科、非筛查系统）。

### 2.2 Europe PMC，2026-12-06

| # | 检索式 | 命中 |
|---|---|---|
| E1 | `(TITLE_ABS:"food-drug interaction" OR "herb-drug interaction" OR "dietary supplement-drug") AND (TITLE_ABS:ophthalmic OR ophthalmology OR glaucoma OR "intraocular pressure")` | **0** |
| E2 | `(TITLE_ABS:"clinical decision support" OR "decision support system") AND (TITLE_ABS:"food-drug" OR "herb-drug") AND (TITLE_ABS:screening OR ophthalm*)` | **1** |
| E3 | `(TITLE_ABS:"herbal medicine" OR "traditional Chinese medicine") AND TITLE_ABS:glaucoma AND (TITLE_ABS:interaction OR TITLE_ABS:safety)` | **10** |

- E2 唯一命中与 P3 为同一篇（PMID 42536629），跨库一致。
- E3 的 10 条经题目筛查：均为**中药治疗青光眼/白内障的疗效或机制研究**（系统综述、
  网络药理学、针刺辅助治疗等），**无一条是食物-药物或草药-药物相互作用的筛查/分级系统**。

### 2.3 Crossref（题录级，用于捕获非 PubMed 索引的会议论文与预印本），2026-12-06

| # | 检索主题 | 返回总量 | 人工判读 |
|---|---|---|---|
| C1 | food drug interaction screening glaucoma ophthalmic decision support | 6,300 万级（宽泛） | 前 8 条中 4 条为青光眼**影像筛查**（深度学习眼底照），与 FDI 无关 |
| C2 | herb drug interaction clinical decision support system screening | 1,100 万级（宽泛） | 前 8 条中 **4 条为 HDI 决策支持系统**，见下表 |

Crossref 的 total-results 为相关度排序下的模糊匹配量，不具检索式特异性，故只作**发现通路**，
命中逐条人工判读，不作为计数证据。

---

## 3. 已确认存在的先例（必须承认）

| # | 文献 | 年 | 出处 | DOI |
|---|---|---|---|---|
| 1 | Reducing Herb–Drug Interaction Risks: A Clinical Decision Support System for Community Pharmacy (Preprint) | 2023 | JMIR Preprints | 10.2196/preprints.47649 |
| 2 | Herb–Drug Interactions: A Holistic Decision Support System in Healthcare | 2022 | IEEE Healthcom 2022 | 10.1109/healthcom54947.2022.9982729 |
| 3 | Systematic developments of evidence-based Chinese herb–drug interaction monographs for a clinical decision-support database | 2026 | Evidence-Based Chinese Medicine and Technology Assessment | 10.26599/ecmta.2026.9570040 |
| 4 | Evaluation of an optimized context-aware clinical decision support system for drug–drug interaction screening | 2021 | Int J Med Inform | 10.1016/j.ijmedinf.2021.104393 |

**这些系统的共同边界**（逐条判读所得）：

- 均面向**全身给药**的药物（社区药房处方审核、住院医嘱、DDI 通用筛查）；
- 均**不含眼科局部给药**（滴眼液）的药代/药效学处理；
- 均**不以"规则持有判级权 + 检索只供证据"的可审计架构**为核心方法学主张；
- 均未报告**目录一致性 vs 文献派生证据的分层评估**设计；
- #1/#2 为同一课题组的预印本/会议论文（Martins 等），#3 为专论数据库构建方法学。

---

## 4. 收窄后的新颖性主张（本文实际采用的表述）

**可以主张**（有检索支撑）：

> 在上述三个数据库中，我们**未发现**任何针对**眼科局部降眼压药物治疗**的
> 食物-药物相互作用**筛查与分级**决策支持系统。

**不得主张**（已被先例否证）：

- ✗ "此前不存在草药-药物相互作用决策支持系统"
- ✗ "首个将规则引擎 + 知识图谱 + LLM 仲裁用于 FDI 筛查的系统"（架构组合的新颖性未做系统检索）
- ✗ "no prior system of this kind"

**必须同时写明**：HDI 决策支持系统已有先例（上表 4 条），本文与之的差别是**眼科给药语境**
与**评估设计**，而非"首次构建此类系统"。

---

## 5. 局限

1. Crossref 为模糊匹配，不能给出可复现的检索式级计数；EMBASE、CINAHL 未检索
   （无订阅）。CNKI 已于 2026-12-09 以四条主题检索式实跑（共 46 条题录，各读第一页），
   未返回合格病例；万方、维普未检索（无订阅）。中文药食同源领域的既有工具（如医院 HIS
   内置的配伍审查模块）多未发表，检索不可及。
2. 商业相互作用数据库中，Micromedex 2.0（Merative）随后已对全部 31 个外部验证组合直接逐对查询
   （2026-12-08/09）；该比较见 §4 局限 (8) 与补充文件 C5。
   Lexidrug/Lexicomp 与 Natural Medicines 仍不在可检索范围内，未作比较。
3. 检索仅反映 2026-12-06 时点。
