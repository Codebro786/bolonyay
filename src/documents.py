"""Explain a user's legal document (FIR, legal notice, court order, RTI reply...).

Pipeline:
  PDF/text bytes -> text (pypdf; scanned PDFs are detected and refused politely)
  -> every Article/Section the document names is looked up in the verified
     corpus (exact citation), plus a hybrid search on the document's opening
  -> one LLM call explains the document in plain Hindi/English, using only
     those provisions as legal evidence
  -> the response carries the verbatim official text of each provision.

The upload lives only in memory for this request; it is never stored or added
to the official corpus.
"""

import io
import re
from dataclasses import asdict, dataclass, field
from typing import Dict, List

from .citations import find_references
from .language import lang_code
from .llm_json import call_json, strings
from .retrieval import Evidence

MAX_UPLOAD_BYTES = 8 * 1024 * 1024
MAX_PAGES = 25
MAX_DOC_CHARS = 9000          # sent to the LLM (fits the free-tier token budget)
MIN_TEXT_CHARS = 80           # below this the PDF is a scan / image only
MAX_PROVISIONS = 5


class DocumentError(ValueError):
    """User-facing problem with the upload; `code` maps to a UI message."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass
class DocumentExplanation:
    language: str
    document_type: str = ""
    summary: str = ""
    key_points: List[str] = field(default_factory=list)
    dates_and_deadlines: List[str] = field(default_factory=list)
    parties: List[str] = field(default_factory=list)
    what_to_do: List[str] = field(default_factory=list)
    questions_to_ask_lawyer: List[str] = field(default_factory=list)
    provisions: List[Dict] = field(default_factory=list)   # verified, with official text
    unverified_citations: List[str] = field(default_factory=list)
    pages: int = 0
    characters: int = 0
    truncated: bool = False
    generated: bool = True
    old_codes: List[Dict] = field(default_factory=list)  # repealed laws cited, e.g. IPC -> BNS

    def to_dict(self) -> Dict:
        return asdict(self)


def extract_text(data: bytes, filename: str = "") -> Dict:
    """Return {"text", "pages", "truncated"} or raise DocumentError."""
    if not data:
        raise DocumentError("empty")
    if len(data) > MAX_UPLOAD_BYTES:
        raise DocumentError("too_large")
    name = (filename or "").lower()
    if data[:5] == b"%PDF-" or name.endswith(".pdf"):
        from pypdf import PdfReader
        try:
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted:
                try:
                    reader.decrypt("")
                except Exception:
                    raise DocumentError("encrypted")
            pages = reader.pages
            count = len(pages)
            text = "\n".join((page.extract_text() or "") for page in list(pages)[:MAX_PAGES])
        except DocumentError:
            raise
        except Exception:
            raise DocumentError("unreadable")
        truncated = count > MAX_PAGES
    elif name.endswith((".txt", ".md")) or not name:
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = data.decode("latin-1", errors="replace")
        count, truncated = 1, False
    else:
        raise DocumentError("unsupported_type")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(re.sub(r"\s", "", text)) < MIN_TEXT_CHARS:
        raise DocumentError("scanned")
    if len(text) > MAX_DOC_CHARS:
        text, truncated = text[:MAX_DOC_CHARS].rsplit(" ", 1)[0], True
    return {"text": text, "pages": count, "truncated": truncated}


def gather_evidence(engine, text: str) -> List[Evidence]:
    """Provisions the document cites (exact), then the best hybrid matches."""
    retriever = engine.provision_retriever
    found, keys = [], set()
    for evidence in retriever.explicit_references(text[:6000]):
        if evidence.provision.key not in keys:
            keys.add(evidence.provision.key)
            found.append(evidence)
    if len(found) < MAX_PROVISIONS:
        for evidence in retriever.hybrid(text[:1500], max_provisions=MAX_PROVISIONS):
            if evidence.provision.key not in keys and len(found) < MAX_PROVISIONS + 2:
                keys.add(evidence.provision.key)
                found.append(evidence)
    return found[:MAX_PROVISIONS + 2]


SYSTEM = """You are BoloNyay, an Indian legal-information assistant. A citizen uploaded a legal document
(e.g. FIR, legal notice, summons, court order, RTI reply, consumer commission notice). Explain it so
that a person with no legal training understands it.

Rules:
- Use ONLY the document text and the official provisions given as evidence [S1], [S2], ... Never
  invent provisions, dates, names or amounts. If something is unclear in the document, say so.
- "document_type": what kind of document this is, in a few words.
- "summary": 2-4 plain sentences on what the document says and what it means for the user.
- "key_points": the most important things in the document.
- "dates_and_deadlines": every date, time limit or hearing date found, with what it is for.
- "parties": who is involved (police station, court, sender, receiver), as written in the document.
- "what_to_do": lawful, practical next steps in India (e.g. reply before the deadline, consult a lawyer,
  District Legal Services Authority / helpline 15100).
- "questions_to_ask_lawyer": short questions the user should ask a lawyer.
- "provisions": for each evidence block that this document relates to, {{"source": "S1", "why": str}}.
- Write every value in {language}. Keep Article/Section numbers and Act names as written.
- Be concise: at most about 300 words in total.

Return ONLY one JSON object with keys: document_type, summary, key_points, dates_and_deadlines, parties,
what_to_do, questions_to_ask_lawyer, provisions."""


def explain_document(engine, data: bytes, filename: str, language: str) -> DocumentExplanation:
    extracted = extract_text(data, filename)
    text = extracted["text"]
    evidence = gather_evidence(engine, text)
    blocks = "\n\n".join(item.context_block(i) for i, item in enumerate(evidence, start=1))
    language_name = "Hindi (Devanagari script)" if lang_code(language) == "hi" else "English"
    messages = [
        ("system", SYSTEM.format(language=language_name)),
        ("human", f"EVIDENCE (official text):\n{blocks or '(none)'}\n\nDOCUMENT TEXT:\n{text}\n\n"
                  f"Answer language: {language_name}. Return the JSON object only."),
    ]
    result = DocumentExplanation(language=language, pages=extracted["pages"], characters=len(text),
                                 truncated=extracted["truncated"])
    data_json = call_json(engine, messages, language)

    result.document_type = str(data_json.get("document_type", "")).strip()
    result.summary = str(data_json.get("summary", "")).strip()
    result.key_points = strings(data_json.get("key_points"), 6)
    result.dates_and_deadlines = strings(data_json.get("dates_and_deadlines"), 6)
    result.parties = strings(data_json.get("parties"), 5)
    result.what_to_do = strings(data_json.get("what_to_do"), 5)
    result.questions_to_ask_lawyer = strings(data_json.get("questions_to_ask_lawyer"), 4)

    why_by_index = {}
    for entry in data_json.get("provisions") or []:
        if isinstance(entry, dict):
            match = re.fullmatch(r"\[?S?(\d{1,2})\]?", str(entry.get("source", "")).strip().upper())
            if match and 1 <= int(match.group(1)) <= len(evidence):
                why_by_index[int(match.group(1))] = str(entry.get("why", "")).strip()
    cited_in_doc = {e.provision.key for e in engine.provision_retriever.explicit_references(text[:6000])}
    for index, item in enumerate(evidence, start=1):
        if index in why_by_index or item.provision.key in cited_in_doc:
            source = item.to_source(index)
            source["why"] = why_by_index.get(index, "")
            source["cited_in_document"] = item.provision.key in cited_in_doc
            result.provisions.append(source)

    # Sections the document names that do not exist in the verified corpus.
    for ref in find_references(text[:6000], engine.sources):
        if ref.source_id and engine.store.get(ref.source_id, ref.unit, ref.number) is None:
            label = f"{ref.unit} {ref.number}"
            if label not in result.unverified_citations:
                result.unverified_citations.append(label)
    result.old_codes = old_codes_mentioned(text)
    return result


OLD_CODES = {
    "IPC": (r"\bI\.?\s?P\.?\s?C\b|Indian Penal Code", "Bharatiya Nyaya Sanhita, 2023 (BNS)"),
    "CrPC": (r"\bCr\.?\s?P\.?\s?C\b|Code of Criminal Procedure", "Bharatiya Nagarik Suraksha Sanhita, 2023 (BNSS)"),
    "Evidence Act": (r"Indian Evidence Act", "Bharatiya Sakshya Adhiniyam, 2023 (BSA)"),
    "Consumer Protection Act, 1986": (r"Consumer Protection Act,?\s*1986", "Consumer Protection Act, 2019"),
}


def old_codes_mentioned(text: str) -> List[Dict]:
    """Repealed laws the document cites, with the law that replaced them. Section numbers
    changed, so BoloNyay does not guess the new number."""
    found = []
    for name, (pattern, replaced_by) in OLD_CODES.items():
        if re.search(pattern, text or "", flags=re.IGNORECASE):
            found.append({"old": name, "replaced_by": replaced_by})
    return found
