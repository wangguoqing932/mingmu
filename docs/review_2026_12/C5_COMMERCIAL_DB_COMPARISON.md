# C-5　与 Micromedex 的可比对性比较（回应 R3-Major 17）

> 检索日期：2026-12-08 / 09
> 数据库：Micromedex 2.0（Merative），Drug Interactions 模块
> 原始查询记录：`data_collection/micromedex_raw/queries_2026-12-08.jsonl`
> 逐条结果表：`data_collection/C5_commercial_db_query_sheet_filled.csv`（31 行）

---

## 1　做了什么

对全部 31 个外部验证组合逐对查询 Micromedex：

- **两药法**：Drug Interactions → Drugs 栏加入食物/草药条目 + 药物条目 → View interactions；
- **单药法**：当食物在相互作用词表中不存在时，改为读取该药物专论的 Drug-FOOD 全表
  （这一步是必要的，见 §3）。

## 2　31 条的可比对性分布

| 判定 | n | 含义 |
|---|---|---|
| concordant | 2 | 双方都收录且方向一致 |
| concordant_lower_tier | 1 | 方向一致，但 Micromedex 分级低一档 |
| discordant | 6 | 双方都收录、我方有判级，Micromedex 无该组合记录 |
| discordant_by_lexicon_gap | 5 | 食物/草药在 Micromedex 词表中不存在 |
| discordant_by_route_gap | 15 | 该药在 Micromedex 中**没有任何** food 相互作用条目 |
| not_comparable | 2 | 条目完全缺失（枸杞） |

**真正可做一致性统计的只有 9 对**（双方条目都存在且都可判定）：
一致 3/9（其中 1 对分级更低）——即 **3/9 agreement, 2 exact + 1 same-direction-lower-tier**。

## 3　三个必须写进方法学的事实

### 3.1　单药专论法不能省，否则会产生假阴性

葡萄柚–他克莫司：**两药法返回 0 条**，因为 Micromedex 词表里没有"grapefruit"这个草药条目
（只有一堆葡萄柚提取物膳食补充剂产品）。但塔克莫司专论的 Drug-FOOD 栏明确列有
"Tacrolimus – Grapefruit Juice，Major/Good"。

→ 若只做两药法，会把这对判成"数据库未收录"，这是**假阴性**。凡食物名在词表缺失，
必须回退到单药专论的 food 表。

### 3.2　"没有条目"主要是覆盖问题，不是漏检

15 对属于"该药在 Micromedex 里根本没有 food 相互作用条目"：

| 药物 | 专论 food 条目数 | 我方与之配对的 15 条 |
|---|---|---|
| 可乐定 Clonidine | **0** | 大蒜/红茶/咖啡/绿茶/芹菜/洋葱 × 眼部可乐定（6 条） |
| 甘露醇 Mannitol | **0** | 大蒜/红茶/咖啡/绿茶/芹菜/洋葱 × 甘露醇（6 条） |
| 异山梨醇 Isosorbide | **0** | 红茶/咖啡/绿茶 × 异山梨醇（3 条） |

这三种药都是**降眼压/渗透性药物**，Micromedex 的相互作用库对它们没有食物维度建模。
这 15 条全部是**登记范围对（registry_scope_pair）**，由我方规则层推导，不是文献病例。
按既定纪律：**不把"对方未收录"当作对方漏检**。

### 3.3　与我方方向相反的一类：华法林食物表

华法林专论列 14 条 food 相互作用，可作为一份直接的外部参照：
维生素 K 食物（Major/Excellent）、葡萄柚汁（Major/Fair）、蔓越莓汁（Major/Good）、
咖啡因（Major/Fair）、石榴（Major/Good）、诺丽汁（Moderate/Good）、芹菜（Moderate/Fair）、
红茶（Moderate/Good）、大豆（Moderate/Good）、**绿茶（Moderate/Excellent）**、
高蛋白饮食、肠内营养、牛油果、欧芹（均 Moderate）。

其中 **绿茶–华法林（Moderate/Excellent）与芹菜–华法林（Moderate/Fair）** 与我方规则层的
相关性最高；我方没有把"绿茶×华法林"作为单独组合列入 31 条，但绿茶规则
（`green_tea_juice_pgp_oatp`）在审稿意见里被点名要求补剂量证据——这份表可作为补充材料的外部佐证。

### 3.4　阿司匹林的食物表极窄

阿司匹林专论只有 **1 条** food 相互作用：抗血小板药 – 芹菜（Moderate/Fair）。
我方 6 条"草药 × 阿司匹林"组合（当归、丹参、枸杞、姜、姜黄、西红花）在 Micromedex 中
全部无记录。这不是说这些组合不存在，而是 Micromedex 的草药-抗血小板覆盖面本身很窄。

## 4　可以直接写进稿件的句子

> We queried Micromedex 2.0 (Merative) Drug Interactions for all 31 external-validation
> pairs (accessed 2026-12-08/09). Of these, 9 were answerable by both systems: 3/9 agreed
> (two identical in direction and tier, one concordant but graded one tier lower by
> Micromedex). The remaining 22 could not support an agreement statistic for three distinct
> reasons, which we report separately rather than as disagreements: no herb entry exists in the
> lexicon (5 pairs, e.g. spinach, kale, danshen, angelica, safflower); the drug has no food-interaction
> dimension at all in Micromedex (15 pairs, all involving clonidine, mannitol or isosorbide,
> each with zero food-interaction records); or both entities exist but the specific pair is
> absent (6 pairs). We note one methodological finding: the two-drug lookup alone produces a
> false negative for grapefruit–tacrolimus because no plain "grapefruit" herb entry exists,
> whereas the tacrolimus monograph lists it as Major/Good under drug–food; food-table review of
> the drug monograph is therefore required, not optional. Absence from Micromedex is treated as
> a coverage fact and is never counted as a missed interaction.

## 5　对局限 (8) 的处置

现在的 (8) 说"无授权无法比较"。这句话**已不成立**，必须改写为：完成了 31 对查询，
可比 9 对、一致 3/9，其余 22 对因词表/药物维度/条目缺失不可比，并给出各自的分解。
仍然保留的诚实边界是：**覆盖面差异极大，不能据此声称优于 Micromedex**；
且本草药目录（133 条）中大部分在 Micromedex 无对应条目，双方覆盖的食物空间几乎不重叠。
