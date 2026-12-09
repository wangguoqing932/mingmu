# -*- coding: utf-8 -*-
"""Phase 1 数据构建：data/seed/entities_a.csv + entities_b.csv。

数据来源:
  A 面(食物): 国家卫健委《按照传统既是食品又是中药材的物质目录》四批共 106 种
    (2002 首批 87 / 第二批 6 / 第三批 9 / 2024-08 第四批 4)，汇编源 cnma.org.cn/nd.jsp?id=2518
    + 常见风险食物扩展集 21 种（交互机制文献明确者）。
  B 面(药物): 子代理经 FDA label / AAO PPP / EyeWiki / 复方说明书核实的
    青光眼及相关眼科药物 58 种（14 类，route 标注入 drug_class）。

flags 纪律: 仅标注机制文献明确、且被 13 条规则分类学（PLAN.md §4.1）引用的旗标；
目录内大多数食物无已知相关交互 → flags 留空（诚实原则）。规则旗标清单见
configs/rules.yaml（Phase 3 落定）与 PLAN.md §4。
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed"

# ─────────────────────────────────────────────────────────────────────────────
# 实体 A：106 目录项 (id, 中文名, aliases, 类别, mechanisms, flags, 批次)
# flags 仅有明确交互机制者；aliases 含英文名以便 Phase 2 PubMed 关联
# ─────────────────────────────────────────────────────────────────────────────
B1 = "卫健委目录2002首批"
B2 = "卫健委目录第二批"
B3 = "卫健委目录第三批"
B4 = "卫健委目录2024第四批"
EXT = "扩展集(Phase2文献核验)"
EXT2 = "经典补充剂扩展集(Phase4-B,F5)"

A_ITEMS: list[tuple] = [
    # ── 2002 首批 87 ──
    ("dingxiang", "丁香", "clove", "温里药", "", [], B1),
    ("bajiaohuixiang", "八角茴香", "star anise", "解表药", "", [], B1),
    ("daodou", "刀豆", "sword bean", "理气药", "", [], B1),
    ("xiaohuixiang", "小茴香", "fennel", "温里药", "", [], B1),
    ("xiaoji", "小蓟", "field thistle", "止血药", "", [], B1),
    ("shanyao", "山药", "Chinese yam", "补虚药", "", [], B1),
    ("shanzha", "山楂", "hawthorn; Crataegus", "消食药", "flavonoid", ["hypotensive_food"], B1),
    ("machixian", "马齿苋", "purslane", "清热药", "", [], B1),
    ("wushaoshe", "乌梢蛇", "black snake", "平肝药", "", [], B1),
    ("wumei", "乌梅", "dark plum", "收涩药", "", [], B1),
    ("mugua", "木瓜", "papaya; Chaenomeles", "祛风湿药", "", [], B1),
    ("huomaren", "火麻仁", "hemp seed", "泻下药", "", [], B1),
    ("daidaihua", "代代花", "Daidai flower", "理气药", "", [], B1),
    ("yuzhu", "玉竹", "Polygonatum odoratum", "补虚药", "", [], B1),
    ("gancao", "甘草", "licorice; glycyrrhiza", "补虚药", "glycyrrhizin; pseudoaldosteronism", ["glycyrrhizin_licorice"], B1),
    ("baizhi", "白芷", "Angelica dahurica", "解表药", "", [], B1),
    ("baiguo", "白果", "ginkgo seed", "化痰药", "", [], B1),
    ("baibiandou", "白扁豆", "white hyacinth bean", "补虚药", "", [], B1),
    ("baibiandouhua", "白扁豆花", "white hyacinth bean flower", "解表药", "", [], B1),
    ("longyanrou", "龙眼肉", "longan; 桂圆", "补虚药", "", [], B1),
    ("juezinzi", "决明子", "cassia seed", "清热药", "", [], B1),
    ("baihe", "百合", "lily bulb", "补虚药", "", [], B1),
    ("roudoukou", "肉豆蔻", "nutmeg", "收涩药", "", [], B1),
    ("rougui", "肉桂", "cinnamon bark", "温里药", "coumarin", [], B1),
    ("yuganzi", "余甘子", "amla; Phyllanthus emblica", "清热药", "", [], B1),
    ("foshou", "佛手", "Buddha's hand", "理气药", "", [], B1),
    ("xingren", "杏仁", "almond; 甜杏仁/苦杏仁", "化痰药", "amygdalin", [], B1),
    ("shaji", "沙棘", "sea buckthorn", "消食药", "", [], B1),
    ("muli", "牡蛎", "oyster; zinc-rich", "平肝药", "high_zinc", [], B1),
    ("qianshi", "芡实", "euryale seed", "收涩药", "", [], B1),
    ("huajiao", "花椒", "Sichuan pepper", "温里药", "", [], B1),
    ("chixiaodou", "赤小豆", "adzuki bean", "利水药", "", [], B1),
    ("ejiao", "阿胶", "donkey-hide gelatin", "补虚药", "", [], B1),
    ("jineijin", "鸡内金", "chicken gizzard lining", "消食药", "", [], B1),
    ("maiya", "麦芽", "malt", "消食药", "", [], B1),
    ("kunbu", "昆布", "kelp; high iodine", "化痰药", "high_iodine", [], B1),
    ("zao", "枣", "jujube; 大枣/酸枣/黑枣", "补虚药", "", [], B1),
    ("luohanuguo", "罗汉果", "monk fruit", "化痰药", "", [], B1),
    ("yuliren", "郁李仁", "Chinese dwarf cherry seed", "泻下药", "", [], B1),
    ("jinyinhua", "金银花", "honeysuckle", "清热药", "", [], B1),
    ("qingguo", "青果", "Chinese olive", "清热药", "", [], B1),
    ("yuxingcao", "鱼腥草", "heartleaf houttuynia", "清热药", "", [], B1),
    ("jiang", "姜", "ginger; 生姜/干姜", "解表药", "antiplatelet-lit; warfarin-interaction SR(PMID 32478963)", ["circulation_activating_herb"], B1),
    ("zhijuzi", "枳椇子", "hovenia", "利水药", "", [], B1),
    ("gouqizi", "枸杞子", "goji; Lycium", "补虚药", "warfarin-INR case(PMID 22392461)", ["circulation_activating_herb"], B1),
    ("zhizi", "栀子", "gardenia", "清热药", "", [], B1),
    ("shareni", "砂仁", "amomum", "化湿药", "", [], B1),
    ("pangdahai", "胖大海", "boat sterculia", "化痰药", "", [], B1),
    ("fuling", "茯苓", "Poria cocos", "利水药", "", [], B1),
    ("xiangyuan", "香橼", "citron", "理气药", "", [], B1),
    ("xiangru", "香薷", "Chinese mosla", "解表药", "", [], B1),
    ("taoren", "桃仁", "peach kernel", "活血药", "", [], B1),
    ("sangye", "桑叶", "mulberry leaf", "解表药", "", [], B1),
    ("sangshen", "桑椹", "mulberry fruit", "补虚药", "", [], B1),
    ("juhong", "橘红", "tangerine red peel", "化痰药", "", [], B1),
    ("jiegeng", "桔梗", "platycodon", "化痰药", "", [], B1),
    ("yizhiren", "益智仁", "alpinia oxyphylla", "收涩药", "", [], B1),
    ("heye", "荷叶", "lotus leaf", "利水药", "", [], B1),
    ("laifuzi", "莱菔子", "radish seed", "消食药", "", [], B1),
    ("lianzi", "莲子", "lotus seed", "收涩药", "", [], B1),
    ("gaoliangjiang", "高良姜", "galangal", "温里药", "", [], B1),
    ("danzhuye", "淡竹叶", "lophatherum", "清热药", "", [], B1),
    ("dandouchi", "淡豆豉", "fermented soybean; tyramine-rich", "解表药", "tyramine", ["tyramine_rich"], B1),
    ("juhua", "菊花", "chrysanthemum", "解表药", "", [], B1),
    ("juku", "菊苣", "chicory", "清热药", "", [], B1),
    ("huangjiezi", "黄芥子", "mustard seed", "化痰药", "", [], B1),
    ("huangjing", "黄精", "Polygonatum", "补虚药", "", [], B1),
    ("zisu", "紫苏", "perilla", "解表药", "", [], B1),
    ("zisuzi", "紫苏籽", "perilla seed", "化痰药", "", [], B1),
    ("gegen", "葛根", "kudzu; Pueraria", "解表药", "puerarin", [], B1),
    ("heizhima", "黑芝麻", "black sesame", "补虚药", "", [], B1),
    ("heihujiao", "黑胡椒", "black pepper", "温里药", "piperine; CYP3A4/P-gp inhibition", ["piperine_pgp_cyp3a4_inhibitor"], B1),
    ("huaimi", "槐米", "sophora bud", "止血药", "", [], B1),
    ("huaihua", "槐花", "sophora flower", "止血药", "", [], B1),
    ("pugongying", "蒲公英", "dandelion", "清热药", "", [], B1),
    ("fengmi", "蜂蜜", "honey", "补虚药", "", [], B1),
    ("feizi", "榧子", "torreya seed", "杀虫药", "", [], B1),
    ("suanzaoren", "酸枣仁", "sour jujube seed", "安神药", "", [], B1),
    ("xianbaimaogen", "鲜白茅根", "fresh imperata rhizome", "止血药", "", [], B1),
    ("xianlugen", "鲜芦根", "fresh reed rhizome", "清热药", "", [], B1),
    ("fushe", "蝮蛇", "pit viper", "祛风湿药", "", [], B1),
    ("jupi", "橘皮", "tangerine peel; 陈皮", "理气药", "", [], B1),
    ("bohe", "薄荷", "mint; Mentha", "解表药", "", [], B1),
    ("yiyiren", "薏苡仁", "coix seed", "利水药", "", [], B1),
    ("xiebai", "薤白", "longstamen onion bulb", "理气药", "", [], B1),
    ("fupenzi", "覆盆子", "raspberry", "收涩药", "", [], B1),
    ("huoxiang", "藿香", "patchouli; Agastache", "化湿药", "", [], B1),
    # ── 第二批 6 ──
    ("danggui", "当归", "angelica sinensis; danggui", "补虚药", "coumarin; antiplatelet", ["circulation_activating_herb"], B2),
    ("shannai", "山柰", "kaempferia", "温里药", "", [], B2),
    ("xihonghua", "西红花", "saffron; Crocus", "活血药", "crocin; antiplatelet(PMID 27881059); CYP-modulation(40167627)", ["circulation_activating_herb"], B2),
    ("caoguo", "草果", "tsaoko", "化湿药", "", [], B2),
    ("jianghuang", "姜黄", "turmeric; curcumin", "活血药", "curcumin; antiplatelet; PK-interactions(PMID 28734960)", ["circulation_activating_herb"], B2),
    ("bibo", "荜茇", "long pepper; 富 piperine", "温里药", "piperine; CYP3A4/P-gp inhibition", ["piperine_pgp_cyp3a4_inhibitor"], B2),
    # ── 第三批 9 ──
    ("dangshen", "党参", "Codonopsis", "补虚药", "", [], B3),
    ("roucongrong", "肉苁蓉", "Cistanche; 荒漠肉苁蓉", "补虚药", "", [], B3),
    ("tiepishihu", "铁皮石斛", "Dendrobium officinale", "补虚药", "", [], B3),
    ("xiyangshen", "西洋参", "american ginseng; Panax quinquefolius", "补虚药", "ginsenoside", [], B3),
    ("huangqi", "黄芪", "astragalus", "补虚药", "", [], B3),
    ("lingzhi", "灵芝", "Ganoderma", "安神药", "", [], B3),
    ("shanzhuyu", "山茱萸", "Cornus", "收涩药", "", [], B3),
    ("tianma", "天麻", "gastrodia", "平肝药", "", [], B3),
    ("duzhongye", "杜仲叶", "eucommia leaf", "补虚药", "", [], B3),
    # ── 2024 第四批 4 ──
    ("dihuang", "地黄", "Rehmannia; 生地/熟地", "补虚药", "", [], B4),
    ("maidong", "麦冬", "Ophiopogon", "补虚药", "", [], B4),
    ("huajuhong", "化橘红", "Exocarpium Citri Grandis", "化痰药", "", [], B4),
    ("tiandong", "天冬", "asparagus root", "补虚药", "", [], B4),
    # ── 常见风险食物扩展集 21（机制文献明确）──
    ("xigrapefruit", "西柚", "grapefruit; 葡萄柚", "水果(扩展)", "furanocoumarin; CYP3A4 intestinal inhibition", ["flavonoid_cyp3a4_inhibitor_grapefruit", "pgp_oatp_modulating_food"], EXT),
    ("jiu", "酒", "alcohol; 白酒/啤酒/黄酒", "酒类(扩展)", "ethanol; IOP fluctuation; disulfiram-like", ["alcohol"], EXT),
    ("hongjiu", "红酒", "red wine", "酒类(扩展)", "ethanol; tyramine; histamine", ["alcohol", "tyramine_rich"], EXT),
    ("kafei", "咖啡", "coffee; caffeinated drink", "饮料(扩展)", "caffeine; transient IOP elevation", ["caffeine_xanthine"], EXT),
    ("nongcha", "浓茶", "strong tea; concentrated tea", "饮料(扩展)", "caffeine; tannin; OATP/P-gp modulation", ["caffeine_xanthine", "tannin_rich", "pgp_oatp_modulating_food"], EXT),
    ("lvcha", "绿茶", "green tea; matcha", "饮料(扩展)", "EGCG; CYP3A4/P-gp inhibition; caffeine", ["caffeine_xanthine", "tannin_rich", "pgp_oatp_modulating_food"], EXT),
    ("hongcha", "红茶", "black tea", "饮料(扩展)", "caffeine; theaflavin", ["caffeine_xanthine", "tannin_rich"], EXT),
    ("gaotangyinliao", "高糖饮料", "sugary drink; hyperosmolar load", "饮料(扩展)", "hyperosmolar load", ["hyperosmotic_load"], EXT),
    ("shuifuhuo", "大量快速饮水", "water loading; rapid water intake", "饮食行为(扩展)", "water-loading test; transient IOP elevation", ["hyperosmotic_load"], EXT),
    ("bocai", "菠菜", "spinach", "蔬菜(扩展)", "vitamin K; oxalate", ["high_vitamin_k", "high_oxalate_food"], EXT),
    ("xiancai", "苋菜", "amaranth", "蔬菜(扩展)", "oxalate", ["high_oxalate_food"], EXT),
    ("tiancaigen", "甜菜根", "beetroot", "蔬菜(扩展)", "oxalate", ["high_oxalate_food"], EXT),
    ("yuyigalan", "羽衣甘蓝", "kale", "蔬菜(扩展)", "vitamin K", ["high_vitamin_k"], EXT),
    ("xilanhua", "西兰花", "broccoli", "蔬菜(扩展)", "vitamin K", ["high_vitamin_k"], EXT),
    ("nadou", "纳豆", "natto; vitamin K2", "豆制品(扩展)", "vitamin K2; nattokinase", ["high_vitamin_k"], EXT),
    ("chennainailao", "陈年奶酪", "aged cheese; cheddar/parmesan", "乳制品(扩展)", "tyramine", ["tyramine_rich"], EXT),
    ("yanyuxunyu", "腌制熏制鱼", "cured/smoked fish", "水产(扩展)", "tyramine", ["tyramine_rich"], EXT),
    ("fajiaodouzhipin", "发酵豆制品", "fermented soy products; 豆瓣酱/味噌", "豆制品(扩展)", "tyramine", ["tyramine_rich"], EXT),
    ("dasuan", "大蒜", "garlic; allicin", "调味蔬菜(扩展)", "allicin; BP-lowering; antiplatelet-lit", ["hypotensive_food"], EXT),
    ("qincai", "芹菜", "celery; apigenin", "蔬菜(扩展)", "BP-lowering-lit", ["hypotensive_food"], EXT),
    ("yangcong", "洋葱", "onion; quercetin", "调味蔬菜(扩展)", "quercetin; BP-lowering-lit", ["hypotensive_food"], EXT),
    # ── 经典补充剂扩展集 6（F5-B, 2026-10-08；只在机制文献确立处挂旗）──
    ("shengyantcao", "圣约翰草", "St. John's wort; 贯叶连翘; Hypericum perforatum", "补充剂(扩展2)", "hyperforin; CYP3A4/P-gp induction", ["sjw_cyp3a4_pgp_inducer"], EXT2),
    ("yinxingye", "银杏叶", "ginkgo leaf; Ginkgo biloba; ginkgolide", "补充剂(扩展2)", "ginkgolides; PAF antagonism; antiplatelet", ["ginkgo_leaf_antiplatelet"], EXT2),
    ("danshen", "丹参", "danshen; Salvia miltiorrhiza; tanshinone", "补充剂(扩展2)", "tanshinones; antiplatelet; warfarin interaction", ["circulation_activating_herb"], EXT2),
    ("renshen", "人参", "Asian ginseng; Panax ginseng; ginsenoside", "补充剂(扩展2)", "ginsenosides; mixed-direction warfarin interaction (no directional flag)", [], EXT2),
    ("hongqu", "红曲", "red yeast rice; monacolin K", "补充剂(扩展2)", "monacolin K (=lovastatin analog); statin-like", ["statin_like_monomacolin"], EXT2),
    ("yuyou", "鱼油", "fish oil; omega-3", "补充剂(扩展2)", "omega-3; weak/mixed antiplatelet signal (no flag)", [], EXT2),
]

# ─────────────────────────────────────────────────────────────────────────────
# 实体 B：58 种药物 (id, 英文名, 中文名, aliases, 类别(含 route), mechanisms,
#                   flags, metabolic_pathways, transporter_substrates, NTI, label_source)
# flags 按类赋值 + 规则分类学对齐；华法林独占 vitamin_k_sensitive_anticoagulant
# ─────────────────────────────────────────────────────────────────────────────
IOP = "any_iop_lowering"
B_ITEMS: list[tuple] = [
    # 前列腺素类似物
    ("latanoprost", "拉坦前列素", "Xalatan; 适利达", "前列腺素类似物(局部)", "FP agonist; uveoscleral outflow", ["prostaglandin_analog", IOP], "", "", False, "DailyMed"),
    ("travoprost", "曲伏前列素", "Travatan; 苏为坦", "前列腺素类似物(局部)", "FP agonist", ["prostaglandin_analog", IOP], "", "", False, "DailyMed"),
    ("bimatoprost", "贝美前列素", "Lumigan; 卢美根; Latisse", "前列腺素类似物(局部)", "PG receptor agonist (bimatoprost free acid)", ["prostaglandin_analog", IOP], "", "", False, "DailyMed"),
    ("tafluprost", "他氟前列素", "Taflotan; Saflutan", "前列腺素类似物(局部)", "FP agonist", ["prostaglandin_analog", IOP], "", "", False, "DailyMed"),
    ("latanoprostene-bunod", "拉坦前列素布诺德", "Vyzulta; Vesneo", "前列腺素类似物/NO供体(局部)", "FP agonist + NO donor", ["prostaglandin_analog", "nitric_oxide_donor", IOP], "", "", False, "DailyMed"),
    ("unoprostone", "乌诺前列酮异丙酯", "Rescula", "前列腺素类似物(局部)", "docosanoid", ["prostaglandin_analog", IOP], "", "", False, "DailyMed(日本)"),
    ("omidenepag", "奥米帕格异丙基", "Eybelis; Omlonti", "EP2受体激动剂(局部)", "selective EP2 agonist", ["prostaglandin_related_ep2", IOP], "", "", False, "DailyMed"),
    # 局部β受体阻滞剂（全身吸收 → 系统性低血压相关）
    ("timolol", "噻吗洛尔", "Timoptic; 马来酸噻吗洛尔滴眼液", "β受体阻滞剂(局部,全身吸收)", "β1/β2 antagonism; CYP2D6", ["beta_blocker_topical_systemic_absorption", "systemic_hypotensive_relevance", IOP], "CYP2D6", "", False, "DailyMed"),
    ("betaxolol", "倍他洛尔", "Betoptic; 贝特舒", "β受体阻滞剂(局部,β1选择性)", "β1 selective", ["beta_blocker_topical_systemic_absorption", "systemic_hypotensive_relevance", IOP], "CYP2D6", "", False, "DailyMed"),
    ("levobunolol", "左布诺洛尔", "Betagan", "β受体阻滞剂(局部)", "nonselective β", ["beta_blocker_topical_systemic_absorption", "systemic_hypotensive_relevance", IOP], "", "", False, "DailyMed"),
    ("carteolol", "卡替洛尔", "Mikelan; 美开朗", "β受体阻滞剂(局部,ISA)", "intrinsic sympathomimetic activity", ["beta_blocker_topical_systemic_absorption", "systemic_hypotensive_relevance", IOP], "", "", False, "DailyMed"),
    ("metipranolol", "美替洛尔", "OptiPranolol", "β受体阻滞剂(局部)", "nonselective β", ["beta_blocker_topical_systemic_absorption", "systemic_hypotensive_relevance", IOP], "", "", False, "DailyMed"),
    # α2 受体激动剂
    ("brimonidine", "溴莫尼定", "Alphagan; 阿法根", "α2受体激动剂(局部)", "α2 agonism; aqueous suppression", ["alpha2_agonist", "systemic_hypotensive_relevance", IOP], "", "", False, "DailyMed"),
    ("apraclonidine", "阿可乐定", "Iopidine", "α2受体激动剂(局部)", "α2 agonism", ["alpha2_agonist", IOP], "", "", False, "DailyMed"),
    ("clonidine-eye", "可乐定(眼部)", "可乐定滴眼液; clonidine drops", "α2受体激动剂(局部,legacy)", "α2 agonism; 中枢交感抑制", ["alpha2_agonist", "systemic_hypotensive_relevance", IOP], "", "", False, "权威书籍(legacy)"),
    # 碳酸酐酶抑制剂（局部）
    ("dorzolamide", "多佐胺", "Trusopt; 添素得", "碳酸酐酶抑制剂(局部)", "CA II inhibition", ["carbonic_anhydrase_inhibitor", IOP], "", "", False, "DailyMed"),
    ("brinzolamide", "布林佐胺", "Azopt; 派立明", "碳酸酐酶抑制剂(局部)", "CA II inhibition", ["carbonic_anhydrase_inhibitor", IOP], "", "", False, "DailyMed"),
    # 碳酸酐酶抑制剂（全身 → 低钾/结石/口服吸收敏感）
    ("acetazolamide", "乙酰唑胺", "Diamox; 丹木斯", "碳酸酐酶抑制剂(口服/IV)", "systemic CA inhibition; alkaline diuresis; citrate↓", ["carbonic_anhydrase_inhibitor", "hypokalemia_relevance", "oral_absorption_sensitive", "systemic_hypotensive_relevance", IOP], "renal excretion", "", False, "DailyMed"),
    ("methazolamide", "醋甲唑胺", "Neptazane", "碳酸酐酶抑制剂(口服)", "systemic CA inhibition", ["carbonic_anhydrase_inhibitor", "hypokalemia_relevance", "oral_absorption_sensitive", IOP], "hepatic metabolism", "", False, "DailyMed"),
    ("dichlorphenamide", "双氯非那胺", "Daranide; Keveyis", "碳酸酐酶抑制剂(口服)", "systemic CA inhibition", ["carbonic_anhydrase_inhibitor", "hypokalemia_relevance", IOP], "", "", False, "DailyMed"),
    # 缩瞳剂/拟胆碱药
    ("pilocarpine", "毛果芸香碱", "Isopto Carpine; 真瑞", "缩瞳剂/拟胆碱药(局部)", "M3 agonism", ["cholinergic_agonist", IOP], "", "", False, "DailyMed"),
    ("carbachol", "卡巴胆碱", "Isopto Carbachol; Miostat", "缩瞳剂/拟胆碱药(局部/眼内)", "M3 agonism", ["cholinergic_agonist", IOP], "", "", False, "DailyMed"),
    ("echothiophate", "碘依可酯", "Phospholine Iodide", "胆碱酯酶抑制剂(局部)", "AChE inhibition", ["cholinergic_agonist", IOP], "", "", False, "DailyMed(legacy)"),
    ("physostigmine", "毒扁豆碱", "Eserine; 依色林", "胆碱酯酶抑制剂(局部)", "AChE inhibition", ["cholinergic_agonist", IOP], "", "", False, "权威书籍"),
    ("acetylcholine-intraop", "乙酰胆碱(术中)", "Miochol-E", "缩瞳剂(眼内注射,术中)", "M3 agonism; 前房注射快速缩瞳", ["cholinergic_agonist", IOP], "", "", False, "DailyMed"),
    # Rho 激酶抑制剂
    ("netarsudil", "奈他舒地尔", "Rhopressa", "Rho激酶抑制剂(局部)", "ROCK+NET inhibition; trabecular outflow", ["rho_kinase_inhibitor", IOP], "", "", False, "DailyMed"),
    # 固定复方（9）
    ("latanoprost-timolol", "拉坦前列素/噻吗洛尔", "Xalacom; 适利加", "固定复方(PG+β阻滞剂)(局部)", "FP agonist + β antagonism", ["prostaglandin_analog", "beta_blocker_topical_systemic_absorption", "systemic_hypotensive_relevance", IOP], "CYP2D6(组分)", "", False, "DailyMed"),
    ("travoprost-timolol", "曲伏前列素/噻吗洛尔", "Duotrav", "固定复方(PG+β阻滞剂)(局部)", "FP agonist + β antagonism", ["prostaglandin_analog", "beta_blocker_topical_systemic_absorption", "systemic_hypotensive_relevance", IOP], "CYP2D6(组分)", "", False, "DailyMed"),
    ("bimatoprost-timolol", "贝美前列素/噻吗洛尔", "Ganfort", "固定复方(PG+β阻滞剂)(局部)", "PG agonist + β antagonism", ["prostaglandin_analog", "beta_blocker_topical_systemic_absorption", "systemic_hypotensive_relevance", IOP], "CYP2D6(组分)", "", False, "DailyMed"),
    ("tafluprost-timolol", "他氟前列素/噻吗洛尔", "Tafcom", "固定复方(PG+β阻滞剂)(局部)", "FP agonist + β antagonism", ["prostaglandin_analog", "beta_blocker_topical_systemic_absorption", IOP], "CYP2D6(组分)", "", False, "DailyMed"),
    ("dorzolamide-timolol", "多佐胺/噻吗洛尔", "Cosopt", "固定复方(CAI+β阻滞剂)(局部)", "CA II inhibition + β antagonism", ["carbonic_anhydrase_inhibitor", "beta_blocker_topical_systemic_absorption", "systemic_hypotensive_relevance", IOP], "CYP2D6(组分)", "", False, "DailyMed"),
    ("brinzolamide-timolol", "布林佐胺/噻吗洛尔", "Azarga; 派立噻", "固定复方(CAI+β阻滞剂)(局部)", "CA II inhibition + β antagonism", ["carbonic_anhydrase_inhibitor", "beta_blocker_topical_systemic_absorption", "systemic_hypotensive_relevance", IOP], "CYP2D6(组分)", "", False, "DailyMed"),
    ("brimonidine-timolol", "溴莫尼定/噻吗洛尔", "Combigan", "固定复方(α2+β阻滞剂)(局部)", "α2 agonism + β antagonism", ["alpha2_agonist", "beta_blocker_topical_systemic_absorption", "systemic_hypotensive_relevance", IOP], "CYP2D6(组分)", "", False, "DailyMed"),
    ("brinzolamide-brimonidine", "布林佐胺/溴莫尼定", "Simbrinza", "固定复方(CAI+α2)(局部)", "CA II inhibition + α2 agonism", ["carbonic_anhydrase_inhibitor", "alpha2_agonist", IOP], "", "", False, "DailyMed"),
    ("netarsudil-latanoprost", "奈他舒地尔/拉坦前列素", "Rocklatan", "固定复方(ROCK+PG)(局部)", "ROCK/NET inhibition + FP agonist", ["rho_kinase_inhibitor", "prostaglandin_analog", IOP], "", "", False, "DailyMed"),
    # 高渗剂（急性降压）
    ("mannitol", "甘露醇", "甘露醇注射液; Osmitrol", "高渗剂(IV)", "osmotic diuresis", ["osmotic_agent", "systemic_hypotensive_relevance", IOP], "", "", False, "DailyMed"),
    ("glycerin", "甘油", "Osmoglyn", "高渗剂(口服)", "osmotic; hyperglycemia risk", ["osmotic_agent", "hyperglycemia_relevance", IOP], "", "", False, "DailyMed"),
    ("isosorbide", "异山梨醇", "异山梨醇口服液", "高渗剂(口服)", "osmotic; not metabolized to glucose", ["osmotic_agent", IOP], "", "", False, "权威书籍"),
    ("urea", "尿素", "Ureaphil", "高渗剂(IV)", "osmotic diuresis", ["osmotic_agent", IOP], "", "", False, "权威书籍"),
    # 肾上腺素能老药
    ("epinephrine-topical", "肾上腺素(局部)", "Epifrin", "肾上腺素能类(局部,legacy)", "α/β agonism", ["adrenergic_legacy", IOP], "", "", False, "DailyMed(legacy)"),
    ("dipivefrin", "地匹福林", "Propine; 普罗品", "肾上腺素能前体药(局部,legacy)", "epinephrine prodrug", ["adrenergic_legacy", IOP], "", "", False, "DailyMed(legacy)"),
    # 局部糖皮质激素（激素性眼压升高语境）
    ("dexamethasone-eye", "地塞米松(眼部)", "Maxidex; 地塞米松滴眼液", "糖皮质激素(局部)", "steroid responder risk", ["topical_corticosteroid", "steroid_iop_response"], "CYP3A4(全身剂型)", "", False, "DailyMed"),
    ("prednisolone-eye", "醋酸泼尼松龙(眼部)", "Pred Forte; 百力特", "糖皮质激素(局部)", "steroid responder risk", ["topical_corticosteroid", "steroid_iop_response"], "", "", False, "DailyMed"),
    ("loteprednol", "氯替泼诺", "Lotemax; 露达舒", "软激素(局部)", "soft steroid; lower IOP risk", ["topical_corticosteroid", "steroid_iop_response"], "", "", False, "DailyMed"),
    ("fluorometholone", "氟米龙", "FML; 艾氟龙", "糖皮质激素(局部)", "lower IOP risk", ["topical_corticosteroid", "steroid_iop_response"], "", "", False, "DailyMed"),
    # 睫状肌麻痹剂/散瞳剂（闭角风险语境）
    ("atropine-eye", "阿托品(眼部)", "硫酸阿托品滴眼液", "睫状肌麻痹剂(局部)", "M3 antagonism; angle-closure trigger", ["mydriatic_agent", "angle_closure_risk"], "CYP2D6", "", False, "DailyMed"),
    ("tropicamide", "托吡卡胺", "Mydriacyl; 托品酰胺", "散瞳剂(局部)", "M3 antagonism", ["mydriatic_agent", "angle_closure_risk"], "", "", False, "DailyMed"),
    ("cyclopentolate", "环喷托酯", "Cyclogyl", "睫状肌麻痹剂(局部)", "M3 antagonism", ["mydriatic_agent", "angle_closure_risk"], "", "", False, "DailyMed"),
    ("phenylephrine-eye", "去氧肾上腺素(眼部)", "Neo-Synephrine; 新福林", "散瞳剂(局部)", "α1 agonism; cardiovascular response", ["mydriatic_agent", "angle_closure_risk"], "", "", False, "DailyMed"),
    ("homatropine", "后马托品", "氢溴酸后马托品滴眼液", "睫状肌麻痹剂(局部)", "M3 antagonism", ["mydriatic_agent", "angle_closure_risk"], "", "", False, "权威书籍"),
    # 抗 VEGF（相关专科：注射后一过性眼压升高）
    ("ranibizumab", "雷珠单抗", "Lucentis; 诺适得", "抗VEGF(玻璃体腔注射)", "VEGF antibody fragment", ["anti_vegf_agent", "iop_transient_rise"], "", "", False, "DailyMed"),
    ("aflibercept", "阿柏西普", "Eylea; 艾力雅", "抗VEGF(玻璃体腔注射)", "VEGF trap", ["anti_vegf_agent", "iop_transient_rise"], "", "", False, "DailyMed"),
    ("bevacizumab", "贝伐珠单抗", "Avastin; 安维汀", "抗VEGF(超说明书眼内)", "VEGF antibody", ["anti_vegf_agent", "iop_transient_rise"], "", "", False, "DailyMed"),
    ("brolucizumab", "布洛赛珠单抗", "Beovu", "抗VEGF(玻璃体腔注射)", "VEGF antibody fragment", ["anti_vegf_agent", "iop_transient_rise"], "", "", False, "DailyMed"),
    ("faricimab", "法瑞西单抗", "Vabysmo", "抗VEGF/Ang-2双抗(玻璃体腔注射)", "bispecific antibody", ["anti_vegf_agent", "iop_transient_rise"], "", "", False, "DailyMed"),
    # 共病抗栓核心集（支撑 R7/R8；超出"纯专科"但在 60+ 预算内，Phase 3 决议规则接线）
    ("warfarin", "华法林", "Coumadin; 可密定", "维生素K拮抗剂(口服,共病抗栓)", "VKORC1 inhibition; CYP2C9", ["vitamin_k_sensitive_anticoagulant", "anticoagulant_context"], "CYP2C9; CYP3A4; CYP1A2", "P-gp(minor)", True, "DailyMed"),
    ("aspirin", "阿司匹林", "拜阿司匹灵; 乙酰水杨酸", "抗血小板(口服,共病抗栓)", "COX-1 irreversible inhibition", ["antiplatelet_anticoagulant"], "CYP2C19(次要)", "", False, "DailyMed"),
    ("clopidogrel", "氯吡格雷", "Plavix; 波立维; 泰嘉", "抗血小板(口服,共病抗栓)", "P2Y12 inhibition; prodrug", ["antiplatelet_anticoagulant"], "CYP2C19", "P-gp", False, "DailyMed"),
    ("rivaroxaban", "利伐沙班", "Xarelto; 拜瑞妥", "Xa因子抑制剂(口服,共病抗栓)", "direct Xa inhibition", ["anticoagulant_context"], "CYP3A4; CYP2J2", "P-gp", False, "DailyMed"),
    ("dabigatran", "达比加群", "Pradaxa; 泰毕全", "凝血酶抑制剂(口服,共病抗栓)", "direct thrombin inhibition", ["anticoagulant_context"], "esterase", "P-gp", False, "DailyMed"),
    # ── 共病免疫抑制核心 2（F5-B：激活 R11/R15，支撑移植患者 demo）──
    ("cyclosporine", "环孢素", "Neoral; 山地明", "钙调磷酸酶抑制剂(口服,共病免疫抑制)", "calcineurin inhibition; NTI", ["immunosuppressant_context"], "CYP3A4", "P-gp", True, "DailyMed"),
    ("tacrolimus", "他克莫司", "Prograf; 普乐可复", "钙调磷酸酶抑制剂(口服,共病免疫抑制)", "calcineurin inhibition; NTI", ["immunosuppressant_context"], "CYP3A4", "P-gp", True, "DailyMed"),
]


def _esc(v) -> str:
    """list → 分号分隔字符串。"""
    if isinstance(v, (list, tuple)):
        return ";".join(str(x) for x in v if str(x).strip())
    return str(v or "")


def build_entities_a() -> None:
    path = SEED / "entities_a.csv"
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["food_id", "primary_name", "aliases", "category",
                    "active_mechanisms", "flags", "evidence_sources"])
        for fid, name, aliases, cat, mech, flags, batch in A_ITEMS:
            w.writerow([fid, name, _esc(aliases.split(";") if isinstance(aliases, str) else aliases),
                        cat, mech, _esc(flags), batch])
    print(f"[a] {path} rows={len(A_ITEMS)}")


def build_entities_b() -> None:
    path = SEED / "entities_b.csv"
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["entity_b_id", "generic_name", "aliases", "drug_class",
                    "flags", "metabolic_pathways", "transporter_substrates",
                    "narrow_therapeutic_index", "label_source"])
        for bid, zh, aliases, dclass, mech, flags, meta, trans, nti, src in B_ITEMS:
            # generic_name 列存中文名（streamlit 展示），英文名/商品名并入 aliases
            w.writerow([bid, zh, aliases, dclass,
                        _esc(flags), _esc(meta), _esc(trans),
                        "1" if nti else "0", src])
    print(f"[b] {path} rows={len(B_ITEMS)}")


if __name__ == "__main__":
    build_entities_a()
    build_entities_b()
    print("Phase 1 seed registries built.")
