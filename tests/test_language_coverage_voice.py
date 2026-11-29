"""Language detection, unsupported-area detection and voice handling."""

import pytest

from src.coverage import unsupported_areas
from src.language import LANG_EN, LANG_HI, detect_language, devanagari_share, lang_code
from ui import voice
from ui.strings import STRINGS


@pytest.mark.parametrize("text,expected", [
    ("The police arrested my brother", LANG_EN),
    ("पुलिस ने मेरे भाई को गिरफ्तार किया", LANG_HI),
    ("mera phone chori ho gaya aur police ne FIR nahi likhi", LANG_HI),   # romanised Hindi
    ("BNSS Section 173 क्या कहता है?", LANG_HI),                          # mixed, mostly Devanagari
    ("What does BNSS Section 173 say?", LANG_EN),
])
def test_detect_language(text, expected):
    assert detect_language(text) == expected


def test_detect_language_defaults_when_no_letters():
    assert detect_language("12345 ?!", default=LANG_HI) == LANG_HI
    assert detect_language("", default=LANG_EN) == LANG_EN


def test_lang_code_and_share():
    assert lang_code(LANG_HI) == "hi" and lang_code(LANG_EN) == "en"
    assert devanagari_share("नमस्ते") == 1.0 and devanagari_share("hello") == 0.0


@pytest.mark.parametrize("query,area", [
    ("मुझे तलाक चाहिए", "family"),
    ("My landlord is forcing eviction without notice", "property"),
    ("My employer has not paid my salary", "labour"),
    ("My bus accident insurance claim is pending", "motor"),
    ("Someone hacked my account and took money through UPI fraud", "cyber"),
])
def test_unsupported_areas_detected(query, area):
    assert area in [a["id"] for a in unsupported_areas(query)]


@pytest.mark.parametrize("query", [
    "The shopkeeper refused a refund for a defective fridge",
    "I want to file an RTI application",
    "विक्रेता रिफंड देने से मना कर रहा है",
])
def test_consumer_and_rti_are_now_covered(query):
    """RTI Act 2005 and Consumer Protection Act 2019 are in the verified corpus."""
    assert {a["id"] for a in unsupported_areas(query)} & {"consumer", "rti"} == set()


@pytest.mark.parametrize("query", [
    "My phone was stolen and the police refused my FIR",
    "Police arrested my brother without telling him why",
    "Can WhatsApp chats be used as evidence?",
])
def test_supported_questions_are_not_flagged(query):
    assert unsupported_areas(query) == []


def test_every_unsupported_area_has_both_languages():
    from src.coverage import UNSUPPORTED_AREAS
    for area in UNSUPPORTED_AREAS:
        assert area["law_en"] and area["law_hi"]
        assert devanagari_share(area["law_hi"]) > 0.5


# ---------------------------------------------------------------------------
def test_strings_have_identical_keys_in_both_languages():
    en, hi = STRINGS[LANG_EN], STRINGS[LANG_HI]
    assert set(en) == set(hi)
    assert set(en["steps"]) == set(hi["steps"])
    assert len(en["starters"]) == len(hi["starters"])
    for key, value in hi.items():
        if isinstance(value, str) and key not in {"brand", "github"}:
            assert devanagari_share(value) > 0.3 or key == "tagline_hi", key


def test_validate_recording():
    assert voice.validate_recording(b"") == "voice_too_short"
    assert voice.validate_recording(b"x" * 100) == "voice_too_short"
    assert voice.validate_recording(b"x" * (voice.MAX_AUDIO_BYTES + 1)) == "voice_too_long"
    assert voice.validate_recording(b"x" * 50_000) is None


def test_transcribe_success_detects_language():
    calls = {}

    def fake(buffer, language):
        calls["name"], calls["language"] = buffer.name, language
        return " पुलिस ने मेरे भाई को पकड़ लिया "

    text, language, error = voice.transcribe(b"x" * 50_000, "rec.wav", LANG_HI, fake)
    assert (text, language, error) == ("पुलिस ने मेरे भाई को पकड़ लिया", LANG_HI, None)
    assert calls == {"name": "recording.wav", "language": LANG_HI}   # named by content


def test_transcribe_failures_never_raise():
    def boom(buffer, language):
        raise RuntimeError("network down")

    assert voice.transcribe(b"x" * 50_000, "r.wav", LANG_EN, boom) == (None, None, "voice_error")
    assert voice.transcribe(b"x" * 50_000, "r.wav", LANG_EN, lambda b, language: "  ") == (None, None, "voice_error")
    assert voice.transcribe(b"x" * 10, "r.wav", LANG_EN, boom) == (None, None, "voice_too_short")


def test_recording_id_is_stable():
    assert voice.recording_id(b"abc") == voice.recording_id(b"abc") != voice.recording_id(b"abd")


def test_synthesize_uses_answer_language(monkeypatch):
    import sys
    import types

    captured = {}

    class FakeTTS:
        def __init__(self, text, lang):
            captured.update(text=text, lang=lang)

        def write_to_fp(self, fp):
            fp.write(b"ID3fake")

    monkeypatch.setitem(sys.modules, "gtts", types.SimpleNamespace(gTTS=FakeTTS))
    assert voice.synthesize("नमस्ते", LANG_HI) == b"ID3fake" and captured["lang"] == "hi"
    voice.synthesize("Hello", LANG_EN)
    assert captured["lang"] == "en"


def test_speech_chunks_split_on_sentences():
    text = "पहला वाक्य। " * 30 + "Last sentence."
    chunks = voice._speech_chunks(text, size=180)
    assert len(chunks) > 1 and all(len(c) <= 190 for c in chunks)
    assert " ".join(chunks).replace("  ", " ").strip() == text.strip()


def test_synthesize_joins_parallel_chunks_in_order(monkeypatch):
    import sys
    import types

    class FakeTTS:
        def __init__(self, text, lang):
            self.text = text

        def write_to_fp(self, fp):
            fp.write(f"<{self.text[:5]}>".encode("utf-8"))

    monkeypatch.setitem(sys.modules, "gtts", types.SimpleNamespace(gTTS=FakeTTS))
    text = "One two three four. " * 15 + "Final words here."
    expected = b"".join(f"<{c[:5]}>".encode("utf-8") for c in voice._speech_chunks(text))
    assert voice.synthesize(text, LANG_EN) == expected


# ---------------------------------------------------------------------------
from ui.conversation import continues_previous


def test_short_answer_after_followup_questions_continues_the_case():
    assert continues_previous("Last night around 10 pm, near the market", awaiting_answers=True)
    assert continues_previous("कल रात 10 बजे, बाज़ार के पास", awaiting_answers=True)


def test_new_long_story_after_followup_questions_starts_fresh():
    story = "मेरा मोबाइल फोन बस स्टैंड पर चोरी हो गया और थाने ने मेरी एफआईआर दर्ज करने से मना कर दिया और कहा बाद में आना"
    assert not continues_previous(story, awaiting_answers=True)


def test_markers_greetings_and_off_topic():
    assert continues_previous("Okay, and what should I do next if the police still refuse to act on it?", False)
    assert not continues_previous("namaste", True, is_greeting=True)
    assert not continues_previous("What is IPL?", True, is_off_topic=True)


@pytest.mark.parametrize("head,fmt", [
    (b"RIFF\x00\x00\x00\x00WAVEfmt ", "wav"),
    (b"\x1a\x45\xdf\xa3\x01\x00\x00\x00", "webm"),
    (b"\x00\x00\x00\x20ftypM4A ", "m4a"),
    (b"OggS\x00\x02", "ogg"),
    (b"ID3\x04\x00", "mp3"),
    (b"\xff\xfb\x90\x00", "mp3"),
    (b"unknown-bytes", "wav"),
])
def test_sniff_audio_format(head, fmt):
    assert voice.sniff_audio_format(head + b"\x00" * 20) == fmt


def test_transcribe_names_file_by_real_content():
    seen = {}

    def fake(buffer, language):
        seen["name"] = buffer.name
        return "hello there"

    webm = b"\x1a\x45\xdf\xa3" + b"\x00" * 50_000
    voice.transcribe(webm, "2026-11-14T01-25_audio.wav", LANG_EN, fake)
    assert seen["name"] == "recording.webm"
