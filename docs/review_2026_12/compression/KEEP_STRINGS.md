# 压缩时不得删除的必需措辞

> 由 `scripts/extract_keep_strings.py` 从修订校验脚本的要求表生成。
> 每条都是某位审稿人要求的限定语；删掉即触发校验失败。

## `outputs/paper/sections/introduction.md`

当前 **771** 词 → 目标 **520** 词（需删 251 词，压缩至 67%）

| 不得删除的措辞 | 对应审稿要求 | 当前是否存在 |
|---|---|---|
| `ophthalmology-specialised` | R3-M18 narrowed novelty claim | ✓ |
| `Europe PMC` | R3-M18 multi-database search | ✓ |
| `Crossref` | R3-M18 multi-database search | ✓ |

## `outputs/paper/sections/methods.md`

当前 **2663** 词 → 目标 **1900** 词（需删 763 词，压缩至 71%）

| 不得删除的措辞 | 对应审稿要求 | 当前是否存在 |
|---|---|---|
| `bibliographic` | R1-4 Chinese corpus is metadata-level | ✓ |
| `wilson` | R2-3 small-sample intervals | ✓ |
| `provisional` | reference standard is provisional | ✓ |
| `food-disease` | R3-M6 IOP-physiology rules distinguished from FDI | ✓ |
| `2.5.1` | R1-2 reference-standard construction in Methods | ✓ |
| `decide-ai` | R1-2 DECIDE-AI alignment | ✓ |
| `revision authority` | R2-5 / R3-M10 arbiter description | ✓ |
| `473` | R1-10 / R2-4 coverage | ✓ |
| `8,246` | R1-10 / R2-4 coverage | ✓ |
| `35 of 133` | R2-4 flag coverage | ✓ |
| `grade d` | R2-1 green-tea evidence downgrade | ✓ |
| `murine` | R2-1 green-tea murine study | ✓ |
| `cell-culture` | R2-1 green-tea cell study | ✓ |
| `route` | R3-M5 administration route | ✓ |
| `oral` | R3-M5 oral vs topical | ✓ |
| `evidence strength` | R3-M7 severity != evidence strength | ✓ |
| `no seniority` | R3-M12 panel qualification gap | ✓ |
| `author referral` | R3-M12 recruitment process | ✓ |

## `outputs/paper/sections/results.md`

当前 **3012** 词 → 目标 **2050** 词（需删 962 词，压缩至 68%）

| 不得删除的措辞 | 对应审稿要求 | 当前是否存在 |
|---|---|---|
| `three under-warnings` | R2-8 corrected under-warning count | ✓ |
| `0.806` | R2-8 corrected per-run floor | ✓ |
| `0.458` | R1-7 ECE decomposition | ✓ |
| `catalogue-derived reference` | R1-3 reference provenance | ✓ |
| `not externally verified` | R1-3 reference provenance | ✓ |
| `by construction` | R2-6 component-test framing | ✓ |
| `asymmetric` | R1-5 fairness caveat | ✓ |
| `not deployed` | R1-6/R1-8 calibration not deployed | ✓ |
| `remediation` | R2-3/R3-M3 turmeric is a development case | ✓ |
| `unevaluated` | R2-4 unflagged pairs are unevaluated | ✓ |
| `155/155` | R1-9 decoupling proof | ✓ |
| `every one of the 15` | R2-5 arbiter harm on catalogue pairs | ✓ |
| `1 of the 7` | R2-2/R3-M13 clinician sensitivity analysis | ✓ |
| `wilson` | R2-3 small-sample interval | ✓ |
| `absence of` | R3-M8 label absence != absence of interaction | ✓ |
| `limitation` | R1-12 limitation cross-reference | ✓ |

## `outputs/paper/sections/discussion.md`

当前 **1547** 词 → 目标 **1000** 词（需删 547 词，压缩至 65%）

| 不得删除的措辞 | 对应审稿要求 | 当前是否存在 |
|---|---|---|
| `lexicomp` | R3-M17 commercial databases named | ✓ |
| `adjudicat` | R2-2/R3-M2 no adjudicated standard | ✓ |
| `independent external` | R3-M1 no independent cohort | ✓ |
| `deployable default` | R3-M10 rule-only as default | ✓ |
| `5.7%` | R3-M11 coverage implication | ✓ |
| `bibliographic` | R1-4 corpus cap | ✓ |
| `not deployed` | R1-8 calibration not deployed | ✓ |
| `0.458` | R1-7 ECE decomposition | ✓ |
| `asymmetric` | R1-5 fairness caveat | ✓ |

## `outputs/paper/figure_legends.md`

当前 **1319** 词 → 目标 **900** 词（需删 419 词，压缩至 68%）

| 不得删除的措辞 | 对应审稿要求 | 当前是否存在 |
|---|---|---|
| `figure1_` | R2-8 file mapping | ✓ |
| `figure5_` | R2-8 file mapping | ✓ |
| `0.806` | R2-8 corrected per-run floor | ✓ |
| `catalogue-derived` | R1-3 provenance in legends | ✓ |

## 全文合计

- 五个分节文件当前 **9312** 词，目标 **6370** 词
- 需净删 **2942** 词（约 32%）

## 压缩纪律

1. **只删冗余，不删限定语。** 上表每条措辞必须原样保留。
2. **不删数字。** 任何数字（尤其 0.914 / 0.875 / 0.680 / 0.458 / 473 / 8,246 / 155/155）都不得改动或删除。
3. **不删审稿编号指向的内容。** 若某段是为回应某条意见新增的，压缩可以改句式，不能删论点。
4. **优先删这些**：重复的论证（同一结论在不同段落出现）、过程性叙述（“we then asked whether…”）、
   已在表中给出的数字的文字复述、修饰性从句、可合并的相邻短句。
5. **保留结构**：`##` / `###` 标题层级与顺序不变，装配脚本依赖它们。
6. **改完必须能装配**：`##` 标题与 `[POOL-` 标记不得破坏。

