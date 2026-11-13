"""Situational reasoning: parsing, citation validation, fallbacks, rendering."""

import json

import pytest

from src.corpus.store import ProvisionStore
from src.language import LANG_EN, LANG_HI, devanagari_share
from src.reasoning import (LegalAnalysis, build_messages, evidence_only_analysis, extract_json,
                           parse_analysis, speech_text, to_markdown)
from src.retrieval import Evidence


@pytest.fixture(scope="module")
def corpus(all_provisions, sources):
    store = ProvisionStore(p for provisions in all_provisions.values() for p in provisions.values())

    def ev(source_id, unit, number):
        return Evidence(store.get(source_id, unit, number), sources[source_id], "test")

    return store, ev


def _answer(**overrides):
    data = {
        "summary": "Your phone was stolen; the police must record information about a cognizable offence.",
        "facts": ["Phone stolen at a bus stand", "Police refused to register an FIR"],
        "assumptions": ["The theft happened in India"],
        "issues": ["Theft", "Refusal to register an FIR"],
        "applicable": [{"source": "S1", "why": "Police must record information about a cognizable offence."},
                       {"source": "S2", "why": "Taking a phone dishonestly is theft."}],
        "missing_facts": ["When did this happen?"],
        "next_steps": ["Send the complaint in writing to the Superintendent of Police."],
        "possible_outcomes": ["The SP may direct an investigation."],
        "related": ["BNSS Section 175"],
        "not_covered": "",
    }
    data.update(overrides)
    return json.dumps(data, ensure_ascii=False)


def test_extract_json_handles_fences_thinking_and_truncation():
    assert extract_json('```json\n{"summary": "x"}\n```') == {"summary": "x"}
    assert extract_json('<think>reasoning…</think>{"summary": "y"}') == {"summary": "y"}
    truncated = '{"summary": "z", "next_steps": ["one", "tw'
    assert extract_json(truncated) == {"summary": "z", "next_steps": ["one", "tw"]}
    assert extract_json("no json here") is None


def test_valid_answer_is_grounded(corpus, sources):
    store, ev = corpus
    evidence = [ev("bnss", "Section", "173"), ev("bns", "Section", "303")]
    a = parse_analysis(_answer(), evidence, LANG_EN, sources, store=store)
    assert a.structured and a.generated
    assert [p.label for p in a.applicable] == ["BNSS Section 173", "BNS Section 303"]
    # Official text is taken verbatim from the corpus, not from the model.
    assert a.applicable[0].official_text == store.get("bnss", "Section", "173").text
    assert a.related == [{"label": "BNSS Section 175",
                          "citation": "Bharatiya Nagarik Suraksha Sanhita (BNSS), Section 175",
                          "heading": store.get("bnss", "Section", "175").heading, "verified": True}]
    assert a.unverified_citations == []
    assert a.needs_follow_up


def test_invented_citations_are_rejected(corpus, sources):
    store, ev = corpus
    evidence = [ev("bnss", "Section", "173")]
    raw = _answer(applicable=[{"source": "S1", "why": "ok"}, {"source": "S7", "why": "made up"}],
                  next_steps=["Rely on BNS Section 999 and Article 21."], related=["BNS Section 999"])
    a = parse_analysis(raw, evidence, LANG_EN, sources, store=store)
    assert [p.label for p in a.applicable] == ["BNSS Section 173"]
    assert "[S7]" in a.unverified_citations
    assert "BNS Section 999" in a.unverified_citations
    # A real provision named but not retrieved is shown with its official heading, not flagged.
    assert "Article 21" not in a.unverified_citations
    assert {"label": "Article 21", "citation": "Constitution of India, Article 21",
            "heading": "Protection of life and personal liberty", "verified": True} in a.related
    assert {"label": "BNS Section 999", "citation": "", "heading": "", "verified": False} in a.related


def test_unstructured_reply_is_still_checked(corpus, sources):
    _, ev = corpus
    a = parse_analysis("Under Article 22 you must be produced before a magistrate. Also BNS Section 999.",
                       [ev("coi", "Article", "22")], LANG_EN, sources)
    assert not a.structured
    assert a.unverified_citations == ["BNS Section 999"]


def test_unsupported_area_is_reported(corpus, sources):
    from src.coverage import unsupported_areas
    store, ev = corpus
    areas = unsupported_areas("The seller refused a refund for a defective mixer")
    a = parse_analysis(_answer(applicable=[], not_covered="Consumer Protection Act, 2019"),
                       [ev("bns", "Section", "318")], LANG_EN, sources, store=store, unsupported=areas)
    assert len(a.not_covered) == 1 and "Consumer Protection Act" in a.not_covered[0]


def test_evidence_only_fallback_is_bilingual(corpus):
    _, ev = corpus
    evidence = [ev("coi", "Article", "22"), ev("bnss", "Section", "58")]
    hi = evidence_only_analysis(evidence, LANG_HI, [], reason="busy")
    assert not hi.generated and devanagari_share(hi.summary) > 0.5
    assert [p.label for p in hi.applicable] == ["Article 22", "BNSS Section 58"]
    assert all(p.why == "" for p in hi.applicable)          # nothing generated without an LLM


def test_hindi_rendering(corpus, sources):
    store, ev = corpus
    raw = _answer(summary="आपका फोन चोरी हुआ है।", next_steps=["एसपी को लिखित शिकायत भेजें।"],
                  missing_facts=["यह कब हुआ?"])
    a = parse_analysis(raw, [ev("bnss", "Section", "173"), ev("bns", "Section", "303")], LANG_HI, sources, store=store)
    md = to_markdown(a)
    assert "**संक्षेप में:**" in md and "अब आप क्या कर सकते हैं" in md and "15100" in md
    spoken = speech_text(a)
    assert "एसपी" in spoken and "यह कब हुआ" in spoken
    assert store.get("bnss", "Section", "173").text[:40] not in spoken   # statute text is not read aloud


def test_round_trip_serialisation(corpus, sources):
    store, ev = corpus
    a = parse_analysis(_answer(), [ev("bnss", "Section", "173"), ev("bns", "Section", "303")], LANG_EN, sources, store=store)
    assert LegalAnalysis.from_dict(json.loads(json.dumps(a.to_dict()))) == a


def test_prompt_contains_evidence_and_language(corpus):
    _, ev = corpus
    messages = build_messages("मेरा फोन चोरी हो गया", LANG_HI, [ev("bns", "Section", "303")], [])
    system, user = messages[0][1], messages[1][1]
    assert "Hindi (Devanagari script)" in system and "RENUMBERED" in system
    assert "[S1] Bharatiya Nyaya Sanhita (BNS), Section 303" in user


def test_spoken_answer_is_short(corpus, sources):
    from src.reasoning import SPEECH_CHARS
    store, ev = corpus
    long_steps = ["Step " + "x" * 300 for _ in range(5)]
    a = parse_analysis(_answer(summary="A short summary. " * 20, next_steps=long_steps),
                       [ev("bnss", "Section", "173"), ev("bns", "Section", "303")], LANG_EN, sources, store=store)
    assert len(speech_text(a)) <= SPEECH_CHARS
