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


def strip_production_notes(text: str) -> str:
    """Remove build-time figure production metadata from the manuscript (BUILD-04).

    The legend source keeps the figure-number -> file-stem mapping for the repository
    (gate R2-8 reads it there), but the submitted manuscript and its PDF/DOCX must not
    carry it: figure numbers are conveyed by the legends themselves and the mapping is
    internal production information.
    """
    text = re.sub(r"\nFigure files:[\s\S]*?(?=\n---|\n## |\Z)", "", text)
    text = re.sub(r"\n## Figure number to file mapping[\s\S]*\Z", "", text)
    return text.strip()


def main() -> int:
    pool = json.loads((P / "citation_pool.json").read_text(encoding="utf-8"))
    pool_by = {e["pool_id"]: e for e in pool["entries"]}
    # 参考文献元数据：只认实查结果，缺一条就中止，绝不退回"题名+期刊"的残缺格式
    meta = json.loads((P / "reference_meta.json").read_text(encoding="utf-8"))
    # Crossref records that are incomplete or carry the wrong author order; corrected
    # against the PubMed record named in the comment (the DOIs resolve to the same paper).
    _META_FIX = {
        "POOL-glaucoma-quigley": {  # PMID 16488940: Quigley HA, Broman AT
            "authors": [{"family": "Quigley", "given": "H A"},
                        {"family": "Broman", "given": "A T"}]},
        "POOL-glaucoma-adherence": {"volume": "15"},  # PMID 34239297 (Crossref: "Volume 15")
        "POOL-caffeine-iop": {  # PMID 22140308: Chandra P, Gaur A, Varma S; vol 5
            "authors": [{"family": "Chandra", "given": "P"},
                        {"family": "Gaur", "given": "A"},
                        {"family": "Varma", "given": "S"}],
            "volume": "5", "page": "1623-1629"},
    }
    for _pid, _fix in _META_FIX.items():
        if _pid in meta:
            meta[_pid].update(_fix)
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

    def _initials_compact(given: str) -> str:
        """Lancet/Vancouver initials: 'Christina S.' -> 'CS', 'J. Malcolm O.' -> 'JMO'."""
        out = []
        for part in [p for p in re.split(r"\s+", given.strip()) if p]:
            out.append("".join(s[0].upper() for s in part.split("-") if s))
        return "".join(out)

    def _pages(page: str) -> str:
        """Abbreviate the end page: 1777-1798 -> 1777-98, 523-530 -> 523-30."""
        p = (page or "").strip().replace("–", "-")
        m = re.match(r"^([A-Za-z]*)(\d+)-([A-Za-z]*)(\d+)$", p)
        if not m:
            return p.replace("-", "–")
        pre1, a, pre2, b = m.group(1), m.group(2), m.group(3), m.group(4)
        prefix = pre1 if pre1 == pre2 else pre1
        if len(a) != len(b):
            return f"{prefix}{a}–{pre2}{b}"
        keep = 0
        while keep < len(b) and a[keep] == b[keep]:
            keep += 1
        return f"{prefix}{a}–{b[keep:] if keep else b}"

    def ref_entry(pid: str) -> str:
        """Lancet/Vancouver numbered entry: authors. title. Journal year; volume: pages. doi."""
        st, m = style[pid], meta[pid]
        if st.get("group_author"):
            names = st["group_author"]
        else:
            listed = []
            for a in meta[pid]["authors"]:
                fam, giv = _split(a)
                _name = f"{st.get('family_fix', {}).get(fam, fam)} {_initials_compact(giv)}".strip()
                listed.append(_name)
            names = ", ".join(listed[:6]) + (", et al" if len(listed) > 6 else "")
        # 题名以 ? 或 ! 结尾时不再补句点（避免 "consequences?."）
        end = "" if st["title"].endswith(("?", "!")) else "."
        journal = re.sub(r"\s+", " ", re.sub(r"\.", "", st["container"])).strip()
        year = _year(pid)
        vol = re.sub(r"^Volume\s+", "", (m.get("volume") or "").strip())
        art = (m.get("article_number") or "").strip()
        page = (st.get("page_fix") or m.get("page") or "").strip()
        if m.get("type") == "proceedings-article":
            return (f"{names}. {st['title']}{end} In: {journal}; {year}. "
                    f"p. {_pages(page)}. doi: {m['doi']}")
        if art:
            loc = f"{year}; {vol}: {art}."
        elif page and vol:
            loc = f"{year}; {vol}: {_pages(page)}."
        elif page:
            loc = f"{year}: {_pages(page)}."
        elif vol:
            loc = f"{year}; {vol}."
        else:
            loc = f"{year}."
        return f"{names}. {st['title']}{end} {journal} {loc} doi: {m['doi']}"

    intro = strip_draft_notes(read("introduction.md"))
    methods = strip_draft_notes(read("methods.md"))
    results = strip_draft_notes(read("results.md"))
    disc = strip_draft_notes(read("discussion.md"))
    legends_raw = strip_draft_notes(read("figure_legends.md"))
    legends_raw = strip_production_notes(legends_raw)
    # EN 主稿只留英文半段（中文半段归 manuscript.md 图注节，保证双语计数一致）
    legends_raw = re.sub(
        r"\*\*图 [0-9][^\n]*(?:\n(?!\*\*Figure|\*\*图)[^\n]*)*",
        "",
        legends_raw,
    )

    # 引用转换必须落到实际组装的分节变量（审计九轮修复：此前 body 转换结果是死代码）
    seen: list[str] = []
    pat = re.compile(r"(?P<pre>\)\s*)?\[POOL-([a-z0-9-]+(?:\s*,\s*POOL-[a-z0-9-]+)*)\]")

    nums: dict[str, int] = {}

    def _repl(m: re.Match) -> str:
        keys = []
        for pid in m.group(2).split(","):
            key = "POOL-" + pid.strip().removeprefix("POOL-")
            if key not in pool_by:
                raise SystemExit(f"[assemble] 池中无 {key}")
            if key not in seen:
                seen.append(key)
            if key not in nums:
                nums[key] = len(nums) + 1
            keys.append(key)
        inner = ",".join(str(nums[k]) for k in keys)
        pre = m.group("pre")
        if pre is not None and m.string[m.start("pre") - 1:m.start("pre")] != "(":
            return f")^[{inner}]"  # "(… ) [POOL-x]" → "(…)^[n]"
        return f"^[{inner}]"

    def _tidy_sup(text: str) -> str:
        """Join adjacent markers (^[3]^[4] -> ^[3,4]) and drop the space before them."""
        text = re.sub(r"[ 	]+\^\[", "^[", text)
        prev = None
        while prev != text:
            prev = text
            text = re.sub(r"\^\[([0-9,]+)\]\^\[([0-9,]+)\]", lambda mm: "^[" + mm.group(1) + "," + mm.group(2) + "]", text)
        return text

    intro = pat.sub(_repl, intro)
    methods = pat.sub(_repl, methods)
    results = pat.sub(_repl, results)
    disc = pat.sub(_repl, disc)
    legends_raw = pat.sub(_repl, legends_raw)
    intro, methods, results, disc, legends_raw = map(_tidy_sup, (intro, methods, results, disc, legends_raw))

    missing_meta = [p for p in set(seen) if p not in meta or p not in style]
    assert not missing_meta, f"[assemble] 缺实查元数据/样式，先跑 fetch_reference_meta.py：{missing_meta}"

    # References 节（Lancet 式：按正文首次引用顺序编号，正文用上标数字）
    ordered = sorted(set(seen), key=lambda p: nums[p])
    refs = ["## References", ""]
    for i, pid in enumerate(ordered, 1):
        mark = "" if pool_by[pid].get("cross_verified") else " [UNVERIFIED — must not appear]"
        refs.append(f"{i} {ref_entry(pid)}{mark}")
    refs_block = "\n".join(refs)

    # 断言：无池标记残留（对实际组装的四节 + 图注计数）
    residue = (intro + methods + results + disc + legends_raw).count("[POOL-")
    assert residue == 0, f"组装稿残留 {residue} 个 [POOL- 标记"

    title = ("Mingmu: a rule-based food–drug interaction screening prototype for glaucoma "
             "pharmacotherapy, a preliminary safety-focused evaluation")

    AUTHORS = (
        "Guoqing Wang 1, Xianglong Yi 1,2 *\n\n"
        "1 Department of Ophthalmology, The First Affiliated Hospital of Xinjiang Medical "
        "University, Urumqi, Xinjiang, China\n"
        "2 Xinjiang Medical University, Xinjiang, China\n\n"
        "* Correspondence: Xianglong Yi, yixianglong1010@163.com\n\n"
        "ORCID: Guoqing Wang 0009-0002-6154-6990; Xianglong Yi 0000-0002-8222-7836"
    )

    abstract = (
        "Background: Patients with glaucoma use lifelong topical therapy and often consume "
        "medicinal foods and herbs. We identified no ophthalmology-specialised food–drug "
        "interaction screening tool, and direct large language model (LLM) answering is fluent "
        "but untraceable. Methods: Mingmu is a three-layer research prototype. A deterministic "
        "rule engine (16 rules, 41 citations) sets the risk grade, risk-guided graph retrieval "
        "(1,867 nodes, 2,342 edges) supplies evidence, and an LLM arbiter holds bounded ±1 "
        "revision authority and cannot downgrade a patient-factor-backed HIGH verdict. We scored "
        "four datasets separately: internal consistency (233 vignettes), rejection (115 literature "
        "cases), negative controls (186 label-absence pairs) and a 31-item external series "
        "(7 case reports, 24 registry pairs). Results: The system reproduced its design reference "
        "on 87.6% of vignettes at case-level majority over five seeds (95% CI 0.833–0.914), with "
        "high-risk sensitivity 0.811 and under-warning 6.4%, indicating design conformance. It declined to grade all 115 "
        "out-of-scope cases and stayed silent on 930/930 negative-control predictions, both "
        "guaranteed by construction. Direct LLM answering asserted a grade on 51.5% of "
        "out-of-scope predictions and raised false alerts on 9.2% of negative controls. On seven "
        "published case reports, the only external evidence, the system matched the provisional "
        "reference on 7/7 at case-level majority (32/35 predictions), against 6/7 for graph "
        "retrieval, 4/7 for direct LLM answering and 0/7 for keyword retrieval; with seven cases, "
        "no difference against graph retrieval or direct LLM answering is resolvable (Holm-adjusted "
        "exact McNemar p = 1.0 and 0.5); the difference against keyword retrieval (Holm-adjusted "
        "p = 0.047) reflects asymmetric benchmarking and is not read as superiority. Excluding the "
        "remediation case and two qualified references "
        "left four cases (4/4 at majority; 19/20 predictions). In a matched ablation, rules alone "
        "scored 24/24 on catalogue-consistency pairs against 23/24 for the full system and were "
        "more stable. Because the arbiter's net benefit is not established, rule-only underlies "
        "the deterministic results reported here; the shipped configuration and demo now default "
        "to it (arbiter opt-in). Confidence was poorly calibrated (expected calibration error "
        "0.680); a logistic recalibration (0.082) is archived for reporting only and was not "
        "deployed. Conclusions: A small, cited rule layer can grade ophthalmic food–drug "
        "interactions so that every verdict is traceable. Scope-gating is a designed behaviour, "
        "not evidence of clinical safety. The evaluation is preliminary: seven case reports carry "
        "the external claim, and the reference standard is provisional."
    )

    DECLARATIONS = (
        "## Ethics statement\n\n"
        "Ethical approval was not required for the studies involving humans because the study used "
        "only publicly available secondary data: published case reports, public drug labels, clinical "
        "practice guideline text and a publicly documented food–herb catalogue. It involved no "
        "patients, no patient-level data, no human tissue and no clinical intervention. Secondary "
        "analysis of published data does not constitute human-subjects research under the Declaration "
        "of Helsinki or the Chinese Measures for Ethical Review of Life Science and Medical Research "
        "Involving Humans, so ethical review was not required. The only human involvement was a "
        "professional-opinion exercise: three licensed clinicians recruited by author referral rated "
        "20 hypothetical, non-patient advice vignettes and 12 open-book grading items (seven published "
        "cases and five catalogue-derived combinations) without patient data; this also does not "
        "constitute human-subjects research. The study was conducted in accordance with local "
        "legislation and institutional requirements. Written informed consent for participation was "
        "not required because no identifiable personal data were analysed or published: the "
        "instrument's one identity field, a free-text name used only to distinguish and resume "
        "responses, was not used in the analysis. Responses are reported under the codes A–C, and no "
        "name, contact detail or other identifier is published. All three were resident-level "
        "physicians with three years' clinical experience (rank and years summarised and supplied by "
        "the corresponding author after the study), and no sub-specialty differentiation was recorded; "
        "these are reported only in aggregate.\n\n"
        "## Data availability statement\n\n"
        "The frozen artefacts underlying the headline numbers in this article are supplied with "
        "the submission as a reviewer package: the rule catalogue and its citation mapping, the "
        "arbiter prompt, the prediction files, the scoring and audit code, and the de-identified "
        "case lists with PMIDs. A manifest gives the file inventory, a per-file digest and the "
        "commands needed to recompute the headline numbers. The package is delivered "
        "as a release archive that carries both the delivered rule file and the evaluated rule "
        "file used for the reported runs. The development pipeline (registries, corpus and index "
        "builders, evaluation harness, figure and table generators) is in the public repository at "
        "https://github.com/wangguoqing932/mingmu; the release archive is the delivered record. "
        "Third-party label and guideline text remains under the terms of the original sources. "
        "Code is released under the MIT licence; data, frozen outputs and documentation under CC BY 4.0.\n\n"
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
        "Mingmu is a research prototype for ophthalmic food–drug interaction screening in which "
        "every verdict can be traced: a small audited rule layer holds the grade, risk-guided "
        "retrieval supplies citable evidence, and an LLM may revise the level only within a bounded "
        "corridor. In the evaluated layers, it declined every out-of-scope query, stayed silent on "
        "the 186 matched negative controls and reproduced its design reference on the internal "
        "consistency test. The evaluation is preliminary: its external evidence is a seven-case "
        "literature-derived series, and the reference standard remains provisional, so this evidence "
        "cannot support a comparative claim between methods or against existing resources. The work "
        "offers a traceable screening architecture and a reusable evaluation design for clinical "
        "tools whose reference labels are provisional. Clinical deployment will require prospective "
        "evaluation against an adjudicated reference standard, an independent external cohort, and "
        "a complete comparison with established interaction databases. The rule catalogue, frozen "
        "predictions and evaluation harness are released so that the work can be reproduced and "
        "extended."
    )

    # Appendix A: every rule-level citation from the verified pool, grouped by rule.
    role_entries = [e for e in pool["entries"]
                    if str(e.get("section", "")).startswith("3.2/rules/")]
    by_rule: dict[str, list[dict]] = {}
    for e in role_entries:
        rule = str(e["section"]).split("/rules/", 1)[1]
        by_rule.setdefault(rule, []).append(e)
    def _n_external(e: dict) -> int:
        return len([s for s in (e.get("sources") or []) if s != "phase3-citation-verification-report"])

    n_multi = sum(1 for e in role_entries if _n_external(e) >= 2)
    single_by_src: dict[str, int] = {}
    for e in role_entries:
        if _n_external(e) == 1:
            src = [s for s in (e.get("sources") or []) if s != "phase3-citation-verification-report"][0]
            single_by_src[src] = single_by_src.get(src, 0) + 1
    single_detail = ", ".join(f"{v} {k}" for k, v in sorted(single_by_src.items()))
    APPENDIX_INTRO = (
        f"> {len(role_entries)} rule-level citations across {len(by_rule)} rules: "
        f"{n_multi} cross-verified against >=2 independent sources and "
        f"{sum(single_by_src.values())} authoritative single-source reports or labels "
        f"({single_detail}) checked against the issuing body only, 0 retracted. Every row "
        "carries its DOI/PMID or URL; the machine-readable pool is deposited with the analysis code.")
    rows = ["| rule_id | citation | year | identifier | sources |", "|---|---|---|---|---|"]
    for rule in sorted(by_rule):
        for e in by_rule[rule]:
            ident = e.get("doi") or e.get("pmid") or e.get("url") or ""
            if e.get("doi"):
                ident = f"DOI {ident}"
            elif e.get("pmid"):
                ident = f"PMID {ident}"
            cite_title = (e.get("title") or "").replace("|", "/")
            # Internal extraction annotations are evidence metadata, not citation titles.
            cite_title = re.sub(r"\s*<section:\s*([^;<>]+)[^<>]*>?", lambda m: " (" + m.group(1) + ")", cite_title)
            cite_title = re.sub(r"\s*<access date[^<>]*>?", "", cite_title)
            cite_title = re.sub(r"[\s/,]*\.\.\.+\)", ")", cite_title)
            cite_title = re.sub(r"\s+\)", ")", cite_title).strip()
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
    ]
    out = "\n".join(doc)
    (P / "manuscript.en.md").write_text(out, encoding="utf-8")
    (P / "citation_order.json").write_text(
        json.dumps({pid: i + 1 for i, pid in enumerate(seen)}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"[assemble] manuscript.en.md：{len(out.splitlines())} 行 / 约 {len(out.split())} 词；"
          f"被引文献 {len(ordered)} 条（Lancet 编号式，正文上标）；池标记残留 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
