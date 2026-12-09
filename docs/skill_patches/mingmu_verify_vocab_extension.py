# skill_patch: verify_rule_citations.py — mingmu GLAUCOMA-FDI 词汇扩展
#
# 背景：verify 门的相关性词表按 flag 键控，明目域 flag 均不在默认表 → 相关性层全灭。
# 修改方式（沿用睛明 2026-09-27 先例）：向共享 skill 脚本 append-only 追加本块，
# 插入位置：`if __name__ == "__main__":` 之前（必须在 guard 前执行，import 序生效）。
# 另含 1 行 token 扩展：AUTHORITY_REPORT_TOKENS += AAO/PPP/DailyMed/专家共识/临床指南
# 及 1 处免疫抑制剂别名（FK506）。
#
# 已知治理缺陷（作者审计 P2）：修改落在共享 skill 目录、无版本控制、影响 skill 家族。
# 本文件即该修改的版本化副本，skill 目录重装/更新后按此重放。
# 后续可选：迁移到 executor skill 的 user_overrides/ 机制（需 gate 脚本支持 override 导入）。

# =========================================================================== #
# mingmu GLAUCOMA-FDI VOCAB EXTENSION (2026-10-08) -- append-only domain vocab
# (same pattern as the jingming extension above): covers the mingmu project's
# entity flags (food side + ophthalmic drug side) and its mechanism ids.
# =========================================================================== #
ENTITY_B_KEYWORDS.update({
    "any_iop_lowering": {"en": ["intraocular pressure", "IOP", "ocular hypertension", "glaucoma", "ocular hypotensive"], "zh": ["眼压", "青光眼", "降眼压"]},
    "carbonic_anhydrase_inhibitor": {"en": ["carbonic anhydrase inhibitor", "acetazolamide", "methazolamide", "dorzolamide", "brinzolamide"], "zh": ["碳酸酐酶抑制剂", "乙酰唑胺"]},
    "beta_blocker_topical_systemic_absorption": {"en": ["timolol", "betaxolol", "beta blocker", "beta-blocker", "beta-adrenergic antagonist"], "zh": ["噻吗洛尔", "β受体阻滞剂"]},
    "alpha2_agonist": {"en": ["brimonidine", "apraclonidine", "clonidine", "alpha-2 agonist", "alpha2 agonist"], "zh": ["溴莫尼定", "α2受体激动剂"]},
    "prostaglandin_analog": {"en": ["latanoprost", "travoprost", "bimatoprost", "tafluprost", "prostaglandin"], "zh": ["前列腺素", "拉坦前列素"]},
    "vitamin_k_sensitive_anticoagulant": {"en": ["warfarin", "vitamin K antagonist", "anticoagulant", "INR", "coumarin"], "zh": ["华法林", "抗凝", "维生素K拮抗剂"]},
    "antiplatelet_anticoagulant": {"en": ["antiplatelet", "aspirin", "clopidogrel", "anticoagulant", "warfarin"], "zh": ["抗血小板", "阿司匹林", "氯吡格雷"]},
    "anticoagulant_context": {"en": ["anticoagulant", "warfarin", "INR", "bleeding", "anticoagulation"], "zh": ["抗凝", "出血"]},
    "systemic_hypotensive_relevance": {"en": ["hypotension", "blood pressure", "bradycardia", "systemic"], "zh": ["低血压", "血压", "心动过缓"]},
    "oral_absorption_sensitive": {"en": ["oral bioavailability", "absorption", "oral administration", "bioavailability"], "zh": ["口服吸收", "生物利用度"]},
    "immunosuppressant_context": {"en": ["tacrolimus", "FK506", "cyclosporine", "ciclosporin", "immunosuppressant"], "zh": ["免疫抑制剂", "他克莫司", "环孢素"]},
    "maoi_context": {"en": ["monoamine oxidase inhibitor", "MAOI", "selegiline", "moclobemide"], "zh": ["单胺氧化酶抑制剂"]},
    "cholinergic_agonist": {"en": ["pilocarpine", "cholinergic", "miotic", "muscarinic agonist"], "zh": ["毛果芸香碱", "缩瞳"]},
    "rho_kinase_inhibitor": {"en": ["netarsudil", "rho kinase", "ROCK inhibitor"], "zh": ["Rho激酶抑制剂", "奈他舒地尔"]},
    "osmotic_agent": {"en": ["mannitol", "glycerol", "osmotic", "hyperosmotic"], "zh": ["甘露醇", "高渗剂"]},
    "topical_corticosteroid": {"en": ["corticosteroid", "dexamethasone", "prednisolone", "steroid", "loteprednol", "fluorometholone"], "zh": ["糖皮质激素", "激素"]},
    "steroid_iop_response": {"en": ["steroid-induced", "intraocular pressure", "ocular hypertension", "steroid responder"], "zh": ["激素性", "眼压升高"]},
    "mydriatic_agent": {"en": ["mydriatic", "atropine", "tropicamide", "cyclopentolate", "anticholinergic", "cycloplegic"], "zh": ["散瞳", "阿托品", "托吡卡胺"]},
    "angle_closure_risk": {"en": ["angle closure", "angle-closure", "acute angle-closure", "pupillary block"], "zh": ["闭角型青光眼", "急性闭角"]},
    "anti_vegf_agent": {"en": ["anti-VEGF", "ranibizumab", "aflibercept", "bevacizumab", "intravitreal"], "zh": ["抗VEGF", "玻璃体腔"]},
    "iop_transient_rise": {"en": ["intraocular pressure", "IOP rise", "ocular hypertension"], "zh": ["眼压升高"]},
    "hyperglycemia_relevance": {"en": ["hyperglycemia", "diabetes", "glucose"], "zh": ["高血糖", "糖尿病"]},
    "adrenergic_legacy": {"en": ["epinephrine", "dipivefrin", "adrenergic agonist"], "zh": ["肾上腺素", "地匹福林"]},
})
ENTITY_A_KEYWORDS.update({
    "caffeine_xanthine": ["caffeine", "coffee", "xanthine", "caffeinated", "咖啡因", "咖啡"],
    "alcohol": ["alcohol", "ethanol", "wine", "beer", "drinking", "酒", "饮酒", "乙醇"],
    "hyperosmotic_load": ["water drinking", "water loading", "water ingestion", "osmotic", "fluid intake", "hyperosmolar", "水负荷", "大量饮水", "高渗"],
    "glycyrrhizin_licorice": ["licorice", "glycyrrhizin", "glycyrrhetinic acid", "pseudoaldosteronism", "甘草", "甘草酸", "假性醛固酮"],
    "high_oxalate_food": ["oxalate", "spinach", "nephrolithiasis", "urolithiasis", "urinary stone", "citrate", "草酸", "结石", "菠菜"],
    "high_vitamin_k": ["vitamin K", "phylloquinone", "menaquinone", "leafy vegetable", "natto", "维生素K", "绿叶菜", "纳豆"],
    "circulation_activating_herb": ["herbal", "Angelica sinensis", "dong quai", "danggui", "curcumin", "turmeric", "Lycium", "goji", "ginger", "saffron", "Crocus", "antiplatelet", "traditional Chinese medicine", "当归", "姜黄", "枸杞", "西红花", "活血", "中药", "生姜"],
    "hypotensive_food": ["garlic", "allicin", "Allium", "blood pressure", "hypotensive", "antihypertensive", "大蒜", "降压", "芹菜"],
    "tannin_rich": ["tannin", "tea", "polyphenol", "catechin", "EGCG", "bioavailability", "鞣酸", "茶", "多酚"],
    "pgp_oatp_modulating_food": ["grapefruit", "green tea", "EGCG", "P-glycoprotein", "OATP", "furanocoumarin", "西柚", "葡萄柚", "绿茶"],
    "tyramine_rich": ["tyramine", "aged cheese", "cured", "fermented", "酪胺", "奶酪", "腌制"],
    "flavonoid_cyp3a4_inhibitor_grapefruit": ["grapefruit", "furanocoumarin", "CYP3A4", "西柚", "葡萄柚"],
})
MECHANISM_KEYWORDS.update({
    "pharmacodynamic_iop": ["intraocular pressure", "IOP", "ocular hypertension", "glaucoma", "眼压", "青光眼"],
    "physiological_iop": ["intraocular pressure", "water drinking", "IOP", " aqueous humor", "眼压", "水负荷"],
    "pharmacodynamic_electrolyte": ["hypokalemia", "potassium", "electrolyte", "pseudoaldosteronism", "metabolic acidosis", "低钾", "血钾", "电解质"],
    "physiological_nephrolithiasis": ["kidney stone", "kidney calculi", "nephrolithiasis", "urolithiasis", "citrate", "结石"],
    "pharmacodynamic_anticoagulant": ["warfarin", "INR", "anticoagulation", "vitamin K", "bleeding", "华法林", "抗凝", "出血"],
    "pharmacodynamic_bleeding": ["bleeding", "hemorrhage", "haemorrhage", "antiplatelet", "warfarin", "interaction", "出血", "相互作用"],
    "pharmacodynamic_hypotension": ["hypotension", "blood pressure", "bradycardia", "orthostatic", "低血压", "血压", "心动过缓"],
    "physicochemical_chelation": ["bioavailability", "absorption", "chelation", "tannin", "complex", "吸收", "生物利用度", "螯合"],
    "pharmacokinetic_cyp3a4": ["CYP3A4", "grapefruit", "furanocoumarin", "bioavailability", "first-pass"],
    "pharmacokinetic_transporter": ["P-glycoprotein", "OATP", "transporter", "tacrolimus", "bioavailability", "转运体"],
    "pharmacodynamic_tyramine": ["tyramine", "monoamine oxidase", "hypertensive crisis", "酪胺", "高血压危象"],
    "pharmacodynamic_hypotension_safe": ["hypotension", "blood pressure"],
    "steroid_iop_response": ["steroid-induced glaucoma", "ocular hypertension", "corticosteroid", "intraocular pressure", "激素性青光眼", "眼压升高"],
    "angle_closure_risk": ["angle closure", "angle-closure", "mydriasis", "anticholinergic", "acute angle-closure", "闭角", "散瞳"],
})
# mingmu guideline bodies (append-only): AAO PPP + DailyMed label + CNKI consensus phrasing
AUTHORITY_REPORT_TOKENS.extend([
    "AAO", "American Academy of Ophthalmology", "Preferred Practice Pattern",
    "PPP", "DailyMed", "专家共识", "临床指南",
])
