"""test_normalize.py — 注册表加载与别名解析测试（临时 CSV，不依赖 Phase 1 数据）。"""

from mingmu_agent.normalize import (
    clear_cache,
    load_entity_a_registry,
    load_entity_b_registry,
    resolve_entity_a,
    resolve_entity_b,
)

A_CSV = """food_id,primary_name,aliases,category,active_mechanisms,flags,evidence_sources
gancao,甘草,licorice;欧亚甘草;甜草,补虚药,anti_mineralocorticoid,glycyrrhizin_licorice;antialdosterone,PMID:123;PMID:456
xigua_pizi,西瓜皮,西瓜翠衣,清热,diuretic_mild,high_potassium,
"""

B_CSV = """entity_b_id,generic_name,aliases,drug_class,flags,metabolic_pathways,transporter_substrates,narrow_therapeutic_index,label_source
acetazolamide,乙酰唑胺,Diamox;醋氮酰胺,碳酸酐酶抑制剂,carbonic_anhydrase_inhibitor;hypokalemia_relevance,none,none,1,DailyMed
timolol,噻吗洛尔,timolol maleate;马来酸噻吗洛尔,β受体阻滞剂,beta_blocker_topical_systemic_absorption;oral_beta_blocker,CYP2D6,none,0,DailyMed
"""


def _write(tmp_path):
    a = tmp_path / "entities_a.csv"
    b = tmp_path / "entities_b.csv"
    a.write_text(A_CSV, encoding="utf-8")
    b.write_text(B_CSV, encoding="utf-8")
    return a, b


def test_load_and_resolve(tmp_path) -> None:
    clear_cache()
    a_path, b_path = _write(tmp_path)
    reg_a = load_entity_a_registry(a_path)
    reg_b = load_entity_b_registry(b_path)

    assert set(reg_a) == {"gancao", "xigua_pizi"}
    assert set(reg_b) == {"acetazolamide", "timolol"}

    # 主名 / 别名（大小写不敏感）/ id 三种入口
    assert resolve_entity_a("甘草", reg_a).entity_a_id == "gancao"
    assert resolve_entity_a("licorice", reg_a).entity_a_id == "gancao"
    assert resolve_entity_a("Licorice", reg_a).entity_a_id == "gancao"
    assert resolve_entity_b("Diamox", reg_b).entity_b_id == "acetazolamide"
    assert resolve_entity_b("乙酰唑胺", reg_b).entity_b_id == "acetazolamide"

    # flags 小写规范化 + 多值分号切分
    assert "glycyrrhizin_licorice" in resolve_entity_a("gancao", reg_a).flags
    assert resolve_entity_b("acetazolamide", reg_b).narrow_therapeutic_index is True
    assert resolve_entity_b("timolol", reg_b).narrow_therapeutic_index is False

    # 未注册名 → None（由 safety_agent 降级处理）
    assert resolve_entity_a("不存在的食物", reg_a) is None

    # 包含式兜底：中文主名包含在查询串中
    assert resolve_entity_a("甘草片", reg_a).entity_a_id == "gancao"


def test_cache_roundtrip(tmp_path) -> None:
    clear_cache()
    a_path, _ = _write(tmp_path)
    r1 = load_entity_a_registry(a_path)
    r2 = load_entity_a_registry(a_path)
    assert r1 is r2  # 命中缓存（同一对象）
    clear_cache()
    r3 = load_entity_a_registry(a_path)
    assert r3 is not r1 and r3 == r1  # 缓存清空后重建，内容一致


# ── v2.2.1 安全回归（审计 B1v2 臂B：包含式兜底把"山"静默解析成山药） ──

def test_typo_single_char_never_resolves():
    from mingmu_agent.normalize import resolve_entity_a
    # 1 字符残缺输入必须拒绝（否则错实体→LOW 假安心）
    assert resolve_entity_a("山") is None          # 山药的前缀但长度 1
    assert resolve_entity_a("咖") is None


def test_typo_garbage_rejected():
    from mingmu_agent.normalize import resolve_entity_a, resolve_entity_b
    assert resolve_entity_a("咖淋") is None
    assert resolve_entity_a("枸札子") is None
    assert resolve_entity_b("乙醯唑胺") is None


def test_prefix_truncation_allowed_ge2():
    from mingmu_agent.normalize import resolve_entity_b
    rec = resolve_entity_b("华法")                 # 官方名前缀且 ≥2 字符 → 允许
    assert rec is not None and rec.entity_b_id == "warfarin"


def test_exact_and_alias_unchanged():
    from mingmu_agent.normalize import resolve_entity_a, resolve_entity_b
    assert resolve_entity_a("山楂").entity_a_id == "shanzha"
    assert resolve_entity_a("咖啡").entity_a_id == "kafei"
    assert resolve_entity_a("coffee").entity_a_id == "kafei"
    assert resolve_entity_b("华法林").entity_b_id == "warfarin"
    assert resolve_entity_b("甘露醇").entity_b_id == "mannitol"


# ── 单字官方名不得在更长查询串内抢先命中（姜 ⊂ 姜黄素） ──

def test_turmeric_compounds_resolve_to_turmeric():
    from mingmu_agent.normalize import resolve_entity_a
    for q in ("姜黄素", "姜黄粉", "姜黄片"):
        rec = resolve_entity_a(q)
        assert rec is not None and rec.entity_a_id == "jianghuang", q
        assert "cyp3a4_inhibitor" in rec.flags, q
    # 单字官方名本身仍可精确解析
    assert resolve_entity_a("姜").entity_a_id == "jiang"
