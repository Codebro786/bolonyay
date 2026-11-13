"""Parser for the Legislative Department's PDF of the Constitution of India.

Splits the official text into Articles (including inserted ones such as 21A
and omitted ones such as 31) and Schedules, each tagged with its PDF pages
and Part. The parser never invents text: every Provision.text is a slice of
the PDF's own extracted text.
"""

import bisect
import re
from typing import List

from ..models import LegalSource, Provision
from .common import (
    OMITTED_BODY, PROVISION_HEAD as ARTICLE_HEAD, in_sequence, normalise,
    provision_key as _article_key, read_pages, strip_footnotes, tidy_provision_text, trim_trailing,
)

PART_HEAD = re.compile(
    r"^[ \t]*(?:\d{1,2}\[|\[)?[ \t]*PART[ \t]+(?P<num>[IVXL]+[A-Z]?)[ \t]*\n(?:[ \t]*\n)?"
    r"[ \t]*(?:\d{1,2}\[|\[)?(?P<title>[A-Z][A-Z ,'\-—&]{2,80}?)[\]\d* \t]*$",
    re.MULTILINE,
)
ORDINALS = ["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH", "SEVENTH",
            "EIGHTH", "NINTH", "TENTH", "ELEVENTH", "TWELFTH"]
SCHEDULE_HEAD = re.compile(
    r"^[ \t]*(?:\d{1,2}\[|\[)?[ \t]*(?P<num>" + "|".join(ORDINALS) + r")[ \t]+SCHEDULE\b",
    re.MULTILINE,
)
APPENDIX_HEAD = re.compile(r"^[ \t]*APPENDIX[ \t]+[IVX]+\b", re.MULTILINE)

RUNNING_TITLE = re.compile(r"^\s*\d*\s*THE\s+CONSTITUTION\s+OF\s+INDIA\s*\d*\s*$", re.IGNORECASE)
RUNNING_PART = re.compile(r"^\s*\((?P<label>(?:Part|[A-Z][a-z]+\s+Schedule)[^)]*)\)\s*$")


class ConstitutionParser:
    name = "constitution"

    def parse(self, source: LegalSource, path) -> List[Provision]:
        pages = read_pages(path)
        body_start = self._find_body_start(pages)

        pieces, offsets, page_numbers, page_parts = [], [], [], []
        cursor = 0
        current_part = ""
        for index in range(body_start, len(pages)):
            text, part = self._clean_page(pages[index])
            current_part = part or current_part
            offsets.append(cursor)
            page_numbers.append(index + 1)
            page_parts.append(current_part)
            pieces.append(text + "\n")
            cursor += len(text) + 1
        body = "".join(pieces)

        def page_at(position: int) -> int:
            return page_numbers[max(0, bisect.bisect_right(offsets, position) - 1)]

        parts = [
            (m.start(), f"Part {m.group('num')} — {m.group('title').strip().title()}")
            for m in PART_HEAD.finditer(body)
        ]
        part_starts = [position for position, _ in parts]

        def part_at(position: int) -> str:
            index = bisect.bisect_right(part_starts, position) - 1
            if index >= 0:
                return parts[index][1]
            return page_parts[max(0, bisect.bisect_right(offsets, position) - 1)]

        boundaries = self._find_boundaries(body)
        provisions = []
        for i, (start, content_start, unit, num, head, status) in enumerate(boundaries):
            end = boundaries[i + 1][0] if i + 1 < len(boundaries) else self._body_end(body, start)
            # A Part heading between two provisions belongs to neither.
            next_part = bisect.bisect_right(part_starts, start)
            if unit == "Article" and next_part < len(part_starts) and part_starts[next_part] < end:
                end = part_starts[next_part]
            raw = body[content_start:end]
            if unit == "Article":
                raw = self._trim_trailing(raw)
            if unit == "Article" and OMITTED_BODY.match(raw):
                status = "omitted"
            heading = re.sub(r"^\d{1,2}\[|[\[\]]", "", tidy_provision_text(head)).strip(" .")
            if unit == "Schedule":
                num = num.title()
            provisions.append(Provision(
                source_id=source.id,
                unit=unit,
                number=num,
                heading=heading or f"{num} Schedule",
                text=tidy_provision_text(raw),
                page_start=page_at(start),
                page_end=page_at(max(start, end - 1)),
                part=part_at(start) if unit == "Article" else "Schedules",
                status=status,
            ))
        return provisions

    # ------------------------------------------------------------------
    @staticmethod
    def _find_body_start(pages: List[str]) -> int:
        for index, text in enumerate(pages):
            if re.search(r"\n\s*\[?1\.\s*Name\s+and\s+territory[^\n]*\.\s*[—–]", normalise(text)):
                return index
        raise ValueError("Could not locate Article 1 in the Constitution PDF.")

    @staticmethod
    def _clean_page(text: str):
        lines = normalise(text).split("\n")
        part = ""
        kept = []
        for position, line in enumerate(lines):
            if position < 4 and RUNNING_TITLE.match(line):
                continue
            match = RUNNING_PART.match(line) if position < 4 else None
            if match:
                part = re.sub(r"\s+", " ", match.group("label")).replace(".—", " — ").strip()
                continue
            kept.append(line)
        return strip_footnotes("\n".join(kept)), part

    _trim_trailing = staticmethod(trim_trailing)

    @staticmethod
    def _body_end(body: str, start: int) -> int:
        match = APPENDIX_HEAD.search(body, start)
        return match.start() if match else len(body)

    _in_sequence = staticmethod(in_sequence)

    def _find_boundaries(self, body: str):
        appendix = APPENDIX_HEAD.search(body)
        limit = appendix.start() if appendix else len(body)

        accepted, last_key, schedules_from = [], None, None
        for match in ARTICLE_HEAD.finditer(body):
            if match.start() >= limit:
                break
            num = match.group("num")
            key = _article_key(num)
            if last_key is None:
                if key != (1, ""):
                    continue
            elif not self._in_sequence(key, last_key):
                # A superscript footnote digit can fuse with the number ("132A." for
                # footnote 1 + Article 32A). Accept the shorter number only if it fits.
                for cut in (1, 2):
                    if len(num) > cut and num[cut:][0].isdigit() and self._in_sequence(_article_key(num[cut:]), last_key):
                        num, key = num[cut:], _article_key(num[cut:])
                        break
                else:
                    continue  # out-of-sequence number: a list item or cross-reference, not a heading
            accepted.append((match.start(), match.end(), "Article", num, match.group("head"), "in_force"))
            last_key = key
            if key[0] == 395:
                schedules_from = match.end()

        if schedules_from is not None:
            last_ordinal = -1
            for match in SCHEDULE_HEAD.finditer(body, schedules_from):
                if match.start() >= limit:
                    break
                ordinal = ORDINALS.index(match.group("num"))
                if ordinal <= last_ordinal:
                    continue
                line_end = body.find("\n", match.end())
                next_end = body.find("\n", line_end + 1)
                heading = body[line_end + 1:next_end].strip() if line_end != -1 else ""
                accepted.append((match.start(), match.start(), "Schedule", match.group("num"), heading, "in_force"))
                last_ordinal = ordinal
        accepted.sort(key=lambda item: item[0])
        return accepted
