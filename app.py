import os

import streamlit as st

# Must be the first Streamlit command, before anything that may read st.secrets.
st.set_page_config(page_title="BoloNyay · बोलो न्याय", page_icon="⚖️", layout="centered",
                   initial_sidebar_state="collapsed",
                   menu_items={"About": "BoloNyay (बोलो न्याय) — legal information from the Constitution, BNS, BNSS and BSA."})

from src.config import has_groq_key, load_settings  # noqa: E402

load_settings()

from src.agentic import (OUT_OF_SCOPE_RESPONSES, NyayaAgentWorkflow, is_greeting_query,  # noqa: E402
                         is_off_topic_query)
from src.engine import IndexUnavailableError, NyayaEngine  # noqa: E402
from src.language import LANG_EN, detect_language  # noqa: E402
from src.reasoning import LegalAnalysis, speech_text  # noqa: E402
from ui.conversation import continues_previous  # noqa: E402
import importlib  # noqa: E402

import ui.components  # noqa: E402
import ui.conversation  # noqa: E402
import ui.strings  # noqa: E402
import ui.theme  # noqa: E402
import ui.voice  # noqa: E402

# After a git update, Streamlit Cloud can rerun the new app.py while older copies of
# these small UI modules are still loaded, mixing old and new code (a TypeError on the
# live site). Reloading them every run costs milliseconds and keeps them in sync.
for _module in (ui.strings, ui.theme, ui.conversation, ui.voice, ui.components):
    importlib.reload(_module)

from ui.components import (render_agent_progress_stepper, render_agent_trace, render_analysis,  # noqa: E402
                           render_disclaimer, render_header, render_sources, render_welcome)
from ui.strings import LANGUAGE_LABELS, LANGUAGES, t  # noqa: E402
from ui.theme import inject_theme  # noqa: E402
from ui.voice import recording_id, synthesize, transcribe  # noqa: E402

inject_theme(dark=st.session_state.get("theme") == "dark")

# The evaluation panel makes ~10 LLM calls per click; keep it off on the public site.
SHOW_EVALUATION = os.getenv("ENABLE_EVALUATION", "").lower() in {"1", "true", "yes"}
MAX_QUESTION_CHARS = 2000
GITHUB_URL = "https://github.com/Codebro786"

EVALUATION_CASES = [
    {"query": "The police detained my brother for 30 hours and have not taken him to a magistrate.",
     "expected": ["Article 22", "Article 21"]},
    {"query": "My employer has not paid my salary for 4 months and is forcing me to keep working.",
     "expected": ["Article 23", "Article 21"]},
    {"query": "A government school refused admission to my daughter because of our caste.",
     "expected": ["Article 15", "Article 21A"]},
    {"query": "The police are punishing me again for the same criminal case.", "expected": ["Article 20"]},
    {"query": "The municipality is treating people in my locality unequally without any reason.",
     "expected": ["Article 14"]},
    {"query": "My peaceful speech at a public meeting was stopped by officials.", "expected": ["Article 19"]},
    {"query": "My child is being made to work in a hazardous factory.", "expected": ["Article 24"]},
    {"query": "I need to approach the Supreme Court for enforcement of my fundamental rights.",
     "expected": ["Article 32"]},
    {"query": "What is IPL?", "expected": ["Reject"]},
    {"query": "Which is the capital of France?", "expected": ["Reject"]},
]



# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner="Loading the legal knowledge base… · कानूनी जानकारी लोड हो रही है…")
def load_nyaya_engine():
    """Created once per server process and shared by every user session.

    Loads the validated prebuilt index; never starts a rebuild on its own."""
    engine = NyayaEngine()
    engine.ensure_index()
    return engine


def show_index_unavailable(error, strings):
    """Explain a missing/incompatible index and offer a rebuild only if explicitly enabled."""
    st.error(strings["index_error"])
    st.markdown("\n".join(f"- {problem}" for problem in error.problems))
    st.markdown(
        "**To fix:** run `python scripts/build_index.py` locally, commit the updated `index/` folder "
        "and push. See DEPLOYMENT.md, section \"Regenerating the legal index\"."
    )
    if os.getenv("ALLOW_INDEX_REBUILD", "").lower() not in {"1", "true", "yes"}:
        st.stop()
    st.warning("Rebuilding here takes about 15–25 minutes on Streamlit Community Cloud, and the result "
               "is lost when the app restarts.")
    if st.button("Rebuild the legal index now"):
        with st.spinner("Rebuilding the legal index. Keep this page open..."):
            NyayaEngine().ensure_index(allow_rebuild=True)
        st.cache_resource.clear()
        st.rerun()
    st.stop()


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
defaults = {"messages": [], "audio": {}, "autoplay": None, "voice_nonce": 0, "last_voice_id": None,
            "voice_error": None, "pending": None, "ui_lang": LANG_EN, "tts_pending": None, "theme": "light"}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def ui_language():
    return st.session_state.get("ui_lang", LANG_EN)


strings = t(ui_language())


# ---------------------------------------------------------------------------
# Conversation helpers
# ---------------------------------------------------------------------------
def last_message(role):
    for message in reversed(st.session_state.messages):
        if message.get("role") == role:
            return message
    return None


def awaiting_followup():
    last = last_message("assistant")
    analysis = (last or {}).get("legal_analysis") or {}
    return bool(analysis.get("missing_facts"))


def should_contextualize_query(query_text):
    normalized = query_text.strip().lower()
    return continues_previous(query_text, awaiting_followup(), is_greeting_query(normalized),
                              is_off_topic_query(normalized))


def build_agent_query(query_text):
    previous = last_message("user")
    if previous and should_contextualize_query(query_text):
        assistant = last_message("assistant") or {}
        questions = (assistant.get("legal_analysis") or {}).get("missing_facts") or []
        asked = ("\nQuestions the assistant asked: " + " | ".join(questions)) if questions else ""
        return (
            f"Earlier, the user described: {previous.get('agent_query') or previous['content']}{asked}\n"
            f"Now the user adds: {query_text}\n"
            "Answer the user's situation using all of this information."
        )
    return query_text


def speak(message_index, message):
    """Generate (once) and cache the spoken answer for a message."""
    if message_index not in st.session_state.audio:
        analysis = message.get("legal_analysis")
        text = speech_text(LegalAnalysis.from_dict(analysis)) if analysis else message["content"]
        st.session_state.audio[message_index] = synthesize(text, message.get("language", LANG_EN))
    return st.session_state.audio[message_index]


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------
def render_assistant_message(index, message, ui_strings):
    if message.get("legal_analysis"):
        render_analysis(LegalAnalysis.from_dict(message["legal_analysis"]), t(message.get("language", LANG_EN)))
    else:
        st.markdown(message["content"])

    if st.session_state.tts_pending == index and index not in st.session_state.audio:
        st.session_state.tts_pending = None
        try:
            with st.spinner(ui_strings["preparing_audio"]):
                speak(index, message)
            st.session_state.autoplay = index
        except Exception:
            st.warning(ui_strings["tts_error"])

    audio = st.session_state.audio.get(index)
    if audio is not None:
        autoplay = st.session_state.autoplay == index
        st.audio(audio, format="audio/mp3", autoplay=autoplay)
        if autoplay:
            st.session_state.autoplay = None
        st.caption(ui_strings["replay_hint"])
    elif st.button(ui_strings["play_audio"], key=f"play_{index}"):
        try:
            with st.spinner(ui_strings["thinking"]):
                st.audio(speak(index, message), format="audio/mp3", autoplay=True)
        except Exception:
            st.warning(ui_strings["tts_error"])

    if message.get("sources"):
        render_sources(message["sources"], ui_strings)
    render_agent_trace(message, ui_strings)


def handle_query(query_text, from_voice=False):
    query_text = query_text.strip()[:MAX_QUESTION_CHARS]
    language = detect_language(query_text, default=ui_language())
    agent_query = build_agent_query(query_text)
    st.session_state.messages.append({"role": "user", "content": query_text, "agent_query": agent_query,
                                      "voice": from_voice, "language": language})
    with st.chat_message("user"):
        if from_voice:
            st.caption(f"🎙️ {t(language)['you_said']}")
        st.markdown(query_text)

    with st.chat_message("assistant"):
        slot = st.empty()
        result = None
        with slot.container():
            render_agent_progress_stepper([{"id": "queued", "status": "active"}], t(language))
        for event in agent_workflow.run_with_events(agent_query, language=language):
            with slot.container():
                render_agent_progress_stepper(event.get("steps", []), t(language))
            if event["event"] == "agent:complete":
                result = event["result"]
        if result is None:
            st.error(t(language)["no_result"])
            return

    rejected = result["answer"] in OUT_OF_SCOPE_RESPONSES.values()
    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "legal_analysis": result.get("legal_analysis"),
        "sources": [] if rejected else result.get("sources", []),
        "trace": result.get("trace", []),
        "intent": result.get("intent"),
        "verification": result.get("verification"),
        "citation_check": result.get("citation_check", {}),
        "timings": result.get("timings", {}),
        "language": language,
    })
    if from_voice:
        # Speak the answer, but only after it is on screen (generated in render_assistant_message).
        st.session_state.tts_pending = len(st.session_state.messages) - 1


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------
render_header(strings)

col_lang, col_theme, col_new, col_git = st.columns([2.4, 1.25, 1.25, 1.1], vertical_alignment="center")
with col_lang:
    chosen = st.radio(strings["language"], LANGUAGES, horizontal=True,
                      index=LANGUAGES.index(ui_language()), format_func=lambda x: LANGUAGE_LABELS[x],
                      key="lang_picker", label_visibility="collapsed")
    if chosen != ui_language():
        st.session_state.ui_lang = chosen
        st.rerun()
with col_theme:
    dark = st.session_state.theme == "dark"
    if st.button(strings["theme_light"] if dark else strings["theme_dark"], key="theme_toggle",
                 use_container_width=True):
        st.session_state.theme = "light" if dark else "dark"
        st.rerun()
with col_new:
    if st.button(strings["new_chat"], key="new_chat", use_container_width=True):
        for key in ("messages", "audio"):
            st.session_state[key] = defaults[key].copy() if hasattr(defaults[key], "copy") else defaults[key]
        st.session_state.autoplay = None
        st.rerun()
with col_git:
    st.link_button(strings["github"], GITHUB_URL, use_container_width=True)

try:
    engine = load_nyaya_engine()
    agent_workflow = NyayaAgentWorkflow(engine)
except IndexUnavailableError as exc:
    show_index_unavailable(exc, strings)
except Exception:
    st.error(strings["init_error"])
    st.stop()

def render_voice_panel():
    """Prominent microphone: record -> transcribe -> sent automatically."""
    with st.container(key="voice_panel"), st.container(border=True):
        st.markdown(f'<div class="bn-voice-title">{strings["voice_title"]}</div>', unsafe_allow_html=True)
        st.caption(strings["voice_help"])
        if has_groq_key():
            audio_file = st.audio_input(strings["voice_title"], key=f"voice_{st.session_state.voice_nonce}",
                                        label_visibility="collapsed")
            if audio_file is not None:
                data = audio_file.getvalue()
                rid = recording_id(data)
                if rid != st.session_state.last_voice_id:
                    st.session_state.last_voice_id = rid
                    with st.spinner(strings["transcribing"]):
                        text, _, error_key = transcribe(data, getattr(audio_file, "name", "recording.wav"),
                                                        ui_language(), engine.transcribe_audio)
                    st.session_state.voice_nonce += 1   # reset the recorder for the next question
                    if error_key:
                        st.session_state.voice_error = error_key
                    else:
                        st.session_state.voice_error = None
                        st.session_state.pending = {"text": text, "voice": True}
                    st.rerun()
            if st.session_state.voice_error:
                st.warning(strings[st.session_state.voice_error])
            st.caption(strings["mic_permission"])
        else:
            st.info(strings["voice_unavailable"])



if not st.session_state.messages:
    render_voice_panel()
    render_welcome(strings)

if not st.session_state.messages:
    st.markdown(f"**{strings['starter_title']}**")
    cols = st.columns(2)
    for i, starter in enumerate(strings["starters"]):
        if cols[i % 2].button(starter, key=f"starter_{i}", use_container_width=True):
            st.session_state.pending = {"text": starter, "voice": False}

for index, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            if message.get("voice"):
                st.caption(f"🎙️ {t(message.get('language', LANG_EN))['you_said']}")
            st.markdown(message["content"])
        else:
            render_assistant_message(index, message, strings)

if st.session_state.messages:
    render_voice_panel()

render_disclaimer(strings)
st.caption(strings["privacy"])

if SHOW_EVALUATION:   # developer-only benchmark, hidden on the public site
    with st.expander("Agent evaluation"):
        if st.button("Run Agent Evaluation"):
            with st.spinner("Running checks..."):
                evaluation = agent_workflow.evaluate_cases(EVALUATION_CASES)
            st.metric("Accuracy", f"{evaluation['accuracy']}%")
            st.dataframe(evaluation["rows"], use_container_width=True, hide_index=True)

typed = st.chat_input(strings["input_placeholder"], max_chars=MAX_QUESTION_CHARS)
pending = st.session_state.pop("pending", None)
st.session_state.pending = None
if typed:
    pending = {"text": typed, "voice": False}
if pending and pending.get("text"):
    handle_query(pending["text"], from_voice=pending.get("voice", False))
    st.rerun()
