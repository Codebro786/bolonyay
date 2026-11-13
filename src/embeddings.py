"""Embedding model selection.

Phase B extension point: register larger or API-hosted models here; the index
fingerprint includes the model name, so switching models triggers a rebuild.
"""

import os
from typing import List

from langchain_core.embeddings import Embeddings
from langchain_huggingface import HuggingFaceEmbeddings

# name -> (query prefix, passage prefix). E5 models are trained with these prefixes.
MODELS = {
    "intfloat/multilingual-e5-small": ("query: ", "passage: "),
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2": ("", ""),
}
DEFAULT_MODEL = "intfloat/multilingual-e5-small"


class PrefixedEmbeddings(Embeddings):
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.query_prefix, self.passage_prefix = MODELS.get(model_name, ("", ""))
        self._inner = HuggingFaceEmbeddings(
            model_name=model_name,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"batch_size": 64, "normalize_embeddings": True},
        )

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self._inner.embed_documents([self.passage_prefix + t for t in texts])

    def embed_query(self, text: str) -> List[float]:
        return self._inner.embed_query(self.query_prefix + text)


def embedding_model_name() -> str:
    return os.getenv("EMBEDDING_MODEL") or DEFAULT_MODEL


def load_embeddings() -> PrefixedEmbeddings:
    return PrefixedEmbeddings(embedding_model_name())
