"""Data types shared by every legal source, parser and retriever.

A *LegalSource* is one official document (an Act, the Constitution, later a
judgment). A *Provision* is its smallest citable unit (Article, Section,
Schedule, ...). Everything downstream (index, citations, UI) works on
Provisions, so new kinds of sources only need a new parser.
"""

from dataclasses import asdict, dataclass, field
from typing import Optional


@dataclass(frozen=True)
class LegalSource:
    id: str                    # stable key, e.g. "coi", "bns"
    title: str                 # "The Constitution of India"
    short_name: str            # "Constitution of India" (used in citations)
    kind: str                  # "constitution" | "act" | (Phase B) "judgment", "state_act"
    unit: str                  # citation unit: "Article" | "Section"
    parser: str                # key into src.corpus.parsers.PARSERS
    file: str                  # path relative to data/
    sha256: str
    official_source_page: str
    edition: str = ""
    publisher: str = ""
    jurisdiction: str = "India (Central)"
    language: str = "en"
    license_note: str = ""
    enabled: bool = True
    aliases: tuple = ()        # lower-case names users write ("bnss", "भारतीय न्याय संहिता")


@dataclass
class Provision:
    source_id: str
    unit: str                  # "Article", "Section", "Schedule"
    number: str                # "21A", "103", "Seventh"
    heading: str
    text: str                  # official text, as published (amendment markers kept)
    page_start: int            # 1-based PDF page
    page_end: int
    part: str = ""             # Part / Chapter label, if known
    status: str = "in_force"   # "in_force" | "omitted"
    extra: dict = field(default_factory=dict)

    @property
    def key(self) -> str:
        return f"{self.source_id}:{self.unit}:{self.number}"

    def citation(self, source: Optional[LegalSource] = None) -> str:
        name = source.short_name if source else self.source_id
        if self.unit == "Schedule":
            return f"{name}, {self.number} Schedule"
        return f"{name}, {self.unit} {self.number}"

    def to_dict(self) -> dict:
        data = asdict(self)
        data["key"] = self.key
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Provision":
        data = {k: v for k, v in data.items() if k != "key"}
        return cls(**data)
