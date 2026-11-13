"""Voice input/output helpers, kept free of Streamlit so they can be unit-tested."""

import hashlib
import io
from typing import Callable, Optional, Tuple

from src.language import detect_language, lang_code

MIN_AUDIO_BYTES = 8_000               # ~0.1–0.25 s of WAV: an accidental tap
MAX_AUDIO_BYTES = 20 * 1024 * 1024    # Groq accepts 25 MB; keep a margin


def recording_id(audio_bytes: bytes) -> str:
    return hashlib.sha1(audio_bytes).hexdigest()[:16]


def validate_recording(audio_bytes: Optional[bytes]) -> Optional[str]:
    """Return a strings-key describing the problem, or None if the recording is usable."""
    if not audio_bytes or len(audio_bytes) < MIN_AUDIO_BYTES:
        return "voice_too_short"
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        return "voice_too_long"
    return None


def transcribe(audio_bytes: bytes, name: str, ui_language: str,
               transcriber: Callable) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """Returns (text, detected_language, error_key). Never raises."""
    problem = validate_recording(audio_bytes)
    if problem:
        return None, None, problem
    buffer = io.BytesIO(audio_bytes)
    buffer.name = name or "recording.wav"
    try:
        text = (transcriber(buffer, language=ui_language) or "").strip()
    except Exception:
        return None, None, "voice_error"
    if len(text) < 2:
        return None, None, "voice_error"
    return text, detect_language(text, default=ui_language), None


def synthesize(text: str, language: str) -> bytes:
    """MP3 bytes spoken in the answer's language (Hindi or English)."""
    from gtts import gTTS

    buffer = io.BytesIO()
    gTTS(text=text[:3000], lang=lang_code(language)).write_to_fp(buffer)
    return buffer.getvalue()
