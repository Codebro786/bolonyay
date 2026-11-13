"""Decides whether a new message continues the previous problem (pure, unit-tested)."""

FOLLOWUP_MAX_WORDS = 15
SHORT_MESSAGE_WORDS = 8
FOLLOWUP_MARKERS = {
    "what can i do", "what should i do", "next step", "explain more", "tell me more", "which article",
    "which section", "is this legal", "what about", "also", "क्या करूँ", "क्या करें", "और बताइए", "आगे क्या",
}


def continues_previous(message: str, awaiting_answers: bool, is_greeting=False, is_off_topic=False) -> bool:
    """True if `message` should be read together with the user's earlier problem.

    - Answers to BoloNyay's follow-up questions are short, so a short message after
      it asked questions continues the case; a longer one is a new problem.
    - Very short messages and explicit follow-up phrases also continue the case.
    """
    normalized = (message or "").strip().lower()
    if not normalized or is_greeting or is_off_topic:
        return False
    words = len(normalized.split())
    if awaiting_answers and words <= FOLLOWUP_MAX_WORDS:
        return True
    if words <= SHORT_MESSAGE_WORDS:
        return True
    return any(marker in normalized for marker in FOLLOWUP_MARKERS)
