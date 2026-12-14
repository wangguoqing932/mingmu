# -*- coding: utf-8 -*-
"""Cross-check the response letter against the final manuscript sources.

The revision gate (gate_review_revision.py) checks that the letter mentions the right
reviewer points and numbers, but it does not read the manuscript the way a reviewer does:
after a condensation pass, a table merge or a renumbering, the letter can still say
"Table 4's note states ..." or "the paper discloses this in section 2.5" about a sentence
that no longer exists there.  This script closes that gap with decidable checks:

  A. every straight-quoted phrase of the letter (>= 4 words) occurs in the English
     manuscript, the table files or the English supplement (misses are listed for review;
     quotes of the reviewers or of the withdrawn wording are expected misses);
  B. every number inside a bold span of the letter occurs in the same corpus;
  C. every section (§x.y.z), Table N, Figure N and Supplement SN the letter cites exists;
  D. letter statements that name a location must find their content there:
     quoted column names, phrases the letter attributes to a table note or a legend,
     the figure stem mapping, "Now Table N" rows, and the word counts the letter quotes.

Read-only.  Run from the project root after any change to the sections, the legends,
the tables or the letter:

    .venv\\Scripts\\python.exe -X utf8 scripts/check_letter_vs_manuscript.py

Exit 0 = nothing contradicts the manuscript.  Exit 1 = at least one FAIL.
Section A misses never fail the run: they are printed for a human decision.
"""
from __future__ import annotations

import io
import re
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

ROOT = Path(__file__).resolve().parent.parent
LETTER = ROOT / "docs/review_2026_12/RESPONSE_TO_REVIEWERS.md"
MANU = ROOT / "outputs/paper/manuscript.en.md"
SECTIONS = ROOT / "outputs/paper/sections"
LEGENDS = ROOT / "outputs/paper/figure_legends.md"
TABLES = ROOT / "outputs/tables"
SUPP = ROOT / "docs/manuscript_supplementary"
FIG_DIR = ROOT / "outputs/submission/UPLOAD_SET/02_Figures"
MAKE_DOCX = ROOT / "scripts/make_docx.py"

RESULTS: list[tuple[bool, str, str, str]] = []


def check(cond: bool, name: str, where: str, why: str = "") -> None:
    RESULTS.append((bool(cond), name, where, "" if cond else why))


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


CITE = re.compile(r"\^\[[^\]]*\]|\[POOL-[^\]]*\]")


def norm(s: str) -> str:
    """Lower-case, dash- and comma-normalised, citation-free whitespace string."""
    for a, b in (("\u2013", "-"), ("\u2014", "-"), ("\u2212", "-"), ("\u2018", "'"), ("\u2019", "'"),
                 ("\u201c", '"'), ("\u201d", '"'), ("\u00a0", " ")):
        s = s.replace(a, b)
    s = CITE.sub(" ", s)
    s = re.sub(r"[`*]", "", s)
    s = re.sub(r"[()]|,", " ", s)
    return " ".join(s.split())


def table_number_map() -> dict[str, int]:
    """TABLE_NUMBER from make_docx.py, read as text (importing would build a document)."""
    src = read(MAKE_DOCX)
    m = re.search(r"TABLE_NUMBER\s*=\s*(\{.*?\})", src, flags=re.S)
    return {k: int(v) for k, v in re.findall(r'"([^"]+\.md)"\s*:\s*(\d+)', m.group(1))} if m else {}


def legend_block(n: int) -> str:
    t = read(LEGENDS)
    m = re.search(r"\*\*Figure %d\.(.*?)(?=\n---|\nFigure files:|\Z)" % n, t, flags=re.S)
    return m.group(1) if m else ""


letter = read(LETTER)
flat = " ".join(letter.split())
manu = read(MANU)
corpus = norm(manu + "\n" + "\n".join(read(p) for p in sorted(TABLES.glob("table*.md"))) + "\n" +
              "\n".join(read(p) for p in sorted(SUPP.glob("*.md"))))
methods = read(SECTIONS / "methods.md")
results_md = read(SECTIONS / "results.md")
discussion = read(SECTIONS / "discussion.md")
tables = {p.name: read(p) for p in sorted(TABLES.glob("table*.md"))}
number_of = table_number_map()
name_of = {v: k for k, v in number_of.items()}

# ---------------------------------------------------------------- A. quoted phrases
miss_a = []
for m in re.finditer(r'"([^"]+)"', flat):
    q = m.group(1)
    if len(q.split()) < 4:
        continue
    n = norm(q).strip(" .;:")
    if n and n not in corpus:
        miss_a.append(q)
print("== A. quoted phrases absent from the manuscript (review by hand) ==")
for q in miss_a:
    print("  REVIEW | \"%s\"" % q[:140])
print("  %d quoted phrase(s) absent" % len(miss_a))

# ---------------------------------------------------------------- B. bold numbers
for m in re.finditer(r"\*\*([^*\n]+)\*\*", flat):
    span = m.group(1)
    fractions = [(int(a), int(b)) for a, b in re.findall(r"\((\d+)/(\d+)\)", span)]
    for x in re.findall(r"\d[\d,]*(?:\.\d+)?(?:/\d+)?", span):
        if len(x.replace(".", "").replace(",", "")) < 2:
            continue
        # "0.855 (47/55)" is the manuscript's 47/55 written as a decimal
        same = any(abs(a / b - float(x)) < 0.0006 for a, b in fractions if b and re.fullmatch(r"\d\.\d{3}", x))
        check(same or norm(x) in corpus, "letter bold number occurs in the manuscript", "letter: **%s**" % span[:60], x)

# ---------------------------------------------------------------- C. pointers
heads = {m.group(1) for m in re.finditer(r"(?m)^#{2,5}\s+(\d+(?:\.\d+)*)\.?\s", manu)}
cited = sorted({m.group(1) for m in re.finditer(r"§\s?(\d+(?:\.\d+)*)", letter)}, key=lambda s: [int(x) for x in s.split(".")])
missing = [s for s in cited if s not in heads]
# supplement codes are positional in build_supplementary_docx.py: S1..S(n-1) plus S5a
supp_src = read(ROOT / "scripts/build_supplementary_docx.py")
n_supp = len(re.findall(r'\("([^"]+\.md)", (?:True|False)\)', supp_src[supp_src.find("SECTIONS = ["):supp_src.find("]", supp_src.find("SECTIONS = ["))]))
supp_valid = {"S%d" % i for i in range(1, n_supp)} | ({"S5a"} if "S5a" in supp_src else set())
supp_cited = set(re.findall(r"\bS(\d+[a-z]?)\b", letter))
for s in missing:
    # §1.1 and §6 are the reviewer's own numbering or a supplement section (S2 §1.1, S5 §6)
    check(bool(re.search(r"S\d+\s*§\s*%s\b" % re.escape(s), letter)), "cited section exists as a heading", "letter: §" + s, "no such heading in the manuscript")
for s in sorted(supp_cited):
    check(("S" + s) in supp_valid, "cited supplement exists", "letter: S" + s)
tab_cited = sorted({int(x) for x in re.findall(r"(?i)table\s+(\d)\b", letter)})
for n in tab_cited:
    check(n in number_of.values(), "cited table exists", "letter: Table %d" % n)
for n in sorted({int(x) for x in re.findall(r"(?i)figure\s+(\d)\b", letter)}):
    check(bool(legend_block(n)), "cited figure has a legend", "letter: Figure %d" % n)

# ---------------------------------------------------------------- D. named-location claims
t3, t4, t5 = tables.get("table3_validation.md", ""), tables.get("table6_performance.md", ""), tables.get("table7_failure_root_cause.md", "")


def header(tab: str) -> list[str]:
    for line in tab.splitlines():
        if line.startswith("|"):
            return [c.strip() for c in line.strip("|").split("|")]
    return []


for m in re.finditer(r'Table (\d) (?:carries a|new)\s*"([^"]+)" column', flat):
    n, col = int(m.group(1)), m.group(2)
    tab = tables.get(name_of.get(n, ""), "")
    check(col in header(tab), "quoted column name is in the cited table header", "letter: Table %d column \"%s\"" % (n, col))
for m in re.finditer(r"Table (\d) column `([^`]+)`", flat):
    n, col = int(m.group(1)), m.group(2)
    check(col in header(tables.get(name_of.get(n, ""), "")), "named column is in the cited table", "letter: Table %d column `%s`" % (n, col))

# phrases the letter attributes to a table note or a legend, in bold or in quotes
for m in re.finditer(r"Table (\d)(?:'s)? note says it is (?:a\s+)?\*\*([^*]+)\*\*", flat):
    n, phrase = int(m.group(1)), m.group(2)
    note = "\n".join(l for l in tables.get(name_of.get(n, ""), "").splitlines() if not l.startswith("|"))
    check(norm(phrase) in norm(note), "phrase attributed to a table note is in that note", "letter: Table %d note" % n, phrase)
# only bold numbers count: the sentence before the mention also quotes the withdrawn value (0.807)
for m in re.finditer(r"the (Figure \d) legend", flat):
    n = int(m.group(1).split()[1])
    window = flat[max(m.start() - 220, 0):m.start()]
    for b in re.finditer(r"\*\*([^*\n]+)\*\*", window):
        for x in re.findall(r"\d+\.\d+", b.group(1)):
            check(x in legend_block(n), "number attributed to a legend is in that legend", "letter: %s legend" % m.group(1), x)

# the Figure 4 direction split that two responses rely on
check("MEDIUM→LOW" in legend_block(4) and "11" in legend_block(4),
      "Figure 4 legend reports the direction split of the arbiter revisions", "figure_legends.md: Figure 4")

# section 2.5 must carry the qualifications of the two case reports (Major 1 / Major 3)
for pmid in ("27453705", "10994537"):
    check(pmid in methods and pmid in results_md, "case-report qualification in §2.5 and Results", "methods.md/results.md: PMID " + pmid)
check("remediation case" in methods, "remediation case labelled where the dataset is defined", "methods.md §2.5")
check("remediation" in t3, "remediation case marked in Table 3", "table3_validation.md")
check("Label absence" in t3, "label-absence layer named in Table 3", "table3_validation.md")

# "Now Table N" rows of the file-changed table
for m in re.finditer(r"\| `(outputs/tables/[^`]+)` \| Now Table (\d)", flat):
    f, n = Path(m.group(1)).name, int(m.group(2))
    check(number_of.get(f) == n, "'Now Table N' matches the typeset number", "letter: %s" % f, "typeset as Table %s" % number_of.get(f))

# figure stem mapping
for m in re.finditer(r"`(figure\d+_[a-z_]+)` = Figure (\d)", flat):
    stem, n = m.group(1), m.group(2)
    check(stem.startswith("figure%s_" % n) and (FIG_DIR / (stem + ".tiff")).is_file(),
          "figure stem mapping matches the uploaded files", "letter: %s = Figure %s" % (stem, n))

# word counts quoted in the letter
before_lim = len(discussion.split("Limitations.")[0].split())
total_disc = len(discussion.split())
m = re.search(r"runs to ([\d,]+) words before Limitations, and the section to ([\d,]+) words", flat)
if m:
    check(int(m.group(1).replace(",", "")) == before_lim and int(m.group(2).replace(",", "")) == total_disc,
          "Discussion word counts in Minor 10 match discussion.md", "letter: Minor 10", "%d / %d" % (before_lim, total_disc))
m = re.search(r"\(([\d,]+) words across the four sections and the legends\)", flat)
if m:
    total = sum(len(read(p).split()) for p in sorted(SECTIONS.glob("*.md"))) + len(read(LEGENDS).split())
    check(int(m.group(1).replace(",", "")) == total, "condensed word total matches the sources", "letter: Files changed", str(total))

# ---------------------------------------------------------------- report
for ok, name, where, why in RESULTS:
    print("%s | %s | %s%s" % ("PASS" if ok else "FAIL", name, where, "" if ok else " | " + why))
failed = sum(1 for r in RESULTS if not r[0])
print("SUMMARY | %d | %d" % (len(RESULTS), failed))
sys.exit(1 if failed else 0)
