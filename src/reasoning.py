"""Situational legal reasoning: from a user's story to a grounded, structured answer.

Pipeline (one LLM call, so it fits Groq free-tier limits):
  narrative + retrieved official provisions [S1..Sn] + unsupported-area notes
    -> LLM returns JSON: facts, assumptions, issues, how each [S#] applies,
       missing facts (follow-up questions), next steps, possible outcomes
    -> validation: every applied provision must be a retrieved [S#]; every
       Article/Section named anywhere is checked against retrieved evidence;
       "related" provisions are looked up in the verified corpus
    -> rendering: official text is always taken verbatim from the corpus,
       never from the LLM, and is shown separately from the explanation.
"""

import json
import re
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional

from .citations import describe, find_references
from .language import LANG_HI, lang_code

MAX_ITEMS = {"facts": 5, "assumptions": 3, "issues": 4, "missing_facts": 3, "next_steps": 5,
             "possible_outcomes": 3, "applicable": 5, "related": 3}

HEADINGS = {
    "en": {
        "summary": "In short", "facts": "What you told us", "assumptions": "What we are assuming",
        "issues": "Legal issues", "applicable": "How the law may apply", "missing_facts": "Please tell us more",
        "next_steps": "What you can do now", "possible_outcomes": "Possible outcomes (not guaranteed)",
        "related": "Also suggested by the assistant (check the heading)", "not_covered": "Outside BoloNyay's verified laws",
        "unverified": "Could not be verified", "official_text": "Official text",
        "explanation": "Simple explanation", "disclaimer":
            "This is legal information, not legal advice. Laws and their application depend on the full facts; "
            "please consult a lawyer or your District Legal Services Authority (free legal aid: call 15100).",
    },
    "hi": {
        "summary": "संक्षेप में", "facts": "आपने बताया", "assumptions": "हम मान रहे हैं",
        "issues": "कानूनी मुद्दे", "applicable": "कानून कैसे लागू हो सकता है", "missing_facts": "कृपया और बताएँ",
        "next_steps": "अब आप क्या कर सकते हैं", "possible_outcomes": "संभावित परिणाम (गारंटी नहीं)",
        "related": "सहायक द्वारा सुझाए गए अन्य प्रावधान (शीर्षक जाँचें)", "not_covered": "बोलो न्याय के सत्यापित कानूनों से बाहर",
        "unverified": "सत्यापित नहीं हो सका", "official_text": "आधिकारिक पाठ (अंग्रेज़ी में)",
        "explanation": "आसान भाषा में", "disclaimer":
            "यह कानूनी जानकारी है, कानूनी सलाह नहीं। कानून का प्रयोग पूरे तथ्यों पर निर्भर करता है; कृपया किसी वकील या "
            "ज़िला विधिक सेवा प्राधिकरण से संपर्क करें (मुफ़्त कानूनी सहायता: 15100 पर कॉल करें)।",
    },
}


@dataclass
class AppliedProvision:
    source_id: int            # evidence index, 1-based ("S1" -> 1)
    citation: str             # "Bharatiya Nyaya Sanhita (BNS), Section 303"
    label: str                # "BNS Section 303"
    heading: str
    why: str                  # LLM explanation of how it applies (in the answer language)
    official_text: str        # verbatim from the corpus


@dataclass
class LegalAnalysis:
    language: str
    summary: str = ""
    facts: List[str] = field(default_factory=list)
    assumptions: List[str] = field(default_factory=list)
    issues: List[str] = field(default_factory=list)
    applicable: List[AppliedProvision] = field(default_factory=list)
    missing_facts: List[str] = field(default_factory=list)
    next_steps: List[str] = field(default_factory=list)
    possible_outcomes: List[str] = field(default_factory=list)
    related: List[Dict] = field(default_factory=list)       # {"label", "citation", "heading", "verified"}
    not_covered: List[str] = field(default_factory=list)    # unsupported-area law names
    unverified_citations: List[str] = field(default_factory=list)
    generated: bool = True     # False = no LLM output (fallback built from evidence only)
    structured: bool = True    # False = LLM did not return valid JSON

    @property
    def needs_follow_up(self) -> bool:
        return bool(self.missing_facts)

    def to_dict(self) -> Dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> "LegalAnalysis":
        data = dict(data)
        data["applicable"] = [AppliedProvision(**a) for a in data.get("applicable", [])]
        return cls(**data)


# ---------------------------------------------------------------------------
# Prompt
# ---------------------------------------------------------------------------
SYSTEM = """You are BoloNyay, a careful Indian legal-information assistant for ordinary citizens.
You may rely ONLY on the official provisions given as evidence blocks [S1], [S2], ... They come from
six verified texts: the Constitution of India, the Bharatiya Nyaya Sanhita 2023 (BNS), the Bharatiya
Nagarik Suraksha Sanhita 2023 (BNSS), the Bharatiya Sakshya Adhiniyam 2023 (BSA), the Right to
Information Act 2005 (RTI) and the Consumer Protection Act 2019 (CPA).

Rules:
- Reason about the user's real situation: extract facts, identify the legal issues, and explain how
  each relevant evidence block may apply to THESE facts.
- Cite provisions ONLY by evidence label (e.g. "S2") in "applicable". Never cite a provision that is
  not in the evidence. Ignore evidence blocks that do not fit the situation.
- In "related" you may name at most 3 other provisions of these six texts that the user should check
  (format exactly like "BNSS Section 175", "RTI Section 19", "CPA Section 35" or "Article 21"); they will be verified separately.
  IMPORTANT: BNS, BNSS and BSA RENUMBERED the old IPC, CrPC and Evidence Act. Never use old IPC/CrPC
  numbers (e.g. FIR is BNSS Section 173, not 154; police investigation is BNSS 175, not 156).
  If unsure of a number, leave "related" empty.
- Separate what the user actually said (facts) from what you assume (assumptions).
- List the missing facts that change the answer as short questions the user can answer.
- Next steps must be lawful, practical and specific to India (police station, Magistrate,
  Superintendent of Police, District Legal Services Authority / helpline 15100, etc.).
- Possible outcomes must be phrased as possibilities, never guarantees.
- "not_covered": name any OTHER law this situation needs that is outside these six texts (e.g.
  "Information Technology Act, 2000"); use "" if none. Do not invent provisions of such laws.
- Write every value in {language}. Keep "Article"/"Section" numbers and Act abbreviations as written.
- Be concise: at most about 300 words in total.

Return ONLY one JSON object, no markdown, with these keys:
{{"summary": str, "facts": [str], "assumptions": [str], "issues": [str],
  "applicable": [{{"source": "S1", "why": str}}], "missing_facts": [str], "next_steps": [str],
  "possible_outcomes": [str], "related": [str], "not_covered": str}}"""


def build_messages(query: str, language: str, evidence: List, unsupported: List[Dict]) -> List:
    blocks = "\n\n".join(item.context_block(index) for index, item in enumerate(evidence, start=1))
    notes = ""
    if unsupported:
        laws = "; ".join(area["law_en"] for area in unsupported)
        notes = f"\n\nNOTE: this situation also involves laws NOT in BoloNyay's corpus: {laws}."
    language_name = "Hindi (Devanagari script)" if lang_code(language) == "hi" else "English"
    user = (
        f"EVIDENCE (official text):\n{blocks or '(no provision was retrieved)'}{notes}\n\n"
        f"USER'S SITUATION:\n{query}\n\nAnswer language: {language_name}. Return the JSON object only."
    )
    return [("system", SYSTEM.format(language=language_name)), ("human", user)]


# ---------------------------------------------------------------------------
# Parsing and validation
# ---------------------------------------------------------------------------
def _close_json(text: str) -> str:
    """Best-effort repair of JSON cut off by an output-token limit."""
    stack, in_string, escape = [], False, False
    for ch in text:
        if in_string:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_string = False
        elif ch == '"':
            in_string = True
        elif ch in "{[":
            stack.append("}" if ch == "{" else "]")
        elif ch in "}]" and stack:
            stack.pop()
    repaired = text + ('"' if in_string else "")
    repaired = re.sub(r",\s*$", "", repaired.rstrip())
    return repaired + "".join(reversed(stack))


def extract_json(raw: str) -> Optional[Dict]:
    text = re.sub(r"<think>.*?(</think>|$)", "", raw or "", flags=re.S).strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.M).strip()
    start = text.find("{")
    if start == -1:
        return None
    candidate = text[start:]
    end = candidate.rfind("}")
    for attempt in (candidate[:end + 1] if end != -1 else candidate, _close_json(candidate)):
        try:
            data = json.loads(attempt)
            if isinstance(data, dict):
                return data
        except (json.JSONDecodeError, ValueError):
            continue
    return None


def _strings(value, limit) -> List[str]:
    if isinstance(value, str):
        value = [value] if value.strip() else []
    if not isinstance(value, list):
        return []
    return [str(v).strip() for v in value if str(v).strip()][:limit]


def _applied(evidence, index: int, why: str) -> AppliedProvision:
    item = evidence[index - 1]
    return AppliedProvision(
        source_id=index, citation=item.citation, label=item.label, heading=item.provision.heading,
        why=why, official_text=item.provision.text,
    )


def parse_analysis(raw: str, evidence: List, language: str, sources: Dict, store=None,
                   unsupported: Optional[List[Dict]] = None) -> LegalAnalysis:
    unsupported = unsupported or []
    code = lang_code(language)
    not_covered = [area[f"law_{code}"] for area in unsupported]
    data = extract_json(raw)
    if data is None:
        analysis = LegalAnalysis(language=language, summary=re.sub(r"<think>.*?</think>", "", raw or "", flags=re.S).strip(),
                                 structured=False, not_covered=not_covered)
        analysis.unverified_citations = _unverified(raw, evidence, sources)
        return analysis

    analysis = LegalAnalysis(
        language=language,
        summary=str(data.get("summary", "")).strip(),
        facts=_strings(data.get("facts"), MAX_ITEMS["facts"]),
        assumptions=_strings(data.get("assumptions"), MAX_ITEMS["assumptions"]),
        issues=_strings(data.get("issues"), MAX_ITEMS["issues"]),
        missing_facts=_strings(data.get("missing_facts"), MAX_ITEMS["missing_facts"]),
        next_steps=_strings(data.get("next_steps"), MAX_ITEMS["next_steps"]),
        possible_outcomes=_strings(data.get("possible_outcomes"), MAX_ITEMS["possible_outcomes"]),
        not_covered=not_covered,
    )
    llm_not_covered = str(data.get("not_covered") or "").strip()
    if llm_not_covered and llm_not_covered.lower() not in {"none", "n/a", "na", "-", "कोई नहीं"}:
        key = llm_not_covered.lower()[:20]
        if not any(key in existing.lower() or existing.lower()[:20] in llm_not_covered.lower()
                   for existing in analysis.not_covered):
            analysis.not_covered.append(llm_not_covered)

    # Applied provisions: only retrieved evidence labels are accepted.
    seen, invalid = set(), []
    for entry in data.get("applicable") or []:
        if not isinstance(entry, dict):
            continue
        ref = str(entry.get("source", "")).strip().upper().lstrip("[").rstrip("]")
        match = re.fullmatch(r"S?(\d{1,2})", ref)
        index = int(match.group(1)) if match else 0
        if 1 <= index <= len(evidence) and index not in seen:
            seen.add(index)
            analysis.applicable.append(_applied(evidence, index, str(entry.get("why", "")).strip()))
        elif ref:
            invalid.append(ref)
    analysis.applicable = analysis.applicable[:MAX_ITEMS["applicable"]]

    # Related provisions: must exist in the verified corpus to be shown as such.
    evidence_keys = {item.provision.key.lower() for item in evidence}
    for text in _strings(data.get("related"), MAX_ITEMS["related"]):
        for ref in find_references(text, sources):
            entry = {"label": describe(ref, sources), "citation": "", "heading": "", "verified": False}
            if ref.source_id and store is not None:
                provision = store.get(ref.source_id, ref.unit, ref.number)
                if provision is not None and provision.key.lower() not in evidence_keys:
                    entry.update(citation=provision.citation(sources[ref.source_id]),
                                 heading=provision.heading, verified=True)
                elif provision is not None:
                    continue  # already shown as applied/evidence
            if entry not in analysis.related:
                analysis.related.append(entry)

    analysis.unverified_citations = invalid and [f"[{r}]" for r in invalid] or []
    mentioned = _unverified(" ".join(_all_text(analysis)), evidence, sources,
                            extra_ok={r["label"] for r in analysis.related if r["verified"]})
    for label in mentioned:
        # A real provision named in the advice but not retrieved (e.g. "file an FIR under
        # BNSS Section 173") is shown with its official heading so the user can check it;
        # only citations that do not exist in the verified texts are flagged.
        entry = _lookup_label(label, sources, store)
        if entry is not None:
            if entry not in analysis.related:
                analysis.related.append(entry)
        else:
            analysis.unverified_citations.append(label)
    return analysis


def _lookup_label(label: str, sources: Dict, store) -> Optional[Dict]:
    if store is None:
        return None
    for ref in find_references(label, sources):
        if ref.source_id:
            provision = store.get(ref.source_id, ref.unit, ref.number)
            if provision is not None:
                return {"label": label, "citation": provision.citation(sources[ref.source_id]),
                        "heading": provision.heading, "verified": True}
    return None


def _all_text(analysis: LegalAnalysis) -> List[str]:
    parts = [analysis.summary] + analysis.facts + analysis.assumptions + analysis.issues
    parts += analysis.missing_facts + analysis.next_steps + analysis.possible_outcomes
    parts += [a.why for a in analysis.applicable]
    return parts


def _unverified(text: str, evidence: List, sources: Dict, extra_ok=frozenset()) -> List[str]:
    """Articles/Sections named in free text that are neither retrieved nor verified-related."""
    keys = {item.provision.key.lower() for item in evidence}
    numbers_by_unit = {(k.split(":")[1], k.split(":")[2]) for k in keys}
    problems = []
    for ref in find_references(text or "", sources):
        label = describe(ref, sources)
        if label in extra_ok:
            continue
        if ref.source_id:
            ok = f"{ref.source_id}:{ref.unit}:{ref.number}".lower() in keys
        else:
            ok = (ref.unit.lower(), ref.number.lower()) in numbers_by_unit
        if not ok and label not in problems:
            problems.append(label)
    return problems


# ---------------------------------------------------------------------------
# Fallbacks and renderings
# ---------------------------------------------------------------------------
def evidence_only_analysis(evidence: List, language: str, unsupported: List[Dict], reason: str) -> LegalAnalysis:
    """Used when no LLM answer is available: show only the retrieved official provisions."""
    code = lang_code(language)
    summary = {
        "no_llm": {"en": "Automatic explanation is unavailable right now, so here are the official provisions "
                         "that matched your situation. Please read them and consult a lawyer.",
                   "hi": "अभी स्वचालित व्याख्या उपलब्ध नहीं है, इसलिए आपकी स्थिति से मिलते आधिकारिक प्रावधान नीचे दिए हैं। "
                         "कृपया इन्हें पढ़ें और किसी वकील से सलाह लें।"},
        "busy": {"en": "The language model is busy or temporarily unavailable. The official provisions that matched "
                       "your situation are shown below; please try again in a minute for a full explanation.",
                 "hi": "भाषा मॉडल अभी व्यस्त है या अस्थायी रूप से उपलब्ध नहीं है। आपकी स्थिति से मिलते आधिकारिक प्रावधान "
                       "नीचे दिए हैं; पूरी व्याख्या के लिए एक मिनट बाद फिर कोशिश करें।"},
    }[reason][code]
    analysis = LegalAnalysis(language=language, summary=summary, generated=False,
                             not_covered=[area[f"law_{code}"] for area in unsupported])
    for index in range(1, len(evidence) + 1):
        analysis.applicable.append(_applied(evidence, index, ""))
    return analysis


def to_markdown(analysis: LegalAnalysis) -> str:
    """Plain-text rendering (chat history, evaluation, accessibility)."""
    h = HEADINGS[lang_code(analysis.language)]
    out = []
    if analysis.summary:
        out.append(f"**{h['summary']}:** {analysis.summary}")

    def section(key, items, numbered=False):
        if items:
            lines = [f"{i}. {x}" if numbered else f"- {x}" for i, x in enumerate(items, 1)]
            out.append(f"**{h[key]}**\n" + "\n".join(lines))

    section("facts", analysis.facts)
    section("assumptions", analysis.assumptions)
    section("issues", analysis.issues)
    if analysis.applicable:
        out.append(f"**{h['applicable']}**\n" + "\n".join(
            f"- **{a.citation}** — {a.heading}" + (f": {a.why}" if a.why else "") for a in analysis.applicable))
    section("missing_facts", analysis.missing_facts)
    section("next_steps", analysis.next_steps, numbered=True)
    section("possible_outcomes", analysis.possible_outcomes)
    if analysis.related:
        section("related", [f"{r['citation']} — {r['heading']}" if r["verified"] else f"{r['label']} ({h['unverified']})"
                            for r in analysis.related])
    section("not_covered", analysis.not_covered)
    if analysis.unverified_citations:
        section("unverified", analysis.unverified_citations)
    out.append(f"_{h['disclaimer']}_")
    return "\n\n".join(out)


SPEECH_CHARS = 550   # ~35-45 s of speech; the full answer stays on screen


def speech_text(analysis: LegalAnalysis, max_chars: int = SPEECH_CHARS) -> str:
    """A short spoken version: main point, top next steps and follow-up questions.
    (Never the English statutory text.) Kept short so audio is ready quickly on phones."""
    code = lang_code(analysis.language)
    h = HEADINGS[code]
    parts = [analysis.summary]
    if analysis.next_steps:
        parts.append(h["next_steps"] + ". " + " ".join(analysis.next_steps[:2]))
    if analysis.missing_facts:
        parts.append(h["missing_facts"] + ". " + " ".join(analysis.missing_facts[:2]))
    text = re.sub(r"[*_`#>\[\]]", "", " ".join(p for p in parts if p))
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    end = max(cut.rfind("।"), cut.rfind(". "), cut.rfind("? "))
    return cut[:end + 1] if end > max_chars // 2 else cut


def is_hindi(analysis: LegalAnalysis) -> bool:
    return analysis.language == LANG_HI
