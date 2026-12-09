# -*- coding: utf-8 -*-
"""Align both languages' figure legends with the redrawn F1/F3/F4."""
from pathlib import Path

# ---------------- Chinese manuscript ----------------
p = Path("outputs/paper/manuscript.md")
t = p.read_text(encoding="utf-8")


def sub(old: str, new: str, label: str) -> None:
    global t
    assert old in t, f"{label}: not found"
    t = t.replace(old, new, 1)
    print("[ok]", label)


sub("即图 1B 概括的审计链。硬底线", "即图 1 概括的审计链。硬底线", "CN §4 1B")

sub("""**图 1. 明目三层架构。**（A）端到端流水线：用户查询（食物+眼科药物+患者因素）经注册表
归一化（133 食物 × 62 药物）、确定性规则引擎（15 规则/36 核验引文）、风险制导知识图谱
检索（1,867 节点/2,342 边，源自 193 证据单元）、LLM 仲裁（±1 级；v2.2 升级硬底线禁止
降级患者因素支持的 HIGH 判定）。（B）可溯源：每份报告携带规则 ID、编号证据块与完整
仲裁链；未注册实体顶层拒识为 UNKNOWN 而非 LOW。""",
    """**图 1. 明目三层架构。**端到端流水线：用户查询（食物/药材 + 眼科药物 + 患者因素）经注册表
归一化（133 食物 × 62 药物；未注册实体在顶层拒识为 UNKNOWN 而非 LOW），由确定性规则引擎
判定分级（16 条规则、37 条核验引文；分级权属规则层），经风险制导检索（证据库 A×5>E×1，
top-5 块；LightRAG 知识图谱 1,867 节点/2,342 边）补充可溯源证据，再由 LLM 仲裁在 ±1 级
走廊内复核（v2.2 升级硬底线禁止降级患者因素支持的 HIGH），最终输出结构化报告。每份报告
携带规则 ID、编号证据块（[EV1]–[EV5]）与完整仲裁链（规则级→仲裁级→终级），故每个判定
可回审至来源。""",
    "CN 图 1")

sub("""**图 2. 四层评估性能。**（a）分级数据集上高危敏感度（5 seed 均值±SD，四方法）；
（b）full system 外部合并混淆计数；（c）一致性检验→病例系列的泛化落差；
（d）证据命中数 vs 四级准确率散点。拒识层/阴性层的敏感度按设计无定义，
分别以拒识率与特异度计分（表 3）。""",
    """**图 2. 跨评估层性能。**（a）两个分级数据集上的高危敏感度（5 seed 均值±SD，四方法）：
内部一致性检验（intval，n = 233）与外部病例系列（inscope，n = 31 例 × 5 轮）；
（b）完整系统在外部系列上的四级混淆矩阵（五轮池化，n = 155）：行为参考级别、列为判定
级别，单元格为全部预测的占比；对角为精确一致（134/155），全部非对角质量均为降级，无一
为假 HIGH；（c）一致性检验→病例系列的泛化落差（intval 对 inscope：敏感度 −0.047、
精确准确率 −0.058、漏警 +0.088）；（d）跨轮稳定性：两集合上各方法的四级精确准确率
（5 seed，柱为跨轮均值±SD）。拒识层/阴性层的敏感度按设计无定义，分别以拒识率与特异度
计分（表 3）。""",
    "CN 图 2")

sub("""**图 3. 完整案例：甘草 × 乙酰唑胺（老年患者）。**规则 `glycyrrhizin_hypokalemia_cai`
（HIGH）命中并升级；检索 5 条证据块（CNKI 病例文献与药理综述，C–B 级）；仲裁维持；
终报 HIGH（置信度 0.80）+ 血钾监测建议——全部结论可溯源至证据块与规则引文。""",
    """**图 3. 完整案例的审计链：甘草 × 乙酰唑胺（老年患者）。**输入为甘草 + 乙酰唑胺 +
年龄 ≥65；第 1 步规则引擎命中 `glycyrrhizin_hypokalemia_cai`（HIGH，经患者因素升级）；
第 2 步检索到 5 条证据块（A×1、B×2、C×2；中文病例文献与说明书文本，C–B 级）；第 3 步
仲裁维持 HIGH（未触发升级硬底线）；终报 HIGH（置信度 0.80）并附血钾监测建议——链上每一
元素均可从报告对象复原，故可在不重跑流水线的情况下事后逐项回审。""",
    "CN 图 3")

sub("""**图 4. Demo 案例三层推理轨迹。**步骤 1 规则引擎（旗标命中→触发规则+升级后级别）；
步骤 2 检索（top-5 证据块等级分布+图谱增强）；步骤 3 仲裁（仲裁前级别→仲裁判定→
硬底线事件→终级）——即图 1B 概括的审计链。""",
    """**图 4. 评估设计：每个数据集能支撑什么、不能支撑什么。**（a）各评估层的病例数：
开发集 321、内部一致性检验 233、阴性对照 186、范围外拒识层 115、外部注册表内病例系列 31；
（b）三个分级层的参考级别构成（HIGH/MEDIUM/LOW 占比）：开发集与一致性检验的级别由规则
目录衍生（设计标签），外部系列的级别由文献衍生且目前为 provisional；阴性对照与拒识层按
设计不带风险级别，故不入图。各层病例数悬殊且标签语义不同，任何跨层合并的单一准确率都
没有意义——这正是全部头条指标按数据集分别报告的原因。""",
    "CN 图 4")

t = t.replace("硬底线事件→终级）——即图 1B 概括的审计链。", "硬底线事件→终级）——即图 1 概括的审计链。")
p.write_text(t, encoding="utf-8")
print("CN manuscript legends updated")

# ---------------- English legend file ----------------
e = Path("outputs/paper/figure_legends.md")
et = e.read_text(encoding="utf-8")


def esub(old: str, new: str, label: str) -> None:
    global et
    assert old in et, f"{label}: not found"
    et = et.replace(old, new, 1)
    print("[ok]", label)


esub("""**Figure 1. System architecture of Mingmu, a three-layer decision support system for
food–drug interaction screening in glaucoma pharmacotherapy.**
(A) End-to-end pipeline: a user query (food + ophthalmic drug + patient factors) is
normalized against curated registries (133 food/herb entries × 62 ophthalmic drugs),
evaluated by a deterministic rule engine (16 rules backed by 37 verified citations;
shipped rule file frozen at SHA-256 a3b5847c), enriched by risk-guided retrieval from a
LightRAG knowledge graph (1,867 nodes / 2,342 edges built from 193 curated evidence
units against the v2.2 rule snapshot 7d4e9406), and arbitrated by an LLM that may adjust
the rule-derived level by at most one grade. A safety floor (system v2.2) prohibits the
arbiter from downgrading any HIGH verdict reached through patient-factor escalation.
(B) Traceability: every report carries the fired rule IDs with mechanisms, numbered
evidence chunks ([EV1]–[EV5]), and a recorded arbitration chain (rule-engine level →
arbiter level → final level), so each output is auditable back to its sources.
Unregistered entities are rejected as UNKNOWN at the top level rather than reported as LOW.""",
     """**Figure 1. System architecture of Mingmu, a three-layer decision support system for
food–drug interaction screening in glaucoma pharmacotherapy.**
A user query (food/herb + ophthalmic drug + patient factors) is normalized against curated
registries (133 food/herb entries × 62 ophthalmic drugs); unregistered entities are rejected
as UNKNOWN at the top level rather than reported as LOW. A deterministic rule engine owns the
grade (16 rules backed by 37 verified citations; shipped rule file frozen at SHA-256
a3b5847c), risk-guided retrieval supplies traceable evidence (evidence store A×5 > E×1,
top-5 chunks; LightRAG knowledge graph of 1,867 nodes / 2,342 edges built against the v2.2
rule snapshot 7d4e9406), and an LLM arbiter reviews the rule-derived level inside a ±1
corridor, with a safety floor (system v2.2) that prohibits downgrading any HIGH verdict
reached through patient-factor escalation. Every report carries the fired rule IDs with
mechanisms, the numbered evidence chunks ([EV1]–[EV5]) and the recorded arbitration chain
(rule level → arbiter level → final level), so each output is auditable back to its sources.""",
     "EN 图 1")

esub("""**Figure 3. Worked example: licorice (Glycyrrhiza) × acetazolamide in an elderly
patient.** The rule engine fires `glycyrrhizin_hypokalemia_cai` (HIGH: glycyrrhizin-
induced potassium loss potentiated by carbonic-anhydrase-inhibitor diuresis; escalated
to HIGH with the elderly factor). Five evidence chunks are retrieved (CNKI case
literature and pharmacology reviews; levels C–B), the arbiter endorses the rule level,
and the final report grades the pair HIGH (confidence 0.80) with a potassium-monitoring
recommendation — every claim traceable to [EVn] chunks and the rule citation list.""",
     """**Figure 3. Audit chain of a worked example: licorice (Glycyrrhiza) × acetazolamide in
an elderly patient.** Input: licorice + acetazolamide + age ≥65. Step 1, the rule engine
fires `glycyrrhizin_hypokalemia_cai` (HIGH: glycyrrhizin-induced potassium loss potentiated
by carbonic-anhydrase-inhibitor diuresis; escalated to HIGH by the patient factor).
Step 2, five evidence chunks are retrieved (A×1, B×2, C×2; Chinese case literature and
label text, levels C–B). Step 3, the arbiter endorses the rule level (the escalation floor
is not needed). The report grades the pair HIGH (confidence 0.80) with a potassium-
monitoring recommendation. Every element of the chain is recoverable from the report
object, so the case can be re-audited without rerunning the pipeline.""",
     "EN 图 3")

esub("""**Figure 4. Reasoning trace of the three-layer pipeline for the demo case.**
Step 1 (rule engine): matched flags → fired rule and post-escalation level. Step 2
(retrieval): EvidenceStore top-5 chunks with evidence levels (A×5 > E×1 weighting) and
optional knowledge-graph augmentation. Step 3 (arbitration): pre-arbiter level, arbiter
verdict, escalation-floor events (if any), and final level — the same audit chain that
Figure 1B summarizes.""",
     """**Figure 4. Evaluation design: what each dataset can and cannot support.**
(a) Cases per evaluation layer: development 321, internal consistency test 233,
negative-control pairs 186, out-of-scope rejection layer 115, external in-scope case
series 31. (b) Reference-grade composition (share of HIGH/MEDIUM/LOW) for the three
graded layers: dev and intval grades are rule-derived design labels, whereas the external
series is literature-derived and currently provisional; the negative-control and rejection
layers carry no risk grade and are absent by design. Because the layers differ by an order
of magnitude in size and carry different label semantics, no pooled accuracy is meaningful
— which is why every headline metric is reported per dataset.""",
     "EN 图 4")

e.write_text(et, encoding="utf-8")
print("EN legends updated")
