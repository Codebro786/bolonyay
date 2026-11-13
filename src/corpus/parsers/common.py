"""PDF text helpers shared by parsers for official Government of India PDFs."""

import re
from typing import List, Tuple

from pypdf import PdfReader

# Footnotes on Legislative Department PDFs record amendment history, e.g.
# "1. Subs. by the Constitution (Seventh Amendment) Act, 1956, ...". They sit at
# the bottom of each page and restart at 1, so everything from the first such
# line onwards is dropped from the provision text.
FOOTNOTE_START = re.compile(
    r"^\s*\*?\s*\d{1,2}\.\s*(?:Subs\.|Ins\.|Omitted|Added|Rep\.|Renumbered|Re-numbered|The\s|Cl\.|Art\.|Arts\.|"
    r"Sub-|Now\s|See\s|Vide|Came|Original|In\s|Certain|For\s|Words|Para|Proviso|Expln|Sch\.|Item|Entry|Entries|"
    r"w\.e\.f|Brought|Section|S\.\s|Ss\.|By\s|Amended|Inserted|Substituted|Clause|Sub-clause|Ibid)",
)

HYPHEN_GAP = re.compile(r"(\w) -(\w)")          # "sub -clause" -> "sub-clause"
FOOTNOTE_MARK = re.compile(r"(?<![\w(])\d{1,2}\[")  # "2[21A." -> "[21A."
MULTISPACE = re.compile(r"[ \t]{2,}")


PRIVATE_USE = re.compile(r"[-]")  # symbol-font glyphs such as "**"
_SQUASH = re.compile(r"\s+")


def _footnote_text(page) -> str:
    """Text printed in the page's footnote font (smaller than the body font).

    Legislative Department PDFs set body text at one size and footnotes about
    1.5 pt smaller; superscript markers are smaller still and stay with the body.
    """
    sizes, fragments = {}, []

    def visit(text, cm, tm, font_dict, font_size):
        if not text.strip():
            return
        size = round(font_size * (tm[3] or 1) * (cm[3] or 1), 1)
        sizes[size] = sizes.get(size, 0) + len(text)
        fragments.append((size, text))

    page.extract_text(visitor_text=visit)
    if not sizes:
        return ""
    body = max(sizes, key=sizes.get)
    note = "".join(t for s, t in fragments if body - 3.0 <= s <= body - 0.75)
    return _SQUASH.sub("", note)


def read_pages(path) -> List[str]:
    """Extract each page's text with footnote lines removed."""
    pages = []
    for page in PdfReader(str(path)).pages:
        text = page.extract_text() or ""
        notes = _footnote_text(page)
        if notes:
            kept = []
            for line in text.split("\n"):
                squashed = _SQUASH.sub("", line)
                if len(squashed) >= 4 and squashed in notes:
                    continue
                kept.append(line)
            text = "\n".join(kept)
        pages.append(PRIVATE_USE.sub("", text))
    return pages


def strip_footnotes(page_text: str) -> str:
    """Fallback for footnotes the font check missed: drop a trailing block that
    starts with an amendment note ("1. Subs. by ...") at the end of the page."""
    lines = page_text.split("\n")
    for index, line in enumerate(lines):
        if FOOTNOTE_START.match(line) and re.match(r"^\s*\*?\s*1\.", line) and index > len(lines) * 0.5:
            return "\n".join(lines[:index])
    return page_text


def normalise(text: str) -> str:
    text = text.replace(" ", " ")
    text = HYPHEN_GAP.sub(r"\1-\2", text)
    text = MULTISPACE.sub(" ", text)
    return text


def tidy_provision_text(text: str) -> str:
    """Make extracted text readable while keeping the official wording."""
    text = FOOTNOTE_MARK.sub("[", text)
    lines = [line.strip() for line in text.split("\n")]
    text = "\n".join(line for line in lines if line)
    # Re-join hard-wrapped lines unless the next line starts a clause/sub-clause.
    text = re.sub(r"\n(?!\(\w{1,5}\)|\[\(|Explanation|Provided)", " ", text)
    return re.sub(r" {2,}", " ", text).strip()


# ---------------------------------------------------------------------------
# Numbered-provision helpers shared by the Constitution and Act parsers.
# ---------------------------------------------------------------------------
# Matches "21. Heading.—", "2[21A. Heading. —", "368. 1[Heading]. —" and
# "31. [Heading. ].—Omitted ...". A leading "2[" is a footnote marker for an
# inserted/substituted provision.
PROVISION_HEAD = re.compile(
    r"^[ \t]*(?:\d{1,2}\[|\[)?[ \t]*(?P<num>\d{1,3}[A-Z]{0,3})\.[ \t]*(?:[—–][ \t]*)?"
    r"(?P<head>[^\n—]{2,220}?(?:\n[^\n—]{1,220}?){0,3}?)[ \t]*[.\]]*[ \t]*[.\]]*[ \t]*[—–]+",
    re.MULTILINE,
)
OMITTED_BODY = re.compile(r"^\s*(?:Omitted|Rep\.)")

# Sub-headings have no closing punctuation; page numbers are bare digits.
TRAILING_NOISE = re.compile(r"^(?:\d{1,3}|\d{0,2}\[?[A-Z][A-Za-z ,'\-]{2,80}\]?)$")


def provision_key(num: str) -> Tuple[int, str]:
    match = re.match(r"(\d+)([A-Z]*)", num)
    return int(match.group(1)), match.group(2)


def in_sequence(key, last_key, max_jump: int = 20) -> bool:
    """Headings must appear in increasing order; big jumps are cross-references."""
    return key > last_key and key[0] <= last_key[0] + max_jump


def trim_trailing(raw: str) -> str:
    """Drop the next sub-heading, printed page numbers and blank lines that sit
    between one provision and the next."""
    lines = raw.rstrip().split("\n")
    while len(lines) > 1:
        last = lines[-1].strip()
        if not last or TRAILING_NOISE.match(last):
            lines.pop()
        else:
            break
    return "\n".join(lines)
