"""Parser for Central Acts published on India Code (indiacode.gov.in).

Works for the Legislative Department's "updated text" PDFs, e.g. the
Bharatiya Nyaya Sanhita, Bharatiya Nagarik Suraksha Sanhita and Bharatiya
Sakshya Adhiniyam. Produces one Provision per Section, tagged with its
Chapter and PDF pages. Schedules (tables and forms) are not parsed yet.
"""

import bisect
import re
from collections import Counter
from typing import List

from ..models import LegalSource, Provision
from .common import (
    OMITTED_BODY, PROVISION_HEAD, in_sequence, normalise, provision_key, read_pages,
    strip_footnotes, tidy_provision_text, trim_trailing,
)

CHAPTER_HEAD = re.compile(
    r"^[ \t]*(?:\d{1,2}\[|\[)?[ \t]*CHAPTER[ \t]+(?P<num>[IVXL]+[A-Z]?)[ \t]*\n(?:[ \t]*\n)?"
    r"[ \t]*(?:\d{1,2}\[|\[)?(?P<title>[A-Z][A-Z ,'\-—&()]{2,120}?)[\]\d* \t.]*$",
    re.MULTILINE,
)
SCHEDULE_START = re.compile(r"^[ \t]*(?:THE[ \t]+)?(?:[A-Z]+[ \t]+)?SCHEDULE[ \t]*$", re.MULTILINE)
WATERMARK = re.compile(r"^\s*IndiaCode\s*$")
TRAILING_WATERMARK = re.compile(r"\s*IndiaCode\s*$")  # stamped by India Code on download
PAGE_NUMBER = re.compile(r"^\s*\d{1,4}\s*$")


def _title(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().title()


_ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}


def _roman(numeral: str) -> int:
    numeral = re.sub(r"[^IVXL]", "", numeral)
    total = 0
    for i, ch in enumerate(numeral):
        value = _ROMAN[ch]
        total += -value if i + 1 < len(numeral) and _ROMAN[numeral[i + 1]] > value else value
    return total


def _label_chapters(matches):
    """Chapter labels by position. If the PDF's text layer lacks a heading (e.g.
    BNSS Chapter V), the boundary is unknown, so the sections between the
    neighbouring headings get an explicit "IV–V" label instead of a wrong one."""
    labels = []
    for i, m in enumerate(matches):
        label = f"Chapter {m.group('num')} — {_title(m.group('title'))}"
        if i + 1 < len(matches):
            nxt = matches[i + 1].group("num")
            if _roman(nxt) - _roman(m.group("num")) > 1:
                label = f"Chapter {m.group('num')}–{_int_to_roman(_roman(nxt) - 1)} (heading missing from PDF text)"
        labels.append((m.start(), label))
    return labels


def _int_to_roman(value: int) -> str:
    out = ""
    for number, numeral in ((50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while value >= number:
            out += numeral
            value -= number
    return out


_WORD = re.compile(r"[A-Za-z]+")
# Real words that must never be glued to a neighbour ("any one", "be fore" stays
# a pair only if "before" is rarer, which it never is for these).
_COMMON = {
    "a", "an", "the", "of", "in", "on", "to", "by", "or", "and", "for", "any", "one", "be", "is",
    "as", "at", "it", "no", "not", "all", "if", "he", "she", "his", "her", "may", "such", "that",
    "this", "with", "from", "under", "other", "shall", "where", "which", "who", "was", "are", "has",
    "have", "had", "made", "out", "up", "so", "do", "per", "its", "into", "over", "time", "case",
    "act", "part", "some", "own", "every", "where", "there", "here", "with", "set", "off", "down",
}


def _vocabulary(body: str) -> Counter:
    return Counter(w.lower() for w in _WORD.findall(body))


def repair_split_words(text: str, vocab: Counter) -> str:
    """Join word fragments split by the PDF's text layer ("Req uest" -> "Request").

    Adjacent fragments are joined only when the joined word occurs intact
    elsewhere in the same Act more often than a fragment does on its own. A
    common word ("of fice") is joined only to a fragment that is not a word, so
    real word pairs ("of the", "any one") are never merged."""
    tokens = re.split(r"( )", text)
    out = []
    for token in tokens:
        if out and token and token != " " and len(out) >= 2 and out[-1] == " ":
            left = out[-2]
            if _WORD.fullmatch(left) and _WORD.fullmatch(token) and token[0].islower():
                merged = vocab[(left + token).lower()]
                l_count, r_count = vocab[left.lower()], vocab[token.lower()]
                l_common, r_common = left.lower() in _COMMON, token.lower() in _COMMON
                if merged and not (l_common and r_common):
                    if l_common or r_common:
                        other = r_count if l_common else l_count
                        ok = other <= 2 and merged >= 3
                    else:
                        ok = min(l_count, r_count) < merged or min(l_count, r_count) <= 3
                    if ok:
                        out[-2:] = [left + token]
                        continue
        out.append(token)
    return "".join(out)


class IndiaCodeActParser:
    name = "india_code_act"

    def parse(self, source: LegalSource, path) -> List[Provision]:
        pages = read_pages(path)
        body_start = self._find_body_start(pages)

        pieces, offsets, page_numbers = [], [], []
        cursor = 0
        for index in range(body_start, len(pages)):
            text = self._clean_page(pages[index])
            offsets.append(cursor)
            page_numbers.append(index + 1)
            pieces.append(text + "\n")
            cursor += len(text) + 1
        body = "".join(pieces)

        def page_at(position: int) -> int:
            return page_numbers[max(0, bisect.bisect_right(offsets, position) - 1)]

        chapters = _label_chapters(list(CHAPTER_HEAD.finditer(body)))
        chapter_starts = [position for position, _ in chapters]

        def chapter_at(position: int) -> str:
            index = bisect.bisect_right(chapter_starts, position) - 1
            return chapters[index][1] if index >= 0 else ""

        vocab = _vocabulary(body)
        heads = self._find_sections(body)
        body_end = self._body_end(body, heads[-1][0] if heads else 0)
        provisions = []
        for i, (start, content_start, num, head) in enumerate(heads):
            end = heads[i + 1][0] if i + 1 < len(heads) else body_end
            next_chapter = bisect.bisect_right(chapter_starts, start)
            if next_chapter < len(chapter_starts) and chapter_starts[next_chapter] < end:
                end = chapter_starts[next_chapter]
            raw = trim_trailing(body[content_start:end])
            heading = re.sub(r"^\d{1,2}\[|[\[\]]", "", tidy_provision_text(head)).strip(" .")
            heading = repair_split_words(heading, vocab)
            provisions.append(Provision(
                source_id=source.id,
                unit="Section",
                number=num,
                heading=heading,
                text=tidy_provision_text(raw),
                page_start=page_at(start),
                page_end=page_at(max(start, end - 1)),
                part=chapter_at(start),
                status="omitted" if OMITTED_BODY.match(raw) else "in_force",
            ))
        return provisions

    # ------------------------------------------------------------------
    @staticmethod
    def _find_body_start(pages: List[str]) -> int:
        for index, text in enumerate(pages):
            if re.search(r"(?m)^\s*1\.\s*Short\s+title[^\n]*?\.?\s*[—–]", normalise(text)):
                return index
        raise ValueError("Could not locate Section 1 (Short title) in the Act PDF.")

    @staticmethod
    def _clean_page(text: str) -> str:
        lines = [
            TRAILING_WATERMARK.sub("", line)
            for line in normalise(text).split("\n")
            if not WATERMARK.match(line)
        ]
        # Drop the printed page number at the top of the page.
        while lines and (not lines[0].strip() or PAGE_NUMBER.match(lines[0])):
            lines.pop(0)
        return strip_footnotes("\n".join(lines))

    @staticmethod
    def _body_end(body: str, last_section_start: int) -> int:
        match = SCHEDULE_START.search(body, last_section_start)
        return match.start() if match else len(body)

    @staticmethod
    def _find_sections(body: str):
        accepted, last_key = [], None
        for match in PROVISION_HEAD.finditer(body):
            num = match.group("num")
            key = provision_key(num)
            if last_key is None:
                if key != (1, ""):
                    continue
            elif not in_sequence(key, last_key):
                for cut in (1, 2):  # superscript footnote digit fused to the number
                    if len(num) > cut and num[cut:][0].isdigit() and in_sequence(provision_key(num[cut:]), last_key):
                        num, key = num[cut:], provision_key(num[cut:])
                        break
                else:
                    continue
            accepted.append((match.start(), match.end(), num, match.group("head")))
            last_key = key
        return accepted
