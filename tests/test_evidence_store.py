"""test_evidence_store.py — 证据检索的等级加权/实体加分/上下文组装测试。"""

import json

from mingmu_agent.evidence_store import EvidenceStore, _tokenize

CHUNKS = [
    {
        "evidence_id": "ev-label-1", "title": "Acetazolamide label: potassium effects",
        "source": "DailyMed", "source_type": "regulatory_label", "evidence_level": "A",
        "pmid": "", "doi": "", "citation_hint": "DailyMed:setid-acetazolamide",
        "entities_a": ["gancao"], "entities_b": ["acetazolamide"],
        "risk_types": ["pharmacodynamic_electrolyte"],
        "text": "Carbonic anhydrase inhibitors increase urinary potassium excretion; licorice may add hypokalemia.",
    },
    {
        "evidence_id": "ev-case-1", "title": "Licorice-induced hypokalemia case",
        "source": "J Med Case Rep", "source_type": "literature", "evidence_level": "C",
        "pmid": "12345678", "doi": "10.1234/x", "citation_hint": "",
        "entities_a": ["gancao"], "entities_b": [],
        "risk_types": ["pharmacodynamic_electrolyte"],
        "text": "Chronic licorice ingestion caused severe hypokalemia with pseudoaldosteronism.",
    },
    {
        "evidence_id": "ev-mech-1", "title": "Caffeine and intraocular pressure",
        "source": "Review", "source_type": "literature", "evidence_level": "E",
        "pmid": "", "doi": "", "citation_hint": "",
        "entities_a": ["coffee"], "entities_b": [],
        "risk_types": ["pharmacodynamic_iop"],
        "text": "Caffeine transiently raises intraocular pressure in glaucoma suspects.",
    },
]


def _store(tmp_path):
    p = tmp_path / "evidence_chunks.jsonl"
    p.write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in CHUNKS), encoding="utf-8")
    return EvidenceStore(p)


def test_tokenize_stops_domain_noise() -> None:
    toks = _tokenize("The patient's risk of hypokalemia with licorice")
    assert "hypokalemia" in toks and "licorice" in toks
    assert "the" not in toks and "of" not in toks and "patient" not in toks


def test_level_weighting_beats_raw_frequency(tmp_path) -> None:
    store = _store(tmp_path)
    # 仅 A 源含 "potassium excretion" → 直接命中
    hits = store.retrieve("potassium excretion", top_k=1)
    assert hits[0].evidence_id == "ev-label-1"

    # 等级乘数直接验证：两块文本/实体完全相同，仅等级不同（A vs C）→ A 必排前
    dup_a = dict(CHUNKS[0], evidence_id="dup-a", evidence_level="A")
    dup_c = dict(CHUNKS[0], evidence_id="dup-c", evidence_level="C")
    p = tmp_path / "dup.jsonl"
    p.write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in (dup_c, dup_a)), encoding="utf-8")
    store2 = EvidenceStore(p)
    hits2 = store2.retrieve("potassium", top_k=2)
    assert [h.evidence_id for h in hits2] == ["dup-a", "dup-c"]


def test_entity_boost(tmp_path) -> None:
    store = _store(tmp_path)
    hits = store.retrieve("acetazolamide potassium", top_k=1, entity_b_id="acetazolamide")
    assert hits[0].evidence_id == "ev-label-1"


def test_no_match_and_empty_query(tmp_path) -> None:
    store = _store(tmp_path)
    assert store.retrieve("quantum entanglement") == []
    assert store.retrieve("", top_k=3) == []  # 空查询且无实体匹配 → 空


def test_build_context_char_limit(tmp_path) -> None:
    store = _store(tmp_path)
    hits = store.retrieve("licorice", top_k=3)
    ctx = store.build_context(hits, char_limit=300)
    assert len(ctx) <= 300 + 50  # 允许截断边界误差
    assert "[EV1]" in ctx


def test_empty_store_graceful(tmp_path) -> None:
    p = tmp_path / "empty.jsonl"
    p.write_text("", encoding="utf-8")
    store = EvidenceStore(p)
    assert len(store) == 0
    assert store.retrieve("anything") == []
    assert store.stats()["total"] == 0
