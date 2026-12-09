# 数据源清单（权威指针——细节以各 dataset.meta.json 为准）

| 数据集 | 角色 | 来源 | 金标准方式 | n | meta |
|---|---|---|---|---|---|
| dev-guideline-label | development | FDA DailyMed 说明书 food/dietary 章节 + AAO PPP + 中日指南 + 机制文献池 | label_guideline | 321 | data/datasets/dev-guideline-label/dataset.meta.json |
| intval-exam-bank | internal_consistency_test | 自编 exam-style 病例（非真题，A1 定性） | rule_engine_design_intent | 233 | data/datasets/intval-exam-bank/dataset.meta.json |
| extval layer1 | out_of_scope_detection | PubMed case reports 2010-2026 三池去重（D 决策） | rejection UNKNOWN | 115 | data/datasets/extval-literature-cases/dataset.meta.json |
| extval negval | in_scope_negative | label-absence matched 阴性对照 | label_absence（待双标注） | 186 | 同上 |
| extval inscope | in_scope_positive | 域内病例系列 | literature_claim（待双标注） | 8 | 同上 |

证据语料 223 条（A68/B13/C65/E70）：PubMed 68 + DailyMed 60 + AAO PPP 17 + CNKI 62 + VIP 13 + curated 5。
规则 15 条（13 活跃）36 引文，SHA 7d4e9406 冻结。
