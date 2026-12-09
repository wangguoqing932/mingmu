# nature-polishing 修改对照清单（2026-10-28）

- 润色对象：`manuscript.en.md`（v2.4 英文终稿，2026-10-22 18:26 版）
- 产出：`manuscript.en.polished.md`（**原件未动**，润色在独立副本上）
- 共 **36 处**修改，全部为语言层；**所有数字、校准表述、限定语、章节结构、引文、图表层零改动**（程序断言校验通过）
- 修改动机 = Frontiers Initial Validation 退回原因："the English language … needs improving"

## 一、修改类型分布

| 类型 | 处数 | 说明 |
|---|---|---|
| 逗号拼接句（comma splice）改分号/冒号/拆句 | 10 | 英文学术写作硬伤，Frontiers 语言退回的最典型病灶 |
| 超长句拆分（>40 词） | 6 | 每句一个主张 |
| 悬垂/错位结构修复 | 5 | 分词悬垂、"Unlike X, there is…" 主语错位等 |
| 同位语链条理顺 | 6 | "…, the registry-scope pairs, which…" 连环同位语改分号 |
| 用词/搭配微调 | 5 | "was complete"→"held without exception" 等 |
| 标点/格式一致性 | 3 | specificity 1.0→1.00、missing comma、artefact 拼写统一 |
| 主谓一致修复 | 1 | "reference … carry"→"carries"（语法硬伤） |

## 二、代表性修改前后对照（8 例）

**1.（§1 首段，最重的一处）** 悬垂比较 + 逗号拼接 + 动词误用三连：
- 原：`…patients … eat, drink and supplement like everyone else, in China against a backdrop in which… Unlike a short antibiotic course, there is no natural window… Guidance exists only in fragments, a label warning…, a case report…, and no ophthalmology-specific tool couples…`
- 改：`…eat, drink and take supplements like everyone else. In China, this co-exposure unfolds against a backdrop in which… Unlike a short antibiotic course, the exposure has no natural pause window…; co-exposure is chronic, unmonitored and invisible…. Guidance exists only in fragments: a label warning…, a case report…. No ophthalmology-specific tool couples those fragments to the drops a patient actually uses.`
- 为什么：`Unlike a short antibiotic course, there is…` 主语错位；三句连排逗号拼接；`supplement` 作动词生硬。

**2.（§1 第二段）** 一句三主张：
- 原：`…returned a specific risk grade in 51.5% of predictions, 39.7% HIGH or MEDIUM and 11.8% outright LOW, the most dangerous output in screening because a LOW reads to a clinician as "evaluated, no concern".`
- 改：`…in 51.5% of predictions: 39.7% HIGH or MEDIUM and 11.8% outright LOW. The LOW is the most dangerous output in screening, because it reads to a clinician as "evaluated, no concern".`

**3.（§3.2）** 逗号拼接：
- 原：`A trivial system answering UNKNOWN unconditionally would score the same, this certifies that…`
- 改：`…would score the same; this result certifies that…`

**4.（§3.4 结尾）** 独立主格生造：
- 原：`…; the LLM's role being explanatory rather than decisive is what makes every output auditable.`
- 改：`…; because the LLM's role is explanatory rather than decisive, every output remains auditable.`

**5.（§3.8 残余失败）** 三连拼接：
- 原：`Per run the arbiter changes 4–7 of 31 verdicts, and across the series it changes the rule level in 26/155 predictions (16.8%; Figure 3), this instability, not rule coverage, sets the per-run spread…`
- 改：`Per run the arbiter changes 4–7 of 31 verdicts; across the series it changes the rule level in 26/155 predictions (16.8%; Figure 3). This instability, not rule coverage, sets the per-run spread…`

**6.（§4 首段）** 硬伤标点（逗号前带空格+断行）+ "were complete" 搭配：
- 原：`Two safety-critical behaviours , refusing out-of-scope queries and staying silent on negative controls, were complete on real literature data…`
- 改：`Two safety-critical behaviours, refusing out-of-scope queries and staying silent on negative controls, held without exception on real literature data…`
- 说明：`held without exception` 仍完整表达 100% 口径，只是符合英语搭配。

**7.（§4 架构段）** `as what it is reliable at` 生硬：
- 原：`Our architecture therefore treats the LLM as what it is reliable at, assembling evidence, …, and records the corridor's own two-directional footprint rather than tuning it away.`
- 改：`Our architecture therefore confines the LLM to what it is reliable at: assembling evidence, … and reviewing rule-backed verdicts inside a bounded ±1 corridor with an escalation floor. The corridor's own two-directional footprint is recorded rather than tuned away.`

**8.（§4 局限 2）** 生造词 "seven-less"：
- 原：`…returned UNKNOWN on 24/31, which are exactly those seven-less registry pairs.`
- 改：`…returned UNKNOWN on 24/31, which are exactly the registry-scope pairs.`

## 三、全部 36 处位置索引

| # | 节 | 类型 |
|---|---|---|
| E34 | Abstract | 加逗号（With seven cases, …） |
| E35 | Abstract | gave→delivered；catalogue-consistent 加连字符 |
| E1 | §1¶1 | 三连修复（见对照 1） |
| E2 | §1¶2 | 拆句（见对照 2） |
| E3 | §1¶3 | 贡献列表改括号 |
| E4 | §2.1 | 悬垂 followed by 改并列从句 |
| E5 | §2.2 | 插入语改分号+we disclose |
| E6 | §2.4 | query is emitted→its verdict is emitted |
| E7 | §2.6 | n=… 括号化；[3] 紧跟 McNemar tests |
| E8 | §2.7 | 同位语链改分号 |
| E9 | §2.9 | artifact→artefact（全文统一英式拼写） |
| E10 | §3.1 | 同位语改分号+并列 |
| E11 | §3.1 | 87.6% 后加逗号；baselines 前加 the |
| E12 | §3.2 | 拼接改分号（见对照 3） |
| E13 | §3.3 | specificity 1.0→1.00；keyword 1.0→100%（格式统一） |
| E14 | §3.3 | Combined with 悬垂改 Taken together with, these results show |
| E15 | §3.4 | 独立主格改 because 从句（见对照 4） |
| E16 | §3.5 | excluding it 加逗号；so 改分号 |
| E17 | §3.8 | 拼接改分号 |
| E18 | §3.8 | 拼接改分号 |
| E19 | §3.8 | Pooled 后加逗号；指标列改 with 并列 |
| E20 | §3.8 | 同位语尾巴改分号独立句 |
| E21 | §3.8 | 50 词长句拆两句 |
| E22 | §3.8 | 三连拼接改分号+新句（见对照 5） |
| E23 | §3.8 | 同位语改分号 |
| E24 | §3.9 | could reveal→could then reveal；and 改分号 |
| E39 | §3.9 | carry→carries（主谓一致） |
| E25 | §4¶1 | 硬伤标点+搭配（见对照 6） |
| E26 | §4¶1 | 55 词长句拆分 |
| E27 | §4 | 拼接改冒号+新句 |
| E28 | §4 | treats…at 改 confines…to（见对照 7） |
| E29 | §4 | forced by data, when 改分号；迭代列表改括号 |
| E30 | §4 | 拼接改分号 |
| E31 | §4 | seven-less 删除（见对照 8） |
| E32 | §4 | evaluation geometry→evaluation design（去生造词） |
| E33 | §5 结论 | 同位语+was complete 同对照 6 的改法 |

## 四、刻意不改的东西（审阅时请重点核对这些没被动过）

1. **全部 954 个数字 token 值零变化**（程序比对：仅 3 处标点跟随变化 + 2 处格式统一 1.0→1.00/100%）
2. **全部校准/限定表述逐字保留**：cannot support a comparative claim / reference standard remains provisional / design conformance, not validation / claim no superiority on it / not an external accuracy estimate / we treat this as input to catalogue review, not validation / for research use only / preregistration was skipped by author decision / 升降级底线表述
3. 图 1–5 图注、表 1–6 引用、参考文献 [1]–[7]、附录 A：一字未动
4. 标题、作者、摘要结构（Background/Methods/Results/Conclusions）：未动
5. em dash：正文本来就 0 个，润色后仍 0 个
6. 中文稿 `manuscript.md` 未动（英文润色不改变语义，中文镜像无需同步；如需我可以再做一轮 CN 对齐检查）
