# rule_rationale.md — 明目 12 条规则机制论证与引文（Phase 3 定稿）

> 规则引擎：`configs/rules.yaml`（12 条显式规则 + 患者因素升级机制内嵌于 `patient_factors`/`escalation_map` 字段，
> 即 PLAN §4.1 的第 13 条）。引文全部通过 `verify_rule_citations.py` 严格门
> （kuku Rule 3 双源交叉验证 + Rule 4 撤稿检查 + 相关性双词命中；报告 `outputs/citation_verification_report.json`，
> rules.yaml SHA256 以最新 verify 报告为准（F5-B/R17 扩展后已随门重验刷新））。
> 引文三类：**PMID**（PubMed 同行评文献，Crossref/OpenAlex/SemanticScholar 多源确认）/**FDA DailyMed SPL**
> （监管标签，guideline 类）/ **AAO PPP 2026**（眼科最高级指南）。
> CNKI/VIP 中文题录（无 DOI/PMID）按门规不作规则引文，保留于证据池作检索证据。

---

## R1 `caffeine_iop_monitoring` — medium · pharmacodynamic_iop
**触发**：含咖啡因食物（咖啡/浓茶/绿茶/红茶）× 任何降眼压药；老年（≥65）上调至 high。
**机制**：咖啡因为一过性升眼压物质，可干扰降眼压疗效监测；PPPs 建议青光眼患者关注咖啡因摄入。
**引文**：AAO PPP POAG 2026（生活方式咨询章节）；PMID:30365973（Surv Ophthalmol 综述）；PMID:39463170（DOI:10.4274/tjo.galenos.2024.43895）；PMID:30562241（咖啡因×眼压临床研究）；池内另有中文《咖啡因对青光眼患者眼压影响的Meta分析》（检验医学与临床 2015，检索证据）。

## R2 `glycyrrhizin_hypokalemia_cai` — high · pharmacodynamic_electrolyte
**触发**：甘草（glycyrrhizin_licorice）× 碳酸酐酶抑制剂；肾功能不全 floor=high；diabetic 为语境标记（甘草酸升血糖，high 封顶不升级，matched_terms 供报告语境）。
**机制**：甘草酸抑制 11β-HSD2 → 假性醛固酮增多症（排钾），与 CAI（尤其全身给药）排钾叠加 → 低钾血症风险。
**引文**：FDA DailyMed 乙酰唑胺 SPL + 醋甲唑胺 SPL（warnings: hypokalemia/electrolyte）。中文证据面（药物不良反应杂志系列病例、机制综述——辽宁中医药大学学报）在池内支撑检索叙事。

## R3 `grapefruit_cyp3a4_oral_bb` — medium · pharmacokinetic_cyp3a4（预留在册）
**触发**：西柚（呋喃香豆素）× 口服β阻滞剂；共病口服β阻滞剂未注册，规则休眠。
**引文**：PMID:21142260（DOI:10.2165/11585250-000000000-00000）；PMID:9723817（DOI:10.1046/j.1365-2125.1998.00764.x）；PMID:10994829（DOI:10.4065/75.9.933）——葡萄柚-药物相互作用三连综述，全部多源确认。

## R4 `alcohol_iop_fluctuation` — low · pharmacodynamic_iop
**机制**：乙醇致眼压双向波动，干扰降眼压疗效的稳定评估。
**引文**：AAO PPP 2026；PMID:35101531（Alcohol, Intraocular Pressure and glaucoma）。

## R5 `water_loading_iop_transient` — low · physiological_iop
**机制**：水负荷试验原理——短时大量饮水使房水生成一过性增加、眼压升高；diabetic 升级（low→medium，高渗负荷与血糖管理交叉）。
**引文**：PMID 组（水负荷试验×眼压池，DOI 富化）+ AAO PPP 2026。

## R6 `oxalate_stone_risk_cai` — medium · physiological_nephrolithiasis
**触发**：高草酸食物（菠菜/苋菜/甜菜根）× CAI；肾功能不全 floor=high。
**机制**：CAI 升高尿钙/降低尿枸橼酸 → 草酸钙结石风险；高草酸饮食叠加。
**引文**：PMID:26606175（Acetazolamide-Induced Nephrolithiasis in IIH Patients，DOI:10.1097/WNO.0000000000000330）+ FDA DailyMed 乙酰唑胺 SPL（urolithiasis warning）。

## R7 `vitamin_k_warfarin_surgery` — high · pharmacodynamic_anticoagulant
**触发**：富维K食物 × 华法林；长期抗凝上调。
**机制**：维K拮抗华法林（NTI 药物，说明书明示膳食维K影响抗凝稳定）；眼科滤过手术语境下 INR 波动 = 出血/血栓双向风险。
**引文**：FDA DailyMed Coumadin SPL（dietary vitamin K 章节）；PMID:32478963（Br J Clin Pharmacol SR，DOI:10.1111/bcp.14404）；PMID:25640094（华法林×中药相互作用，SMJ，DOI:10.11622/smedj.2015004）。

## R8 `antiplatelet_herb_bleeding` — high · pharmacodynamic_bleeding
**触发**：活血类药食（当归/姜/姜黄/西红花/枸杞）× 抗血小板/抗凝；长期抗凝上调。
**机制**：活血类成分抗血小板效应与抗栓药叠加；病例级证据（枸杞×华法林 INR 升高；华法林联用中药致皮下出血——CNKI 池内）。
**引文**：PMID:32478963（SR，DOI:10.1111/bcp.14404）；PMID:22392461（Lycium-warfarin 病例，DOI:10.1002/j.1875-9114.2012.01018.x）。

## R9 `hypotensive_food_additive` — medium · pharmacodynamic_hypotension
**触发**：降压相关食物（大蒜/芹菜/洋葱）× 具全身血压影响的降眼压药（局部β阻滞剂/全身CAI）；老年上调。
**引文**：PMID:26764326（Garlic Lowers Blood Pressure in Hypertensives，J Nutr RCT，DOI:10.3945/jn.114.202192）；PMID:37686723（Aged garlic extract RCT，DOI:10.1038/ejcn.2012.178）。

## R10 `tannin_chelation_oral` — low · physicochemical_chelation
**机制**：浓茶鞣酸/多酚螯合口服药物，降低生物利用度。
**引文**：FDA DailyMed 乙酰唑胺 SPL（口服给药指导）；PMID:29405736（Polyphenols and bioavailability: an update，Crit Rev Food Sci Nutr，DOI:10.1080/10408398.2018.1437023）。

## R11 `green_tea_juice_pgp_oatp` — medium · pharmacokinetic_transporter（预留在册）
**触发**：绿茶/西柚（P-gp/OATP 调节）× 免疫抑制剂（共病语境，休眠中）。
**引文**：PMID:26293093（Green Tea Extract × Tacrolimus-Induced Nephrotoxicity，Transplant Proc，DOI:10.1016/j.transproceed.2015.06.008——标题双面命中）；PMID:16445594（green tea × FK506，Basic Clin Pharmacol Toxicol，DOI:10.1111/j.1742-7843.2006.pto_284.x）。

## R12 `tyramine_maoi_context` — medium · pharmacodynamic_tyramine（预留在册）
**触发**：酪胺富集食物 × MAOI（共病语境，休眠中）。经典防御性规则。
**引文**：PMID:2666453（The MAOI-tyramine interaction，J Clin Pharmacol 1989，DOI:10.1002/j.1552-4604.1989.tb03376.x）；PMID:28148312（CNS Spectr，DOI:10.1017/S1092852916000651）；PMID:14163106（JAMA 1964 经典：MAOIs, tyramine, and cheese，DOI:10.1001/jama.1964.03060390010002）。

---

## R17 `piperine_pgp_cyp3a4_inhibition` — high · pharmacokinetic_transporter（F5-B 续，已激活）
**触发**：黑胡椒/荜茇（piperine_pgp_cyp3a4_inhibitor）× 免疫抑制共病药（环孢素/他克莫司在册）。
**机制**：胡椒碱抑制 CYP3A4 与 P-gp（JPET 2002 机制旗舰），PBPK 模型预测 CYP3A4 底物暴露显著升高；NTI 免疫抑制剂暴露升高 = 毒性/排斥双向风险。
**引文**：PMID:12130727（JPET 2002，DOI:10.1124/jpet.102.034728）；PMID:39456737（IJMS 2025 PBPK，DOI:10.3390/ijms252010955）——均多源确认。

## Deferred 清单（正式记录，论文 limitation 直接引用）

| 候选 | 状态 | 理由 |
|---|---|---|
| 红曲（statin_like_monomacolin） | 明确放弃 | monacolin K=洛伐他汀类似物，但注册表无他汀类 victim——加旗=构造性休眠，零激活收益（vs piperine 的分界线：在册 victim 有无） |
| SJW-SSRI/避孕药/地高辛族 | 休眠（UNKNOWN 安全覆盖） | 对应药物类不在册；扩展=破"眼科+共病核心"范围纪律 |
| R3（西柚×口服BB）/ R12（酪胺×MAOI） | 预留在册 | 同上；负例覆盖成本已付 |
| 黑胡椒 piperine | **已采纳（R17）** | 教科书级缺口 + 在册 victim（环孢素/他克莫司）+ 建图前廉价窗口 |

## 教训记录：休眠→激活的检查单

R11 激活（F5-B 注册表扩展）时遗漏了 dev 构建脚本 `ACTIVE_RULES` 的同步——设计表与引擎双侧
不一致被一致性检查捕获（314/315→修复后 100%）。**检查单**：规则从休眠转激活时必须同步
① rules.yaml（引文+门）② gate 词表 ③ 引擎（自动，规则加载自 yaml）④ dev 构建脚本 ACTIVE_RULES
⑤ intval ANCHOR_KW ⑥ 一致性复测。前次遗漏①⑤之外的④——已补。

## 引文纪律说明（门的实证记录）

1. **撤稿防线兑现**：初版大蒜引文 PMID:39437887 被 kuku Rule 4 拦截（已撤稿）→ 剔除，换用 RCT 双连——0 容忍设计在真实数据上生效。
2. **不对靶剔除**：4 篇同域不同题引文被 LLM 相关性层判定剔除（含一篇德文眼科综述、EGCG 纳米颗粒、柑橘黄烷酮等），每规则仅保留标题/摘要双词命中者。
3. **单源修复**：全部 PMID 引文补 DOI 后达 kuku Rule 3 ≥2 源确认（Crossref + PubMed + OpenAlex/SemanticScholar 组合）。
4. **休眠规则**：R3/R11/R12 引文完备但实体侧共病用药未注册——实体扩展后自动激活（Phase 5 亚组分析评估是否扩展注册表）。
5. **setid 手工誊写事故（作者审计发现，已修复）**：R2/R6/R7/R10 四处 DailyMed 引文曾含誊写损坏的 setid（首 4 段正确、尾段虚构，如 …74aa6811be9d 应为 …74aa6827125d）——DailyMed 兜底页哈希实验定位。已全部替换为池中下载真值，并新增项目级存在性检查器 `scripts/check_guideline_urls.py`（真值 setid 在页 = OK；幽灵/垃圾 setid 落 75118 字节兜底页 = PHANTOM，校准对照实验通过），填补 kuku 门对 guideline 类只查格式不查存在性的盲区。
6. **diabetic 升级因子（作者审计发现，已补实现）**：PLAN §4.2 承诺四因子，首版 rules/设计表一致地漏了 diabetic（两阶段同缺致一致性检查不可见）。已补：R5 diabetic 升级（low→medium）、R2 diabetic 语境标记；dev 301 例（新增 4 例 diabetic 用例）/intval 213 条同步，一致性复测 301/301=100%。

---

## F5-B 扩展（2026-10-08，作者批准轻量扩展路线）

### R15 `sjw_cyp3a4_pgp_induction` — high · pharmacokinetic_cyp3a4_induction（已激活）
**触发**：圣约翰草/贯叶连翘 × 免疫抑制共病药（环孢素/他克莫司已入注册表）。
**机制**：hyperforin 强诱导 CYP3A4/P-gp → 免疫抑制浓度下降 → 移植排斥风险（经典 FDI 案例）。
**引文**：PMID:31742659（Br J Pharmacol 综述）；PMID:28885074（Expert Opin Drug Metab Toxicol）——均多源确认。

### R16 `ginkgo_anticoag_bleeding` — medium · pharmacodynamic_bleeding（已激活）
**触发**：银杏叶 × 抗血小板/抗凝；长期抗凝上调。
**引文**：PMID:40198642（PLoS ONE 出血风险综合分析 2025）；PMID:18214851（Eur J Food Res Technol 证据综述）。

### 配套变更
- 注册表：A 127→133（+圣约翰草/银杏叶/丹参/人参/红曲/鱼油——人参/鱼油按诚实原则不挂方向性旗标）、B 60→62（+环孢素/他克莫司，NTI）
- 丹参挂 circulation_activating_herb → 自动激活既有 R8；红曲 statin_like 旗标为未来规则预留
- dev 311 例（58:42，含 2 新规则正例/升级例）一致性 311/311=100%；intval 223 条
- 注册表外实体语义修复：报告显式标注「范围外条目」，不再静默落 LOW（集成测试在案）
- 门 PASS（SHA 以最新 verify 报告为准）：34 引文 = 24 verified + 11 report_ok（R15/R16 计 5 条文献全多源确认）
