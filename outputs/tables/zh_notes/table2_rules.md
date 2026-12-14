**渲染节选。**排版表省略目录 11 列中的 3 列（`risk_type`、`entity_a_flags`、`entity_b_flags`）。完整的 11 列表随审稿人材料包交付（`reviewer_package/tables/table2_rules.md`）；交付的规则文件含这些标志，但不含 `interaction_class`、`evidence_directness`、`route_basis` 和 `citation_count`。

n = 16 条规则、41 条引文（30 条正式核验，11 条权威来源）。其中 3 条是食物–疾病规则（眼压生理），不是药物相互作用。`evidence_directness` 从 A（直接临床证据）到 D（仅机制推断）：A 3、B 5、C 7、D 1，逐规则明细见补充材料 S2。两条规则按给药途径设限，不会在局部治疗上触发（西柚规则需要口服 β 受体阻滞剂，鞣质规则需要口服吸收敏感药物）；两条碳酸酐酶抑制剂规则在局部用药上同样触发（32 个可达组合中的 20 个），尽管其警示针对全身暴露（§2.2；S2）。严重度是目录的固定属性，不随证据强度变化（S4）。

**患者因素。**`patient_factors` 将规则严重度升高一级（上限 HIGH）；`escalation_map` 只设下限，从不降级。它只对一条规则改变等级（`oxalate_stone_risk_cai`，MEDIUM → HIGH）；对 `glycyrrhizin_hypokalemia_cai`，基础严重度已是 HIGH，该条目为空操作。年龄 ≥65、长期抗凝和糖尿病只通过 `patient_factors` 起作用（S4）。
