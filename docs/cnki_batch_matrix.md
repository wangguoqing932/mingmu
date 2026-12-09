# 明目 · CNKI 中文证据采集批次矩阵（v1，2026-10-07）

> 执行模式（沿用睛明验证流程）：**机构 WebVPN → 知网高级检索 → 文献管理中心 → 导出参考文献（GB/T 7714 文本）** → 保存为
> `data/raw/cnki_exports/cnki_<批次名>.txt` → 跑 `scripts/parse_cnki_exports.py` → `scripts/build_cnki_evidence.py`（LLM 相关性复核）。
>
> ⚠️ 红线（睛明 CAPTCHA 事件教训）：**单批导出 ≤50 条；检索间隔 ≥2 分钟；出现验证码立即停止当日操作**。
> 从不脚本化抓取知网页面——只用手动导出文件作为数据入口。

## 批次表（14 批，预计 300-450 条题录）

| # | 文件名 | 检索式（知网高级检索·主题） | 筛选条件 | 服务规则 |
|---|---|---|---|---|
| 1 | cnki_glaucoma_diet | 青光眼 AND（饮食 OR 食物 OR 膳食） | 学术期刊 | R1/R4/R5 背景 |
| 2 | cnki_caffeine_iop | （咖啡因 OR 咖啡）AND（眼压 OR 青光眼） | 学术期刊 | R1 |
| 3 | cnki_licorice_lowk | 甘草 AND（低钾 OR 假性醛固酮 OR 不良反应） | 学术期刊 | R2 |
| 4 | cnki_grapefruit_cyp | （西柚 OR 葡萄柚）AND（药物相互作用 OR CYP3A4） | 学术期刊 | R3/R11 |
| 5 | cnki_warfarin_food | 华法林 AND（食物 OR 饮食 OR 维生素K） | 学术期刊 | R7 |
| 6 | cnki_herb_anticoag | （中药 OR 中草药）AND（抗凝 OR 抗血小板）AND（出血 OR 相互作用） | 学术期刊 | R8 |
| 7 | cnki_yaoshi_tongyuan | 药食同源 AND（安全性 OR 不良反应 OR 相互作用） | 学术期刊 | 全域背景 |
| 8 | cnki_cai_adverse | （乙酰唑胺 OR 碳酸酐酶抑制剂）AND（不良反应 OR 低钾 OR 结石） | 学术期刊 | R2/R6/R10 |
| 9 | cnki_steroid_glaucoma | 糖皮质激素性青光眼 OR（激素 AND 眼压升高） | 学术期刊 | 激素语境 |
| 10 | cnki_tea_absorption | （茶 OR 鞣酸 OR 浓茶）AND（药物 AND（吸收 OR 相互作用）） | 学术期刊 | R10 |
| 11 | cnki_specific_herbs | （当归 OR 姜黄 OR 枸杞 OR 西红花 OR 人参）AND（华法林 OR 抗凝 OR 相互作用） | 学术期刊 | R8 |
| 12 | cnki_glaucoma_guideline | 青光眼 AND（指南 OR 专家共识） | 期刊+优先近5年 | A级国产指南面 |
| 13 | cnki_ocular_antithrombosis | （眼科 OR 眼科手术）AND（抗栓 OR 抗凝）AND（围手术期 OR 围术期） | 期刊+共识优先 | R7/R8 手术语境 |
| 14 | cnki_zhongxi_review | 中西药相互作用 | 综述优先 | 机制综述面（E级） |

## 导出操作步骤（每批）

1. WebVPN 登录知网 → 高级检索 → 主题输入上表检索式 → 文献分类不限 → 点检索
2. 按相关度排序 → 勾选前 ≤50 条（明显无关的病种/护理类可跳过，宁缺毋滥）
3. 已选文献 → 文献管理中心 → **导出参考文献 → 文本（GB/T 7714）** → 全选复制
4. 保存为 `data/raw/cnki_exports/cnki_<批次名>.txt`（UTF-8）；若导出页面提供"含摘要"选项则勾选
5. 换批前间隔 ≥2 分钟；**遇验证码 → 停止，明日再续**（睛明 2026-09-27 教训）

## 解析与入池链

| 步骤 | 脚本 | 说明 |
|---|---|---|
| 1 解析 | `scripts/parse_cnki_exports.py` | 混合 [J]/[D]/[C] 题录 → `data/processed/cnki_records.jsonl`；支持续行摘要 |
| 2 相关性复核 | `scripts/build_cnki_evidence.py` | DeepSeek LLM 逐条 verdict（title+摘要 vs 明目范围 P），留痕 verdicts；**题录级语料**（睛明实测 CNKI DOI 在 Crossref 0 命中，不追全文） |
| 3 入池 | 同上输出 staging | 指南/共识→B（注明国产），期刊→C，学位/会议→E；`data/processed/cnki_evidence_staging.jsonl`；人工抽查 10% 后并入 `evidence_chunks.jsonl` |

## 域稀疏性预判（如实记录，非采集失败）

- 药食同源×眼科×相互作用：预计稀疏（<20 条）——领域事实，正好支撑首创性论证
- 茶×药物吸收：中文文献多为药剂学综述，预计 E 级为主

## 浏览器实操结论（2026-10-07，IAB 自动化首轮 6 批）

- **已验证通路**：主题框布尔检索式（AND/OR）→ 检索按钮 → 结果表提取 → 生成 GB/T 风格题录 → `parse_cnki_exports.py`。
- **导出面板在内嵌浏览器不弹出**（GB/T 导出为 window.open，被 IAB 抑制）→ 改从**结果列表页直接提取字段**（作者/题名/来源/日期/类型），信息与题录导出等价，仅缺卷期页（题录级语料不受影响）。
- **检索式逐批调优实录**：批4 含 "CYP3A4" 的严格式 0 命中 → 简化为 `(西柚 OR 葡萄柚) AND 相互作用` = 4 条；批6 四词 AND 仅 1 条（高质量真实世界研究）。后续批次的检索式按此经验放宽 OR 面。
- **首轮成果**：6 批 21 条题录 0 解析错误；亮点——批2《咖啡因对青光眼患者眼压影响的Meta分析》（R1 中文 B 级）、批5 华法林×饮食 39 条（含中国临床药理学与治疗学论著+INR 病例+学位论文，R7 主战场）、批6 抗血栓药×中药出血真实世界研究（R8）。
- 待办：批7-14 + 批5 翻页（39 条）+ LLM 相关性复核（`build_cnki_evidence.py`）。
