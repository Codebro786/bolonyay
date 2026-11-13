"""End-to-end retrieval and agent checks. Builds the index on first run (~2 min).

Run all tests:        pytest
Skip the slow ones:   pytest -m "not slow"
"""

import pytest

pytestmark = pytest.mark.slow

RETRIEVAL_CASES = [
    ("The police detained my brother for 30 hours and have not taken him to a magistrate.", {"22"}),
    ("My employer has not paid my salary for 4 months and is forcing me to keep working.", {"23"}),
    ("A government school refused admission to my daughter because of our caste.", {"15", "21A"}),
    ("The police are punishing me again for the same criminal case.", {"20"}),
    ("The municipality is treating people in my locality unequally without any reason.", {"14"}),
    ("My peaceful speech at a public meeting was stopped by officials.", {"19"}),
    ("My child is being made to work in a hazardous factory.", {"24"}),
    ("I need to approach the Supreme Court for enforcement of my fundamental rights.", {"32"}),
    ("Explain Article 21A", {"21A"}),
    ("पुलिस ने मेरे भाई को 30 घंटे से हिरासत में रखा है और मजिस्ट्रेट के सामने पेश नहीं किया।", {"22"}),
    ("मेरे मालिक ने चार महीने से वेतन नहीं दिया और जबरदस्ती काम करवा रहा है।", {"23"}),
    ("अनुच्छेद 32 क्या है?", {"32"}),
]

ACT_CASES = [
    ("The police refused to register my FIR about a theft.", {("bnss", "173")}),
    ("Someone stole my motorcycle from outside my house.", {("bns", "303")}),
    ("What is the punishment for murder?", {("bns", "103")}),
    ("Police arrested my son without telling him why.", {("bnss", "47"), ("bnss", "35")}),
    ("How can I get anticipatory bail?", {("bnss", "482")}),
    ("Is a confession made to the police admissible in court?", {("bsa", "23")}),
    ("Can WhatsApp chats be used as evidence?", {("bsa", "63")}),
    ("मेरे पति और ससुराल वाले दहेज के लिए मुझे परेशान करते हैं।", {("bns", "85"), ("bns", "80")}),
    ("पुलिस ने मेरी एफआईआर दर्ज करने से मना कर दिया।", {("bnss", "173")}),
    ("What does Section 58 BNSS say?", {("bnss", "58")}),
]


@pytest.mark.parametrize("query,expected", ACT_CASES)
def test_act_retrieval(engine, query, expected):
    found = {(e.source.id, e.provision.number) for e in engine.retrieve_provisions(query)}
    assert found & expected, f"got {found}"


def test_semantic_search_alone_finds_acts(engine):
    """Without topic hints, semantic search must still reach the new Acts."""
    found = {(e.source.id, e.provision.number) for e in engine.provision_retriever.semantic(
        "punishment for cheating someone out of money")}
    assert ("bns", "318") in found or ("bns", "316") in found, found


def test_index_is_complete(engine):
    assert len(engine.store) >= 490
    assert engine.index_count() > 2000


@pytest.mark.parametrize("query,expected", RETRIEVAL_CASES)
def test_retrieval_finds_expected_provision(engine, query, expected):
    numbers = {e.provision.number for e in engine.retrieve_provisions(query)}
    assert numbers & expected, f"got {numbers}"


def test_explicit_citation_returns_full_official_text(engine):
    evidence = engine.retrieve_provisions("What does Article 21 say?")[0]
    assert evidence.via == "exact citation"
    assert evidence.citation == "Constitution of India, Article 21"
    assert evidence.provision.text.startswith("No person shall be deprived of his life")


def test_agent_offline_uses_only_retrieved_provisions(engine):
    """Runs the full agent graph with no LLM (no API calls)."""
    from src.agentic import NyayaAgentWorkflow

    saved, engine.llm = engine.llm, None
    try:
        result = NyayaAgentWorkflow(engine).run(
            "The police detained my brother for 30 hours and have not taken him to a magistrate."
        )
    finally:
        engine.llm = saved
    labels = [s["label"] for s in result["sources"]]
    assert "Article 22" in labels
    assert all(s["official_url"].startswith("https://") for s in result["sources"])
    assert "Official text retrieved for" in result["verification"]
    assert result["citation_check"]["unverified"] == []


def test_out_of_scope_is_rejected(engine):
    from src.agentic import NyayaAgentWorkflow
    result = NyayaAgentWorkflow(engine).run("What is IPL?")
    assert result["sources"] == []
