"""Voice input/output helpers, kept free of Streamlit so they can be unit-tested."""

import hashlib
import io
import re
from concurrent.futures import ThreadPoolExecutor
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


def sniff_audio_format(data: bytes) -> str:
    """Audio container from the file's first bytes (defaults to wav)."""
    head = data[:16]
    if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
        return "wav"
    if head[:4] == bytes([0x1A, 0x45, 0xDF, 0xA3]):   # EBML header (WebM/Matroska)
        return "webm"
    if head[4:8] == b"ftyp":
        return "m4a"
    if head[:4] == b"OggS":
        return "ogg"
    if head[:4] == b"fLaC":
        return "flac"
    if head[:3] == b"ID3" or (len(head) > 1 and head[0] == 0xFF and head[1] & 0xE0 == 0xE0):
        return "mp3"
    return "wav"


def transcribe(audio_bytes: bytes, name: str, ui_language: str,
               transcriber: Callable) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """Returns (text, detected_language, error_key). Never raises."""
    problem = validate_recording(audio_bytes)
    if problem:
        return None, None, problem
    buffer = io.BytesIO(audio_bytes)
    # Groq identifies the format from the file extension, so name the file after its
    # real content (phones may deliver WebM/MP4 even when the name says .wav).
    buffer.name = f"recording.{sniff_audio_format(audio_bytes)}"
    try:
        text = (transcriber(buffer, language=ui_language) or "").strip()
    except Exception:
        return None, None, "voice_error"
    if len(text) < 2:
        return None, None, "voice_error"
    return text, detect_language(text, default=ui_language), None


def _speech_chunks(text: str, size: int = 180):
    """Split at sentence ends (। . ? !) into chunks of at most ~size characters."""
    sentences = [s for s in re.split(r"(?<=[।.?!])\s+", text.strip()) if s]
    chunks, current = [], ""
    for sentence in sentences:
        if current and len(current) + len(sentence) + 1 > size:
            chunks.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)
    return chunks or [text]


def synthesize(text: str, language: str) -> bytes:
    """MP3 bytes spoken in the answer's language (Hindi or English).

    gTTS makes one slow web request per ~100 characters, one after another; the
    text is split into sentence chunks that are synthesised in parallel and the
    MP3 streams are joined (MP3 frames concatenate cleanly)."""
    from gtts import gTTS

    code = lang_code(language)

    def one(chunk):
        buffer = io.BytesIO()
        gTTS(text=chunk, lang=code).write_to_fp(buffer)
        return buffer.getvalue()

    chunks = _speech_chunks(text[:3000])
    if len(chunks) == 1:
        return one(chunks[0])
    with ThreadPoolExecutor(max_workers=min(6, len(chunks))) as pool:
        return b"".join(pool.map(one, chunks))
