"""test_risk_rules.py — 规则引擎单元测试（命中/升级/置信度公式/无信号语义）。"""

from pathlib import Path

import yaml

from mingmu_agent.risk_rules import assess, escalate, load_rules, match_rules
from mingmu_agent.schemas import EntityA, EntityB, RiskLevel

FIXTURE_RULES = {
    "risk_levels": {"high": 3, "medium": 2, "low": 1, "unknown": 0},
    "rules": [
        {
            "id": "grapefruit_cyp3a4_oral_bb",
            "severity": "medium",
            "risk_type": "pharmacokinetic_cyp3a4",
            "entity_a_flags": ["flavonoid_cyp3a4_inhibitor_grapefruit"],
            "entity_b_flags": ["oral_beta_blocker"],
            "patient_factors": ["elderly_65_plus"],
            "rationale": "呋喃香豆素抑制肠壁 CYP3A4，升高口服β阻滞剂生物利用度。",
            "recommendation": "服药期间避免西柚类果汁。",
            "citations": [{"source_type": "label", "ref": "DailyMed:setid-example"}],
        },
        {
            "id": "glycyrrhizin_hypokalemia_cai",
            "severity": "medium",
            "risk_type": "pharmacodynamic_electrolyte",
            "entity_a_flags": ["glycyrrhizin_licorice"],
            "entity_b_flags": ["carbonic_anhydrase_inhibitor"],
            "escalation_map": {"renal_impairment": "high"},
            "rationale": "甘草酸假性醛固酮增多致排钾，与碳酸酐酶抑制剂排钾叠加。",
            "recommendation": "长期甘草制品使用者监测血钾。",
            "citations": [],
        },
    ],
}


def _write_rules(tmp_path: Path) -> Path:
    p = tmp_path / "rules.yaml"
    p.write_text(yaml.safe_dump(FIXTURE_RULES, allow_unicode=True), encoding="utf-8")
    return p


def _entities():
    a = EntityA(entity_a_id="xigrapefruit", primary_name="西柚", flags=["flavonoid_cyp3a4_inhibitor_grapefruit"])
    b = EntityB(entity_b_id="timolol_oral", generic_name="口服噻吗洛尔", flags=["oral_beta_blocker"])
    return a, b


def test_load_rules(tmp_path: Path) -> None:
    rules = load_rules(_write_rules(tmp_path))
    assert len(rules) == 2
    assert rules[0].id == "grapefruit_cyp3a4_oral_bb"
    assert rules[1].escalation_map == {"renal_impairment": "high"}


def test_match_hit_and_signal() -> None:
    rules = [_make(r) for r in FIXTURE_RULES["rules"]]
    a, b = _entities()
    signals = match_rules(rules, a, b)
    assert len(signals) == 1
    sig = signals[0]
    assert sig.rule_id == "grapefruit_cyp3a4_oral_bb"
    assert sig.risk_level == RiskLevel.MEDIUM
    assert sig.matched_terms["entity_a_flags"] == ["flavonoid_cyp3a4_inhibitor_grapefruit"]


def test_patient_factor_escalation() -> None:
    rules = [_make(r) for r in FIXTURE_RULES["rules"]]
    a, b = _entities()
    signals = match_rules(rules, a, b, patient_factors=["elderly_65_plus"])
    assert signals[0].risk_level == RiskLevel.HIGH  # medium + elderly → high


def test_escalation_map_floor() -> None:
    rules = [_make(r) for r in FIXTURE_RULES["rules"]]
    a = EntityA(entity_a_id="gancao", primary_name="甘草", flags=["glycyrrhizin_licorice"])
    b = EntityB(entity_b_id="acetazolamide", generic_name="乙酰唑胺", flags=["carbonic_anhydrase_inhibitor"])
    signals = match_rules(rules, a, b, patient_factors=["renal_impairment"])
    assert signals[0].risk_level == RiskLevel.HIGH  # escalation_map floor


def test_no_hit() -> None:
    rules = [_make(r) for r in FIXTURE_RULES["rules"]]
    a = EntityA(entity_a_id="rice", primary_name="大米", flags=["staple_carb"])
    b = EntityB(entity_b_id="timolol_oral", generic_name="口服噻吗洛尔", flags=["oral_beta_blocker"])
    assert match_rules(rules, a, b) == []


def test_assess_confidence_composition() -> None:
    rules = [_make(r) for r in FIXTURE_RULES["rules"]]
    a, b = _entities()
    signals = match_rules(rules, a, b, patient_factors=["elderly_65_plus"])
    # v2.3 连续置信度：strength × (0.50 + 0.20·sat + 0.15·quality + 0.10·agree + 0.05·div + 0.05)
    # 无证据：0.8 × 0.55 = 0.44 → 下界截断语义下的实际值 0.333
    assessment = assess(signals, evidence_chunks=[])
    assert assessment.risk_level == RiskLevel.HIGH
    assert assessment.confidence_score == 0.333

    # 双来源：饱和度 sat(2)=0.551 + 质量 + 一致度 → 0.433
    ev = [_Ev(pmid="12345678"), _Ev(citation_hint="DailyMed:setid-x")]
    assessment2 = assess(signals, evidence_chunks=ev)
    assert assessment2.confidence_score == 0.433

    # 无信号 → LOW 且置信度 0（防虚高原则）
    empty = assess([], evidence_chunks=ev)
    assert empty.risk_level == RiskLevel.LOW
    assert empty.confidence_score == 0.0


def test_escalate_helper() -> None:
    assert escalate("low") == "medium"
    assert escalate("medium") == "high"
    assert escalate("high") == "high"  # 封顶


# ── helpers ──
def _make(d: dict):
    from mingmu_agent.risk_rules import Rule

    return Rule(
        id=d["id"], severity=d["severity"], risk_type=d["risk_type"],
        entity_a_flags=d["entity_a_flags"], entity_b_flags=d["entity_b_flags"],
        patient_factors=d.get("patient_factors", []),
        escalation_map=d.get("escalation_map", {}),
        rationale=d["rationale"], recommendation=d["recommendation"],
        citations=d.get("citations", []),
    )


class _Ev:
    """轻量证据桩（duck-type EvidenceChunk 所需字段）。"""

    def __init__(self, pmid: str = "", doi: str = "", citation_hint: str = "", source_locator: str = ""):
        self.pmid, self.doi, self.citation_hint, self.source_locator = pmid, doi, citation_hint, source_locator
