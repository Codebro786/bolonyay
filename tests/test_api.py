"""Web API (backend/server.py): every route, with a scripted LLM (no network)."""

import json

import pytest

pytestmark = pytest.mark.slow


class ScriptedLLM:
    """Returns a fixed JSON reply chosen by what the prompt asks for."""

    def __init__(self):
        self.calls = []

    def invoke(self, messages):
        system, human = messages[0][1], messages[-1][1]
        self.calls.append(human)

        class R:
            pass

        r = R()
        if "draft formal letters" in system:
            r.content = json.dumps({"subject": "Refusal to register FIR",
                                    "body": ["I am writing about the refusal.", "I request action under Section 173."],
                                    "enclosures": ["Copy of ID"]})
        elif "uploaded a legal document" in system:
            r.content = json.dumps({"document_type": "FIR", "summary": "An FIR for theft.",
                                    "key_points": ["Theft of phone"],
                                    "dates_and_deadlines": [{"date": "12/10/2026", "purpose": "FIR date"}],
                                    "parties": ["P.S. Sadar"], "what_to_do": ["Keep a copy"],
                                    "questions_to_ask_lawyer": ["Can I get my phone back?"],
                                    "provisions": [{"source": "S1", "why": "Cited in the FIR"}]})
        else:
            r.content = json.dumps({"summary": "The police must register an FIR.", "facts": ["Phone stolen"],
                                    "assumptions": [], "issues": ["Refusal of FIR"],
                                    "applicable": [{"source": "S1", "why": "Duty to register FIR"}],
                                    "missing_facts": ["When did this happen?"], "next_steps": ["Write to the SP"],
                                    "possible_outcomes": ["FIR may be registered"], "related": [], "not_covered": ""})
        return r


@pytest.fixture(scope="module")
def client(engine):
    from fastapi.testclient import TestClient

    import backend.server as server

    llm = ScriptedLLM()
    saved = engine.llm
    engine.llm = llm
    server.STATE.engine, server.STATE.workflow = engine, server.NyayaAgentWorkflow(engine)
    server.STATE.loading = False
    server._hits.clear()
    saved_limits = dict(server.LIMITS)
    server.LIMITS.update({k: (1000, 60) for k in server.LIMITS})
    with TestClient(server.app) as c:
        c.llm = llm
        yield c
    engine.llm = saved
    server.LIMITS.update(saved_limits)


def _events(text):
    out = []
    for block in text.strip().split("\n\n"):
        lines = dict(line.split(": ", 1) for line in block.splitlines() if ": " in line)
        out.append((lines["event"], json.loads(lines["data"])))
    return out


def test_health_and_sources(client):
    health = client.get("/api/health").json()
    assert health["status"] == "ready" and health["provisions"] == 1701
    ids = {s["id"]: s for s in client.get("/api/sources").json()}
    assert set(ids) == {"coi", "bns", "bnss", "bsa", "rti", "cpa"}
    assert ids["rti"]["provisions"] == 31 and ids["cpa"]["abbreviation"] == "CPA"


def test_browse_search_and_detail(client):
    listing = client.get("/api/provisions", params={"source": "rti"}).json()
    assert listing["total"] == 31 and listing["items"][5]["heading"] == "Request for obtaining information"
    hits = client.get("/api/provisions", params={"q": "first appeal RTI"}).json()["items"]
    assert ("rti", "19") in {(h["source_id"], h["number"]) for h in hits}
    assert ("bnss", "173") not in {(h["source_id"], h["number"]) for h in hits}   # "fir" != "first"
    detail = client.get("/api/provisions/coi/21").json()
    assert detail["heading"] == "Protection of life and personal liberty" and "personal liberty" in detail["text"]
    assert client.get("/api/provisions/coi/9999").status_code == 404
    assert client.get("/api/provisions").status_code == 400


def test_ask_streams_progress_then_result(client):
    response = client.post("/api/ask", json={"query": "My phone was stolen and the police refused my FIR"})
    events = _events(response.text)
    assert events[0][0] == "progress" and events[-1][0] == "result"
    result = events[-1][1]
    assert result["kind"] == "analysis" and result["language"] == "en"
    assert result["analysis"]["applicable"][0]["official_text"]        # verbatim corpus text
    assert result["speech"]


def test_ask_hindi_and_follow_up(client):
    response = client.post("/api/ask", json={"query": "मेरा फोन चोरी हो गया और पुलिस ने एफआईआर से मना कर दिया", "language": "en"})
    assert _events(response.text)[-1][1]["language"] == "hi"           # the question's script decides
    history = [{"role": "user", "content": "My phone was stolen and the police refused my FIR"},
               {"role": "assistant", "content": "", "missing_facts": ["When did this happen?"]}]
    client.post("/api/ask", json={"query": "Yesterday evening", "history": history})
    assert "Earlier, the user described: My phone was stolen" in client.llm.calls[-1]


def test_ask_greeting_and_off_topic(client):
    greet = _events(client.post("/api/ask", json={"query": "hello"}).text)[-1][1]
    assert greet["kind"] == "message" and "BoloNyay" in greet["message"]
    off = _events(client.post("/api/ask", json={"query": "What is IPL?"}).text)[-1][1]
    assert off["kind"] == "out_of_scope" and off["sources"] == []


def test_document_explainer(client, tmp_path):
    fir = ("FIRST INFORMATION REPORT (Under Section 173 B.N.S.S.)\nAct: Bharatiya Nyaya Sanhita, 2023 Section 303(2)\n"
           "On 11/10/2026 the complainant's phone was snatched. Earlier complaint under Section 379 IPC. " * 2)
    data = client.post("/api/document", files={"file": ("fir.txt", fir.encode(), "text/plain")},
                       data={"language": "en"}).json()
    assert data["document_type"] == "FIR"
    assert data["dates_and_deadlines"] == ["12/10/2026 — FIR date"]
    labels = {p["label"] for p in data["provisions"]}
    assert {"BNSS Section 173", "BNS Section 303"} <= labels
    assert "Section 379" not in " ".join(data["unverified_citations"])  # IPC number not pinned on BNS
    assert data["old_codes"][0]["old"] == "IPC"


@pytest.mark.parametrize("payload,code", [
    (b"", "empty"), (b"%PDF-1.4 broken", "unreadable"), (b"too short", "scanned"),
])
def test_document_errors(client, payload, code):
    response = client.post("/api/document", files={"file": ("x.pdf" if payload.startswith(b"%PDF") else "x.txt", payload)},
                           data={"language": "en"})
    assert response.status_code == 422 and response.json()["error"]["code"] == code


def test_draft_templates_and_letter(client):
    templates = {t["id"]: t for t in client.get("/api/draft/templates").json()}
    assert set(templates) == {"police_complaint", "rti_application", "consumer_complaint"}
    values = {"district": "Shimla", "police_station": "Sadar", "incident_date": "2026-10-11",
              "facts": "Phone snatched; FIR refused.", "name": "Ramesh Kumar", "address": "Dhalli\nShimla"}
    letter = client.post("/api/draft", json={"template": "police_complaint", "language": "hi", "values": values}).json()
    assert letter["to"] == "पुलिस अधीक्षक महोदय\nShimla" and letter["sender"][:2] == ["Ramesh Kumar", "Dhalli"]
    assert letter["provisions"][0]["label"] == "BNSS Section 173"
    missing = client.post("/api/draft", json={"template": "rti_application", "values": {"name": "A"}})
    assert missing.status_code == 422 and missing.json()["error"]["field"] == "public_authority"
    assert client.post("/api/draft", json={"template": "nope", "values": {}}).status_code == 422


def test_rate_limit(client):
    import backend.server as server
    server._hits.clear()
    saved = server.LIMITS["tts"]
    server.LIMITS["tts"] = (0, 60)
    try:
        response = client.post("/api/tts", json={"text": "hi", "language": "en"})
        assert response.status_code == 429 and response.headers["retry-after"]
    finally:
        server.LIMITS["tts"] = saved
        server._hits.clear()
