# -*- coding: utf-8 -*-
"""One definition of the manuscript word counts, shared by every artefact (R1-05).

The title page (scripts/make_docx.py) and the submission checklist
(scripts/build_submission_pkg_local.py) used to count different spans with different
tokenisers: the title page counted Introduction -> Ethics statement with whitespace
(9,791 words), the checklist counted Introduction -> Figure legends with a regex
(10,734 words) under the label "Intro->Discussion".  Neither slice was what the label
said, and the two artefacts therefore disagreed on the same manuscript.

R1-05 fixes the definition here, once:

  * main text = ``## 1. Introduction`` up to (excluding) ``## Ethics statement`` — the
    whole numbered body, Conclusions included; no ethics/data-availability/
    author-contribution/funding/COI/GenAI back matter, no figure legends, no references;
  * abstract = ``## Abstract`` up to (excluding) the ``**Keywords:**`` line;
  * tokeniser = whitespace (``str.split``), the convention the word-processor count and
    the title page already used.  Do not reintroduce the regex tokeniser for a number
    that is compared with a journal cap.

Both callers import these functions so the two artefacts cannot drift again.  Change a
marker or the tokeniser here, never in one caller only.

    >>> from text_limits import main_text_words
    >>> main_text_words(open("outputs/paper/manuscript.en.md", encoding="utf-8").read())
"""
from __future__ import annotations

# English manuscript markers (outputs/paper/manuscript.en.md).
EN_ABSTRACT_START = "## Abstract"
EN_BODY_START = "## 1. Introduction"
EN_BODY_END = "## Ethics statement"      # first back-matter heading after Conclusions
EN_KEYWORDS = "**Keywords:**"

# Chinese manuscript markers (outputs/paper/manuscript.md), same definition.
ZH_ABSTRACT_START = "## 摘要"
ZH_BODY_START = "## 1. 引言"
ZH_BODY_END = "## 伦理声明"              # first back-matter heading after 结论
ZH_KEYWORDS = "**关键词"


def slice_between(text: str, start: str, end: str) -> str:
    """Return the text strictly between the first ``start`` line and the next ``end``.

    Raises ValueError when either marker is missing: a silently empty slice would
    report a zero word count, which is worse than a failed build.
    """
    i = text.find(start)
    if i < 0:
        raise ValueError(f"section marker not found: {start!r}")
    j = text.find(end, i + len(start))
    if j < 0:
        raise ValueError(f"section marker not found after {start!r}: {end!r}")
    return text[i + len(start):j]


def tokens(text: str) -> int:
    """Whitespace tokeniser used for every reported word count."""
    return len(text.split())


def abstract_words(text: str) -> int:
    """Abstract word count, keyword list excluded."""
    body = slice_between(text, EN_ABSTRACT_START, EN_BODY_START)
    body = body.split(EN_KEYWORDS)[0]
    return tokens(body)


def main_text_words(text: str) -> int:
    """Main-text word count: Introduction through Conclusions, back matter excluded."""
    return tokens(slice_between(text, EN_BODY_START, EN_BODY_END))


def manuscript_words(text: str) -> int:
    """Whole-manuscript word count, same whitespace tokeniser."""
    return tokens(text)


def abstract_words_zh(text: str) -> int:
    """Chinese abstract length in characters (CJK ideographs only)."""
    body = slice_between(text, ZH_ABSTRACT_START, ZH_BODY_START)
    body = "\n".join(l for l in body.splitlines() if not l.strip().startswith(ZH_KEYWORDS))
    return len([c for c in body if "\u4e00" <= c <= "\u9fff"])
