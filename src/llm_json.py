"""One structured LLM call with the same safety net everywhere.

Used by the document explainer and the letter drafter. The chat model is
picked per answer language (Hindi needs a larger output budget), and the
reply is parsed with the tolerant JSON extractor from `reasoning`.
"""

import logging
from typing import Dict, List, Optional, Tuple

from .reasoning import extract_json


class LLMUnavailable(RuntimeError):
    """No key configured, or the provider failed after its retries."""


def call_json(engine, messages: List[Tuple[str, str]], language: str) -> Dict:
    llm = engine.llm_for(language) if hasattr(engine, "llm_for") else engine.llm
    if llm is None:
        raise LLMUnavailable("no_llm")
    try:
        response = llm.invoke(messages)
    except Exception as exc:  # rate limit / network; never log credentials
        logging.warning("LLM request failed (%s)", type(exc).__name__)
        raise LLMUnavailable("busy") from exc
    data: Optional[Dict] = extract_json(getattr(response, "content", "") or "")
    if data is None:
        raise LLMUnavailable("bad_output")
    return data


def _flat(value) -> str:
    """Models sometimes return {"date": ..., "purpose": ...} instead of a sentence."""
    if isinstance(value, dict):
        return " — ".join(_flat(v) for v in value.values() if _flat(v))
    if isinstance(value, (list, tuple)):
        return ", ".join(_flat(v) for v in value if _flat(v))
    return str(value if value is not None else "").strip()


def strings(value, limit: int) -> List[str]:
    if isinstance(value, (str, dict)):
        value = [value]
    if not isinstance(value, list):
        return []
    return [text for text in (_flat(v) for v in value) if text][:limit]
