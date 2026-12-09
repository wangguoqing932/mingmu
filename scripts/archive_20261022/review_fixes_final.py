# -*- coding: utf-8 -*-
"""终稿全面修复（作者授权：能改的全部修改）——S1/S2/S4/S5 + 审稿措辞清单。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
applied, missed = [], []

ABSTRACT_OLD = ('"normalization security fix, is reported in full. In the absence of a formal expert "\n'
                '        "panel, the literature-derived reference standard was strengthened by dual "\n'
                '        "independent extraction and a blinded cross-vendor LLM annotator agreement analysis."')
ABSTRACT_NEW = ('"normalization security fix, is reported in full. On the two designed safety layers, "\n'
                '        "the system achieved 100% UNKNOWN rejection (n = 115 literature cases) and 100% "\n'
                '        "specificity (n = 186 author-constructed negative controls); graded accuracy on the "\n'
                '        "sole external case series remains preliminary (62.5%, n = 8, under-warning 37.5%, "\n'
                '        "not superior to direct LLM answering). In the absence of a formal expert panel, the "\n'
                '        "reference standard was probed by a blinded cross-vendor LLM annotator (raw κ = 0.385, "\n'
                '        "fair; exact agreement 6/8)."')


def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for o, n in pairs:
        if o in s:
            s = s.replace(o, n, 1)
            applied.append(f"{path.split('/')[-1]}: {o[:40]}…")
        else:
            missed.append(f"{path.split('/')[-1]}: {o[:50]}")
    open(path, "w", encoding="utf-8").write(s)


# ═══ 1. 标题（S2：external validation 降档）═══
for p in ["outputs/paper/manuscript.en.md", "outputs/paper/manuscript.md",
          "outputs/paper/outline.md"]:
    edit(p, [
        ("development and safety-focused external validation",
         "development and a four-semantics safety-focused literature-based evaluation"),
        ("——研发与安全性导向的外部验证",
         "——研发与四语义安全性导向的文献评估"),
    ])

# ═══ 2. EN 摘要结论句（S1：JAMA 改写 + 补 n=8）═══
edit("scripts/assemble_manuscript.py", [
    (ABSTRACT_OLD, ABSTRACT_NEW),
])

# ═══ 3. CN 摘要同步（S1）═══
edit("outputs/paper/manuscript.md", [
    ("结论：规则主导、全程可溯源的架构在真实文献数据上实现了端到端 LLM 筛查无法达到的\n安全行为；包括校准尝试撤回与归一化安全修复在内的完整失败记录一并披露。在无正式专家面板的条件下，文献衍生参考标准以双独立\n提取与盲态跨厂商 LLM 注释者一致性分析强化。",
     "结论：在两个设计安全层上，系统达成 100% UNKNOWN 拒识（n = 115 真实文献病例）与\n100% 特异度（n = 186 作者构造阴性对照）；唯一外部分级证据（病例系列，n = 8）仍处\n早期（62.5%，漏警 37.5%，不优于直接 LLM）。在无正式专家面板条件下，参考标准由\n盲态跨厂商 LLM 注释者探查（raw κ = 0.385，fair；精确一致 6/8）。包括校准尝试撤回\n与归一化安全修复在内的完整失败记录一并披露。"),
])

# ═══ 4. Methods §2.5 pre-analysis 时间线（S4）═══
edit("outputs/paper/methods.md", [
    ("By design and per our\npre-analysis decision, this layer is scored as design conformance, not as an\nindependent validation estimate.",
     "By design, this layer is scored as design conformance rather than an independent\nvalidation estimate. Timeline disclosure: this framing was adopted in a post-run\naudit (2026-10-09) after the metrics freeze (2026-10-08); preregistration was\nskipped by author decision and is logged in the frozen configuration."),
])

# ═══ 5. EN §2.7 注释者独立性措辞降格（LLM 审稿 C2）═══
edit("outputs/paper/methods.md", [
    ("A second LLM (GLM-5.3-flash, Zhipu; a different vendor\nfrom the system's DeepSeek arbiter) acted as a blinded annotator:",
     "A second LLM (GLM-5.3-flash, Zhipu; a different vendor from the system's DeepSeek\narbiter, though training-data independence between the two Chinese-web-corpus vendors\nis unverified) acted as a blinded annotator:"),
])

# ═══ 6. EN §3.8 "conservative direction" 框架修正（LLM 审稿 M2）═══
edit("outputs/paper/results.md", [
    ("graded the remaining 2 one grade below\n(a conservative direction — zero reversals toward over-grading; raw Cohen's κ = 0.385\nunder small-sample/prevalence constraints).",
     "graded the remaining 2 one grade below — the annotator never exceeded the published\ngrading, but agreement remains fair (raw Cohen's κ = 0.385) and below the\nhigh-prevalence baseline (7/8 reference items are HIGH); the reference standard\ntherefore stays literature-derived pending the expert panel."),
])

# ═══ 7. EN §3.2 null-system 对照 + naive_rag 结果（LLM 审稿 C1/M5）═══
edit("outputs/paper/results.md", [
    ("specific assertions; Figure 2). Baselines failed this safety behavior: direct LLM answering\nreturned UNKNOWN only 48.5% of the time and asserted an unsupported specific risk level\nin 228/575 predictions (68 of them LOW — silent false reassurance); graph-retrieval RAG\nreached 89.2% rejection with 57 unsupported assertions.",
     "specific assertions; Figure 2). A trivial system answering UNKNOWN unconditionally\nwould score identically — these two numbers certify that the scope gate does not leak\n(a regression property demonstrated by the v2.2.1 resolver incident), not a comparative\nadvantage over any baseline. The empirical content of this layer is the baseline\ncontrast: direct LLM answering returned UNKNOWN only 48.5% of the time and asserted an\nunsupported specific risk level in 228/575 predictions (68 of them LOW — silent false\nreassurance); graph-retrieval RAG reached 89.2% rejection with 57 unsupported\nassertions; keyword-RAG reached 94.6% rejection (one false-LOW) but 30 unsupported\nassertions."),
    ("versus 90.8% for direct LLM answering (17 spurious alerts) and 99.5% for graph-RAG.",
     "versus 90.8% for direct LLM answering (17/186 cases with ≥3/5-seed spurious alerts)\nand 99.5% for graph-RAG; keyword-RAG also scored 1.0."),
])

# ═══ 8. Discussion：research-use 限定（NEJM 重大6）+ 外推边界段（Lancet M4/S5）═══
edit("outputs/paper/discussion.md", [
    ("**Deployment and outlook.** The system ships as a clinician-facing screening aid\n(three-tab application)",
     "**Deployment and outlook.** The system is provided for research use only; it is not\ncleared for clinical deployment (see §3.7 calibration prohibition). The current build\nis a clinician-facing screening aid (three-tab application)"),
    ("More broadly, we propose that the four-semantics evaluation geometry —\nmatching each dataset's scoring to what its provenance can support — is a reusable\npattern for evaluating LLM-augmented clinical tools under honest uncertainty about\ntheir own training data.",
     """More broadly, we propose that the four-semantics evaluation geometry —
matching each dataset's scoring to what its provenance can support — is a reusable
pattern for evaluating LLM-augmented clinical tools under honest uncertainty about
their own training data.

**Generalizability boundaries.** The system's evidence base defines a narrow but
honest scope: adult Chinese-context patients on Western-style glaucoma topical
therapy (labels sourced from DailyMed/AAO), co-exposed to items in a Chinese
pharmacopoeia diet-therapy catalogue. No evidence supports extension to other
ethnomedical traditions, non-Chinese herbal regulatory classifications, specific
Chinese-market formulations, pediatric or pregnant populations (only four patient
factors are modeled), or non-glaucoma ophthalmic therapy. The cross-jurisdiction
assumption — United States label logic applied to Chinese prescribing behavior — is
itself an undeclared transfer that future work should evaluate directly. Patient-
facing deployment additionally depends on the first mile this paper could not close:
patients disclosing supplement use to their ophthalmologist."""),
])

# ═══ 9. Intro 措辞（Lancet 清单）═══
edit("outputs/paper/introduction.md", [
    ("The design was stress-tested with an unusual\nevaluation geometry:",
     "The design was stress-tested with a four-dataset,\nfour-semantics evaluation:"),
    ("recommended by family, pharmacies, and online advice [1].",
     "recommended by family, pharmacies, and online advice."),
    ("— and the specialists we approached for validation reported they could not\nanswer such combinations from memory either.",
     "— and the clinicians we informally consulted reported they could not\nanswer such combinations from memory either."),
])

print("[applied]", len(applied))
for a in applied:
    print("  ✓", a[:70])
if missed:
    print("[MISSED]", len(missed))
    for m in missed:
        print("  ✗", m)
