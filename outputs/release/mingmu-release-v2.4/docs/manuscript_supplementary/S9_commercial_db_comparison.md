# S9  Comparison with a commercial interaction database (Micromedex 2.0)

**Database.** Micromedex 2.0 (Merative), *Drug Interactions* module, accessed 2026-12-08 and 2026-12-09. Both the two-entity lookup and, where the herb or food had no lexicon entry, the drug monograph's drug–food table were used.

**Scope.** All 31 external-validation pairs (7 literature cases + 24 registry-scope pairs). Each pair is reported with an explicit comparability verdict rather than being pooled into a single agreement denominator, because most pairs cannot be answered by Micromedex for reasons that are coverage facts rather than disagreements.

## S9.1  Comparability of the 31 pairs

| Comparability verdict | n | Meaning |
|---|---|---|
| Concordant (same direction and tier) | 2 | Both systems list the pair; same direction and same tier. |
| Concordant, Micromedex one tier lower | 1 | Both systems list the pair; same direction, Micromedex grades one tier lower. |
| Pair absent though both entities exist | 6 | Both entities resolve in Micromedex, no record for this specific pair. |
| Herb/food absent from the interaction lexicon | 5 | The herb or food has no entry in the interaction lexicon. |
| Drug has no food-interaction dimension in Micromedex | 15 | The drug has zero food-interaction records in Micromedex, so no food pairing can be tested. |
| Not resolvable | 2 | No entry could be resolved for the herb/food at all. |
| **Total** | **31** | |

**Answerable by both systems: 9 of 31. Agreement among those: 3/9 (2 identical in direction and tier, 1 concordant with Micromedex one tier lower).**

Class-level records (warfarin's "Vitamin K foods", Major/Excellent) are shown in the Severity/Documentation columns for transparency but are not counted as a listed pair, because neither spinach nor kale has its own lexicon entry (§9.6).

## S9.2  Per-drug food-interaction coverage in Micromedex

The 15 pairs in the route-gap group all involve three drugs for which Micromedex models no food dimension at all:

| Drug | Food-interaction records in Micromedex | Pairs affected here |
|---|---|---|
| Clonidine | 0 | 6 (garlic, black tea, caffeine, green tea, celery, onion) |
| Mannitol | 0 | 6 (garlic, black tea, caffeine, green tea, celery, onion) |
| Isosorbide | 0 | 3 (black tea, caffeine, green tea) |

For contrast, the same module lists 14 food interactions for warfarin and 1 for aspirin (celery, against antiplatelet agents). The reference drugs of interest to this study therefore differ by orders of magnitude in food-interaction coverage, which is a property of the database, not of the pairs.

## S9.3  Methodological finding: the two-entity lookup alone yields a false negative

Grapefruit–tacrolimus returns **no record** from a two-entity lookup, because Micromedex has no plain "grapefruit" herb entry (only multi-ingredient grapefruit dietary-supplement products). The tacrolimus monograph nevertheless lists the pair in its drug–food table as **Major / Good**. A comparison that consulted only the two-entity lookup would therefore have recorded a false negative for this pair. Every pair whose herb entry was missing was re-checked against the drug monograph's food table for this reason.

## S9.4  What this comparison does and does not establish

- It establishes that the two systems **index almost disjoint food spaces**: Micromedex covers Western botanicals and does not index the Chinese diet–therapy catalogue used here, so a large majority of the 133-item food catalogue has no Micromedex counterpart at all.
- It does **not** establish comparative accuracy. With 9 answerable pairs and 3 concordant, the denominator is too small and too selected to support any performance claim in either direction.
- Absence from Micromedex is recorded as a coverage fact throughout and is **never** counted as a missed interaction. Lexicomp (Lexidrug) and Natural Medicines were not accessed.

## S9.5  Full per-pair table (31 rows)

| # | Pair (food × drug) | Route | Evidence type | Micromedex listing | Severity | Documentation | Comparability |
|---|---|---|---|---|---|---|---|
| 1 | 咖啡 × 多佐胺 | topical ophthalmic | literature_case | no | — | — | Pair absent though both entities exist |
| 2 | 银杏叶 × 华法林 | systemic | literature_case | yes | Major | Good | Concordant (same direction and tier) |
| 3 | 姜 × 利伐沙班 | systemic | literature_case | yes | Moderate | Fair | Concordant, Micromedex one tier lower |
| 4 | 枸杞子 × 华法林 | systemic | literature_case | n/a | — | — | Not resolvable |
| 5 | grapefruit × tacrolimus | systemic | literature_case | yes | Major | Good | Concordant (same direction and tier) |
| 6 | ginger × warfarin | systemic | literature_case | no | — | — | Pair absent though both entities exist |
| 7 | turmeric × tacrolimus | systemic | literature_case | no | — | — | Pair absent though both entities exist |
| 8 | 菠菜 × 华法林 | systemic | registry_scope_pair | no | Major (class) | Excellent | Herb/food absent from the interaction lexicon |
| 9 | 当归 × 阿司匹林 | systemic | registry_scope_pair | no | — | — | Herb/food absent from the interaction lexicon |
| 10 | 丹参 × 阿司匹林 | systemic | registry_scope_pair | no | — | — | Herb/food absent from the interaction lexicon |
| 11 | 大蒜 × 可乐定(眼部) | topical ophthalmic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 12 | 大蒜 × 甘露醇 | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 13 | 枸杞子 × 阿司匹林 | systemic | registry_scope_pair | no | — | — | Not resolvable |
| 14 | 红茶 × 可乐定(眼部) | topical ophthalmic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 15 | 红茶 × 异山梨醇 | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 16 | 红茶 × 甘露醇 | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 17 | 姜 × 阿司匹林 | systemic | registry_scope_pair | no | — | — | Pair absent though both entities exist |
| 18 | 姜 × 华法林 | systemic | registry_scope_pair | no | — | — | Pair absent though both entities exist |
| 19 | 姜黄 × 阿司匹林 | systemic | registry_scope_pair | no | — | — | Pair absent though both entities exist |
| 20 | 咖啡 × 可乐定(眼部) | topical ophthalmic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 21 | 咖啡 × 异山梨醇 | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 22 | 咖啡 × 甘露醇 | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 23 | 绿茶 × 可乐定(眼部) | topical ophthalmic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 24 | 绿茶 × 异山梨醇 | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 25 | 绿茶 × 甘露醇 | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 26 | 芹菜 × 可乐定(眼部) | topical ophthalmic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 27 | 芹菜 × 甘露醇 | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 28 | 西红花 × 阿司匹林 | systemic | registry_scope_pair | no | — | — | Herb/food absent from the interaction lexicon |
| 29 | 洋葱 × 可乐定(眼部) | topical ophthalmic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 30 | 洋葱 × 甘露醇 | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 31 | 羽衣甘蓝 × 华法林 | systemic | registry_scope_pair | no | Major (class) | Excellent | Herb/food absent from the interaction lexicon |

**Raw query records**, including per-drug food tables and verbatim entry summaries, are held in `data_collection/micromedex_raw/queries_2026-12-08.jsonl`; the machine-readable per-pair sheet is `data_collection/C5_commercial_db_query_sheet_filled.csv`.

## S9.6  Food-lexicon coverage audit (all 133 catalogue items)

Sections S9.1–S9.5 compare 31 pre-specified pairs. To test whether that comparison could
ever have been larger, we separately audited **the entire 133-item food–herb catalogue**
against the same Micromedex interaction lexicon (2026-12-09), using each item's English
common name with a Latin-name fallback where a common name found nothing.

### Method

Each item was typed into the *Find a drug* field and the returned candidate list was read
in full. Candidates were then graded on a four-level scale, with the **most conservative
reading** applied throughout:

| Grade | Definition |
|---|---|
| **Whole-entity entry** | A standalone interaction entry naming the food itself (e.g. `Onion`, `Chicory`, `Kudzu`) |
| **Preparation only** | Only a plant-part or processed form is indexed (e.g. `Licorice Root`, `Fennel Seed`, `Clove Oil`, `Red Wine Extract`, `Maltsupex`, `Kelp-Tabs`) |
| **Combination only** | The item appears only inside a multi-ingredient product (e.g. `Ginger/Turmeric Extract`) |
| **Not indexed** | The interface returns "No matching entry.", or the hit is a literal string collision with an unrelated product |

The last category deserves emphasis because it is a trap. Searching `kale` returns
**Kaletra**, an antiretroviral; searching `mint` returns **Mintuss**, a cough preparation;
searching `tea` returns **Tears Naturale**, an artificial-tear brand. None of these is a
coverage of the food. They were excluded, and the raw candidate strings are retained in the
audit file so the classification can be rechecked.

### Result

| Grade | n | % of 133 |
|---|---|---|
| Whole-entity entry | **7** | **5.26%** |
| Preparation only | 10 | 7.5% |
| Combination only | 16 | 12.0% |
| Not indexed (including 6 literal collisions) | 100 | 75.2% |

The seven items with a standalone entry are: onion, chicory, kudzu, honeysuckle, broccoli,
Asian ginseng and garlic (Chinese names: 洋葱、菊苣、葛根、金银花、西兰花、人参、大蒜).

### What this bounds

The catalogue cross the 62-drug ophthalmic registry defines 133 × 62 = **8,246 possible
food–drug combinations**. The Micromedex lexicon can represent at most 7 × 62 = **434** of
them — **5.26%** — and even that is an upper bound, because a whole-entity entry does not
imply a food-interaction record. By comparison, the same registry's own reachability
analysis reports 473 of 8,246 combinations as reachable by the Mingmu rule layer, so the
two systems are not two measurements of one space: they occupy largely different spaces.

This is a **coverage** result, not an **accuracy** result. It says nothing about whether
Micromedex is right or wrong about any pair; it says that for about 95% of this catalogue no
comparison is even expressible. That is why no agreement statistic could be computed over
the full catalogue and why the 3/9 figure in S9.1 is reported only for the subset both
systems can answer.

*Per-item audit file: `data_collection/micromedex_raw/food_lexicon_audit.csv` (133 rows,
one per catalogue item, with the exact candidate strings returned).*
