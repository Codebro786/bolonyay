"""Scenario-based tests across all four legal texts, in Hindi and English, plus app startup.

The agent runs with a scripted LLM so no API calls are made; the scripted model
applies the first retrieved provision and invents one citation, which must be
caught. Live end-to-end runs are done by scripts/demo_check.py.
"""

import json
from pathlib import Path

import pytest

from src.coverage import unsupported_areas
from src.demo import DEMO_SCENARIOS, scenario_query
from src.language import LANG_EN, LANG_HI, detect_language, devanagari_share

pytestmark = pytest.mark.slow


class _Reply:
    def __init__(self, content):
        self.content = content


class ScriptedLLM:
    """Answers in the requested language, applies S1 and slips in a fake citation."""

    def __init__(self):
        self.calls = []

    def invoke(self, messages):
        self.calls.append(messages)
        hindi = "Hindi (Devanagari script)" in messages[0][1]
        text = "आपकी स्थिति पर यह प्रावधान लागू हो सकता है।" if hindi else "This provision may apply to your situation."
        return _Reply(json.dumps({
            "summary": text, "facts": [text], "assumptions": [], "issues": [text],
            "applicable": [{"source": "S1", "why": text}],
            "missing_facts": ["कब हुआ?" if hindi else "When did this happen?"],
            "next_steps": [text + " BNS Section 999"], "possible_outcomes": [text],
            "related": [], "not_covered": "",
        }, ensure_ascii=False))


@pytest.fixture()
def scripted(engine):
    saved, engine.llm = engine.llm, ScriptedLLM()
    yield engine
    engine.llm = saved


CASES = [(s, code) for s in DEMO_SCENARIOS for code in ("en", "hi")]


@pytest.mark.parametrize("scenario,code", CASES, ids=[f"{s['id']}-{c}" for s, c in CASES])
def test_demo_scenario_retrieval(engine, scenario, code):
    query = scenario_query(scenario, code)
    assert detect_language(query) == (LANG_HI if code == "hi" else LANG_EN)
    found = {(e.source.id, e.provision.number) for e in engine.retrieve_provisions(query)}
    if scenario["expect_any"]:
        assert found & set(scenario["expect_any"]), f"{scenario['id']}/{code}: got {sorted(found)}"
    if scenario.get("expect_unsupported"):
        assert scenario["expect_unsupported"] in [a["id"] for a in unsupported_areas(query)]


def test_retrieval_reaches_all_four_texts(engine):
    reached = set()
    for scenario in DEMO_SCENARIOS:
        for code in ("en", "hi"):
            reached |= {e.source.id for e in engine.retrieve_provisions(scenario_query(scenario, code))}
    assert {"coi", "bns", "bnss", "bsa"} <= reached


@pytest.mark.parametrize("code", ["en", "hi"])
def test_full_reasoning_pipeline(scripted, code):
    from src.agentic import NyayaAgentWorkflow
    from src.reasoning import LegalAnalysis

    scenario = DEMO_SCENARIOS[1]   # stolen phone, FIR refused
    language = LANG_HI if code == "hi" else LANG_EN
    result = NyayaAgentWorkflow(scripted).run(scenario_query(scenario, code), language=language)
    analysis = LegalAnalysis.from_dict(result["legal_analysis"])

    assert result["language"] == language
    assert analysis.applicable[0].label == result["sources"][0]["label"]
    assert analysis.applicable[0].official_text == result["sources"][0]["content"]
    assert "BNS Section 999" in analysis.unverified_citations          # fabricated citation caught
    assert "BNS Section 999" in result["citation_check"]["unverified"]
    assert analysis.needs_follow_up
    if code == "hi":
        assert devanagari_share(analysis.summary) > 0.8
        assert "संक्षेप में" in result["answer"]


def test_llm_failure_falls_back_to_official_provisions(engine):
    from src.agentic import NyayaAgentWorkflow
    from src.reasoning import LegalAnalysis

    class Failing:
        def invoke(self, messages):
            raise RuntimeError("429 rate limit")

    saved, engine.llm = engine.llm, Failing()
    try:
        result = NyayaAgentWorkflow(engine).run(scenario_query(DEMO_SCENARIOS[0], "hi"), language=LANG_HI)
    finally:
        engine.llm = saved
    analysis = LegalAnalysis.from_dict(result["legal_analysis"])
    assert not analysis.generated and analysis.applicable
    assert devanagari_share(analysis.summary) > 0.5


def test_greeting_and_out_of_scope_are_bilingual(engine):
    from src.agentic import GREETING_RESPONSE, OUT_OF_SCOPE_RESPONSES, NyayaAgentWorkflow
    wf = NyayaAgentWorkflow(engine)
    assert wf.run("नमस्ते", language=LANG_HI)["answer"] == GREETING_RESPONSE["hi"]
    assert wf.run("What is IPL?", language=LANG_EN)["answer"] == OUT_OF_SCOPE_RESPONSES["en"]


# ---------------------------------------------------------------------------
# Frontend startup (Streamlit AppTest, no API key so no network calls)
# ---------------------------------------------------------------------------
@pytest.fixture()
def app(monkeypatch):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("GROQ_API_KEY", "")      # blocks .env; LLM and voice are disabled
    at = AppTest.from_file("app.py", default_timeout=300)
    at.run()
    return at


def _all_text(app):
    parts = [m.value for m in app.markdown] + [c.value for c in app.caption] + [b.label for b in app.button]
    return " ".join(parts).lower()


def test_app_starts_in_english(app):
    assert not app.exception
    assert app.chat_input[0].placeholder == "Describe your problem…"          # chat bar with the mic beside it
    assert any("Tell us what happened" in m.value for m in app.markdown)
    assert any("Voice input is not available" in i.value for i in app.info)  # no key -> graceful
    labels = [b.label for b in app.button]
    assert "Dark" in labels and "New chat" in labels
    assert len(app.sidebar.button) == 0                                       # no sidebar


def test_site_never_mentions_demo_or_viva(app):
    assert "demo" not in _all_text(app) and "viva" not in _all_text(app)
    app.radio[0].set_value(LANG_HI).run()
    assert "demo" not in _all_text(app) and "डेमो" not in _all_text(app)


def test_theme_toggle_switches_dark_and_back(app):
    app.button(key="theme_toggle").click().run()
    assert app.session_state["theme"] == "dark"
    assert any("--canvas: #000000" in m.value for m in app.markdown)       # AMOLED-black stylesheet injected
    assert "Light" in [b.label for b in app.button]
    app.button(key="theme_toggle").click().run()
    assert app.session_state["theme"] == "light"
    assert not any("--canvas: #000000" in m.value for m in app.markdown)


def test_github_profile_button_present():
    source = Path("app.py").read_text(encoding="utf-8")
    assert 'GITHUB_URL = "https://github.com/Codebro786"' in source and "st.link_button(" in source


def test_app_switches_to_hindi(app):
    app.radio[0].set_value(LANG_HI).run()
    assert not app.exception
    assert app.chat_input[0].placeholder == "अपनी समस्या लिखें…"
    assert any("नई बातचीत" == b.label for b in app.button)


def test_app_answers_a_hindi_scenario_without_llm(app):
    app.radio[0].set_value(LANG_HI).run()
    starter = next(b for b in app.button if b.label.startswith("मेरा फोन चोरी"))
    starter.click().run()
    assert not app.exception
    messages = app.session_state["messages"]
    assert [m["role"] for m in messages] == ["user", "assistant"]
    assistant = messages[1]
    assert assistant["language"] == LANG_HI
    assert assistant["legal_analysis"]["generated"] is False          # no key: official text only
    assert {s["label"] for s in assistant["sources"]} & {"BNSS Section 173", "BNS Section 303"}
