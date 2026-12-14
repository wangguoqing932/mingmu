# 补充材料 S5. 扩展新颖性检索方案与结果

**执行日期**：2026-12-06　**执行人**：作者（脚本 `scripts/novelty_search.py`，原始输出 `novelty_search_raw.json`）

> 本文件替换原稿中仅检索 PubMed 的做法：新颖性检索扩展到更多数据库与更多术语（含草药资源与已有临床决策支持系统）。原 PubMed-only 方案保留为 S5a。

---

## 1. 为什么改

初稿的新颖性主张基于单一 PubMed 检索（三族检索式，2026-10-09 执行）。扩展检索发现**草药-药物相互作用（HDI）的临床决策支持系统已有发表**，且不含眼科给药途径，因此本文的新颖性主张被收窄（见第 4 节）。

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
| C1 | food drug interaction screening glaucoma ophthalmic decision support | 约 500 万（500 × 10⁴；total 5,006,253；宽泛） | 前 8 条中 1 条为青光眼**影像筛查**（深度学习眼底照）；其余为筛查综述或筛查项目评估，或与 FDI 无关的记录 |
| C2 | herb drug interaction clinical decision support system screening | 1,100 万级（宽泛） | 前 8 条中 **4 条为 HDI 决策支持系统**，见下表 |

Crossref 的 total-results 为相关度排序下的模糊匹配量，不具检索式特异性，故只作**发现通路**，
命中逐条人工判读，不作为计数证据。

---

## 3. 已确认存在的先例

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

HDI 决策支持系统已有先例（上表 4 条），本文与之的差别是**眼科给药语境**
与**评估设计**，而非"首次构建此类系统"。

---

## 5. 局限

1. Crossref 为模糊匹配，不能给出可复现的检索式级计数；CINAHL 未检索（无订阅）。中文药食同源领域的既有工具（如医院 HIS 内置的配伍审查模块）多未发表，检索不可及。
2. 商业相互作用数据库中，Micromedex 2.0（Merative）随后已对 31 项外部在册系列（7 例已发表病例报告与 24 个注册表范围组合）直接逐对查询
   （2026-12-08/09）；该比较见 §4 局限 (8) 与补充材料 S9。

3. 新颖性检索反映 2026-12-06 的文献状态；病例报告补充检索于 2026-12-08 至 12-10 实跑。


---

## 6. 病例报告补充检索的 search yield（2026-12-08 至 12-10）

外部系列纳入 7 例已发表病例报告（另有两例符合纳入标准的已发表报告未纳入，见补充材料 S3 §2.2–2.3）；按预先设定的纳入/排除标准对中文库做了
补充检索。下表逐库列出检索式组、命中、初筛与合格数；**合格数为 0 也如实写出**。

| 数据库 | 检索式组 | 命中题录 | 初筛 | 合格新增病例 | 状态与说明 |
|---|---|---|---|---|---|
| PubMed | PM1–PM6（食物/草药 × 降眼压药或注册表药物 × 病例报告；见 `C4_chinese_literature_search.md`） | 490 + 2 + 1,664 + 10 + 11 + ≥50（有重叠） | PM6 前 14 条；PM2/PM4/PM5 全部 | 0 | 2026-12-08 执行；PM1/PM3 过宽，未逐条筛完 |
| Europe PMC | EP1–EP3（中文 + 相互作用 + 华法林/他克莫司/青光眼/降眼压药） | 0 / 0 / 0 | 0 | 0 | 中文分词检索能力有限，阴性不能外推 |
| CNKI | CN1–CN4（降眼压中药相互作用；华法林食物相互作用病例；银杏华法林出血病例；药食同源药物相互作用） | 1 + 40 + 4 + 1 = 46 | 46（各读第一页） | 0 | 2026-12-09，作者账号实跑，无验证码 |
| 万方 | 同 CN1–CN4 的主题词组合 | 4 + 15 + 2 + 16 = 37 | 37（逐条读题名/摘要） | 0 | 2026-12-10，作者会话实跑，无验证码；2 个候选排除（会议摘要；多暴露且黄芪无规则覆盖），逐条记录见 `C4_wanfang_screening_2026-12-10.md` |
| 维普 | 同 CN1–CN4 的主题词组合 | 120 + 130 + 247 + 860 = 1,357 | 80（各读第一页） | 0 | 2026-12-10，贵州省图书馆机构会话实跑，无验证码；3 个候选排除（两味药同时暴露且无规则覆盖；两个静脉制剂），逐条记录见 `C4_vip_screening_2026-12-10.md` |
| Embase E1 | 华法林 ×（银杏/草药/食物/姜黄/生姜/大蒜）×（病例报告/病例系列），题名/摘要 | 150（145 篇文献 + 5 项临床试验） | 25（第一页文献） | 0 | 2026-12-10，机构访问实跑；4 条药食记录排除（柿子、大麻不在 133 条注册表；姜黄-华法林为未给剂量的会议摘要；补充剂致维生素 K 缺乏无药物暴露） |
| Embase E2 | （环孢素/他克莫司/西罗莫司/依维莫司）×（圣约翰草/贯叶连翘/姜黄/姜黄素/生姜/葡萄柚）×（病例报告/病例系列），题名/摘要 | 25（24 篇文献） | 24 | 1* | 2026-12-10 实跑；发现 1 例合格病例（圣约翰草 × 环孢素，PMID 11684566），见脚注 |
| Embase E3 | （银杏/大蒜/生姜/姜黄/人参/绿茶）×（阿司匹林/氯吡格雷/普拉格雷/替格瑞洛/双嘧达莫）×（病例报告/病例系列），题名/摘要——**实跑版本**，六味规则覆盖的活血药中只含生姜、姜黄两味 | 8 | 8 | 0 | 2026-12-10 实跑；人参-雷特格韦病例的药物不在注册表，另有生姜-抗血小板会议摘要无法提取剂量与结局。**覆盖缺口**：带 `circulation_activating_herb` 旗标的六味药为生姜、枸杞子、当归、西红花、姜黄、丹参（`data/seed/entities_a.csv`）；补全六味的检索臂（加入枸杞子/当归/西红花/丹参）本轮已列明但未实跑。后果：PMID 43058486（丹参 × 阿司匹林，*BMC Gastroenterol* 2026）未被检出，已在补充材料 S3 §2.3 披露 |
| CINAHL | 同 PubMed 主题词 | — | — | — | 无订阅，未检索 |

**覆盖说明。** 实跑的 E2 检索式未含黑胡椒、荜茇（长胡椒）或胡椒碱，胡椒碱规则（`piperine_pgp_cyp3a4_inhibition`，HIGH）因此不在本次扫查范围内；E2 的 25 条实跑结果不变。E3 的原始导出未保留，8 条 E3 结果依据的是筛查记录，其中仅 EMB3-06 一条可逐条复核。

\* 该例在 31 项分析冻结后才检出，没有五轮全系统预测，在论文中仅作为规则层事后核验报告：规则 `sjw_cyp3a4_pgp_induction` 判为 HIGH，与文献报告的环孢素活性下降一致。该例不计入 31 项估计。

**结论**：在可执行的检索范围内（PubMed、Europe PMC、CNKI、万方、维普、Embase），未向冻结的 7 例系列新增病例；所有估计所用的外部系列仍为 31 项（7 + 24）。Embase 在冻结后检出 1 例新的合格病例，仅作为规则层事后核验报告。CINAHL 因无订阅未检索，属访问权限限制，而非阴性结果。Embase E3 的实跑臂只覆盖六味规则覆盖活血药中的两味（生姜、姜黄），因此补充材料 S3 §2.2 披露的丹参 × 阿司匹林病例无法被该臂检出；这是检索覆盖缺口，不是阴性发现。
