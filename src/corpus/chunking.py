"""Turn provisions into embedding-sized chunks that always carry their citation.

The multilingual MiniLM embedding model reads at most 128 tokens, so chunks are
kept short and every chunk starts with its citation line ("Constitution of
India, Article 21 — Protection of life and personal liberty"). That way a
search hit always identifies its exact provision.
"""

import re
from typing import Dict, List

from langchain_core.documents import Document

from .models import LegalSource, Provision

CHUNK_CHARS = 420
CHUNK_OVERLAP = 80
CHUNKING_VERSION = 1


def _windows(text: str, size: int = CHUNK_CHARS, overlap: int = CHUNK_OVERLAP) -> List[str]:
    if len(text) <= size:
        return [text]
    pieces, start = [], 0
    while start < len(text):
        end = min(len(text), start + size)
        if end < len(text):
            # Prefer to break at a clause boundary or sentence end.
            window = text[start:end]
            cut = max(window.rfind("\n("), window.rfind("; "), window.rfind(". "))
            if cut > size // 2:
                end = start + cut + 1
        pieces.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return [p for p in pieces if p]


def provision_metadata(provision: Provision, source: LegalSource) -> Dict:
    return {
        "provision_key": provision.key,
        "source_id": source.id,
        "source_title": source.short_name,
        "unit": provision.unit,
        "number": provision.number,
        "heading": provision.heading,
        "citation": provision.citation(source),
        "part": provision.part,
        "page_start": provision.page_start,
        "page_end": provision.page_end,
        "status": provision.status,
        "edition": source.edition,
        "official_source": source.official_source_page,
        "source": source.file,
        "page": provision.page_start - 1,  # legacy 0-based field used by older code
    }


def chunk_provision(provision: Provision, source: LegalSource) -> List[Document]:
    header = f"{provision.citation(source)} — {provision.heading}"
    body = re.sub(r"\s+", " ", provision.text).strip()
    meta = provision_metadata(provision, source)
    documents = []
    for index, piece in enumerate(_windows(body)):
        documents.append(Document(page_content=f"{header}\n{piece}", metadata={**meta, "chunk": index}))
    return documents
