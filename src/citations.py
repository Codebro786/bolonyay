"""Find legal references in text, and check an answer's citations.

Used in two places with the same rules:
* retrieval: "What does Section 35 BNSS say?" -> exact lookup of that provision;
* answer check: every Article/Section the answer cites must be one of the
  official provisions that were actually retrieved.

Phase B: add judgment citation patterns ("(2017) 10 SCC 1") here.
"""

import re
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

# The letter suffix ("21A", "21a") must be attached to the number, so
# "Article 22 of the Constitution" stays "22".
ARTICLE_PATTERN = re.compile(r"(?:(?i:\barticles?|\bart\.)|अनुच्छेद)\s*(\d{1,3}[A-Za-z]{0,3})(?![A-Za-z])")
SECTION_PATTERN = re.compile(r"(?:(?i:\bsections?|\bsec\.|\bs\.)|धारा)\s*(\d{1,3}[A-Za-z]?)(?![A-Za-z])")
NEAR_CHARS = 60  # an Act name this close to "Section N" decides which Act is meant


@dataclass(frozen=True)
class Reference:
    source_id: Optional[str]   # None = Section number without an identifiable Act
    unit: str
    number: str


def abbreviation(source) -> str:
    """"BNSS" for Acts (first alias), "Constitution" otherwise."""
    if source.kind == "constitution":
        return "Constitution"
    return source.aliases[0].upper() if source.aliases else source.short_name


# Repealed codes. A Section number next to one of these belongs to the OLD law
# ("Section 379 IPC"), so it must not be attributed to BNS/BNSS/BSA.
REPEALED_CODES = {
    "ipc": r"\bi\.?\s?p\.?\s?c\b\.?|indian penal code|भारतीय दंड संहिता|भा\.?\s?द\.?\s?वि\.?",
    "crpc": r"\bcr\.?\s?p\.?\s?c\b\.?|code of criminal procedure|दंड प्रक्रिया संहिता",
    "iea": r"indian evidence act|भारतीय साक्ष्य अधिनियम,?\s*1872",
    "cpa1986": r"consumer protection act,?\s*1986",
}
OLD_LAW = "__repealed__"


def _dotted(alias: str) -> Optional[str]:
    """"bnss" -> pattern for "B.N.S.S." / "B. N. S. S" (how FIR forms often print it)."""
    if alias.isascii() and alias.isalpha() and 2 <= len(alias) <= 5:
        return r"(?<![a-z])" + r"\.?\s?".join(re.escape(ch) for ch in alias) + r"\.(?![a-z])"
    return None


def _alias_spans(text: str, sources: Dict) -> List[tuple]:
    lowered = text.lower()
    spans = []
    for source in sources.values():
        if source.kind == "constitution":
            continue
        for alias in source.aliases:
            patterns = [re.escape(alias)]
            if alias.isascii():
                patterns = [r"\b" + patterns[0] + r"\b"]
                dotted = _dotted(alias)
                if dotted:
                    patterns.append(dotted)
            for pattern in patterns:
                for match in re.finditer(pattern, lowered):
                    spans.append((match.start(), match.end(), source.id))
    for pattern in REPEALED_CODES.values():
        for match in re.finditer(pattern, lowered):
            spans.append((match.start(), match.end(), OLD_LAW))
    # A longer alias wins over one it contains ("b.n.s.s." over "b.n.s.").
    spans.sort(key=lambda s: (s[0], -(s[1] - s[0])))
    kept = []
    for span in spans:
        if not any(k[0] <= span[0] and span[1] <= k[1] and k != span for k in kept):
            kept.append(span)
    return kept


def find_references(text: str, sources: Dict) -> List[Reference]:
    text = text or ""
    refs: List[Reference] = []

    def add(ref):
        if ref not in refs:
            refs.append(ref)

    for match in ARTICLE_PATTERN.finditer(text):
        add(Reference("coi", "Article", match.group(1).replace(" ", "").upper()))

    spans = _alias_spans(text, sources)
    acts_in_text = {span[2] for span in spans if span[2] != OLD_LAW}
    section_hits = [(m.start(), m.end(), m.group(1).upper()) for m in SECTION_PATTERN.finditer(text)]
    # "BNS 103" / "BNSS s. 35" (Act name first, then the number)
    for start, end, source_id in spans:
        tail = re.match(r"\s*(?:,\s*)?(?:sections?|sec\.|s\.|धारा)?\s*(\d{1,3}[A-Za-z]?)\b", text[end:end + 25], re.IGNORECASE)
        if tail:
            section_hits.append((start, end + tail.end(), tail.group(1).upper(), source_id))

    for hit in section_hits:
        start, end, number = hit[0], hit[1], hit[2]
        if len(hit) == 4:
            if hit[3] != OLD_LAW:
                add(Reference(hit[3], "Section", number))
            continue
        near = [s for s in spans if s[0] - NEAR_CHARS <= end and s[1] + NEAR_CHARS >= start]
        if near:
            nearest = min(near, key=lambda s: min(abs(s[0] - end), abs(start - s[1])))
            if nearest[2] != OLD_LAW:   # an old-code number is not a BNS/BNSS/BSA number
                add(Reference(nearest[2], "Section", number))
        elif len(acts_in_text) == 1:
            add(Reference(next(iter(acts_in_text)), "Section", number))
        else:
            add(Reference(None, "Section", number))
    return refs


def describe(ref: Reference, sources: Dict) -> str:
    if ref.unit == "Article":
        return f"Article {ref.number}"
    if ref.source_id and ref.source_id in sources:
        return f"{abbreviation(sources[ref.source_id])} Section {ref.number}"
    return f"Section {ref.number} (Act not named)"


def check_citations(answer: str, evidence_keys: Iterable[str], sources: Dict) -> Dict:
    """`evidence_keys` are Provision.key values ("bnss:Section:35") that were retrieved."""
    retrieved = {key.lower() for key in evidence_keys}
    retrieved_sections = {key.split(":")[2] for key in retrieved if ":section:" in key}
    verified, unverified = [], []
    for ref in find_references(answer, sources):
        if ref.source_id is None:
            ok = ref.number.lower() in retrieved_sections
        else:
            ok = f"{ref.source_id}:{ref.unit}:{ref.number}".lower() in retrieved
        (verified if ok else unverified).append(describe(ref, sources))
    return {"cited": verified + unverified, "verified": verified, "unverified": unverified}


# Backwards-compatible helper used by tests and older code.
def cited_articles(text: str) -> List[str]:
    return [r.number for r in find_references(text, {}) if r.unit == "Article"]
