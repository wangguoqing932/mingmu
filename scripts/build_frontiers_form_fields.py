# -*- coding: utf-8 -*-
"""Regenerate the Frontiers submission form snapshot from the current manuscript.

The form fields are a copy of the submitted title/abstract/methods. They used to be
maintained by hand, so they lagged the manuscript (XREFS-04). This script derives
them from outputs/paper/manuscript.en.md and refuses to write a file that does not
contain the corrected claims.

    python -X utf8 scripts/build_frontiers_form_fields.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "outputs/paper/manuscript.en.md"
OUT = ROOT / "outputs/submission/frontiers_upload/_form_fields.json"

SHORT_TITLE = "Mingmu: rule-based FDI screening in glaucoma"
KEYWORDS = [
    "food–drug interaction",
    "glaucoma",
    "decision support system",
    "rule engine",
    "knowledge graph",
    "large language model",
    "catalogue conformance",
    "reference standard",
]

# Author metadata is stable across manuscript revisions; the manuscript carries the
# names, affiliations, ORCIDs and the corresponding e-mail. The second e-mail is not
# printed in the manuscript and is retained from the submission record.
#
# R1-04: the title page reads "Guoqing Wang 1, Xianglong Yi 1,2 *" (manuscript.en.md:3),
# so the author records must not share one affiliation.  Each record lists its own
# affiliation numbers and full strings, copied from manuscript.en.md:5-6.
AFFILIATIONS = {
    1: "Department of Ophthalmology, The First Affiliated Hospital of Xinjiang Medical University, Urumqi, Xinjiang, China",
    2: "Xinjiang Medical University, Xinjiang, China",
}
AUTHORS = [
    {
        "first": "Guoqing",
        "last": "Wang",
        "email": "17690924120@163.com",
        "orcid": "0009-0002-6154-6990",
        "affiliation_numbers": [1],
        "affiliations": [AFFILIATIONS[1]],
    },
    {
        "first": "Xianglong",
        "last": "Yi",
        "email": "yixianglong1010@163.com",
        "orcid": "0000-0002-8222-7836",
        "corresponding": True,
        "affiliation_numbers": [1, 2],
        "affiliations": [AFFILIATIONS[1], AFFILIATIONS[2]],
    },
]


def section(lines: list[str], start: str, end: str) -> str:
    try:
        i = next(k for k, line in enumerate(lines) if line.strip() == start)
    except StopIteration:
        raise SystemExit(f"section not found: {start}") from None
    j = next((k for k in range(i + 1, len(lines)) if lines[k].strip() == end), len(lines))
    return "\n".join(lines[i + 1:j])


def _table_to_prose(block: list[str]) -> str:
    """Transcribe one Markdown table as running text.

    R1-03: the Methods field must be plain text.  Table 4 (reference kinds) is set
    inline in §2.5.1, so dropping the pipe rows would delete the content the form is
    supposed to carry; each row becomes one sentence instead.
    """
    rows: list[list[str]] = []
    for line in block:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue  # |---|---| separator row
        rows.append(cells)
    if len(rows) < 2:
        return ""
    header = [h.strip().lower() for h in rows[0]]
    sentences = []
    for row in rows[1:]:
        rest = "; ".join(
            f"{header[i]}: {cell.replace(';', ',')}"
            for i, cell in enumerate(row[1:], start=1)
            if i < len(header) and cell and cell != "-"
        )
        if rest:
            sentences.append(f"{header[0].capitalize()} '{row[0]}' — {rest}.")
    return " ".join(sentences)


def _tables_to_prose(md: str) -> str:
    """Replace every block of consecutive pipe rows with its prose transcription."""
    out: list[str] = []
    block: list[str] = []
    for line in md.splitlines() + [""]:
        if line.lstrip().startswith("|"):
            block.append(line)
            continue
        if block:
            prose = _table_to_prose(block)
            if prose:
                out.append(prose)
            block = []
        if line:
            out.append(line)
    return "\n".join(out)


def plain(md: str) -> str:
    """Markdown -> the plain text the submission form stores."""
    md = md.replace("^[", "[")          # footnotes become bracketed citations
    # R1-03: no ATX headings in the form field; keep the number and close the heading
    # with a full stop so "2.5.1 Reference standard …" does not run into the next sentence.
    md = re.sub(
        r"(?m)^[ \t]*#{1,6}[ \t]+(.+?)[ \t]*$",
        lambda m: m.group(1) + ("" if m.group(1).endswith((".", ":", "?", "!")) else "."),
        md,
    )
    md = _tables_to_prose(md)           # pipe tables become running text
    md = md.replace("**", "")           # bold markers
    md = md.replace("`", "")            # inline-code markers are markdown, not form text
    md = re.sub(r"\s+", " ", md)
    return md.strip()


def main() -> int:
    lines = SRC.read_text(encoding="utf-8").splitlines()
    title = next(line for line in lines if line.startswith("# ")).lstrip("# ").strip()
    # The abstract field is the abstract only; the keyword list has its own field.
    abstract = plain(section(lines, "## Abstract", "## 1. Introduction").split("**Keywords:**")[0])
    methods = plain(section(lines, "## 2. Materials and methods", "## 3. Results"))
    kw_line = next(line for line in lines if line.startswith("**Keywords:**"))
    # R1-03: the keyword field is form text, so it gets the same Markdown stripping as
    # the abstract — the raw split used to emit "** food–drug interaction" as keyword 0.
    keywords = [k for k in (plain(part) for part in kw_line.split(":", 1)[1].split(";")) if k]

    payload = {
        "title": title,
        "short_title": SHORT_TITLE,
        "keywords": keywords or KEYWORDS,
        "abstract": abstract,
        "methods": methods,
        "authors": AUTHORS,
    }

    required = {
        "eight_rules": "Eight rules carry C or D (A 3, B 5, C 7, D 1)",
        "endpoint": "no single-endpoint statement",
        "graph_count": "1,265 of the 1,320 graded in-scope predictions (95.8%)",
        "graph_caveat": "not reproduced exactly",
        "graph_not_fill_rate": "not as a verified knowledge-graph fill rate",
        "turmeric": "the case is in the seven-case series",
        "citations": "41 citations: 30 formally verified, 11 authoritative",
    }
    body = payload["abstract"] + " " + payload["methods"]
    missing = [name for name, text in required.items() if text not in body]
    if missing:
        raise SystemExit("manuscript lacks corrected claim(s): " + ", ".join(missing))

    # R1-03 / R1-04: the form fields are plain text and the author block must mirror the
    # title page.  Fail here rather than write a snapshot a reviewer can see is markup.
    problems = []
    if keywords[:1] != ["food–drug interaction"]:
        problems.append(f"keywords[0] is {keywords[0]!r}, expected 'food–drug interaction'")
    for field in ("abstract", "methods"):
        for token, label in (("### ", "ATX heading"), ("|", "pipe table")):
            if token in payload[field]:
                problems.append(f"{field} still contains a {label} ({token!r})")
    for author in AUTHORS:
        if not author.get("affiliations"):
            problems.append(f"{author['last']} has no affiliation")
    yi = next(a for a in AUTHORS if a["last"] == "Yi")
    if yi["affiliation_numbers"] != [1, 2] or len(yi["affiliations"]) != 2:
        problems.append("corresponding author must carry both title-page affiliations")
    if problems:
        raise SystemExit("[frontiers] form snapshot rejected: " + "; ".join(problems))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[frontiers] wrote {OUT} ({OUT.stat().st_size:,} bytes)")
    print(f"[frontiers] abstract {len(abstract):,} chars, methods {len(methods):,} chars")
    return 0


if __name__ == "__main__":
    sys.exit(main())
