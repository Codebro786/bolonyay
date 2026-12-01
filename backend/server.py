"""BoloNyay web API (FastAPI) + the built React frontend.

Run locally:
    uvicorn backend.server:app --port 8000
The React app (frontend/dist) is served from "/" when it has been built; all
API routes live under /api. Nothing a user sends is stored: questions,
recordings and uploaded documents exist only for the duration of a request.
"""

import json
import logging
import os
import threading
import time
from collections import defaultdict, deque
from pathlib import Path
from typing import Deque, Dict, List, Optional

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.config import BASE_DIR, has_groq_key, load_settings

load_settings()

from src.agentic import OUT_OF_SCOPE_RESPONSES, NyayaAgentWorkflow, is_greeting_query, is_off_topic_query  # noqa: E402
from src.citations import abbreviation  # noqa: E402
from src.documents import DocumentError, explain_document  # noqa: E402
from src.drafting import DraftError, draft_letter, public_templates  # noqa: E402
from src.engine import IndexUnavailableError, NyayaEngine  # noqa: E402
from src.language import LANG_EN, LANG_HI, detect_language, lang_code  # noqa: E402
from src.llm_json import LLMUnavailable  # noqa: E402
from src.reasoning import LegalAnalysis, speech_text  # noqa: E402
from ui.conversation import continues_previous  # noqa: E402
from ui.voice import synthesize, transcribe  # noqa: E402

log = logging.getLogger("bolonyay")
MAX_QUESTION_CHARS = 2000
FRONTEND_DIST = Path(os.getenv("FRONTEND_DIST", BASE_DIR / "frontend" / "dist"))

app = FastAPI(title="BoloNyay API", version="2.0.0", docs_url="/api/docs", redoc_url=None,
              openapi_url="/api/openapi.json")
app.add_middleware(GZipMiddleware, minimum_size=1024)


# ---------------------------------------------------------------------------
# Engine (loaded once, in the background, so the server answers /api/health at once)
# ---------------------------------------------------------------------------
class _State:
    engine: Optional[NyayaEngine] = None
    workflow: Optional[NyayaAgentWorkflow] = None
    error: Optional[str] = None
    loading = True


STATE = _State()
_load_lock = threading.Lock()


def _load_engine():
    with _load_lock:
        if STATE.engine is not None:
            return
        try:
            engine = NyayaEngine()
            engine.ensure_index()
            STATE.engine, STATE.workflow = engine, NyayaAgentWorkflow(engine)
        except IndexUnavailableError as exc:
            STATE.error = "index: " + "; ".join(exc.problems)
            log.error("Legal index unavailable: %s", exc.problems)
        except Exception as exc:  # pragma: no cover - logged for the operator
            STATE.error = f"startup: {type(exc).__name__}"
            log.exception("Engine failed to start")
        finally:
            STATE.loading = False


@app.on_event("startup")
def _startup():
    if os.getenv("BOLONYAY_LAZY_ENGINE") != "1":
        threading.Thread(target=_load_engine, daemon=True).start()


def engine_or_503() -> NyayaEngine:
    if STATE.engine is None:
        if STATE.loading:
            raise HTTPException(503, detail={"code": "starting"})
        raise HTTPException(503, detail={"code": "unavailable"})
    return STATE.engine


# ---------------------------------------------------------------------------
# Fair use: per-client limits protect the shared Groq quota (in memory, per process)
# ---------------------------------------------------------------------------
LIMITS = {"ask": (8, 60), "document": (3, 60), "draft": (4, 60), "voice": (10, 60), "tts": (12, 60)}
_hits: Dict[str, Deque[float]] = defaultdict(deque)
_hits_lock = threading.Lock()


def _client_id(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    return (forwarded.split(",")[0].strip() or (request.client.host if request.client else "anon"))


def rate_limit(request: Request, bucket: str):
    limit, window = LIMITS[bucket]
    key = f"{bucket}:{_client_id(request)}"
    now = time.monotonic()
    with _hits_lock:
        hits = _hits[key]
        while hits and now - hits[0] > window:
            hits.popleft()
        if len(hits) >= limit:
            retry = int(window - (now - hits[0])) + 1 if hits else window
            raise HTTPException(429, detail={"code": "rate_limited", "retry_after": retry},
                                headers={"Retry-After": str(retry)})
        hits.append(now)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def language_of(value: Optional[str], text: str = "") -> str:
    if value in ("hi", LANG_HI):
        return LANG_HI
    if value in ("en", LANG_EN):
        return LANG_EN
    return detect_language(text, default=LANG_EN)


class Turn(BaseModel):
    role: str
    content: str = Field("", max_length=4000)
    missing_facts: List[str] = Field(default_factory=list)


class AskBody(BaseModel):
    query: str = Field(..., min_length=1, max_length=MAX_QUESTION_CHARS * 2)
    history: List[Turn] = Field(default_factory=list, max_length=20)
    language: Optional[str] = None   # "en" | "hi"; detected from the question when omitted


def build_agent_query(query: str, history: List[Turn]) -> str:
    """Read a short follow-up together with the user's earlier problem (same rules as the
    Streamlit app; see ui/conversation.py)."""
    users = [t for t in history if t.role == "user" and t.content.strip()]
    assistants = [t for t in history if t.role == "assistant"]
    if not users:
        return query
    awaiting = bool(assistants and assistants[-1].missing_facts)
    normalized = query.strip().lower()
    # The web app's "Answer" button pre-fills one of the assistant's questions.
    answers_question = awaiting and any(
        normalized.startswith(q.strip().lower().rstrip("?？।").strip()[:40]) for q in assistants[-1].missing_facts if q.strip())
    if not answers_question and not continues_previous(query, awaiting, is_greeting_query(normalized),
                                                       is_off_topic_query(normalized)):
        return query
    questions = assistants[-1].missing_facts if assistants else []
    asked = ("\nQuestions the assistant asked: " + " | ".join(questions)) if questions else ""
    return (f"Earlier, the user described: {users[-1].content}{asked}\n"
            f"Now the user adds: {query}\n"
            "Answer the user's situation using all of this information.")


def _sse(event: str, data) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


STEP_FIELDS = ("id", "status", "duration")


def _steps(steps) -> List[Dict]:
    return [{k: s.get(k) for k in STEP_FIELDS} for s in steps or []]


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------
@app.get("/api/health")
def health():
    engine = STATE.engine
    return {
        "status": "ready" if engine else ("starting" if STATE.loading else "error"),
        "error": STATE.error,
        "llm": bool(engine and engine.llm is not None),
        "voice": has_groq_key(),
        "provisions": len(engine.store) if engine else 0,
    }


@app.get("/api/sources")
def sources():
    engine = engine_or_503()
    counts: Dict[str, int] = defaultdict(int)
    for provision in engine.store.all():
        counts[provision.source_id] += 1
    return [{
        "id": s.id, "title": s.title, "short_name": s.short_name, "abbreviation": abbreviation(s),
        "unit": s.unit, "edition": s.edition, "official_url": s.official_source_page,
        "publisher": s.publisher, "provisions": counts[s.id],
    } for s in engine.sources.values()]


@app.get("/api/provisions")
def provisions(source: Optional[str] = None, q: Optional[str] = None, limit: int = 600):
    """Browse a law (source=bns) or search all laws (q=anticipatory bail)."""
    engine = engine_or_503()
    limit = max(1, min(limit, 600))
    if q and q.strip():
        hits = engine.provision_retriever.search(q.strip()[:300], max_provisions=min(limit, 12))
        items = [h for h in hits if not source or h.source.id == source]
        return {"items": [_brief(e.provision, e.source, via=e.via) for e in items]}
    if not source or source not in engine.sources:
        raise HTTPException(400, detail={"code": "source_required"})
    src = engine.sources[source]
    items = [p for p in engine.store.all() if p.source_id == source]
    return {"items": [_brief(p, src) for p in items[:limit]], "total": len(items)}


def _brief(provision, source, via: str = "") -> Dict:
    return {"key": provision.key, "source_id": source.id, "abbreviation": abbreviation(source),
            "unit": provision.unit, "number": provision.number, "heading": provision.heading,
            "part": provision.part, "status": provision.status, "via": via}


@app.get("/api/provisions/{source_id}/{number}")
def provision_detail(source_id: str, number: str):
    engine = engine_or_503()
    source = engine.sources.get(source_id)
    if source is None:
        raise HTTPException(404, detail={"code": "not_found"})
    provision = engine.store.get(source_id, source.unit, number)
    if provision is None:
        raise HTTPException(404, detail={"code": "not_found"})
    data = _brief(provision, source)
    data.update(citation=provision.citation(source), text=provision.text, page_start=provision.page_start,
                page_end=provision.page_end, edition=source.edition, official_url=source.official_source_page,
                source_title=source.title)
    return data


@app.post("/api/ask")
def ask(body: AskBody, request: Request):
    """Server-sent events: `progress` (pipeline steps) ... then `result` or `error`."""
    rate_limit(request, "ask")
    engine_or_503()
    query = body.query.strip()[:MAX_QUESTION_CHARS]
    # The question's own script decides the answer language; the UI choice is the fallback
    # (e.g. for "Article 21?" which has no Hindi or English words to go by).
    language = detect_language(query, default=language_of(body.language) if body.language else LANG_EN)
    agent_query = build_agent_query(query, body.history)

    def stream():
        result = None
        try:
            for event in STATE.workflow.run_with_events(agent_query, language=language):
                yield _sse("progress", {"steps": _steps(event.get("steps"))})
                if event["event"] == "agent:complete":
                    result = event["result"]
        except Exception as exc:
            log.warning("ask failed: %s", type(exc).__name__)
            yield _sse("error", {"code": "failed"})
            return
        if result is None:
            yield _sse("error", {"code": "failed"})
            return
        rejected = result["answer"] in OUT_OF_SCOPE_RESPONSES.values()
        analysis = result.get("legal_analysis")
        yield _sse("result", {
            "language": lang_code(language),
            "kind": "analysis" if analysis else ("out_of_scope" if rejected else "message"),
            "message": None if analysis else result["answer"],
            "analysis": analysis,
            "sources": [] if rejected else result.get("sources", []),
            "citation_check": result.get("citation_check", {}),
            "timings": result.get("timings", {}),
            "speech": speech_text(LegalAnalysis.from_dict(analysis)) if analysis else result["answer"][:500],
        })

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.post("/api/transcribe")
async def transcribe_audio(request: Request, audio: UploadFile = File(...), language: str = Form("en")):
    rate_limit(request, "voice")
    engine = engine_or_503()
    if not has_groq_key():
        raise HTTPException(503, detail={"code": "voice_unavailable"})
    data = await audio.read()
    lang = language_of(language)
    text, detected, error_key = transcribe(data, audio.filename or "recording.webm", lang, engine.transcribe_audio)
    if error_key:
        raise HTTPException(422, detail={"code": error_key})
    return {"text": text, "language": lang_code(detected)}


class SpeakBody(BaseModel):
    text: str = Field(..., min_length=1, max_length=3000)
    language: str = "en"


@app.post("/api/tts")
def tts(body: SpeakBody, request: Request):
    rate_limit(request, "tts")
    try:
        audio = synthesize(body.text, language_of(body.language))
    except Exception as exc:
        log.warning("tts failed: %s", type(exc).__name__)
        raise HTTPException(502, detail={"code": "tts_error"})
    return Response(audio, media_type="audio/mpeg", headers={"Cache-Control": "no-store"})


@app.post("/api/document")
async def document(request: Request, file: UploadFile = File(...), language: str = Form("en")):
    rate_limit(request, "document")
    engine = engine_or_503()
    data = await file.read()
    try:
        result = explain_document(engine, data, file.filename or "", language_of(language))
    except DocumentError as exc:
        raise HTTPException(422, detail={"code": exc.code})
    except LLMUnavailable as exc:
        raise HTTPException(503, detail={"code": str(exc)})
    payload = result.to_dict()
    payload["language"] = lang_code(result.language)
    return payload


@app.get("/api/draft/templates")
def draft_templates():
    return public_templates()


class DraftBody(BaseModel):
    template: str
    language: str = "en"
    values: Dict[str, str] = Field(default_factory=dict)


@app.post("/api/draft")
def draft(body: DraftBody, request: Request):
    rate_limit(request, "draft")
    engine = engine_or_503()
    try:
        result = draft_letter(engine, body.template, body.values, language_of(body.language))
    except DraftError as exc:
        raise HTTPException(422, detail={"code": exc.code, "field": exc.field})
    except LLMUnavailable as exc:
        raise HTTPException(503, detail={"code": str(exc)})
    payload = result.to_dict()
    payload["language"] = lang_code(result.language)
    return payload


@app.exception_handler(HTTPException)
async def _http_error(request: Request, exc: HTTPException):
    detail = exc.detail if isinstance(exc.detail, dict) else {"code": str(exc.detail)}
    return JSONResponse(status_code=exc.status_code, content={"error": detail}, headers=exc.headers)


# ---------------------------------------------------------------------------
# Frontend (single-page app)
# ---------------------------------------------------------------------------
if (FRONTEND_DIST / "index.html").exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.startswith("api/"):
            raise HTTPException(404, detail={"code": "not_found"})
        candidate = (FRONTEND_DIST / path).resolve()
        if path and candidate.is_file() and FRONTEND_DIST.resolve() in candidate.parents:
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html", headers={"Cache-Control": "no-cache"})
