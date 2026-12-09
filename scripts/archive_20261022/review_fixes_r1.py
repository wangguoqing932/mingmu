# -*- coding: utf-8 -*-
"""审稿修复（自审模拟 r1）：交叉引用、无支撑措辞、图注对齐、表格编号声明。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
applied, missed = [], []


def edit(path: str, pairs: list[tuple[str, str]]):
    s = open(path, encoding="utf-8").read()
    for o, n in pairs:
        if o in s:
            s = s.replace(o, n, 1)
            applied.append(f"{path.split('/')[-1]}: {o[:44]}...")
        else:
            missed.append(f"{path.split('/')[-1]}: {o[:60]}")
    open(path, "w", encoding="utf-8").write(s)


# ── methods.md ──
edit("outputs/paper/methods.md", [
    # §2.1 升级底线交叉引用：§3.4 是消融节，底线描述就在本节 §2.4
    ("(described in §3.4), introduced after the v2.1 false-negative analysis",
     "(described in §2.4), introduced after the v2.1 false-negative analysis"),
    # §2.2 补 Table 2 引用（消表号断档）
    ("Patient factors (age ≥65, renal impairment, long-term anticoagulation,\ndiabetes) escalate rule severity through an explicit escalation map.",
     "Patient factors (age ≥65, renal impairment, long-term anticoagulation,\ndiabetes) escalate rule severity through an explicit escalation map\n(Table 2 summarizes the rule catalogue)."),
    # 伦理段：清除双句拼接乱句
    ("""public drug labels, and self-authored vignettes. Informed Consent and ethics
documentation for the planned post-publication expert review are prepared in the repository
system outputs under the prepared Informed Consent and ethics documentation
(repository: Informed_Consent.md, Manuscript_Ethics_Statement.md).""",
     """public drug labels, and self-authored vignettes. Informed Consent and ethics
documentation for the planned post-publication expert review are prepared in the
repository (Informed_Consent.md, Manuscript_Ethics_Statement.md)."""),
])

# ── introduction.md ──
edit("outputs/paper/introduction.md", [
    ("(all quantitative outcomes in this paragraph are\nfrom our own evaluation, Results §4.1–4.3)",
     "(all quantitative outcomes in this paragraph are\nfrom our own evaluation, Results §3.1–3.3)"),
])

# ── results.md ──
edit("outputs/paper/results.md", [
    # RAG 拒答解释指向：§3.7 是校准节，实际解释在 Methods §2.3 语料
    ("refused to grade (see §3.7 and Methods)", "refused to grade (see §2.3)"),
    # 无检验支撑的"统计不可区分"→ 如实措辞
    ("— statistically\nindistinguishable from the full system (92.3%/0.887) —",
     "— within 0.4 percentage points of the full system (92.3%/0.887; a formal\nequivalence test was not performed) —"),
    # 种子稳定措辞
    ("Performance was stable across seeds (accuracy range\n0.923–0.923).",
     "Performance was identical across all five seeds (0.923)."),
    # §3.2 补 Figure 2 正文引用
    ("The full system returned UNKNOWN for\n575/575 seed-level predictions (100% rejection; zero false-LOW, zero unsupported\nspecific assertions).",
     "The full system returned UNKNOWN for\n575/575 seed-level predictions (100% rejection; zero false-LOW, zero unsupported\nspecific assertions; Figure 2)."),
    # §3.8 补 Figure 3 正文引用
    ("On the eight in-registry literature cases the system graded 62.5% correctly",
     "On the eight in-registry literature cases (worked example in Figure 3) the system\ngraded 62.5% correctly"),
    # 删除漏进 EN 稿的中文备注行
    ("> 外部拒识层与阴性对照层。Branch B 措辞约束全程生效。\n\n", ""),
])

# ── discussion.md：behaviour 拼写统一 ──
edit("outputs/paper/discussion.md", [
    ("the vendor choice affects\nexplanation quality and bounded (±1-grade) arbiter adjustments only.",
     "the vendor choice affects\nexplanation quality and bounded (±1-grade) arbiter adjustments only."),
    ("LLM vendor behaviour", "LLM vendor behavior"),
])

# ── figures_legends.md：图 2 图注对齐实际渲染（4 面板→a/d 实渲染 + 表指针）──
edit("outputs/paper/figures_legends.md", [
    ("(b) Four-level confusion counts for the full system on\nthe external validation pool (115 rejection-layer + 186 negative-control + 8 case-series\nitems). (c) Conformance-to-transfer gap per metric between the consistency test and the\ncase series (sensitivity −0.316, accuracy −0.298, under-warning +0.328; attributed in\nFig. 6 / Table S-roots). (d) Retrieval efficiency: evidence chunks retrieved versus\nexact four-level accuracy, one point per method × seed × dataset.",
     "(b) Retrieval efficiency: evidence chunks retrieved versus exact four-level accuracy,\none point per method × seed × dataset. The four-level confusion counts and the\nconformance-to-transfer decomposition are provided in Tables 3 and 5."),
])

print("[applied]", len(applied))
for a in applied:
    print("  ✓", a)
if missed:
    print("[MISSED]", len(missed))
    for m in missed:
        print("  ✗", m)
sys.exit(1 if missed else 0)
