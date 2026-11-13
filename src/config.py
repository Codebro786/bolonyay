"""Runtime configuration for local and Streamlit Community Cloud deployments.

Credentials are resolved in this order (first match wins):
1. Real environment variables (e.g. set by the host).
2. Streamlit secrets (`.streamlit/secrets.toml` locally, or the Secrets
   panel on Streamlit Community Cloud).
3. A local `.env` file (development only; never committed).

Secret values are copied into ``os.environ`` so that libraries which read
the environment directly (``langchain_groq``, ``groq``) keep working. They are
never logged or rendered.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Repository root, resolved from this file so no machine-specific path is needed.
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CORPUS_MANIFEST = DATA_DIR / "corpus.json"

# Writable location for the generated vector index. Override with CHROMA_DIR
# if the default location is read-only on a given host.
CHROMA_DIR = Path(os.getenv("CHROMA_DIR", BASE_DIR / "chroma_db"))
# Prebuilt index committed to the repo (built by scripts/build_index.py). It is
# copied into CHROMA_DIR at startup when its fingerprint matches the code + corpus.
BUNDLED_INDEX_DIR = BASE_DIR / "index"

SECRET_KEYS = (
    "GROQ_API_KEY",
    "GROQ_MODEL",
    "GROQ_MAX_TOKENS",
    "GROQ_FALLBACK_MODEL",
    "OPENROUTER_API_KEY",
    "OPENROUTER_MODEL",
    "ENABLE_EVALUATION",
    "ALLOW_INDEX_REBUILD",
)

# Chosen 2026-11-14 from the models available on the project's Groq key (see DEPLOYMENT.md).
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"
DEFAULT_GROQ_FALLBACK_MODEL = "openai/gpt-oss-20b"


def _read_streamlit_secret(key):
    try:
        import streamlit as st

        # Plain `key in st.secrets` renders a "No secrets found" error element when
        # no secrets.toml exists (normal for local .env development), so probe silently.
        if not st.secrets.load_if_toml_exists():
            return None
        if key in st.secrets:
            value = st.secrets[key]
            return str(value) if value is not None else None
    except Exception:
        return None
    return None


def load_settings():
    """Populate os.environ from Streamlit secrets and .env without overriding."""
    for key in SECRET_KEYS:
        if os.getenv(key):
            continue
        value = _read_streamlit_secret(key)
        if value:
            os.environ[key] = value

    # .env is a local-development convenience; it never overrides the above.
    load_dotenv(BASE_DIR / ".env", override=False)


def has_llm_key():
    return bool(os.getenv("GROQ_API_KEY") or os.getenv("OPENROUTER_API_KEY"))


def has_groq_key():
    return bool(os.getenv("GROQ_API_KEY"))
