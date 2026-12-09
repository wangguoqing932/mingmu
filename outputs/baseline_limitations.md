# 基线局限披露：naive_rag 的"全 unknown"现象（审稿人防线文档）

> 日期：2026-10-09 ｜ 状态：Phase 5 计分后附录 ｜ 对应审稿风险：F2 稻草人质疑
> 结论先行：**naive_rag 的 0.0 准确率不是"模型不会"，而是证据语料中文题录块无实质内容所致的诚实拒答**。
> 论文叙事已据此校准：主要对比锚定 pure_llm（真实力对照），naive_rag/lightrag 数字标注语料版本，
> F2 摘要回填后需重测并更新表格。

## 1. 现象

naive_rag 基线（EvidenceStore 关键词检索 top-5 + LLM 仅基于证据回答）在 intval n=233 上
预测分布为 unknown 1165/1165（5 seeds 池化），准确率 0.0、漏警率 1.0。

## 2. 三步排除取证（按顺序执行）

| # | 假设 | 取证方法 | 结论 |
|---|---|---|---|
| 1 | LEVEL 解析失败（中文回答失配正则） | 人工复现 3 例，打印 raw response | **排除**：模型输出为规范 `LEVEL: unknown`，解析无失配 |
| 2 | 检索查询构造不当（整句 vs 实体词） | 检索查询改为实体词重跑全基线（2710 调用） | **排除**：分布不变（unknown 1165/1165） |
| 3 | 语料块内容无实质信息 | 人工复现枸杞子×华法林（检索命中最准的案例），打印完整 context | **确认**（见下） |

## 3. 根因证据（案例复现原文）

检索命中 5 条全部是 CNKI 相关文献，但 context 中每个 [EVn] 块的正文只有**标题重复两遍**：

```
[EV2] (Level C | 中国药物警戒 (CNKI 中文文献) | 2022; ...) 活血化瘀中药增强华法林抗凝作用及机制的研究进展
活血化瘀中药增强华法林抗凝作用及机制的研究进展     ← 正文 = 标题，无摘要无结论
```

模型回答（原文）：

> LEVEL: unknown
> REASON: 提供的证据片段仅泛泛涉及中药与华法林相互作用，未包含枸杞子与华法林相互作用的任何具体信息。

在"仅基于提供的证据回答"的 grounding 约束下，这是**正确行为**：证据里确实没有可分级的实质内容。

## 4. 与 F2 债的关系

中文语料（CNKI 62 + VIP 13 块）定格在题录级（DOI Crossref 0 命中，摘要未回填），
即 PLAN 遗留清单中的 **F2 摘要回填（66 薄块）**。full_system 不受此影响的原因：
其分级主要由规则引擎驱动（引文经双源核验），证据块仅用于置信度与报告佐证。

## 5. 论文叙事约束（Writer 必读）

1. **主对比锚定 pure_llm**（0.518 vs full_system 0.78）——这是无检索约束的真实力对照，不受语料内容影响。
2. naive_rag / lightrag 的数字**必须伴随语料版本声明**（"retrieved over a corpus whose Chinese
   literature chunks are bibliographic-record level, pending abstract backfill"）。
3. 禁止"全面占优/beats all baselines"措辞；naive_rag 结果定性为
   *"a grounded RAG baseline correctly refuses to grade when retrieved evidence lacks substantive
   content — a known failure mode of naive RAG over thin domain corpora"*。
4. **F2 回填后重测** naive_rag/lightrag 并更新表/图——届时本文件随之更新。
5. figure2 中 naive_rag 行解读注意：其 layer1 unknown_rate≈0.95 是"拒答倾向"的副产品，不得表述为
   "naive_rag 具备范围外拒识能力"。

## 6. 复现命令

```bash
# 三步取证的第 3 步（无 LLM 依赖的部分）：
./.venv/Scripts/python.exe -c "from mingmu_agent.evidence_store import EvidenceStore; s=EvidenceStore(); \
  hits=s.retrieve('枸杞子 华法林 药物相互作用', top_k=5); [print(h.evidence_id, '|', h.text[:120]) for h in hits]"
```
