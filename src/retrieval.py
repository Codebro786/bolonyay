"""Provision-level retrieval: exact citation lookup, topic hints, and hybrid
(semantic + BM25 keyword) search fused by reciprocal rank.

Callers only consume `Evidence` objects, so further strategies (e.g. a
cross-encoder reranker) can be added inside `ProvisionRetriever.search`.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional

from .bm25 import BM25Index
from .citations import abbreviation, find_references
from .corpus.models import LegalSource, Provision
from .corpus.store import ProvisionStore
from .topic_hints import topic_matches
RRF_K = 60            # reciprocal-rank-fusion constant (standard value)
KEYWORD_WEIGHT = 0.6  # BM25 counts a little less than meaning; it only sees English words
MAX_CONTEXT_CHARS = 1800  # per provision sent to the LLM; keeps requests within Groq free-tier limits


@dataclass
class Evidence:
    provision: Provision
    source: LegalSource
    via: str                     # "exact citation" | "semantic search" | "topic hint"
    matched_text: str = ""       # the chunk that matched (semantic only)
    rank: int = 0

    @property
    def citation(self) -> str:
        return self.provision.citation(self.source)

    @property
    def label(self) -> str:
        """Short label used by analysis/evaluation, e.g. "Article 21"."""
        if self.source.kind == "constitution":
            return f"{self.provision.unit} {self.provision.number}"
        return f"{abbreviation(self.source)} {self.provision.unit} {self.provision.number}"

    def context_block(self, index: int) -> str:
        text = self.provision.text
        if len(text) > MAX_CONTEXT_CHARS:
            text = text[:MAX_CONTEXT_CHARS].rsplit(" ", 1)[0] + " …[truncated]"
        status = " [OMITTED — no longer in force]" if self.provision.status == "omitted" else ""
        return (
            f"[S{index}] {self.citation} — {self.provision.heading}{status}\n"
            f"(Official text, PDF page {self.provision.page_start})\n{text}"
        )

    def to_source(self, index: int) -> Dict:
        return {
            "id": index,
            "citation": self.citation,
            "label": self.label,
            "heading": self.provision.heading,
            "content": self.provision.text,
            "excerpt": self.matched_text,
            "source": self.source.short_name,
            "edition": self.source.edition,
            "page": self.provision.page_start,
            "page_end": self.provision.page_end,
            "part": self.provision.part,
            "status": self.provision.status,
            "official_url": self.source.official_source_page,
            "via": self.via,
            "key": self.provision.key,
        }


class ProvisionRetriever:
    def __init__(self, vectorstore, store: ProvisionStore, sources: Dict[str, LegalSource]):
        self.vectorstore = vectorstore
        self.store = store
        self.sources = sources
        self.keyword_index = BM25Index.from_store(store) if len(store) else None

    # -- exact lookup ---------------------------------------------------
    def lookup(self, source_id: str, unit: str, number: str) -> Optional[Evidence]:
        provision = self.store.get(source_id, unit, number)
        source = self.sources.get(source_id)
        if provision is None or source is None:
            return None
        return Evidence(provision=provision, source=source, via="exact citation")

    def explicit_references(self, query: str) -> List[Evidence]:
        found = []
        for ref in find_references(query, self.sources):
            # A Section number without an Act name may exist in several Acts: return each.
            source_ids = [ref.source_id] if ref.source_id else [
                sid for sid, src in self.sources.items() if src.unit == "Section"
            ]
            for source_id in source_ids:
                evidence = self.lookup(source_id, ref.unit, ref.number)
                if evidence:
                    found.append(evidence)
        return found

    # -- semantic search -------------------------------------------------
    def semantic(self, query: str, k_chunks: int = 30, max_provisions: int = 4) -> List[Evidence]:
        results, seen = [], set()
        for doc in self.vectorstore.similarity_search(query, k=k_chunks):
            key = doc.metadata.get("provision_key")
            if not key or key in seen:
                continue
            provision = self.store.by_key(key)
            source = self.sources.get(doc.metadata.get("source_id"))
            if provision is None or source is None:
                continue
            seen.add(key)
            matched = doc.page_content.split("\n", 1)[-1]
            results.append(Evidence(provision, source, "semantic search", matched_text=matched))
            if len(results) >= max_provisions:
                break
        return results

    def keyword(self, query: str, k: int = 20) -> List[Evidence]:
        if self.keyword_index is None:
            return []
        results = []
        for key, _ in self.keyword_index.search(query, k=k):
            provision = self.store.by_key(key)
            source = self.sources.get(provision.source_id) if provision else None
            if provision is not None and source is not None:
                results.append(Evidence(provision, source, "keyword search"))
        return results

    def hybrid(self, query: str, max_provisions: int = 4) -> List[Evidence]:
        """Semantic and keyword results fused by reciprocal rank (RRF)."""
        semantic = self.semantic(query, max_provisions=12)
        keyword = self.keyword(query, k=12)
        scores, by_key = {}, {}
        for weight, ranked in ((1.0, semantic), (KEYWORD_WEIGHT, keyword)):
            for rank, evidence in enumerate(ranked):
                key = evidence.provision.key
                scores[key] = scores.get(key, 0.0) + weight / (RRF_K + rank + 1)
                if key not in by_key or evidence.via == "semantic search":
                    by_key[key] = evidence
        both = {e.provision.key for e in semantic} & {e.provision.key for e in keyword}
        ordered = sorted(scores, key=lambda key: -scores[key])[:max_provisions]
        out = []
        for key in ordered:
            evidence = by_key[key]
            if key in both:
                evidence.via = "semantic + keyword search"
            out.append(evidence)
        return out

    def topic(self, query: str) -> List[Evidence]:
        found = []
        for source_id, unit, number in topic_matches(query):
            evidence = self.lookup(source_id, unit, number)
            if evidence:
                evidence.via = "topic match"
                found.append(evidence)
        return found

    def search(self, query: str, max_provisions: int = 5) -> List[Evidence]:
        """Explicit citations, then topic matches, then the best hybrid matches."""
        merged: List[Evidence] = []
        keys = set()
        candidates = (
            self.explicit_references(query)
            + self.topic(query)
            + self.hybrid(query, max_provisions=max_provisions)
        )
        for evidence in candidates:
            if evidence.provision.key not in keys and len(merged) < max_provisions:
                keys.add(evidence.provision.key)
                merged.append(evidence)
        for rank, evidence in enumerate(merged, start=1):
            evidence.rank = rank
        return merged
