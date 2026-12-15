# Supplementary S9. Comparison with commercial interaction resources (Micromedex 2.0 and Lexicomp)

**Resources.** Micromedex 2.0 (Merative), *Drug Interactions* module, accessed 2026-12-08 and 2026-12-09, using both the two-entity lookup and, where the herb or food had no lexicon entry, the drug monograph's drug–food table. Lexicomp Drug Interactions (Wolters Kluwer, through UpToDate) was queried on 2026-12-10 for the same items and is reported in S9.7.

**Scope.** All 31 items of the external series (7 literature cases + 24 registry-scope pairs; the latter carry a catalogue-derived reference, not externally verified), covering 30 distinct pairs. Each pair is reported with an explicit comparability verdict rather than pooled into a single agreement denominator, because most pairs cannot be answered by Micromedex for reasons that are coverage facts rather than disagreements.

## S9.1  Comparability of the 31 pairs

| Comparability verdict | n | Meaning |
|---|---|---|
| Concordant (same direction and tier) | 2 | Both systems list the pair; same direction and same tier. |
| Concordant, Micromedex one tier lower | 1 | Both systems list the pair; same direction, Micromedex grades one tier lower. |
| Pair absent though both entities exist | 6 | Both entities resolve in Micromedex, no record for this specific pair. (6 rows = 5 distinct pairs: ginger × warfarin appears in both subsets, rows 6 and 18.) |
| Herb/food absent from the interaction lexicon | 5 | The herb or food has no entry in the interaction lexicon. |
| Drug has no food-interaction dimension in Micromedex | 15 | The drug has zero food-interaction records in Micromedex, so no food pairing can be tested. |
| Not resolvable | 2 | No entry could be resolved for the herb/food at all. |
| **Total** | **31** | |

**Answerable in Micromedex (both entities resolve): 8 distinct pairs (9 rows).** Micromedex lists 3 pairs (3 rows; query_no 2, 3, 5), all 3 concordant (3/3); the other 5 pairs (6 rows; ginger × warfarin occurs in both subsets) have no record, not counted as a miss.

**Tier convention.** Micromedex Severity is a three-level ordinal (Major / Moderate / Minor), aligned to Mingmu's HIGH / MEDIUM / LOW as Major → HIGH, Moderate → MEDIUM and Minor → LOW; no Minor record occurs in the 31 rows, and the alignment is ordinal only, so the two scales are not equivalent. The Mingmu side of each verdict is the **case-level majority over the five 2026-10-22 runs**. At the deterministic rule layer ginkgo × warfarin and grapefruit × tacrolimus are **MEDIUM before arbitration**, so the two "same direction and tier" verdicts hold at the case level and at the reference level, not at the rule layer. Class-level records (warfarin's "Vitamin K foods", Major/Excellent) are shown in the Severity/Documentation columns but are not counted as a listed pair, because neither spinach nor kale has its own lexicon entry (§9.6).

## S9.2  Per-drug food-interaction coverage in Micromedex

The 15 pairs in the route-gap group all involve three drugs for which Micromedex models no food dimension at all:

| Drug | Food-interaction records in Micromedex | Pairs affected here |
|---|---|---|
| Clonidine | 0 | 6 (garlic, black tea, caffeine, green tea, celery, onion) |
| Mannitol | 0 | 6 (garlic, black tea, caffeine, green tea, celery, onion) |
| Isosorbide | 0 | 3 (black tea, caffeine, green tea) |

For contrast, the same module lists 14 food interactions for warfarin and 1 for aspirin (celery, against antiplatelet agents).

## S9.3  Methodological finding: the two-entity lookup alone yields a false negative

Grapefruit–tacrolimus returns **no record** from a two-entity lookup, because Micromedex has no plain "grapefruit" herb entry (only multi-ingredient grapefruit dietary-supplement products), yet the tacrolimus monograph lists the pair in its drug–food table as **Major / Good**. Every pair whose herb entry was missing was therefore re-checked against the drug monograph's food table.

## S9.4  What this comparison does and does not establish

- It establishes that the two systems **index almost disjoint food spaces**: Micromedex covers Western botanicals and does not index the Chinese diet–therapy catalogue used here.
- It does **not** establish comparative accuracy: the denominator (3 listed pairs, all concordant) is too small and too selected to support any performance claim in either direction.
- Absence from Micromedex is recorded as a coverage fact throughout and is **never** counted as a missed interaction.
- For the seven literature cases these results also serve as **external anchor status** (Supplement S11 §4): five of the seven items have at least one external anchor record for the provisional grade in Micromedex or Lexicomp; four are directionally concordant with the provisional HIGH grade (ginkgo × warfarin, ginger × rivaroxaban, grapefruit × tacrolimus, ginger × warfarin), one is discordant (turmeric × tacrolimus: Lexicomp lists no interaction of Risk Level A or greater) and two have no severity anchor (caffeine × dorzolamide, whose negative Lexicomp return is consistent with the O0 qualification and not counted as a severity anchor, and goji × warfarin).

## S9.5  Full per-pair table (31 rows)

| # | Pair (food × drug) | Route | Evidence type | Micromedex listing | Severity | Documentation | Comparability |
|---|---|---|---|---|---|---|---|
| 1 | caffeine × dorzolamide | topical ophthalmic | literature_case | no | — | — | Pair absent though both entities exist |
| 2 | ginkgo leaf × warfarin | systemic | literature_case | yes | Major | Good | Concordant (same direction and tier) |
| 3 | ginger × rivaroxaban | systemic | literature_case | yes | Moderate | Fair | Concordant, Micromedex one tier lower |
| 4 | goji (Lycium barbarum) × warfarin | systemic | literature_case | n/a | — | — | Not resolvable |
| 5 | grapefruit × tacrolimus | systemic | literature_case | yes | Major | Good | Concordant (same direction and tier) |
| 6 | ginger × warfarin | systemic | literature_case | no | — | — | Pair absent though both entities exist |
| 7 | turmeric × tacrolimus | systemic | literature_case | no | — | — | Pair absent though both entities exist |
| 8 | spinach × warfarin | systemic | registry_scope_pair | no | Major (class) | Excellent | Herb/food absent from the interaction lexicon |
| 9 | angelica root (Danggui) × aspirin | systemic | registry_scope_pair | no | — | — | Herb/food absent from the interaction lexicon |
| 10 | danshen (Salvia miltiorrhiza) × aspirin | systemic | registry_scope_pair | no | — | — | Herb/food absent from the interaction lexicon |
| 11 | garlic × clonidine (ophthalmic) | topical ophthalmic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 12 | garlic × mannitol | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 13 | goji (Lycium barbarum) × aspirin | systemic | registry_scope_pair | no | — | — | Not resolvable |
| 14 | black tea × clonidine (ophthalmic) | topical ophthalmic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 15 | black tea × isosorbide | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 16 | black tea × mannitol | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 17 | ginger × aspirin | systemic | registry_scope_pair | no | — | — | Pair absent though both entities exist |
| 18 | ginger × warfarin (registry-scope twin of row 6) | systemic | registry_scope_pair | no | — | — | Pair absent though both entities exist |
| 19 | turmeric × aspirin | systemic | registry_scope_pair | no | — | — | Pair absent though both entities exist |
| 20 | caffeine × clonidine (ophthalmic) | topical ophthalmic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 21 | caffeine × isosorbide | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 22 | caffeine × mannitol | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 23 | green tea × clonidine (ophthalmic) | topical ophthalmic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 24 | green tea × isosorbide | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 25 | green tea × mannitol | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 26 | celery × clonidine (ophthalmic) | topical ophthalmic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 27 | celery × mannitol | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 28 | saffron × aspirin | systemic | registry_scope_pair | no | — | — | Herb/food absent from the interaction lexicon |
| 29 | onion × clonidine (ophthalmic) | topical ophthalmic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 30 | onion × mannitol | systemic | registry_scope_pair | no | — | — | Drug has no food-interaction dimension in Micromedex |
| 31 | kale × warfarin | systemic | registry_scope_pair | no | Major (class) | Excellent | Herb/food absent from the interaction lexicon |

Pair names follow the frozen query sheet; the Mingmu level behind each verdict is the case-level majority over the five runs. For row 28, `saffron` was queried directly on 2026-12-10 and returned **No matching entry** (0 drugs resolved), while `aspirin` resolved normally in the same session as a positive control. An earlier pair-level lookup under the query sheet's preprinted name `safflower` (a different plant) is not the basis for this verdict. The per-pair sheet and the raw query records (per-drug food tables and verbatim entry summaries) are deposited with the release archive.

## S9.6  Food-lexicon coverage audit (all 133 catalogue items)

Each of the 133 food–herb items was looked up in the same Micromedex interaction lexicon (2026-12-09) by English common name, with a Latin-name fallback where a common name found nothing. Each returned candidate list was read in full and graded on the most conservative reading:

| Grade | Definition |
|---|---|
| **Whole-entity entry** | A standalone interaction entry naming the food itself (e.g. `Onion`, `Chicory`, `Kudzu`) |
| **Preparation only** | Only a plant-part or processed form is indexed (e.g. `Licorice Root`, `Fennel Seed`, `Clove Oil`, `Red Wine Extract`, `Maltsupex`, `Kelp-Tabs`) |
| **Combination only** | The item appears only inside a multi-ingredient product (e.g. `Ginger/Turmeric Extract`) |
| **No entry at all** | The interface returns "No matching entry.", or the hit is a literal string collision with an unrelated product |

String collisions were excluded: searching `kale` returns **Kaletra**, an antiretroviral; `mint` returns **Mintuss**, a cough preparation; `tea` returns **Tears Naturale**, an artificial-tear brand.

### Result

| Grade | n | % of 133 |
|---|---|---|
| Whole-entity entry | **6** | **4.51%** |
| Preparation only | 11 | 8.3% |
| Combination only | 16 | 12.0% |
| No entry at all (94 absent + 6 literal collisions) | 100 | 75.2% |

The six items with a standalone entry are onion, chicory, kudzu, honeysuckle, broccoli and Asian ginseng. Garlic is graded **preparation only** because the lexicon returns only branded garlic products and no standalone `Garlic` entry; the same reading was applied to kelp and malt.

### What this bounds

The catalogue cross the 62-drug ophthalmic registry defines 133 × 62 = **8,246 possible food–drug combinations**. Only 6 × 62 = **372** of them (**4.51%**) involve a food that is itself a whole-entity entry, and 33 × 62 = 2,046 (24.8%) a food with any indexable entry. This is the narrowest reading of what Micromedex can be asked, **not an upper bound**, because the drug-level food tables of S9.3 extend it; none of the pairs with a Micromedex record in S9.5 falls within the 372. About 95% of the 8,246 combinations (7,874) therefore lack a whole-entity food entry (127 of the 133 items, 95.5%; 100 of the 133, 75.2%, have no entry at all), which is why no agreement statistic could be computed over the full catalogue and why the 3-of-3 figure in S9.1 is reported only for the subset both systems can answer. The 473 pairs reachable by the Mingmu rule layer count graded pairs, not queryable ones, so the two figures are not like-for-like. The per-item audit file with the exact candidate strings returned is deposited with the release archive.

---

## S9.7  Second commercial resource: Lexicomp Drug Interactions (2026-12-10)

| Food/herb | Drug(s) tested | Both items resolved | Lexicomp result | Rating |
|---|---|---|---|---|
| ginkgo | warfarin | yes | Interaction listed | **D** |
| ginger | warfarin (literature case and registry twin), rivaroxaban, aspirin | yes | Interaction listed for each pair | **D** |
| turmeric | tacrolimus; aspirin | yes | No interaction ≥A for tacrolimus; interaction for aspirin | **D** for aspirin; — for tacrolimus |
| grapefruit juice | tacrolimus | yes | Interaction listed | **X** |
| caffeine | dorzolamide, clonidine, isosorbide, mannitol | yes | No interactions of Risk Level A or greater | — |
| garlic | clonidine, mannitol | yes | No interactions of Risk Level A or greater | — |
| green tea | clonidine, isosorbide, mannitol | yes | No interactions of Risk Level A or greater | — |
| celery | clonidine, mannitol | yes | No interactions of Risk Level A or greater | — |
| spinach | warfarin | no | No items found for this term | — |
| angelica | aspirin | no | No items found for this term | — |
| danshen | aspirin | no | No items found for this term | — |
| black tea | clonidine, isosorbide, mannitol | no | No items found for this term | — |
| goji | warfarin, aspirin | no | No items found (goji and lycium) | — |
| onion | clonidine, mannitol | no | No items found for this term | — |
| saffron | aspirin | no | No items found for this term | — |
| kale | warfarin | no | Hits were Kaletra and Kalexate (literal collisions) | — |

**Method.** All 31 items (30 distinct pairs) were entered separately and selected from the autocomplete list; a pair was counted as answerable only when **both** items resolved. Lexicomp's own ratings were recorded as displayed (A no known interaction, B no action needed, C monitor therapy, D consider therapy modification, X avoid combination) and were not mapped onto the Mingmu HIGH/MEDIUM/LOW scale. Only food–drug rows are counted.

**Discordance, defined.** A pair is **discordant** when Mingmu's case-level majority is **HIGH** and Lexicomp returns no interaction of Risk Level A or greater; a D or X rating against a Mingmu HIGH is concordant in direction. Of the 12 Lexicomp-negative pairs, 11 are Mingmu case-level MEDIUM and one is HIGH.

**Result.** Eighteen of the 30 distinct pairs were answerable. Six returned a warning-level rating — D for ginkgo–warfarin, ginger–warfarin, ginger–rivaroxaban, ginger–aspirin and turmeric–aspirin, and X for grapefruit–tacrolimus — and **all six are HIGH at the case-level majority** (per-case HIGH counts over the five runs: ginkgo–warfarin 4/5, ginger–rivaroxaban 4/5, ginger–aspirin 4/5, turmeric–aspirin 3/5, ginger–warfarin 5/5, grapefruit–tacrolimus 5/5; ginkgo–warfarin and grapefruit–tacrolimus are MEDIUM at the rule layer). The other 12 answerable pairs returned no interaction of Risk Level A or greater: 11 are MEDIUM at the case level (the ten catalogue-derived registry-scope pairs involving clonidine, mannitol and isosorbide, plus caffeine–dorzolamide, the disclosed non-interaction case) and the twelfth is turmeric–tacrolimus, the one discordant pair. Twelve of the 30 pairs were unanswerable because the food or herb was not indexed.

**Interpretation.** This is a **coverage and concordance check**, not an accuracy comparison. Lexicomp is answerable for more of the 30 pairs than Micromedex (18 versus 8 distinct pairs; Micromedex covers 9 of 31 rows and lists a record for only 3 of the 8), mainly because it indexes garlic, green tea and celery, but it still misses 12 of the 30. Absence from Lexicomp is not evidence that an interaction does not exist.

**Raw records** (deposited with the release archive under `docs/review_2026_12/`): `data_collection/C5_commercial_db_query_sheet_filled.csv` (per-pair sheet), `data_collection/micromedex_raw/queries_2026-12-08.jsonl` (Micromedex queries with per-drug food tables), `data_collection/micromedex_raw/food_lexicon_audit.csv` (133-item lexicon audit), `data_collection/micromedex_raw/saffron_query_2026-12-10.png` (saffron query screenshot) and `data_collection/lexicomp_7cases_2026-12-10.json` (Lexicomp queries).
