"""test_integration.py — 三层流水线集成测试 + streamlit 契约 + 域词零残留。"""

import json
from pathlib import Path

from mingmu_agent.evidence_store import EvidenceStore
from mingmu_agent.llm_client import DualLLMClient, LLMClient, LLMConfig
from mingmu_agent.normalize import clear_cache
from mingmu_agent.safety_agent import SafetyAgent, SafetyAgentConfig
from mingmu_agent.schemas import RiskLevel

# ─────────────────────────────────────────────────────────────────────────────
# fixtures：临时注册表 + 证据库 + 规则库（不依赖 Phase 1/2 数据，也不触碰项目文件）
# ─────────────────────────────────────────────────────────────────────────────
RULES_YAML = """
risk_levels:
  high: 3
  medium: 2
  low: 1
  unknown: 0
rules:
  - id: caffeine_iop_monitoring
    severity: medium
    risk_type: pharmacodynamic_iop
    entity_a_flags: [caffeine_xanthine]
    entity_b_flags: [any_iop_lowering]
    patient_factors: [elderly_65_plus]
    rationale: 咖啡因可一过性升高眼压，可能干扰降眼压疗效监测。
    recommendation: 测眼压前避免咖啡因摄入。
    citations:
      - source_type: literature
        ref: "PMID:33333333"
  - id: glycyrrhizin_hypokalemia_cai
    severity: medium
    risk_type: pharmacodynamic_electrolyte
    entity_a_flags: [glycyrrhizin_licorice]
    entity_b_flags: [carbonic_anhydrase_inhibitor]
    escalation_map:
      renal_impairment: high
    rationale: 甘草酸假性醛固酮增多致排钾，与碳酸酐酶抑制剂排钾叠加。
    recommendation: 长期甘草制品使用者监测血钾。
    citations: []
"""

A_CSV = """food_id,primary_name,aliases,category,active_mechanisms,flags,evidence_sources
kafei,咖啡,coffee;咖啡因饮料,饮料,xanthine_stimulant,caffeine_xanthine,PMID:33333333
gancao,甘草,licorice,补虚,glycyrrhizin,glycyrrhizin_licorice,PMID:44444444
"""

B_CSV = """entity_b_id,generic_name,aliases,drug_class,flags,metabolic_pathways,transporter_substrates,narrow_therapeutic_index,label_source
timolol,噻吗洛尔,timolol maleate,β受体阻滞剂,beta_blocker_topical_systemic_absorption;any_iop_lowering;oral_beta_blocker,CYP2D6,none,0,DailyMed
acetazolamide,乙酰唑胺,Diamox,碳酸酐酶抑制剂,carbonic_anhydrase_inhibitor;any_iop_lowering;hypokalemia_relevance,none,none,1,DailyMed
"""

EV_ROWS = [
    {
        "evidence_id": "ev-caf-1", "title": "Caffeine and IOP: systematic review",
        "source": "Eye", "source_type": "literature", "evidence_level": "B",
        "pmid": "33333333", "doi": "", "citation_hint": "",
        "entities_a": ["kafei"], "entities_b": ["timolol"],
        "risk_types": ["pharmacodynamic_iop"],
        "text": "Caffeine intake transiently raises intraocular pressure; monitoring advised for glaucoma patients.",
    },
    {
        "evidence_id": "ev-lic-1", "title": "Licorice × acetazolamide hypokalemia",
        "source": "DailyMed", "source_type": "regulatory_label", "evidence_level": "A",
        "pmid": "", "doi": "", "citation_hint": "DailyMed:setid-acetazolamide",
        "entities_a": ["gancao"], "entities_b": ["acetazolamide"],
        "risk_types": ["pharmacodynamic_electrolyte"],
        "text": "Carbonic anhydrase inhibitor plus licorice-derived glycyrrhizin additive potassium loss.",
    },
]


class _StubLLM:
    """无网络桩：满足 safety_agent 对 llm_client 的鸭子类型接口。"""

    def __init__(self) -> None:
        self.degraded = True
        self.label = "stub"

    def complete(self, prompt: str, system: str | None = None):
        from mingmu_agent.llm_client import ChatResponse

        return ChatResponse(text="[stub] offline", degraded=True)

    def complete_arbiter(self, prompt: str, system: str | None = None):
        return self.complete(prompt, system)


def _make_agent(tmp_path: Path):
    """构建 (agent, reg_a, reg_b)；注册表已注入缺省缓存键供 resolve 使用。"""
    clear_cache()
    (tmp_path / "rules.yaml").write_text(RULES_YAML, encoding="utf-8")
    a_path = tmp_path / "entities_a.csv"
    b_path = tmp_path / "entities_b.csv"
    a_path.write_text(A_CSV, encoding="utf-8")
    b_path.write_text(B_CSV, encoding="utf-8")
    ev_path = tmp_path / "evidence_chunks.jsonl"
    ev_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in EV_ROWS), encoding="utf-8")

    import mingmu_agent.normalize as norm

    reg_a = norm.load_entity_a_registry(a_path)
    reg_b = norm.load_entity_b_registry(b_path)
    # resolve 的缺省路径走项目 data/seed；测试用临时注册表占据缺省缓存键
    norm._A_CACHE[str(norm._default_path("a"))] = reg_a
    norm._B_CACHE[str(norm._default_path("b"))] = reg_b

    store = EvidenceStore(ev_path)
    agent = SafetyAgent(
        evidence_store=store,
        lightrag=None,
        llm_client=_StubLLM(),
        config=SafetyAgentConfig(
            use_lightrag=False,
            use_llm_arbiter=True,
            tiered_arbiter=True,
            top_k_evidence=3,
            rules_path=tmp_path / "rules.yaml",
        ),
    )
    return agent, reg_a, reg_b


def test_full_pipeline_caffeine_timolol(tmp_path: Path) -> None:
    agent, _reg_a, _reg_b = _make_agent(tmp_path)

    report = agent.evaluate("咖啡", "噻吗洛尔", patient_factors=["elderly_65_plus"], case_id="t1")

    assert report.case_id == "t1"
    assert report.risk_assessment.risk_level in (RiskLevel.MEDIUM, RiskLevel.HIGH)
    assert report.risk_assessment.signals, "至少命中 caffeine_iop_monitoring"
    assert report.metadata["entity_a_id"] == "kafei"
    assert report.metadata["n_evidence"] >= 1
    assert "咖啡" in report.report_text and "明目筛查报告" in report.report_text
    assert report.context_char_count > 0
    # v2.3 连续置信度：HIGH 升级 + 真实证据池检索（组合见 risk_rules.assess 五因子式）
    assert abs(report.risk_assessment.confidence_score - 0.426) < 1e-6

    # stub LLM（degraded）→ 仲裁被跳过且不崩溃
    assert report.metadata["llm_label"] == "stub"


def test_escalation_floor_in_pipeline(tmp_path: Path) -> None:
    agent, _reg_a, _reg_b = _make_agent(tmp_path)

    report = agent.evaluate("甘草", "乙酰唑胺", patient_factors=["renal_impairment"], case_id="t2")
    assert report.risk_assessment.risk_level == RiskLevel.HIGH  # escalation_map floor
    assert any(s.rule_id == "glycyrrhizin_hypokalemia_cai" for s in report.risk_assessment.signals)


def test_streamlit_import_contract() -> None:
    """app/streamlit_app.py 依赖的 5 组符号必须存在且可调用。"""
    from mingmu_agent.evidence_store import EvidenceStore as _ES
    from mingmu_agent.llm_client import DualLLMClient as _D
    from mingmu_agent.llm_client import LLMClient as _LC
    from mingmu_agent.llm_client import LLMConfig as _Cfg
    from mingmu_agent.normalize import clear_cache as _cc
    from mingmu_agent.normalize import load_entity_a_registry as _la
    from mingmu_agent.normalize import load_entity_b_registry as _lb
    from mingmu_agent.safety_agent import SafetyAgent as _SA

    assert all(callable(x) for x in (_ES, _D, _LC, _cc, _la, _lb, _SA))
    assert isinstance(_Cfg(provider="stub"), LLMConfig)
    stub_agent = LLMClient(LLMConfig(provider="stub"))
    assert stub_agent.degraded and stub_agent.model == "stub"
    dual = DualLLMClient(primary=stub_agent)
    assert dual.degraded and dual.label == "stub"


def test_out_of_registry_entities_labeled(tmp_path: Path) -> None:
    """F5 语义修复：注册表外实体必须显式标注范围外，而非静默 LOW。"""
    agent, _ra, _rb = _make_agent(tmp_path)
    r = agent.evaluate("圣约翰草草不存在的东西", "某未注册药物", case_id="oor")
    assert r.metadata["entity_a_registered"] is False
    assert r.metadata["entity_b_registered"] is False
    assert "范围外条目" in r.report_text
    # 顶层级别必须是 UNKNOWN（不是 LOW）——"不知道"要长得像"不知道"
    assert r.risk_assessment.risk_level == RiskLevel.UNKNOWN
    assert r.metadata["out_of_scope"] is True
    assert r.metadata["level_before_out_of_scope"] == "low"


def test_domain_hygiene_zero_residue() -> None:
    """防混淆硬闸：src/mingmu_agent 不得残留前作（睛明）或其他项目域词（大小写敏感）。"""
    forbidden = ["jingming", "睛明", "围手术", "术前筛查", "白内障", "proc_name",
                 "fac_name", "COPD", "PM2.5", "GOLD III", "ivf_patient",
                 "low_selenium", "low_zinc"]
    src_dir = Path(__file__).resolve().parents[1] / "src" / "mingmu_agent"
    offenders: list[str] = []
    for py in src_dir.glob("*.py"):
        text = py.read_text(encoding="utf-8")
        for term in forbidden:
            if term in text:
                offenders.append(f"{py.name}:{term}")
    assert not offenders, f"域词残留: {offenders}"
