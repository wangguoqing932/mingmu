# 期刊推荐分析（Writer 7_9 前置 · 2026-10-09）

> 方法说明：med-journal-matchmaker 工具的通用库返回无领域区分度（前 8 名均为
> Nat Med/Lancet 级综合大刊），以下为基于论文真实画像的领域人工分析。
> 画像：方法学系统论文（CDSS）+ 回顾性文献验证；无临床结局数据、无前瞻部署；
> 强项=首创 niche（PubMed 三族检索 0 竞品）、安全行为满分（拒识/特异度双 100%）、
> 四语义诚实评估几何、全程可溯源、开放失败记录（撤回+安全修复入文）；
> 弱项=外部病例系列 n=8、一致性检验自编、中文语料题录级、专家标注进行中、单 LLM 厂商。

## 第一梯队（主推：IF 4–7，方法学读者，命中率最高）

| 期刊 | IF | 契合点 | 注意 |
|---|---|---|---|
| **JAMIA**（牛津，OA） | ~4.5–6 | 健康信息学旗舰；CDSS+评估方法学论文标准发表地；"四语义评估几何"正是其审稿人欣赏的诚实方法论；开放失败记录在该刊有先例 | 需按 IMRaD+信息学审稿清单微调；OA 版面费 |
| **International Journal of Medical Informatics**（Elsevier） | ~4–5 | 系统论文+严谨评估设计定位精准；规则/图/LLM 混合架构有先例 | 强调可复现性与审计链是加分 |
| **Artificial Intelligence in Medicine**（Elsevier） | ~5–6 | "规则拥有分级权、LLM 只解释"的分工论证+安全硬底线正对其 scope | 需补一段与 AI 医学方法学文献的关系 |

## 第二梯队（IF 2.5–4，高命中概率，快速发表）

| 期刊 | IF | 契合点 | 注意 |
|---|---|---|---|
| **JMIR AI / JMIR Medical Informatics** | ~3–4 | LLM 医疗工具积极接收；评审快 | OA 费用；IF 每年波动 |
| **BMC Medical Informatics and Decision Making** | ~3 | 诚实限制报告在该刊文化中受欢迎；OA | 影响力中等 |
| **Journal of Medical Systems** | ~3–4 | CDSS 系统论文常规发表地，稳 | 质量参差，读者面略窄 |

## 眼科领域梯队（IF 2–4，领域读者精准）

- **Clinical Ophthalmology**（Dove，IF ~2.5-3）：青光眼药学管理论文有版面
- **BMC Ophthalmology**（IF ~2）：领域覆盖，OA
- **Frontiers in Medicine (Ophthalmology)**（IF ~3）：范围合适

## 冲刺梯队（不建议首轮）

- **npj Digital Medicine**（IF ~12-15）：通常要求前瞻性临床验证或重大方法学突破；
  当前 n=8 外部系列 + 专家标注未完成 → 高 desk-reject 风险。**若 C4 专家面板完成
  且 inscope 增容后**，可作为升级投稿目标。

## 推荐策略

1. **首轮：JAMIA**（方法学受众最对口；四语义设计+开放失败记录是差异化卖点）
2. 备选：IJMI → Artif Intell Med → JMIR AI（按审稿意见阶梯下移）
3. 投稿材料：TRIPOD+AI/DECIDE-AI 清单（方法已对齐）、数据可用性声明
   （仓库+冻结产物）、检索方案补充材料、COI 声明
4. 投稿前动作：C4 专家（若达成→Branch A 升级+figure3）；inscope 逐条挂源文献
   PMID；更新检索方案重跑日期
