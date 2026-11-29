import logging
import re
import time
from typing import Any, Dict, List, TypedDict

try:
    from langgraph.graph import END, START, StateGraph
except ImportError:  # Allows the app to run before requirements are installed.
    END = START = StateGraph = None

from .coverage import unsupported_areas
from .language import LANG_EN, lang_code
from .reasoning import build_messages, evidence_only_analysis, parse_analysis, to_markdown


OUT_OF_SCOPE_RESPONSES = {
    "en": ("I am unable to deliver an answer to this question. BoloNyay only covers the Constitution of India "
           ", India's criminal laws (the Bharatiya Nyaya Sanhita, Bharatiya Nagarik Suraksha Sanhita and Bharatiya "
           "Sakshya Adhiniyam), the Right to Information Act and the Consumer Protection Act. Please describe a legal problem."),
    "hi": ("मैं इस प्रश्न का उत्तर नहीं दे सकता। बोलो न्याय केवल "
           "भारतीय संविधान, आपराधिक कानूनों — भारतीय न्याय संहिता (BNS), भारतीय नागरिक सुरक्षा संहिता (BNSS), "
           "भारतीय साक्ष्य अधिनियम (BSA) — तथा सूचना का अधिकार अधिनियम और उपभोक्ता संरक्षण अधिनियम से जुड़ी जानकारी देता है। कृपया अपनी कानूनी समस्या बताइए।"),
}
OUT_OF_SCOPE_RESPONSE = OUT_OF_SCOPE_RESPONSES["en"]
GREETING_RESPONSE = {
    "en": "Namaste! I am BoloNyay. Tell me what happened, in your own words, by typing or speaking. "
          "I will find the relevant law in the Constitution, BNS, BNSS, BSA, RTI Act and Consumer Protection Act and explain what you can do.",
    "hi": "नमस्ते! मैं बोलो न्याय हूँ। जो हुआ, अपने शब्दों में लिखकर या बोलकर बताइए। मैं संविधान, BNS, BNSS, BSA, RTI और उपभोक्ता संरक्षण अधिनियम में "
          "संबंधित कानून खोजकर बताऊँगा कि आप क्या कर सकते हैं।",
}


OFF_TOPIC_KEYWORDS = {
    "ipl",
    "capital of france",
    "binary search",
    "python code",
    "weather",
    "recipe",
    "stock price",
}

GREETING_QUERIES = {
    "hi",
    "hii",
    "hiii",
    "hello",
    "hey",
    "namaste",
    "namaskar",
    "नमस्ते",
    "हाय",
}


def is_greeting_query(query: str) -> bool:
    normalized = re.sub(r"[^\w\s\u0900-\u097F]", "", query.strip().lower())
    normalized = re.sub(r"\s+", " ", normalized)
    if normalized in GREETING_QUERIES:
        return True
    return bool(re.fullmatch(r"h+i+", normalized))


def is_off_topic_query(query: str) -> bool:
    normalized = re.sub(r"[^\w\s\u0900-\u097F]", " ", query.strip().lower())
    normalized = re.sub(r"\s+", " ", normalized)
    constitutional_terms = {
        "article",
        "constitution",
        "constitutional",
        "fundamental right",
        "rights",
        "court",
        "writ",
        "police",
        "arrest",
        "detain",
        "detained",
        "discrimination",
        "equality",
        "liberty",
        "speech",
        "religion",
        "education",
    }
    if any(term in normalized for term in constitutional_terms):
        return False
    return any(keyword in normalized for keyword in OFF_TOPIC_KEYWORDS)




class AgentState(TypedDict, total=False):
    query: str
    language: str
    intent: str
    in_scope: bool
    is_greeting: bool
    plan: List[str]
    retrieved_docs: List[Any]
    sources: List[Dict[str, Any]]
    relevant_articles: List[str]
    analysis: str
    citation_check: Dict[str, Any]
    legal_analysis: Dict[str, Any]
    verification_result: str
    confidence: int
    final_response: str
    trace: List[Dict[str, str]]
    timings: Dict[str, float]
    progress_steps: List[Dict[str, Any]]


class NyayaAgentWorkflow:
    """Agent workflow around the existing NyayaAI RAG engine."""

    def __init__(self, engine):
        self.engine = engine
        self.graph = self._build_graph()

    def run(self, query: str, language: str = "English") -> Dict[str, Any]:
        initial_state: AgentState = {
            "query": query,
            "language": language,
            "trace": [],
            "timings": {},
        }
        started_at = time.perf_counter()

        if self.graph is not None:
            state = self.graph.invoke(initial_state)
        else:
            state = initial_state
            for step in (
                self.orchestrator_agent,
                self.planner_agent,
                self.retrieval_agent,
                self.rights_analysis_agent,
                self.verification_agent,
                self.response_agent,
            ):
                state = step(state)

        state["timings"]["total"] = round(time.perf_counter() - started_at, 3)
        return {
            "answer": state.get("final_response", ""),
            "sources": state.get("sources", []),
            "trace": state.get("trace", []),
            "intent": state.get("intent", "Unclassified"),
            "plan": state.get("plan", []),
            "articles": state.get("relevant_articles", []),
            "verification": state.get("verification_result", "Not verified"),
                "citation_check": state.get("citation_check", {}),
                "legal_analysis": state.get("legal_analysis"),
                "language": state.get("language", LANG_EN),
            "confidence": state.get("confidence", 0),
            "timings": state.get("timings", {}),
            "progress_steps": state.get("progress_steps", []),
        }

    def run_with_events(self, query: str, language: str = "English"):
        state: AgentState = {
            "query": query,
            "language": language,
            "trace": [],
            "timings": {},
        }
        started_at = time.perf_counter()
        steps = self._build_progress_steps(query)

        yield {
            "event": "agent:start",
            "steps": self._step_snapshot(steps),
            "state": state,
        }

        for step in steps:
            step["status"] = "active"
            step["started_at"] = time.perf_counter()
            yield {
                "event": "step:start",
                "step": step,
                "steps": self._step_snapshot(steps),
                "state": state,
            }

            try:
                state = step["runner"](state)
                step["status"] = "completed"
                step["duration"] = round(time.perf_counter() - step["started_at"], 3)
                step["description"] = self._progress_summary(step["id"], state)
            except Exception as exc:
                step["status"] = "error"
                step["duration"] = round(time.perf_counter() - step["started_at"], 3)
                step["description"] = str(exc)
                state["progress_steps"] = self._step_snapshot(steps)
                yield {
                    "event": "step:error",
                    "step": step,
                    "steps": self._step_snapshot(steps),
                    "state": state,
                    "error": str(exc),
                }
                raise

            yield {
                "event": "step:complete",
                "step": step,
                "steps": self._step_snapshot(steps),
                "state": state,
            }

        state["timings"]["total"] = round(time.perf_counter() - started_at, 3)
        state["progress_steps"] = self._step_snapshot(steps)
        yield {
            "event": "agent:complete",
            "steps": self._step_snapshot(steps),
            "state": state,
            "result": {
                "answer": state.get("final_response", ""),
                "sources": state.get("sources", []),
                "trace": state.get("trace", []),
                "intent": state.get("intent", "Unclassified"),
                "plan": state.get("plan", []),
                "articles": state.get("relevant_articles", []),
                "verification": state.get("verification_result", "Not verified"),
                "citation_check": state.get("citation_check", {}),
                "legal_analysis": state.get("legal_analysis"),
                "language": state.get("language", LANG_EN),
                "confidence": state.get("confidence", 0),
                "timings": state.get("timings", {}),
                "progress_steps": state.get("progress_steps", []),
            },
        }

    def evaluate_cases(self, cases: List[Dict[str, Any]]) -> Dict[str, Any]:
        rows = []
        started_at = time.perf_counter()

        for case in cases:
            query = case["query"]
            expected = case["expected"]
            state: AgentState = {
                "query": query,
                "language": "English",
                "trace": [],
                "timings": {},
            }
            state = self.orchestrator_agent(state)
            state = self.planner_agent(state)
            state = self.retrieval_agent(state)
            state = self.rights_analysis_agent(state)
            state = self.verification_agent(state)
            predicted = ["Reject"] if not state.get("in_scope") else state.get("relevant_articles", [])
            correct = self._case_matches(expected, predicted)
            rows.append(
                {
                    "Query": query,
                    "Expected": ", ".join(expected),
                    "Agent Result": ", ".join(predicted) if predicted else "No article found",
                    "Correct": "Yes" if correct else "No",
                    "Intent": state.get("intent", "Unclassified"),
                    "Verification": state.get("verification_result", "Not verified"),
                }
            )

        total = len(rows)
        correct_count = sum(1 for row in rows if row["Correct"] == "Yes")
        return {
            "rows": rows,
            "accuracy": round((correct_count / total) * 100, 1) if total else 0,
            "correct": correct_count,
            "total": total,
            "latency": round(time.perf_counter() - started_at, 3),
        }

    def orchestrator_agent(self, state: AgentState) -> AgentState:
        started_at = time.perf_counter()
        query = state["query"].strip().lower()
        is_greeting = is_greeting_query(query)
        off_topic = is_off_topic_query(query)
        in_scope = bool(query) and not off_topic and not is_greeting
        intent = "Greeting" if is_greeting else self._classify_intent(query) if in_scope else "Out of scope"

        state["intent"] = intent
        state["in_scope"] = in_scope
        state["is_greeting"] = is_greeting
        if is_greeting:
            self._record_timing(state, "orchestration", started_at)
            return state
        self._add_trace(
            state,
            "Orchestrator Agent",
            "Classify whether the user problem needs constitutional investigation.",
            f"Intent: {intent}; Scope: {'accepted' if in_scope else 'rejected'}",
            "Proceed to planning" if in_scope else "Return scope guardrail",
        )
        self._record_timing(state, "orchestration", started_at)
        return state

    def planner_agent(self, state: AgentState) -> AgentState:
        started_at = time.perf_counter()
        if state.get("is_greeting"):
            state["plan"] = ["Respond with a short welcome message"]
            self._record_timing(state, "planning", started_at)
            return state
        if not state.get("in_scope"):
            state["plan"] = ["Apply scope guardrail", "Do not retrieve unrelated documents"]
        else:
            state["plan"] = [
                "Identify the citizen grievance and likely right category",
                "Use the Constitution search tool",
                "Analyze retrieved Articles against the facts",
                "Verify that claims are supported by retrieved evidence",
                "Generate a plain-language educational response with citations",
            ]
        self._add_trace(
            state,
            "Planner Agent",
            "Create a short legal investigation plan.",
            " → ".join(state["plan"]),
            "Delegate to retrieval agent" if state.get("in_scope") else "Stop workflow early",
        )
        self._record_timing(state, "planning", started_at)
        return state

    def retrieval_agent(self, state: AgentState) -> AgentState:
        started_at = time.perf_counter()
        if state.get("is_greeting") or not state.get("in_scope"):
            state["retrieved_docs"] = []
            state["sources"] = []
            self._record_timing(state, "retrieval", started_at)
            return state

        evidence = self.engine.retrieve_provisions(state["query"])
        state["retrieved_docs"] = evidence
        state["sources"] = [item.to_source(index) for index, item in enumerate(evidence, start=1)]
        found = "; ".join(f"{item.citation} ({item.via})" for item in evidence)
        self._add_trace(
            state,
            "Legal Retrieval Agent",
            "Look up cited provisions, topic matches and semantically similar provisions in the official text.",
            f"Retrieved {len(evidence)} provision(s): {found or 'none'}",
            "Send evidence to rights analysis agent",
        )
        self._record_timing(state, "retrieval", started_at)
        return state

    def rights_analysis_agent(self, state: AgentState) -> AgentState:
        started_at = time.perf_counter()
        if state.get("is_greeting"):
            state["relevant_articles"] = []
            state["analysis"] = "Greeting handled without legal retrieval."
            self._record_timing(state, "analysis", started_at)
            return state
        if not state.get("in_scope"):
            state["relevant_articles"] = ["Reject"]
            state["analysis"] = "The query is outside NyayaAI's constitutional scope."
            self._record_timing(state, "analysis", started_at)
            return state

        in_force = [item for item in state.get("retrieved_docs", []) if item.provision.status != "omitted"]
        state["relevant_articles"] = self._merge_articles([item.label for item in in_force])[:5]
        state["analysis"] = (
            f"The query appears to involve {state.get('intent', 'constitutional rights')}. "
            f"Likely relevant Articles: {', '.join(state['relevant_articles']) or 'not clear from retrieval'}."
        )
        self._add_trace(
            state,
            "Rights Analysis Agent",
            "Map the problem facts to likely constitutional protections.",
            state["analysis"],
            "Send mapped claims to verification agent",
        )
        self._record_timing(state, "analysis", started_at)
        return state

    def verification_agent(self, state: AgentState) -> AgentState:
        started_at = time.perf_counter()
        if state.get("is_greeting"):
            state["verification_result"] = "No legal claim to verify."
            state["confidence"] = 100
            self._record_timing(state, "verification", started_at)
            return state
        if not state.get("in_scope"):
            state["verification_result"] = "Rejected by constitutional scope guardrail."
            state["confidence"] = 100
            self._record_timing(state, "verification", started_at)
            return state

        retrieved = {item.label: item for item in state.get("retrieved_docs", [])}
        supported_articles = [
            article for article in state.get("relevant_articles", [])
            if article in retrieved and retrieved[article].provision.text.strip()
        ]
        omitted = [label for label, item in retrieved.items() if item.provision.status == "omitted"]
        state["verification_result"] = (
            f"Official text retrieved for: {', '.join(supported_articles)}"
            if supported_articles
            else "No in-force provision matched this question in the official text."
        )
        if omitted:
            state["verification_result"] += f" (omitted, not in force: {', '.join(omitted)})"
        state["confidence"] = min(95, 55 + (len(supported_articles) * 12) + (len(state.get("sources", [])) * 4))
        self._add_trace(
            state,
            "Verification Agent",
            "Check whether generated legal claims are grounded in the retrieved official legal texts.",
            state["verification_result"],
            "Generate final answer" if supported_articles else "Generate cautious answer with source caveat",
        )
        self._record_timing(state, "verification", started_at)
        return state

    def response_agent(self, state: AgentState) -> AgentState:
        started_at = time.perf_counter()
        language = state.get("language", LANG_EN)
        code = lang_code(language)
        if state.get("is_greeting"):
            state["final_response"] = GREETING_RESPONSE[code]
            self._record_timing(state, "generation", started_at)
            return state
        if not state.get("in_scope"):
            state["final_response"] = OUT_OF_SCOPE_RESPONSES[code]
            self._record_timing(state, "generation", started_at)
            return state

        evidence = state.get("retrieved_docs", [])
        unsupported = unsupported_areas(state["query"])
        if self.engine.llm is None:
            analysis = evidence_only_analysis(evidence, language, unsupported, reason="no_llm")
        else:
            try:
                llm = self.engine.llm_for(language) if hasattr(self.engine, "llm_for") else self.engine.llm
                response = llm.invoke(build_messages(state["query"], language, evidence, unsupported))
                analysis = parse_analysis(response.content, evidence, language, self.engine.sources,
                                          store=self.engine.store, unsupported=unsupported)
            except Exception as exc:
                # Usually a rate limit or transient API error; never log credentials.
                logging.warning("LLM request failed (%s); showing retrieved provisions only.", type(exc).__name__)
                analysis = evidence_only_analysis(evidence, language, unsupported, reason="busy")

        state["legal_analysis"] = analysis.to_dict()
        state["final_response"] = to_markdown(analysis)
        verified = [a.label for a in analysis.applicable] + [r["label"] for r in analysis.related if r["verified"]]
        state["citation_check"] = {
            "cited": verified + analysis.unverified_citations,
            "verified": verified,
            "unverified": list(analysis.unverified_citations),
        }
        if analysis.unverified_citations:
            state["verification_result"] += (
                f" | Cited without retrieved official text: {', '.join(analysis.unverified_citations)}"
            )
        self._add_trace(
            state,
            "Reasoning & Citation Checker",
            "Extract facts and issues, apply retrieved provisions, and validate every citation.",
            (f"Applied: {', '.join(a.label for a in analysis.applicable) or 'none'}; "
             f"follow-up questions: {len(analysis.missing_facts)}; "
             f"unverified: {', '.join(analysis.unverified_citations) or 'none'}; "
             f"outside corpus: {len(analysis.not_covered)}"),
            "Ask follow-up questions" if analysis.needs_follow_up else "Return grounded answer",
        )
        self._record_timing(state, "generation", started_at)
        return state

    def _build_progress_steps(self, query: str) -> List[Dict[str, Any]]:
        query_text = query.strip().lower()
        if is_greeting_query(query_text):
            return [
                {
                    "id": "understand",
                    "label": "Understanding request",
                    "status": "pending",
                    "runner": self.orchestrator_agent,
                },
                {
                    "id": "respond",
                    "label": "Preparing welcome",
                    "status": "pending",
                    "runner": self.response_agent,
                },
            ]

        if is_off_topic_query(query_text):
            return [
                {
                    "id": "understand",
                    "label": "Understanding request",
                    "status": "pending",
                    "runner": self.orchestrator_agent,
                },
                {
                    "id": "guardrail",
                    "label": "Checking scope",
                    "status": "pending",
                    "runner": self.planner_agent,
                },
                {
                    "id": "respond",
                    "label": "Preparing response",
                    "status": "pending",
                    "runner": self.response_agent,
                },
            ]

        return [
            {
                "id": "understand",
                "label": "Understanding request",
                "status": "pending",
                "runner": self.orchestrator_agent,
            },
            {
                "id": "plan",
                "label": "Planning approach",
                "status": "pending",
                "runner": self.planner_agent,
            },
            {
                "id": "retrieve",
                "label": "Searching official legal texts",
                "status": "pending",
                "runner": self.retrieval_agent,
            },
            {
                "id": "analyze",
                "label": "Analyzing rights",
                "status": "pending",
                "runner": self.rights_analysis_agent,
            },
            {
                "id": "verify",
                "label": "Verifying evidence",
                "status": "pending",
                "runner": self.verification_agent,
            },
            {
                "id": "respond",
                "label": "Creating response",
                "status": "pending",
                "runner": self.response_agent,
            },
        ]

    def _step_snapshot(self, steps: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        visible_keys = ("id", "label", "description", "status", "duration", "metadata")
        return [{key: step[key] for key in visible_keys if key in step} for step in steps]

    def _progress_summary(self, step_id: str, state: AgentState) -> str:
        if step_id == "understand":
            return f"Intent: {state.get('intent', 'Unclassified')}"
        if step_id == "plan":
            return f"{len(state.get('plan', []))} action(s) planned"
        if step_id == "retrieve":
            return f"{len(state.get('sources', []))} source snippet(s) found"
        if step_id == "analyze":
            articles = state.get("relevant_articles", [])
            return ", ".join(articles) if articles else "No Article labels identified"
        if step_id == "verify":
            return state.get("verification_result", "Verification completed")
        if step_id == "guardrail":
            return "Scope decision completed"
        if step_id == "respond":
            return "Response ready"
        return "Completed"

    def _build_graph(self):
        if StateGraph is None:
            return None
        graph = StateGraph(AgentState)
        graph.add_node("orchestrator", self.orchestrator_agent)
        graph.add_node("planner", self.planner_agent)
        graph.add_node("retriever", self.retrieval_agent)
        graph.add_node("analyzer", self.rights_analysis_agent)
        graph.add_node("verifier", self.verification_agent)
        graph.add_node("responder", self.response_agent)
        graph.add_edge(START, "orchestrator")
        graph.add_edge("orchestrator", "planner")
        graph.add_edge("planner", "retriever")
        graph.add_edge("retriever", "analyzer")
        graph.add_edge("analyzer", "verifier")
        graph.add_edge("verifier", "responder")
        graph.add_edge("responder", END)
        return graph.compile()

    def _classify_intent(self, query: str) -> str:
        if any(word in query for word in ["police", "detained", "arrest", "custody", "magistrate"]):
            return "Police detention and personal liberty"
        if any(word in query for word in ["salary", "wage", "labour", "labor", "worker"]):
            return "Labour, livelihood, and forced work"
        if any(word in query for word in ["caste", "religion", "gender", "discrimination"]):
            return "Equality and discrimination"
        if any(word in query for word in ["school", "education", "admission"]):
            return "Education rights"
        if any(word in query for word in ["speech", "expression", "protest"]):
            return "Freedom of speech and expression"
        return "Constitutional rights inquiry"

    def _merge_articles(self, articles: List[str]) -> List[str]:
        seen = set()
        merged = []
        for article in articles:
            if article not in seen:
                seen.add(article)
                merged.append(article)
        return merged

    def _article_number(self, article: str) -> str:
        return article.lower().replace("article", "").strip()

    def _case_matches(self, expected: List[str], predicted: List[str]) -> bool:
        if expected == ["Reject"]:
            return predicted == ["Reject"]
        return any(article in predicted for article in expected)

    def _add_trace(self, state: AgentState, agent: str, action: str, observation: str, decision: str) -> None:
        state.setdefault("trace", []).append(
            {
                "agent": agent,
                "action": action,
                "observation": observation,
                "decision": decision,
            }
        )

    def _record_timing(self, state: AgentState, key: str, started_at: float) -> None:
        state.setdefault("timings", {})[key] = round(time.perf_counter() - started_at, 3)
