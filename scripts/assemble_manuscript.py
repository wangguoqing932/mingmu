# -*- coding: utf-8 -*-
"""Writer 7_8: 组装投稿主稿（英文）manuscript.en.md。

- 分节文件重组：Title/Abstract → Introduction → Methods → Results → Discussion →
  Figure legends → References → Appendix A（规则引文附表）
- 引用转换：[POOL-x] / [POOL-a, POOL-b] → Frontiers Harvard 作者-年份 (作者, 年份)
  （Frontiers in Pharmacology 用 Harvard；2026-12 修回起不再用编号）
- 参考文献表：作者、DOI、卷期页来自 outputs/paper/reference_meta.json
  （scripts/fetch_reference_meta.py 向 Crossref / arXiv 实查），刊名缩写与句首大写题名
  来自 reference_style.json；按第一作者姓氏字母序排列
- 断言：组装稿不得残留 "[POOL-"（checker C7b 同源）；被引条目必须有实查元数据
输出: outputs/paper/manuscript.en.md
"""
from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(".").resolve()
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
P = ROOT / "outputs/paper"


def read(name: str) -> str:
    """Section files live in outputs/paper/sections/ (v3.0 layout) and nowhere else.

    2026-12-08: this function used to prefer <outputs/paper>/<name> when such a file existed.
    Stale top-level copies of the four section files (dated 2026-12-07) therefore silently
    overrode the edited ones in sections/ for a whole day's work. One canonical location only.
    """
    # figure_legends.md has always lived at the top level; the four section files live in sections/
    path = P / name if name == "figure_legends.md" else P / "sections" / name
    if not path.exists():
        raise SystemExit(f"[assemble] missing source file: {path}")
    return path.read_text(encoding="utf-8")


def strip_draft_notes(text: str) -> str:
    """去除草稿期备注块（文件顶部 > 引用策略/数字来源纪律 等）、草稿标题行与小节尾注。"""
    lines = text.splitlines()
    out = []
    for i, l in enumerate(lines):
        if l.startswith("> ") and i < 6:  # 顶部备注块
            continue
        if re.match(r"^# .*(提交稿|提交物)", l):  # 分节文件的草稿标题行（防泄漏为一级头）
            continue
        out.append(l)
    t = "\n".join(out)
    t = re.sub(r"\n### 段落字数与提交对照[\s\S]*$", "", t)          # results 尾注
    t = re.sub(r"\n## Citations（citation_pool[\s\S]*$", "", t)      # methods 引用表（由 References 取代）
    return t.strip()


def main() -> int:
    pool = json.loads((P / "citation_pool.json").read_text(encoding="utf-8"))
    pool_by = {e["pool_id"]: e for e in pool["entries"]}
    # 参考文献元数据：只认实查结果，缺一条就中止，绝不退回"题名+期刊"的残缺格式
    meta = json.loads((P / "reference_meta.json").read_text(encoding="utf-8"))
    style = json.loads((P / "reference_style.json").read_text(encoding="utf-8"))

    def _split(name: dict) -> tuple[str, str]:
        fam, giv = (name.get("family") or "").strip(), (name.get("given") or "").strip()
        if not giv and " " in fam:  # arXiv API 把全名放在同一个字段
            giv, fam = fam.rsplit(" ", 1)
        return fam, giv

    def _initials(given: str) -> str:
        out = []
        for part in [p for p in re.split(r"\s+", given.strip()) if p]:
            out.append("-".join(s[0].upper() + "." for s in part.split("-") if s))
        return " ".join(out)

    def _year(pid: str) -> str:
        return str(style[pid].get("year") or meta[pid]["year"])

    def _first_surname(pid: str) -> str:
        if style[pid].get("group_author"):
            return style[pid]["group_author"]
        return _split(meta[pid]["authors"][0])[0]

    def intext(pid: str) -> str:
        if style[pid].get("group_author"):
            return f"{style[pid]['group_author']}, {_year(pid)}"
        fams = [_split(a)[0] for a in meta[pid]["authors"]]
        if len(fams) == 1:
            return f"{fams[0]}, {_year(pid)}"
        if len(fams) == 2:
            return f"{fams[0]} and {fams[1]}, {_year(pid)}"
        return f"{fams[0]} et al., {_year(pid)}"

    def ref_entry(pid: str) -> str:
        st, m = style[pid], meta[pid]
        if st.get("group_author"):
            names = st["group_author"]
        else:
            nm = [_split(a) for a in m["authors"]]
            listed = [f"{st.get('family_fix', {}).get(fam, fam)}, {_initials(giv)}" for fam, giv in nm]
            if len(nm) > 6:  # Frontiers: more than six authors -> first six, then et al.
                names = ", ".join(listed[:6]) + ", et al."
            elif len(nm) > 1:
                names = ", ".join(listed[:-1]) + ", and " + listed[-1]
            else:
                names = listed[0]
        # 题名以 ? 或 ! 结尾时不再补句点（避免 "consequences?."）
        end = "" if st["title"].endswith(("?", "!")) else "."
        return f"{names} ({_year(pid)}). {st['title']}{end} {st['container']}{st['locator']} doi: {m['doi']}"

    intro = strip_draft_notes(read("introduction.md"))
    methods = strip_draft_notes(read("methods.md"))
    results = strip_draft_notes(read("results.md"))
    disc = strip_draft_notes(read("discussion.md"))
    legends_raw = strip_draft_notes(read("figure_legends.md"))
    # EN 主稿只留英文半段（中文半段归 manuscript.md 图注节，保证双语计数一致）
    legends_raw = re.sub(
        r"\*\*图 [0-9][^\n]*(?:\n(?!\*\*Figure|\*\*图)[^\n]*)*",
        "",
        legends_raw,
    )

    # 引用转换必须落到实际组装的分节变量（审计九轮修复：此前 body 转换结果是死代码）
    seen: list[str] = []
    pat = re.compile(r"(?P<pre>\)\s*)?\[POOL-([a-z0-9-]+(?:\s*,\s*POOL-[a-z0-9-]+)*)\]")

    def _repl(m: re.Match) -> str:
        cites = []
        for pid in m.group(2).split(","):
            key = "POOL-" + pid.strip().removeprefix("POOL-")
            if key not in pool_by:
                raise SystemExit(f"[assemble] 池中无 {key}")
            if key not in seen:
                seen.append(key)
            cites.append(intext(key))
        inner = "; ".join(cites)
        pre = m.group("pre")
        if pre is not None and m.string[m.start("pre") - 1:m.start("pre")] != "(":
            return f"; {inner})"  # "(… ) [POOL-x]" → "(…; 作者, 年份)"
        return f"({inner})"

    intro = pat.sub(_repl, intro)
    methods = pat.sub(_repl, methods)
    results = pat.sub(_repl, results)
    disc = pat.sub(_repl, disc)
    legends_raw = pat.sub(_repl, legends_raw)

    missing_meta = [p for p in set(seen) if p not in meta or p not in style]
    assert not missing_meta, f"[assemble] 缺实查元数据/样式，先跑 fetch_reference_meta.py：{missing_meta}"

    # References 节（Harvard：第一作者姓氏字母序，同年再按题名）
    ordered = sorted(set(seen), key=lambda p: (_first_surname(p).lower(), _year(p), style[p]["title"].lower()))
    refs = ["## References", ""]
    for pid in ordered:
        mark = "" if pool_by[pid].get("cross_verified") else " [UNVERIFIED — must not appear]"
        refs.append(ref_entry(pid) + mark)
    refs_block = "\n".join(refs)

    # 断言：无池标记残留（对实际组装的四节 + 图注计数）
    residue = (intro + methods + results + disc + legends_raw).count("[POOL-")
    assert residue == 0, f"组装稿残留 {residue} 个 [POOL- 标记"

    title = ("Mingmu: a rule-based food–drug interaction screening prototype for glaucoma "
             "pharmacotherapy — a preliminary safety-focused evaluation")

    AUTHORS = (
        "Guoqing Wang 1, Xianglong Yi 1,2 *\n\n"
        "1 Department of Ophthalmology, The First Affiliated Hospital of Xinjiang Medical "
        "University, Urumqi, Xinjiang, China\n"
        "2 Xinjiang Medical University, Xinjiang, China\n\n"
        "* Correspondence: Xianglong Yi, yixianglong1010@163.com\n\n"
        "ORCID: Guoqing Wang 0009-0002-6154-6990; Xianglong Yi 0000-0002-8222-7836"
    )

    abstract = (
        "Background: Glaucoma patients on lifelong therapy routinely use medicinal foods and "
        "herbs, yet we did not identify an ophthalmology-specialised food–drug interaction "
        "(FDI) screening tool, and direct large language model (LLM) answering returns fluent, "
        "untraceable advice. Methods: Mingmu is a three-layer research prototype: a "
        "deterministic rule engine (16 rules, 38 verified citations) sets the risk grade; "
        "risk-guided graph retrieval (1,867 nodes, 2,342 edges) supplies evidence; and an LLM "
        "arbiter holds a bounded ±1 revision authority that does not recompute the rule-derived "
        "grade and cannot downgrade a patient-factor-backed HIGH verdict. Four datasets were "
        "scored separately: internal consistency (233 vignettes), rejection (115 literature "
        "cases), negative controls (186 label-absence pairs) and 31 external items (7 case "
        "reports, 24 registry-scope pairs). Results: Internal consistency, scored as design "
        "conformance, gave 0.876 (95% CI 0.833–0.914), sensitivity 0.811 and under-warning "
        "6.4%. In the catalogue conformance test, on 24 catalogue-consistency pairs "
        "(catalogue-derived reference, not externally verified) the rule layer scored 24/24 by "
        "construction and the full system 23/24. The "
        "rejection layer returned UNKNOWN for all 115 out-of-scope cases, and negative controls "
        "raised no alert in 930/930 predictions (specificity 1.00 by construction), versus "
        "90.8% specificity and 48.5% rejection for direct LLM answering. The only external "
        "evidence is a literature-derived case series (n = 7, provisional reference): 7/7 at "
        "case-level majority (32/35 predictions) versus 6/7 for graph retrieval, 4/7 for "
        "direct LLM answering and 0/7 for keyword retrieval; with seven cases no between-method "
        "difference is resolvable. All 15 arbiter revisions on the catalogue pairs were "
        "harmful, so rule-only is the deployable default and the arbiter optional, its net "
        "benefit unestablished; a turmeric–tacrolimus gap was found and repaired. Raw "
        "calibration error was 0.680; archived logistic recalibration (0.082) is for reporting "
        "only, not deployed and not used in any clinical decision. Conclusions: Mingmu is a "
        "research prototype: within the evaluated layers it produced no out-of-scope grading "
        "and no alert on the 186 matched negative controls, but no safety claim extends beyond "
        "these datasets. No comparative claim is supported; external grading evidence is a "
        "seven-case literature-derived series and the reference standard remains provisional."
    )

    DECLARATIONS = (
        "## Ethics statement\n\n"
        "**Ethical approval was not required for the studies involving humans.** The study used "
        "only publicly available secondary data — published case reports, public drug labels, "
        "clinical practice guideline text and a publicly documented food–herb catalogue — and "
        "involved no patients, no patient-level data, no human tissue and no clinical "
        "intervention. Secondary analysis of published data does not constitute human-subjects "
        "research under the Declaration of Helsinki or the Chinese Measures for Ethical Review "
        "of Life Science and Medical Research Involving Humans, so ethical review was not "
        "required. The only human involvement was an anonymous professional-opinion exercise: "
        "three licensed clinicians rated 20 hypothetical, non-patient advice vignettes and 12 "
        "open-book grading items (seven published cases and five catalogue-derived "
        "combinations), all with no identifiable data, which also does not constitute "
        "human-subjects research. All three were resident-level physicians with three years' "
        "clinical experience, and no sub-specialty differentiation was recorded; these are "
        "reported only in aggregate. The study was conducted in accordance with local "
        "legislation and institutional requirements. Written informed consent for participation "
        "was not required because no identifiable personal data were collected: the raters "
        "returned their responses anonymously and are reported under the pseudonymous codes "
        "A–C; no name, contact detail or other identifier is published.\n\n"
        "## Data availability statement\n\n"
        "The frozen artefacts underlying every number in this article are supplied with the "
        "submission as a reviewer package (`reviewer_package/`): the rule catalogue and its "
        "citation mapping, the arbiter and annotator prompts, the prediction files, the "
        "scoring and audit scripts, and the de-identified case lists with PMIDs. A manifest "
        "gives the version table, SHA-256 hashes and reproduction commands, and per-artefact "
        "provenance is recorded in `phase5_provenance.json`. The complete pipeline "
        "(registries, corpus and index builders, evaluation harness, figure and table "
        "generators) is provided with the manuscript. Third-party label and guideline text "
        "remains under the terms of the original sources. The code, rule catalogue, frozen "
        "predictions and evaluation harness are deposited at "
        "https://github.com/wangguoqing932/mingmu (private while the manuscript is under "
        "review; access is granted to editors and reviewers on request, and the repository is "
        "made public on acceptance). A `PROVENANCE.md` in the repository maps the commit "
        "identifiers cited in the supplementary version table to the deposited snapshot and "
        "records what the deposit excludes.\n\n"
        "## Author contributions\n\n"
        "GW: conceptualization, methodology, software, validation, formal analysis, "
        "investigation, data curation, writing (original draft), visualization. XY: "
        "conceptualization, supervision, writing (review and editing). Both authors approved "
        "the final manuscript and agree to be accountable for all aspects of the work.\n\n"
        "## Funding\n\n"
        "This research received no specific grant from any funding agency in the public, "
        "commercial or not-for-profit sectors.\n\n"
        "## Conflict of interest\n\n"
        "The authors declare that the research was conducted in the absence of any commercial "
        "or financial relationships that could be construed as a potential conflict of interest. "
        "The LLM providers (DeepSeek, Zhipu, Volcengine Ark) supplied API access only and had no "
        "role in study design, analysis or reporting.\n\n"
        "## Generative AI statement\n\n"
        "Generative AI was used as a system component (knowledge-graph extraction and the "
        "bounded arbiter of §2.4) and as the blinded annotator of §2.7. It was not used to "
        "generate study data. All outputs were reviewed by the authors, who take full "
        "responsibility for the content of the article."
    )

    CONCLUSIONS = (
        "Mingmu is a research prototype, not a validated clinical tool. It shows that a "
        "small, audited rule layer can carry grading authority while retrieval supplies "
        "evidence and an LLM provides bounded review. Within the evaluated layers the system "
        "produced no out-of-scope grading and no alerts on the 186 matched negative controls, "
        "but that safety behaviour is limited to these datasets and does not extend beyond "
        "them. Its external grading evidence is a literature-derived case series of seven "
        "cases, which cannot support a comparative claim between methods or against any "
        "existing resource. On the present evidence the rule-only configuration is the "
        "deployable default and the arbiter an optional layer whose net benefit is not "
        "established, since all 15 of its revisions on the 24 catalogue-consistency pairs "
        "were harmful. Three requirements remain unmet: the reference standard has not been "
        "adjudicated by an independent multidisciplinary panel; no independent external "
        "cohort exists beyond the seven literature cases; and the comparison with "
        "commercial interaction databases remains partial — Micromedex was queried for all "
        "31 external-validation pairs, but only 9 were answerable by both systems and 3 of "
        "those agreed, while Lexicomp and Natural Medicines remained unaccessed — so no "
        "claim of superiority over any mature resource is made."
    )

    # Appendix A: every rule-level citation from the verified pool, grouped by rule.
    role_entries = [e for e in pool["entries"]
                    if str(e.get("section", "")).startswith("3.2/rules/")]
    by_rule: dict[str, list[dict]] = {}
    for e in role_entries:
        rule = str(e["section"]).split("/rules/", 1)[1]
        by_rule.setdefault(rule, []).append(e)
    n_verified = sum(1 for e in role_entries if e.get("cross_verified"))
    n_sources = sum(len(e.get("sources") or []) for e in role_entries)
    APPENDIX_INTRO = (
        f"> {len(role_entries)} rule-level citations across {len(by_rule)} rules "
        f"({n_verified} cross-verified against >=2 independent sources, "
        f"{n_sources} source resolutions in total, 0 retracted). Every row is citable "
        "at the DOI/PMID shown; the machine-readable pool is `citation_pool.json`.")
    rows = ["| rule_id | citation | year | identifier | sources |", "|---|---|---|---|---|"]
    for rule in sorted(by_rule):
        for e in by_rule[rule]:
            ident = e.get("doi") or e.get("pmid") or e.get("url") or ""
            if e.get("doi"):
                ident = f"DOI {ident}"
            elif e.get("pmid"):
                ident = f"PMID {ident}"
            cite_title = (e.get("title") or "").replace("|", "/")
            if len(cite_title) > 95:
                cite_title = cite_title[:92] + "..."
            rows.append(f"| `{rule}` | {cite_title} | {e.get('year') or ''} | {ident} | "
                        f"{len(e.get('sources') or [])} |")
    appendix_table = "\n".join(rows)

    doc = [
        f"# {title}", "",
        AUTHORS, "",
        "## Abstract", "", abstract, "",
        "**Keywords:** food–drug interaction; glaucoma; decision support system; rule engine; "
        "knowledge graph; large language model; catalogue conformance; reference standard", "",
        "## 1. Introduction", "", intro, "",
        "## 2. Materials and methods", "", methods, "",
        "## 3. Results", "", results, "",
        "## 4. Discussion", "", disc, "",
        "## 5. Conclusions", "", CONCLUSIONS, "",
        DECLARATIONS, "",
        "## Figure legends", "", legends_raw, "",
        refs_block, "",
        "## Appendix A. Rule citation appendix", "",
        APPENDIX_INTRO, "",
        appendix_table, "",
    ]
    out = "\n".join(doc)
    (P / "manuscript.en.md").write_text(out, encoding="utf-8")
    (P / "citation_order.json").write_text(
        json.dumps({pid: i + 1 for i, pid in enumerate(seen)}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"[assemble] manuscript.en.md：{len(out.splitlines())} 行 / 约 {len(out.split())} 词；"
          f"被引文献 {len(ordered)} 条（Harvard 作者-年份）；池标记残留 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
