"""Hindi/English detection. BoloNyay 1.0 supports exactly these two languages."""

import re

LANG_EN = "English"
LANG_HI = "Hindi (हिन्दी)"
SUPPORTED = (LANG_EN, LANG_HI)

_DEVANAGARI = re.compile(r"[ऀ-ॿ]")
_LETTER = re.compile(r"[^\W\d_]", re.UNICODE)
# Common words of Hindi typed in Latin script ("mera phone chori ho gaya").
_ROMAN_HINDI = {
    "mera", "meri", "mere", "mujhe", "maine", "hamara", "humne", "kya", "kyun", "kaise", "hai", "hain",
    "nahi", "nahin", "kar", "karo", "raha", "rahi", "gaya", "gayi", "diya", "liya", "ko", "ka", "ki",
    "aur", "lekin", "pulis", "chori", "paise", "paisa", "bhai", "behen", "pati", "sasural", "kripya",
}


def detect_language(text: str, default: str = LANG_EN) -> str:
    """Return LANG_HI for Devanagari or romanised-Hindi text, else LANG_EN."""
    text = text or ""
    letters = _LETTER.findall(text)
    if not letters:
        return default
    devanagari = sum(1 for ch in letters if _DEVANAGARI.match(ch))
    if devanagari / len(letters) >= 0.3:
        return LANG_HI
    words = re.findall(r"[a-z]+", text.lower())
    if words and sum(w in _ROMAN_HINDI for w in words) >= max(2, len(words) // 4):
        return LANG_HI
    return LANG_EN


def lang_code(language: str) -> str:
    return "hi" if language == LANG_HI or str(language).lower().startswith("hi") else "en"


def devanagari_share(text: str) -> float:
    letters = _LETTER.findall(text or "")
    return sum(1 for ch in letters if _DEVANAGARI.match(ch)) / len(letters) if letters else 0.0
