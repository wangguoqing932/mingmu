"""safety_agent — 明目三层筛查编排器（规则引擎 → 风险制导检索 → LLM 仲裁）。

流水线（PLAN.md §2）::

    用户输入 (entity_a + entity_b + 患者因素)
      → normalize（名称 → 注册表规范记录）
      → 规则引擎（risk_rules.match_rules，YAML 驱动）
      → 风险制导检索（EvidenceStore 等级加权 + LightRAG 可选增强）
      → 证据压缩（top-k + 字符上限）
      → LLM 仲裁（可选；tiered 模式仅在有规则信号时调用）
      → 结构化报告（report.build_report）+ 置信度混合（rules + 证据）

仲裁器可上调/下调一级（high 不下调至 low 以下，unknown 表示证据不足）；
仲裁失败静默降级为纯规则输出，并在 metadata 标注。
"""
from __future__ import annotations

import hashlib
import json
import re
import threading
import time
from dataclasses import dataclass
from pathlib import Path

from .evidence_store import EvidenceStore
from .normalize import resolve_entity_a, resolve_entity_b
from .report import build_report
from .risk_rules import RISK_ORDER, SEVERITY_ORDER, assess, load_rules, match_rules
from .schemas import (
    EntityA,
    EntityB,
    EvidenceChunk,
    RiskAssessment,
    RiskLevel,
    SafetyReport,
)

_PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 仲裁器输出 JSON 解析容错（允许模型包裹 ```json 等）
_JSON_RE = re.compile(r"\{.*\}", re.DOTALL)

# LightRAG 查询串行化（与 run_phase5_eval.LIGHTRAG_LOCK 同理：内部 async 锁不保证跨线程安全）
_LIGHTRAG_LOCK = threading.Lock()
# 图检索结果 memo：{sha256(query): {"text": str, "mode": str}}。
# mode 记录该次上下文实际由哪种检索模式产生（hybrid/local/global/mix = 图检索；
# naive = 纯向量回退）——只有图检索块才允许计入 n_kg_evidence。
_KG_MEMO: dict = {}
_KG_MEMO_LOCK = threading.Lock()

# LightRAG 中真正走知识图谱的检索模式；naive 是纯向量回退，不能标成 knowledge_graph。
_GRAPH_RETRIEVAL_MODES = {"local", "global", "hybrid", "mix"}


def _cached_retrieval_mode(rec: dict) -> str:
    """旧缓存没有 mode 字段时的保守判定：只有文本里确实出现图数据段才认作图检索。

    不能默认成 hybrid——naive 回退的纯文本块一旦被认作图检索，就会虚增
    n_kg_evidence（MERGE-06）。无法证明是图检索的旧条目按 unknown 处理（不计入）。
    """
    mode = str(rec.get("mode") or "").strip().lower()
    if mode:
        return mode
    text = str(rec.get("text") or "")
    if "Knowledge Graph Data (Entity)" in text or "Knowledge Graph Data (Relationship)" in text:
        return "hybrid"
    return "unknown"


@dataclass
class SafetyAgentConfig:
    """编排配置（app/streamlit_app.py 契约）。"""

    use_lightrag: bool = True
    use_llm_arbiter: bool = False  # 默认 rule-only（与评估结论一致）；仲裁器为 opt-in
    tiered_arbiter: bool = True   # True: 仅当存在规则信号时调用仲裁器（省调用、降噪）
    top_k_evidence: int = 5
    kg_evidence_quota: int = 2    # v2.4：top-k 中保留给 LightRAG 图检索块的配额（0=回退纯证据库）
    kg_cache_path: str | None = None  # v2.4：图检索结果落盘缓存（jsonl：k=sha256(query)），跨进程复用
    context_char_limit: int = 6000
    rules_path: str | None = None  # 缺省 <project_root>/configs/rules.yaml


# FDI 域原生仲裁提示词（全新撰写，仅依赖传入的规则信号与证据，禁止编造）
# v2.2（2026-10-09）：增设升级硬底线——患者因素支持的规则 high 不得降级（安全优先，
# 仲裁器只在证据明确矛盾时复核，不允许乐观偏置；代码层同步强制，见 _run_arbiter）
_ARBITER_SYSTEM = (
    "你是青光眼及眼科药物治疗背景下的食物-药物相互作用（FDI）仲裁器。"
    "输入包括：食物与药物条目、规则引擎已命中的信号、以及检索到的证据片段。"
    "你的职责：在规则信号与证据的基础上做最终分级复核。"
    "规则：1) 只能基于给出的证据与药理常识推理，不得虚构文献或机制；"
    "2) 输出必须是单个 JSON 对象，字段："
    '{"risk_level": "high|medium|low|unknown", '
    '"rationale": "一句话机制依据", "recommendation": "一句可执行建议"}；'
    "3) risk_level 只能相对规则最高级上调或下调一级，或在该证据互相矛盾/不足时给 unknown；"
    "4) rationale 中引用证据时使用 [EVn] 编号；"
    "5) 升级硬底线：仅当输入标注【升级硬底线】适用（规则 high 由患者/人群因素升级支持）时，"
    "不得下调分级；即使 rationale 引用了 [EVn] 反证也不得下调（代码层无条件拦截降级）；"
    "本安全优先系统宁可过警，不可漏警。"
)

# 筛查系统版本（Methods 披露用）。v2.4（2026-10-22）：修复图检索块被 top-k 截断、
# 从未进入仲裁上下文的集成缺陷（PROJECT_VS_PAPER_AUDIT），改为配额合并并全量重评。
SYSTEM_VERSION = "mingmu-screening v2.4 (KG-integrated retrieval + arbiter escalation floor)"


def _arbiter_user_prompt(
    entity_a: EntityA,
    entity_b: EntityB,
    assessment: RiskAssessment,
    context: str,
    patient_factors: list[str],
    escalation_backed_high: bool = False,
) -> str:
    sig_lines = [
        f"- [{s.risk_level.value}] {s.rule_id} ({s.risk_type}): {s.rationale}"
        for s in assessment.signals
    ] or ["- （无规则信号）"]
    return (
        f"【食物】{entity_a.primary_name} (id={entity_a.entity_a_id}, flags={entity_a.flags})\n"
        f"【药物】{entity_b.generic_name} (id={entity_b.entity_b_id}, flags={entity_b.flags})\n"
        f"【患者/人群因素】{patient_factors or '无'}\n"
        f"【规则引擎信号】\n" + "\n".join(sig_lines) + "\n"
        f"【规则引擎当前分级】{assessment.risk_level.value} (confidence={assessment.confidence_score:.2f})\n"
        f"【升级硬底线】"
        f"{'适用（规则 high 由患者/人群因素升级支持，不得下调）' if escalation_backed_high else '不适用'}\n"
        f"【证据片段】\n{context or '（无检索证据）'}\n\n"
        "请输出最终分级 JSON。"
    )


class SafetyAgent:
    """三层混合筛查 agent。"""

    def __init__(
        self,
        evidence_store: EvidenceStore | None = None,
        lightrag=None,  # LightRAGAdapter | None
        llm_client=None,  # LLMClient | DualLLMClient
        config: SafetyAgentConfig | None = None,
    ) -> None:
        self.store = evidence_store or EvidenceStore()
        self.lightrag = lightrag
        self.config = config or SafetyAgentConfig()
        self.llm = llm_client
        self.rules = load_rules(self.config.rules_path)
        # v2.4：图检索落盘缓存预热（k=sha256(query)；同索引跨进程复用）。
        # 空 text 是 miss 而不是命中：早期缓存把失败/空结果写成 ""，若 setdefault
        # 后当作命中，重放会静默跳过所有图检索（MERGE-06：1,265/1,320 不可复现）。
        if self.config.kg_cache_path and Path(self.config.kg_cache_path).exists():
            try:
                for line in Path(self.config.kg_cache_path).read_text(encoding="utf-8").splitlines():
                    if not line.strip():
                        continue
                    rec = json.loads(line)
                    key = rec.get("k")
                    text = str(rec.get("text") or "").strip()
                    if not key or not text:
                        continue  # 空串视为 miss，下一次真正查询并回填
                    _KG_MEMO.setdefault(key, {"text": text, "mode": _cached_retrieval_mode(rec)})
            except Exception:
                pass  # 缓存文件损坏时退化为进程内 memo

    # ------------------------------------------------------------------ #
    def _retrieve(
        self,
        query: str,
        entity_a: EntityA,
        entity_b: EntityB,
    ) -> list[EvidenceChunk]:
        """风险制导检索：EvidenceStore 等级加权 + LightRAG 图检索配额增强，按块文本去重。

        v2.4 修复：v2.1–v2.3 中证据库固定返回 top_k 条、图检索块追加其后，
        上层 chunks[:top_k] 截断导致图检索块永远进不了仲裁上下文（PROJECT_VS_PAPER_AUDIT §2.2）。
        现改为：证据库过量召回 top_k+quota 条候选，图检索块去重后最多占 quota 个配额，
        其余名额由证据库等级加权排序填充；图检索不可用/失败时行为与纯证据库完全一致。
        图检索走 query_context 快速通道（零 LLM 调用、原始上下文）并按查询串 memo——
        5 个 seed 的同一病例共享一次图检索。
        """
        chunks: list[EvidenceChunk] = list(
            self.store.retrieve(
                query,
                top_k=self.config.top_k_evidence + max(0, self.config.kg_evidence_quota),
                entity_a_id=entity_a.entity_a_id,
                entity_b_id=entity_b.entity_b_id,
            )
        )
        if self.config.use_lightrag and self.lightrag is not None and getattr(self.lightrag, "available", True):
            try:
                cache_key = hashlib.sha256(query.encode("utf-8")).hexdigest()
                with _KG_MEMO_LOCK:
                    cached = _KG_MEMO.get(cache_key)
                if cached is None:
                    with _LIGHTRAG_LOCK:
                        # 优先调用带 mode 返回的 API；老 adapter 只返回文本时，
                        # 允许它通过 last_context_mode 暴露实际模式，否则按 unknown 处理。
                        with_mode = getattr(self.lightrag, "query_context_with_mode", None)
                        if callable(with_mode):
                            rag_text, retrieval_mode = with_mode(
                                query,
                                ll_keywords=[entity_a.primary_name, entity_b.generic_name],
                                hl_keywords=[entity_a.category, entity_b.drug_class,
                                             "药物相互作用", "interaction"],
                                mode="hybrid",
                            )
                        else:
                            rag_text = self.lightrag.query_context(
                                query,
                                ll_keywords=[entity_a.primary_name, entity_b.generic_name],
                                hl_keywords=[entity_a.category, entity_b.drug_class,
                                             "药物相互作用", "interaction"],
                                mode="hybrid",
                            ) or ""
                            retrieval_mode = getattr(self.lightrag, "last_context_mode", "unknown")
                    rag_text = (rag_text or "").strip()
                    retrieval_mode = str(retrieval_mode or "unknown").strip().lower()
                    with _KG_MEMO_LOCK:
                        _KG_MEMO[cache_key] = {"text": rag_text, "mode": retrieval_mode}
                    cache_file = self.config.kg_cache_path
                    # 只落盘非空结果；空结果不是证据，若写入并回放会被当成命中（MERGE-06）
                    if cache_file and rag_text:
                        try:
                            with _KG_MEMO_LOCK:
                                with open(cache_file, "a", encoding="utf-8") as cf:
                                    cf.write(json.dumps({"k": cache_key, "q": query[:200],
                                                         "text": rag_text, "mode": retrieval_mode},
                                                        ensure_ascii=False) + "\n")
                        except Exception:
                            pass  # 缓存写失败不影响评估
                else:
                    rag_text = cached.get("text", "")
                    retrieval_mode = str(cached.get("mode") or "unknown").lower()
                is_graph = retrieval_mode in _GRAPH_RETRIEVAL_MODES
                source_type = "knowledge_graph" if is_graph else "vector_fallback"
                source_label = "LightRAG 图检索" if is_graph else "LightRAG 向量回退"
                # 去重按块文本前缀（与证据库 chunk 的 text[:80] 同一口径）。
                # 不能把 enumerate 索引放进 key：索引每次都不同，相同块永不碰撞，
                # 结果会重复进入 top-k（verification D05）。
                seen_texts = {ev.text[:80] for ev in chunks}
                for i, block in enumerate([b.strip() for b in rag_text.split("\n\n") if b.strip()]):
                    key = block[:80]
                    if not block or key in seen_texts:
                        continue
                    chunks.append(
                        EvidenceChunk(
                            evidence_id=f"lightrag_{i}",
                            title=block.split("\n")[0][:80],
                            source=source_label,
                            source_type=source_type,
                            retrieval_mode=retrieval_mode,
                            evidence_level="E",  # 图检索输出按机制推断级处理，不虚标高等级
                            text=block[:800],  # 原始上下文块可能很长；截断保住证据库块的空间
                        )
                    )
                    seen_texts.add(key)
            except Exception:
                pass  # LightRAG 失败不阻塞流水线（EvidenceStore 结果已足够出报告）
        return chunks

    def _run_arbiter(
        self,
        entity_a: EntityA,
        entity_b: EntityB,
        assessment: RiskAssessment,
        context: str,
        patient_factors: list[str],
        escalation_backed_high: bool = False,
    ) -> tuple[RiskAssessment, str | None]:
        """LLM 仲裁：返回（可能调整后的 assessment, 仲裁说明）。失败时原样返回。

        v2.2 升级硬底线：escalation_backed_high=True（规则 high 由患者因素升级支持）时，
        仲裁降级建议一律拦截——提示词约束模型，代码层强制兜底。
        """
        if self.llm is None or not self.config.use_llm_arbiter:
            return assessment, None
        if self.config.tiered_arbiter and not assessment.signals:
            return assessment, None  # 分层仲裁：无信号不烧调用

        try:
            complete = getattr(self.llm, "complete_arbiter", None) or self.llm.complete
            prompt = _arbiter_user_prompt(entity_a, entity_b, assessment, context,
                                          patient_factors, escalation_backed_high)
            resp = complete(prompt, system=_ARBITER_SYSTEM)
            if resp.degraded:
                return assessment, None
            m = _JSON_RE.search(resp.text)
            if not m:
                return assessment, None
            verdict = json.loads(m.group(0))
            new_level = str(verdict.get("risk_level", "")).lower()
            if new_level not in ("high", "medium", "low", "unknown"):
                return assessment, None

            old_key = SEVERITY_ORDER[assessment.risk_level.value]
            new_key = SEVERITY_ORDER[new_level]
            # v2.2 升级硬底线：患者因素支持的 high，任何降级建议一律拦截（含 unknown）
            if escalation_backed_high and new_key < old_key:
                return assessment, (
                    f"[arbiter_floor] 仲裁建议降级至 {new_level} 被升级硬底线拦截"
                    f"（患者因素支持的 {assessment.risk_level.value} 不可降，系统 v2.2）；"
                    f"仲裁理由存档：{verdict.get('rationale', '').strip()}"
                )
            # 只允许 ±1 级（unknown 视为 from-low 的特殊下调）且 high 不可降为 low
            allowed = (
                new_key == old_key
                or abs(new_key - old_key) == 1
                or (new_level == "unknown" and old_key <= SEVERITY_ORDER["low"])
            )
            if not allowed:
                new_level = assessment.risk_level.value
                note = f"仲裁建议越级（已忽略，维持 {new_level}）"
                return assessment, note

            note = f"{verdict.get('rationale', '').strip()}"
            final_level = RiskLevel(new_level)
            if final_level == assessment.risk_level:
                return assessment, note or None

            # 信号保持规则引擎原貌；总级由仲裁复核调整（报告里两者都有，可解释）
            new_assessment = assessment.model_copy(update={"risk_level": final_level})
            return new_assessment, note or None
        except Exception as e:
            return assessment, f"仲裁失败（降级为纯规则输出）：{type(e).__name__}"

    # ------------------------------------------------------------------ #
    def evaluate(
        self,
        entity_a_name: str,
        entity_b_name: str,
        patient_factors: list[str] | None = None,
        case_id: str = "case",
    ) -> SafetyReport:
        """主入口：食物名 × 药物名（+患者因素）→ SafetyReport。"""
        t0 = time.time()
        factors = [str(f).strip() for f in (patient_factors or []) if str(f).strip()]

        rec_a = resolve_entity_a(entity_a_name)
        rec_b = resolve_entity_b(entity_b_name)
        # 未注册条目按空 flags 处理（引擎自然 no-op），metadata 如实标注
        entity_a = rec_a or EntityA(entity_a_id=entity_a_name.strip().lower().replace(" ", "_") or "unknown_a",
                                    primary_name=entity_a_name)
        entity_b = rec_b or EntityB(entity_b_id=entity_b_name.strip().lower().replace(" ", "_") or "unknown_b",
                                    generic_name=entity_b_name)

        # ① 规则引擎
        signals = match_rules(self.rules, entity_a, entity_b, factors)
        base_level = (
            max((s.risk_level for s in signals), key=lambda lv: RISK_ORDER[lv]).value
            if signals else "low"
        )
        # v2.2 升级硬底线判定：规则 high 是否由患者因素升级支持
        # （对比无因素规则输出：升级贡献了级别 → 该 high 受因素证据支持，仲裁不可降）
        escalation_backed_high = False
        if factors and base_level == "high":
            sig_nf = match_rules(self.rules, entity_a, entity_b, [])
            base_nf = (
                max((s.risk_level for s in sig_nf), key=lambda lv: RISK_ORDER[lv]).value
                if sig_nf else "low"
            )
            escalation_backed_high = RISK_ORDER[base_nf] < RISK_ORDER["high"]

        # ② 风险制导检索 + 证据压缩
        # v2.4：范围外输入（任一实体未注册）跳过检索——其顶层级别由范围门强制 UNKNOWN，
        # 检索证据不影响任何输出，跳过既省调用也避免"范围外却有证据"的误导性报告
        in_scope = rec_a is not None and rec_b is not None
        query = " ".join(
            [entity_a.primary_name, entity_b.generic_name,
             entity_a.category, entity_b.drug_class, base_level, "interaction"]
        )
        chunks = self._retrieve(query, entity_a, entity_b) if in_scope else []
        # v2.4 配额选择：图检索块最多占 kg_evidence_quota 个名额，其余由证据库排序填充
        kg_blocks = [
            c for c in chunks if c.source_type == "knowledge_graph"
        ][: max(0, self.config.kg_evidence_quota)]
        store_blocks = [c for c in chunks if c.source_type != "knowledge_graph"]
        top_chunks = store_blocks[: max(0, self.config.top_k_evidence - len(kg_blocks))] + kg_blocks
        context = self.store.build_context(top_chunks, char_limit=self.config.context_char_limit)

        # ③ 置信度（规则 + 证据）→ 仲裁复核
        assessment = assess(signals, top_chunks)
        assessment, arbiter_note = self._run_arbiter(
            entity_a, entity_b, assessment, context, factors,
            escalation_backed_high=escalation_backed_high,
        )

        # ③.5 范围外语义（F5 审计）：任一实体未注册时顶层级别强制 UNKNOWN——
        # "评估范围外"必须长得像"不知道"，不能以 LOW 呈现（LOW = 已评估无显著）。
        level_before_scope = assessment.risk_level.value
        if not (rec_a is not None and rec_b is not None):
            assessment = assessment.model_copy(update={"risk_level": RiskLevel.UNKNOWN})

        # ④ 报告
        llm_label = getattr(self.llm, "label", "none") if self.llm is not None else "none"
        report_text = build_report(
            entity_a_name=entity_a.primary_name,
            entity_b_name=entity_b.generic_name,
            assessment=assessment,
            evidence=top_chunks,
            patient_factors=factors,
            case_id=case_id,
            arbiter_note=arbiter_note,
            registered=(rec_a is not None, rec_b is not None),
        )

        return SafetyReport(
            case_id=case_id,
            entity_a=entity_a.primary_name,
            entity_b=entity_b.generic_name,
            patient_factors=factors,
            risk_assessment=assessment,
            evidence=top_chunks,
            report_text=report_text,
            context_char_count=len(context),
            metadata={
                "entity_a_id": entity_a.entity_a_id,
                "entity_b_id": entity_b.entity_b_id,
                "entity_a_registered": rec_a is not None,
                "entity_b_registered": rec_b is not None,
                "llm_role": "arbiter" if arbiter_note and "失败" not in (arbiter_note or "") else (
                    "none" if self.llm is None or not self.config.use_llm_arbiter else "skipped_tiered"
                ),
                "llm_label": llm_label,
                "n_signals": len(assessment.signals),
                "n_evidence": len(top_chunks),
                "n_kg_evidence": len(kg_blocks),
                "retrieval_skipped_out_of_scope": not in_scope,
                "level_before_arbiter": base_level,
                "escalation_backed_high": escalation_backed_high,
                "arbiter_floor_triggered": bool(arbiter_note and "[arbiter_floor]" in arbiter_note),
                "system_version": SYSTEM_VERSION,
                "out_of_scope": not (rec_a is not None and rec_b is not None),
                "level_before_out_of_scope": level_before_scope,
                "elapsed_sec": round(time.time() - t0, 3),
            },
        )
