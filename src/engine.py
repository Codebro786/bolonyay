import os
import logging
import warnings
from dataclasses import dataclass

# --- PyTorch & Hugging Face CPU/Noise Optimizations ---
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

# Suppress Hugging Face download telemetry & rate limit warning logs
warnings.filterwarnings("ignore", message=".*unauthenticated requests.*")
warnings.filterwarnings("ignore", category=UserWarning)

try:
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
except (ImportError, RuntimeError):
    pass

try:
    from transformers.utils import logging as transformers_logging
    transformers_logging.set_verbosity_error()
except ImportError:
    pass

logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
# -----------------------------------------------------

import hashlib
import json
import re
import shutil
import time
from pathlib import Path

import requests
from langchain_groq import ChatGroq
from langchain_chroma import Chroma
from .prompts import SYSTEM_PROMPT
from .config import BUNDLED_INDEX_DIR, CHROMA_DIR, DEFAULT_GROQ_FALLBACK_MODEL, DEFAULT_GROQ_MODEL, load_settings
from .corpus.chunking import CHUNK_CHARS, CHUNK_OVERLAP, CHUNKING_VERSION, chunk_provision
from .corpus.parsers import get_parser
from .corpus.registry import sources_by_id, verify_source_file
from .corpus.store import ProvisionStore
from .embeddings import embedding_model_name, load_embeddings
from .retrieval import ProvisionRetriever

load_settings()

COLLECTION_NAME = "nyaya_legal_db"
INDEX_MARKER = "index_fingerprint.json"
PARSER_VERSION = 4  # bump when a parser changes so indexes rebuild
# Chroma's default HNSW search breadth (ef=10) misses the true best match on
# this corpus (e.g. Article 24 for a child-labour query), so search wider.
HNSW_SETTINGS = {"hnsw:space": "cosine", "hnsw:construction_ef": 200, "hnsw:search_ef": 200, "hnsw:M": 32}
# Groq's speech-to-text endpoint accepts files up to 25 MB on the free tier.
MAX_AUDIO_BYTES = 20 * 1024 * 1024


INDEX_SCHEMA_VERSION = 1  # bump when the manifest/collection layout changes


class IndexUnavailableError(RuntimeError):
    """The legal index is missing or does not match this code + corpus."""

    def __init__(self, problems):
        self.problems = list(problems)
        super().__init__("Legal index unavailable: " + "; ".join(self.problems))


def _package_version(name):
    try:
        from importlib.metadata import version
        return version(name)
    except Exception:
        return "unknown"


def index_components(sources, model_name):
    """Everything an index depends on. Any change here invalidates the index."""
    return {
        "schema_version": INDEX_SCHEMA_VERSION,
        "documents": [
            {"id": s.id, "file": s.file, "sha256": s.sha256, "parser": s.parser}
            for s in sorted(sources.values(), key=lambda s: s.id)
        ],
        "parser_version": PARSER_VERSION,
        "embedding_model": model_name,
        "chunking": {"version": CHUNKING_VERSION, "chars": CHUNK_CHARS, "overlap": CHUNK_OVERLAP},
        "collection": COLLECTION_NAME,
        "hnsw": HNSW_SETTINGS,
        # Chroma's on-disk format and the HNSW binary files are version-specific.
        "chromadb": _package_version("chromadb"),
        "chroma_hnswlib": _package_version("chroma-hnswlib"),
    }


def fingerprint_of(components):
    return hashlib.sha256(json.dumps(components, sort_keys=True).encode()).hexdigest()


def compute_fingerprint(sources, model_name):
    """Cheap to compute: no model or PDF is loaded."""
    return fingerprint_of(index_components(sources, model_name))


def describe_mismatch(stored, current):
    """Human-readable list of components that differ between two manifests."""
    problems = []
    for key in sorted(set(stored) | set(current)):
        if stored.get(key) != current.get(key):
            if key == "documents":
                old = {d["id"]: d for d in stored.get(key, [])}
                for doc in current.get(key, []):
                    before = old.get(doc["id"])
                    if before is None:
                        problems.append(f"source '{doc['id']}' is not in the index")
                    elif before != doc:
                        problems.append(f"source '{doc['id']}' changed (PDF checksum or parser)")
                for missing in set(old) - {d["id"] for d in current.get(key, [])}:
                    problems.append(f"index contains removed source '{missing}'")
            else:
                problems.append(f"{key}: index has {stored.get(key)!r}, code expects {current.get(key)!r}")
    return problems or ["fingerprint mismatch"]


def build_manifest(components, fingerprint, stats):
    import platform
    return {
        "fingerprint": fingerprint,
        "components": components,
        "stats": stats,
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "built_with": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "torch": _package_version("torch"),
            "sentence_transformers": _package_version("sentence-transformers"),
            "langchain_chroma": _package_version("langchain-chroma"),
        },
    }


def read_marker(directory):
    try:
        return json.loads((Path(directory) / INDEX_MARKER).read_text(encoding="utf-8"))
    except Exception:
        return {}


def restore_bundled_index(fingerprint, target=CHROMA_DIR, bundle=BUNDLED_INDEX_DIR):
    """Copy the prebuilt index shipped in the repo into the writable index folder
    when the local copy is missing/stale and the bundle matches this code + corpus.
    Returns True if a copy was made."""
    if read_marker(target).get("fingerprint") == fingerprint:
        return False
    if read_marker(bundle).get("fingerprint") != fingerprint:
        return False
    target = Path(target)
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(bundle, target)
    return True


# Output-token budgets per answer language. Devanagari needs roughly 3x the tokens of
# English for the same answer: with a single 1,000-token cap, Hindi answers were cut off
# mid-JSON (finish_reason="length") and shown as errors. Measured on the 8 demo
# scenarios: Hindi 520-1,000+ tokens, English 350-600.
MAX_TOKENS = {"en": 1200, "hi": 2200}


def max_tokens_for(code):
    """GROQ_MAX_TOKENS (older deployments set it to 1000) only adjusts the English
    budget; Hindi never gets less than its measured need, or answers are cut off."""
    default = MAX_TOKENS.get(code, MAX_TOKENS["en"])
    try:
        override = int(os.getenv("GROQ_MAX_TOKENS") or 0)
    except ValueError:
        override = 0
    if not override:
        return default
    return max(override, default) if code == "hi" else override


def _groq_chat(model, max_tokens=None):
    """A Groq chat client. Reasoning models (gpt-oss) get low reasoning effort so their
    hidden reasoning does not consume the answer's output-token budget."""
    kwargs = {"reasoning_effort": "low"} if model.startswith("openai/gpt-oss") else {}
    return ChatGroq(
        model=model,
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.1,
        # An unset max_tokens can exceed the free tier's tokens-per-minute budget and
        # get every request rejected, so it is always set explicitly.
        max_tokens=max_tokens or max_tokens_for("en"),
        # Rate-limit (429) and 5xx responses are retried with backoff by the Groq SDK.
        max_retries=3,
        timeout=60,
        model_kwargs=kwargs,
    )


def _groq_chain(max_tokens):
    primary = _groq_chat(os.getenv("GROQ_MODEL") or DEFAULT_GROQ_MODEL, max_tokens)
    fallback_name = os.getenv("GROQ_FALLBACK_MODEL", DEFAULT_GROQ_FALLBACK_MODEL)
    # If the primary model is rate-limited or fails, retry on the fallback model, which
    # has its own separate rate limit.
    return primary.with_fallbacks([_groq_chat(fallback_name, max_tokens)]) if fallback_name else primary


@dataclass
class ChatResponse:
    content: str


class OpenRouterChat:
    def __init__(self, api_key, model=None):
        self.api_key = api_key
        self.model = model or os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.3-70b-instruct")

    def invoke(self, messages):
        payload_messages = []
        for role, content in messages:
            payload_messages.append({"role": role, "content": content})

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:8501",
                "X-Title": "NyayaAI",
            },
            json={
                "model": self.model,
                "messages": payload_messages,
                "temperature": 0.1,
            },
            timeout=60,
        )
        if response.status_code >= 400:
            raise RuntimeError(f"OpenRouter request failed: {response.status_code} {response.text}")

        data = response.json()
        return ChatResponse(content=data["choices"][0]["message"]["content"])


class NyayaEngine:
    def __init__(self, use_bundle=True):
        # 0. Use the prebuilt index shipped in index/ when it matches (fast cold start).
        self.sources = sources_by_id()
        self.components = index_components(self.sources, embedding_model_name())
        self.fingerprint = fingerprint_of(self.components)
        self.restored_bundle = restore_bundled_index(self.fingerprint) if use_bundle else False

        # 1. Local embedding model (still needed to embed each user question)
        self.embeddings = load_embeddings()

        self.llm = None
        self._llm_by_lang = {}
        if os.getenv("OPENROUTER_API_KEY"):
            self.llm = OpenRouterChat(
                api_key=os.getenv("OPENROUTER_API_KEY"),
                model=os.getenv("OPENROUTER_MODEL")
            )
        elif os.getenv("GROQ_API_KEY"):
            self._llm_by_lang = {code: _groq_chain(max_tokens_for(code)) for code in MAX_TOKENS}
            self.llm = self._llm_by_lang["en"]

        # 2. Setup Storage (repo-relative or CHROMA_DIR; never machine-specific)
        CHROMA_DIR.mkdir(parents=True, exist_ok=True)
        self.vectorstore = self._open_vectorstore()

        # 3. Provision store + retriever (populated by ensure_index)
        self.store = ProvisionStore.load(CHROMA_DIR)
        self._bind_retrievers()

    def llm_for(self, language):
        """The chat model sized for an answer in `language` (None if no key)."""
        from .language import lang_code
        if self.llm is None or self.llm is not self._llm_by_lang.get("en"):
            return self.llm   # no key, OpenRouter, or a model swapped in (tests)
        return self._llm_by_lang.get(lang_code(language), self.llm)

    def _open_vectorstore(self):
        return Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=self.embeddings,
            persist_directory=str(CHROMA_DIR),
            collection_metadata=HNSW_SETTINGS,
        )

    def _bind_retrievers(self):
        self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 4})  # legacy chunk retriever
        self.provision_retriever = ProvisionRetriever(self.vectorstore, self.store, self.sources)

    # ------------------------------------------------------------------
    # Legal corpus indexing
    # ------------------------------------------------------------------

    def index_count(self):
        try:
            return self.vectorstore._collection.count()
        except Exception:
            return 0

    def index_status(self):
        """Compare the index in CHROMA_DIR with what this code + corpus expect."""
        manifest = read_marker(CHROMA_DIR)
        expected = manifest.get("stats", {})
        count = self.index_count()
        problems = []
        if not manifest:
            problems.append("no index manifest found")
        elif manifest.get("fingerprint") != self.fingerprint:
            problems.extend(describe_mismatch(manifest.get("components", {}), self.components))
        if manifest and count != expected.get("chunks"):
            problems.append(f"vector store has {count} chunks, manifest says {expected.get('chunks')}")
        if manifest and len(self.store) != expected.get("provisions"):
            problems.append(f"provision store has {len(self.store)} provisions, manifest says {expected.get('provisions')}")
        return {"valid": not problems, "problems": problems, "chunks": count, "provisions": len(self.store)}

    def ensure_index(self, allow_rebuild=False, progress=None):
        """Load the validated index. Never rebuilds unless `allow_rebuild` is True.

        A full build takes minutes (estimated 15–25 on Streamlit Cloud), so a
        missing or incompatible index raises IndexUnavailableError with the exact
        reason instead of silently starting one.
        """
        status = self.index_status()
        if status["valid"]:
            origin = "prebuilt index (index/)" if self.restored_bundle else "existing local index"
            return {"rebuilt": False, "origin": origin, "chunks": status["chunks"], "provisions": status["provisions"]}
        if not allow_rebuild:
            raise IndexUnavailableError(status["problems"])
        return self.build_index(progress=progress)

    def build_index(self, progress=None):
        """Parse every registered source and build the index + manifest from scratch."""
        started = time.perf_counter()
        try:
            self.vectorstore.delete_collection()
        except Exception:
            pass
        self.vectorstore = self._open_vectorstore()
        self.store = ProvisionStore()

        total_chunks, per_source = 0, {}
        for source in self.sources.values():
            path = verify_source_file(source)
            if progress:
                progress(f"Parsing {source.title}...")
            provisions = get_parser(source.parser).parse(source, path)
            for provision in provisions:
                self.store.add(provision)
            documents = [doc for p in provisions for doc in chunk_provision(p, source)]
            if progress:
                progress(f"Embedding {len(documents)} chunks of {source.title}...")
            total_chunks += self._add_documents(documents)
            per_source[source.id] = {"provisions": len(provisions), "chunks": len(documents)}

        self.store.save(CHROMA_DIR)
        self._bind_retrievers()
        manifest = build_manifest(
            self.components, self.fingerprint,
            stats={"chunks": total_chunks, "provisions": len(self.store), "per_source": per_source,
                   "build_seconds": round(time.perf_counter() - started, 1)},
        )
        (CHROMA_DIR / INDEX_MARKER).write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        return {"rebuilt": True, "origin": "built now", "chunks": total_chunks, "provisions": len(self.store)}

    def _add_documents(self, documents):
        # Queries run single-threaded (see top of file), but the one-time index
        # build may use every available core.
        previous_threads = None
        try:
            import torch
            previous_threads = torch.get_num_threads()
            torch.set_num_threads(max(1, os.cpu_count() or 1))
        except Exception:
            pass
        try:
            batch = 256
            for start in range(0, len(documents), batch):
                chunk = documents[start:start + batch]
                # Deterministic ids ("coi:Article:21#0") keep rebuilds reproducible.
                ids = [f"{d.metadata['provision_key']}#{d.metadata['chunk']}" for d in chunk]
                self.vectorstore.add_documents(chunk, ids=ids)
        finally:
            if previous_threads:
                try:
                    import torch
                    torch.set_num_threads(previous_threads)
                except Exception:
                    pass
        return len(documents)

    def retrieve_provisions(self, query, max_provisions=4):
        return self.provision_retriever.search(query, max_provisions=max_provisions)

    def lookup_provision(self, source_id, unit, number):
        return self.provision_retriever.lookup(source_id, unit, number)

    def get_response(self, query, language="English"):
        """Retrieves context and generates legal advice in the specified language, alongside cited sources."""
        retrieved_docs = self.retriever.invoke(query)
        context = "\n\n".join([doc.page_content for doc in retrieved_docs])

        # Append language instruction to LLM prompt
        lang_instruction = ""
        if language and language != "English":
            lang_instruction = f"\n\nCRITICAL LANGUAGE INSTRUCTION: You MUST translate and write your entire response (including all headings, bullet points, rights descriptions, action steps, disclaimers, and fallback responses) into {language}. Do not output any English text unless it is an official legal terms or article numbers (like 'Article 21')."

        formatted_prompt = SYSTEM_PROMPT.format(context=context) + lang_instruction

        # Structure source documents for the UI to display explainability information
        sources = []
        for idx, doc in enumerate(retrieved_docs):
            page_num = doc.metadata.get("page", 0) + 1 if "page" in doc.metadata else "Unknown"
            source_file = os.path.basename(doc.metadata.get("source", "constitution.pdf"))
            sources.append({
                "id": idx + 1,
                "content": doc.page_content,
                "source": source_file,
                "page": page_num
            })

        response_content = self._fallback_response(query, sources=sources, language=language)
        if self.llm is not None:
            try:
                response = self.llm.invoke([
                    ("system", formatted_prompt),
                    ("human", query)
                ])
                response_content = response.content
            except Exception as exc:
                logging.warning("Hosted LLM request failed; using grounded fallback: %s", exc)

        return {
            "answer": response_content,
            "sources": sources
        }

    def _fallback_response(self, query, sources, language="English", articles=None, verification=None):
        """Builds a grounded response when no hosted LLM API key is configured."""
        if language and language != "English":
            if self.llm is not None:
                # A key is configured but the request failed (rate limit / network).
                return (
                    "भाषा मॉडल अभी व्यस्त है या अस्थायी रूप से उपलब्ध नहीं है। कृपया एक मिनट बाद फिर से कोशिश करें।\n\n"
                    "The language model is busy or temporarily unavailable. Please try again in a minute."
                )
            return (
                "No hosted LLM API key is configured, so BoloNyay cannot generate multilingual responses yet. "
                "Please configure GROQ_API_KEY to enable full multilingual response generation."
            )

        articles = articles or []
        article_text = ", ".join(articles) if articles else "the retrieved Constitutional provisions"
        verification_text = verification or "The answer is based on retrieved official legal provisions."
        source_lines = []
        for source in sources[:3]:
            source_lines.append(f"- Source {source['id']}: {source['source']}, page {source['page']}")

        return (
            "**Constitutional Protection**\n\n"
            f"Your problem may relate to {article_text}. {verification_text}\n\n"
            "**Your Rights**\n\n"
            "NyayaAI found relevant Constitutional context and is presenting a cautious, source-grounded summary. "
            "Review the source snippets below before relying on any conclusion.\n\n"
            "**Suggested Action**\n\n"
            "1. Write down the facts, dates, names, and any documents or witnesses.\n"
            "2. Contact the nearest District Legal Services Authority or a legal aid clinic.\n"
            "3. For urgent police, detention, violence, or safety issues, contact a qualified advocate immediately.\n\n"
            "**Sources Checked**\n\n"
            f"{chr(10).join(source_lines) if source_lines else '- No matching source snippets were retrieved.'}\n\n"
            "**Disclaimer**\n\n"
            "This is educational information, not a substitute for advice from a qualified lawyer."
        )


    def transcribe_audio(self, audio_file, language="English"):
        """Transcribe Hindi or English speech, whatever language the UI is set to.

        Forcing the UI language broke voice input: Hindi spoken with the UI on
        English was "translated" by Whisper into unrelated English (and echoed
        the prompt). So Whisper first detects the spoken language; Hindi (or
        Hindi that Whisper labels Urdu) is then transcribed again with
        language="hi" so the text is in Devanagari. `language` (the UI choice)
        is only a tie-breaker when detection fails.
        """
        try:
            from groq import Groq

            if not os.getenv("GROQ_API_KEY"):
                raise RuntimeError("GROQ_API_KEY is not configured.")

            client = Groq(api_key=os.getenv("GROQ_API_KEY"))
            audio_bytes = audio_file.getvalue() if hasattr(audio_file, "getvalue") else audio_file.read()
            if not audio_bytes:
                raise ValueError("The recording is empty.")
            if len(audio_bytes) > MAX_AUDIO_BYTES:
                raise ValueError("The recording is too long. Please keep it under about 2 minutes.")
            name = os.path.basename(getattr(audio_file, "name", "") or "recorded_audio.wav")
            model = os.getenv("GROQ_STT_MODEL") or "whisper-large-v3-turbo"

            def run(**kwargs):
                return client.audio.transcriptions.create(file=(name, audio_bytes), model=model, **kwargs)

            detected = run(response_format="verbose_json")
            spoken = str(getattr(detected, "language", "") or "").lower()
            text = (getattr(detected, "text", "") or "").strip()
            hindi_like = spoken in {"hindi", "hi", "urdu", "ur"} or re.search(r"[\u0600-\u06ff]", text)
            if not spoken and str(language).startswith("Hindi"):
                hindi_like = True
            if hindi_like and not re.search(r"[\u0900-\u097f]", text) or hindi_like and spoken in {"urdu", "ur"}:
                text = str(run(language="hi", response_format="text",
                               prompt="यह भारतीय कानूनी सहायता से जुड़ी बातचीत है। हिंदी को देवनागरी लिपि में लिखें।") or "").strip()
            return text

        except Exception as e:
            raise RuntimeError(f"Voice transcription failed: {str(e)}")
