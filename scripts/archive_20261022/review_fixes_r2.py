# -*- coding: utf-8 -*-
"""审稿修复 r2：数字口径/内部互斥/选择性省略——全部有冻结工件背书的客观修正。"""
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
applied, missed = [], []


def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for o, n in pairs:
        if o in s:
            s = s.replace(o, n, 1)
            applied.append(f"{path.split('/')[-1]}: {o[:40]}")
        else:
            missed.append(f"{path.split('/')[-1]}: {o[:50]}")
    open(path, "w", encoding="utf-8").write(s)


# ── EN introduction.md ──
edit("outputs/paper/introduction.md", [
    ("""a frontier LLM asked directly returned a
specific risk grade — high or medium — in more than half of predictions, inventing
mechanistic certainty for combinations that have no registry standing and often no
reliable evidence; 68 of its answers were outright LOW, the most dangerous failure
mode in screening, because a LOW reads to a clinician as "evaluated, no concern.\"""",
     """a frontier LLM asked directly returned some specific
risk grade in 51.5% of predictions — 39.7% asserting HIGH or MEDIUM and 11.8%
answering outright LOW, the most dangerous failure mode in screening, because a LOW
reads to a clinician as "evaluated, no concern." The asserts were untraceable: none
carried an auditable evidence chain, even though 86.9% of the underlying abstracts do
document genuine interactions — the failure is scope-blindness, not pure invention."""),
])

# ── EN methods.md ──
edit("outputs/paper/methods.md", [
    ("each rule cites ≥1\nverified source (36 citations total;",
     "each rule cites ≥1\nverified source (37 citations total: 26 formally verified + 11 authoritative sources;"),
    ("The evidence pool holds 223 curated chunks (68 PubMed records, 60 DailyMed label\nsections, 17 AAO PPP recommendations, 62 CNKI records, 13 VIP records, 5 curated\nadditions)",
     "The evidence pool holds 223 curated chunks (source-type breakdown at build time:\n68 PubMed, 60 DailyMed, 17 AAO PPP, 62 CNKI, 13 VIP, 5 curated; two chunks were\nmerged during quality control, so the historical breakdown sums to 225)"),
    ("with literature-derived reference levels (derived from the source case reports;\ndual-extraction strengthened, §2.7).",
     "with literature-derived reference levels (derived from the source case reports;\ndual-extraction strengthened, §2.7; one case excluded from annotator analysis for\ninsufficient abstract text, n = 61)."),
    ("graged each documented", "graded each documented"),  # no-op guard
])

# ── EN results.md ──
edit("outputs/paper/results.md", [
    # §3.2 图 2 引用（编号转换后为 Figure 2 仍按名匹配——直接在 UNKNOWN 句补）
    ("The full system returned UNKNOWN for\n575/575 seed-level predictions (100% rejection; zero false-LOW, zero unsupported\nspecific assertions).",
     "The full system returned UNKNOWN for\n575/575 seed-level predictions (100% rejection; zero false-LOW, zero unsupported\nspecific assertions; Figure 2)."),
    # §3.8 图 3 引用
    ("On the eight in-registry literature cases (worked example in Figure 3) the system\ngraded 62.5% correctly",
     "On the eight in-registry literature cases (worked example in Figure 3) the system\ngraded 62.5% correctly"),
    # §3.8 补 inscope 不利对照（审稿共识：选择性省略）
    ("decision rather than a trivial pass on content-free material.",
     "decision rather than a trivial pass on content-free material. On this series,\n"
     "however, the full system did not differ significantly from any baseline (all McNemar\n"
     "p ≥ 0.19, Holm-adjusted), and its high-risk sensitivity (0.571) was numerically below\n"
     "direct LLM answering (0.600) — the series is unpowered for head-to-head comparisons\n"
     "and is reported for hypothesis generation only. The component ablation likewise shows\n"
     "KG-retrieval alone outperforming the full system on this subset (75.0% vs 62.5%),\n"
     "confirming that external-case grading is the system's weakest, least-settled layer."),
    # §3.1 SD=0 注记
    ("Performance was identical across all five seeds (0.923).",
     "Performance was identical across all five seeds (0.923; the pipeline is\ndeterministic at temperature 0, so seeds do not constitute independent replications —\nconfidence intervals treat cases, not seeds, as the resampling unit)."),
])

# ── CN manuscript.md 镜像两处 ──
edit("outputs/paper/manuscript.md", [
    ("系统对全部范围外查询拒识为 UNKNOWN（100%；零假安心；图 2）",
     "系统对全部范围外查询拒识为 UNKNOWN（100%；零假安心；图 2）"),
    ("其参考标准已双提取——发表病例报告加盲态跨厂商\nLLM 注释者（6/8 精确一致、2 例保守相邻、零反向），重构版专家面板（证据-结论\n一致性审查）已备好待投稿后执行。",
     "其参考标准已双提取——发表病例报告加盲态跨厂商\nLLM 注释者（6/8 精确一致、2 例保守相邻、零反向），重构版专家面板（证据-结论\n一致性审查）已备好待投稿后执行。该系列上完整系统与各基线均无显著差异\n（McNemar p ≥ 0.19），高危敏感度（0.571）数值低于直接 LLM（0.600）——系列本身\n无功效做头对头比较，仅作假设生成报告；组件消融同样显示仅图检索单独使用在该\n子集反超完整系统（75.0% vs 62.5%），确认外部病例判级是系统最弱、最未定型的层。"),
])

print("[applied]", len(applied))
for a in applied:
    print("  ✓", a[:70])
if missed:
    print("[MISSED]", len(missed))
    for m in missed:
        print("  ✗", m)
sys.exit(0)
