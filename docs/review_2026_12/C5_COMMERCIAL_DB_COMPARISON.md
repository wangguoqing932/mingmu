# C-5　与 Micromedex 的可比对性比较（回应 R3-Major 17）

> 检索日期：2026-12-08 / 09
> 数据库：Micromedex 2.0（Merative），Drug Interactions 模块
> 原始查询记录：`docs/review_2026_12/data_collection/micromedex_raw/queries_2026-12-08.jsonl`
> 逐条结果表：`docs/review_2026_12/data_collection/C5_commercial_db_query_sheet_filled.csv`（31 行）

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
| pair_absent_both_entities（Pair absent though both entities exist，覆盖缺失） | 6 | 双方实体在 Micromedex 中均可解析，但该具体组合无记录；属覆盖缺失，不计为不一致 |
| discordant_by_lexicon_gap | 5 | 食物/草药在 Micromedex 词表中不存在 |
| discordant_by_route_gap | 15 | 该药在 Micromedex 中**没有任何** food 相互作用条目 |
| not_comparable | 2 | 条目完全缺失（枸杞） |

**分级口径（先声明，再比较）。** Micromedex 的 Severity 只有 Major / Moderate / Minor 三档；
本文只作序数对应 **Major → HIGH、Moderate → MEDIUM、Minor → LOW**，不把两套分级当作等同：
Micromedex 的 Major 有其自己的定义，严重度与证据质量分轴，Mingmu 的 HIGH 也不是它的翻译。
比较所用的 Mingmu 级别是**病例级五轮多数**（`outputs/inscope31_full_multirun.jsonl` 的
`predicted_level`）；若改用确定性规则层（`level_before_arbiter`），ginkgo–warfarin 与
grapefruit–tacrolimus 在仲裁前为 MEDIUM，“两对分级相同”的读法就不成立（按规则层反而是
Micromedex 高一级，只有 ginger–rivaroxaban 仍低一级）。31 行中无 Minor 记录，故本表实际
只用到 Major/Moderate 两档。

**可做一致性统计的只有 Micromedex 有记录的 3 对（3 行；query_no 2、3、5）**：
一致 **3/3**（病例级多数口径下 2 对方向与分级相同，1 对方向一致但 Micromedex 分级低一档；
规则层口径见上）。
另有 5 对（6 行；姜 × 华法林同时出现在文献病例与登记范围两个子集）双方实体均可解析、
但 Micromedex 无该组合记录，属**覆盖缺失，不计入分母**。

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
> pairs (accessed 2026-12-08/09). Both entities resolved for 9 rows (8 distinct pairs). Of these,
> Micromedex lists a record for 3 rows (query_no 2, 3, 5), and all 3 are concordant (3/3; two
> identical in direction and tier under the case-level majority convention, with Major → HIGH
> and Moderate → MEDIUM treated as an ordinal alignment only, one concordant but graded one tier
> lower by Micromedex). The
> other 5 pairs (6 rows; ginger × warfarin occurs in both subsets) have no record and are not
> counted as a miss. The remaining 22 rows could not support an agreement statistic for three
> distinct reasons, which we report separately rather than as disagreements: no herb entry exists in the
> lexicon (5 pairs, e.g. spinach, kale, danshen, angelica, saffron); the drug has no food-interaction
> dimension at all in Micromedex (15 pairs, all involving clonidine, mannitol or isosorbide,
> each with zero food-interaction records); or no entry could be resolved for the herb/food at all
> (2 pairs, goji). We note one methodological finding: the two-drug lookup alone produces a
> false negative for grapefruit–tacrolimus because no plain "grapefruit" herb entry exists,
> whereas the tacrolimus monograph lists it as Major/Good under drug–food; food-table review of
> the drug monograph is therefore required, not optional. Absence from Micromedex is treated as
> a coverage fact and is never counted as a missed interaction.

引句中的 “identical” 只在病例级多数（或参考标准）口径下成立；规则层下 ginkgo–warfarin 与
grapefruit–tacrolimus 为 MEDIUM，不能读作与 Micromedex 同级（见 §2 分级口径）。

注意：上面引句中的 saffron × aspirin 一对，当时 Micromedex 查询用的是查询底稿预印的
safflower 一名（不同植物）；但 133 项词表审计直接查询 saffron，结果为 absent（0 候选），故 saffron 的"无条目"结论成立。
回复信与补充材料 S9.5 已按此口径写明。

## 5　对局限 (8) 的处置

现在的 (8) 说"无授权无法比较"。这句话**已不成立**，必须改写为：完成了 31 条（30 个不同组合）查询，
双方实体均可解析 8 对（9 行），其中 Micromedex 有记录 3 对、一致 3/3（病例级多数口径；
规则层下两对为 MEDIUM，见 §2），另 5 对（6 行）无记录属覆盖缺失、
不计入分母；其余 22 行因词表/药物维度/条目缺失不可比，并给出各自的分解。
仍然保留的诚实边界是：**覆盖面差异极大，不能据此声称优于 Micromedex**；
且本草药目录（133 条）中大部分在 Micromedex 无对应条目，双方覆盖的食物空间几乎不重叠。
