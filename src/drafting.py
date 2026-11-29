"""Draft ready-to-print letters: police complaint, RTI application, consumer complaint.

The template fixes the addressee format, the user's fields and the anchor
provisions (verified in the corpus). The LLM writes ONLY the subject and the
body paragraphs, grounded in those provisions' official text. Names,
addresses, dates and amounts are inserted verbatim from what the user typed,
never generated. The letter is returned as structured parts so the browser
can lay it out and print it (Save as PDF) with correct Devanagari shaping.
"""

import datetime as _dt
import re
from dataclasses import asdict, dataclass, field
from typing import Dict, List

from .language import lang_code
from .llm_json import call_json, strings

FIELD_MAX_CHARS = 600
FACTS_MAX_CHARS = 2500


def _f(key, en, hi, kind="text", required=True, placeholder_en="", placeholder_hi=""):
    return {"key": key, "label_en": en, "label_hi": hi, "kind": kind, "required": required,
            "placeholder_en": placeholder_en, "placeholder_hi": placeholder_hi}


COMMON_FIELDS = [
    _f("name", "Your full name", "आपका पूरा नाम"),
    _f("address", "Your address", "आपका पता", "textarea"),
    _f("phone", "Phone number", "फ़ोन नंबर", required=False),
    _f("email", "Email", "ईमेल", required=False),
]

TEMPLATES = {
    "police_complaint": {
        "title_en": "Complaint to the Superintendent of Police",
        "title_hi": "पुलिस अधीक्षक को शिकायत",
        "description_en": "When the police station refuses to register your FIR. Sent to the SP under BNSS Section 173(4).",
        "description_hi": "जब थाना आपकी एफआईआर दर्ज करने से मना करे। BNSS धारा 173(4) के तहत पुलिस अधीक्षक को भेजें।",
        "anchors": [("bnss", "Section", "173")],
        "fields": [
            _f("district", "District", "ज़िला", placeholder_en="e.g. Shimla", placeholder_hi="जैसे शिमला"),
            _f("police_station", "Police station that refused", "थाना जिसने मना किया"),
            _f("incident_date", "Date of the incident", "घटना की तारीख", "date"),
            _f("refusal_date", "Date the FIR was refused", "एफआईआर से मना करने की तारीख", "date", required=False),
            _f("facts", "What happened (in your own words)", "क्या हुआ (अपने शब्दों में)", "longtext",
               placeholder_en="Describe the incident, the people involved and what the police said.",
               placeholder_hi="घटना, शामिल लोग और पुलिस ने क्या कहा, यह लिखें।"),
        ],
        "to_en": "The Superintendent of Police\n{district}",
        "to_hi": "पुलिस अधीक्षक महोदय\n{district}",
    },
    "rti_application": {
        "title_en": "RTI application",
        "title_hi": "सूचना का अधिकार (RTI) आवेदन",
        "description_en": "Ask a government office for information under Section 6 of the RTI Act, 2005.",
        "description_hi": "RTI अधिनियम, 2005 की धारा 6 के तहत किसी सरकारी कार्यालय से सूचना माँगें।",
        "anchors": [("rti", "Section", "6"), ("rti", "Section", "7")],
        "fields": [
            _f("public_authority", "Government office / department", "सरकारी कार्यालय / विभाग",
               placeholder_en="e.g. Municipal Corporation, Shimla", placeholder_hi="जैसे नगर निगम, शिमला"),
            _f("information", "What information do you want?", "आपको कौन-सी सूचना चाहिए?", "longtext",
               placeholder_en="e.g. status of my pension application no. 123 dated 1 May 2026",
               placeholder_hi="जैसे 1 मई 2026 के मेरे पेंशन आवेदन संख्या 123 की स्थिति"),
            _f("period", "Time period of the information", "सूचना की अवधि", required=False),
            _f("bpl", "Are you below the poverty line (fee exempt)?", "क्या आप गरीबी रेखा से नीचे (BPL) हैं?",
               "yesno", required=False),
        ],
        "to_en": "The Public Information Officer\n{public_authority}",
        "to_hi": "लोक सूचना अधिकारी\n{public_authority}",
    },
    "consumer_complaint": {
        "title_en": "Consumer complaint",
        "title_hi": "उपभोक्ता शिकायत",
        "description_en": "For defective goods or poor service. Filed before the District Consumer Commission under CPA Section 35.",
        "description_hi": "खराब सामान या सेवा में कमी के लिए। CPA धारा 35 के तहत ज़िला उपभोक्ता आयोग में।",
        "anchors": [("cpa", "Section", "35"), ("cpa", "Section", "34")],
        "fields": [
            _f("district", "District", "ज़िला"),
            _f("opposite_party", "Seller / company name and address", "विक्रेता / कंपनी का नाम और पता", "textarea"),
            _f("product", "Product or service", "सामान या सेवा"),
            _f("purchase_date", "Date of purchase", "खरीद की तारीख", "date"),
            _f("amount", "Amount paid (₹)", "भुगतान की गई राशि (₹)"),
            _f("facts", "What went wrong", "क्या समस्या हुई", "longtext"),
            _f("relief", "What do you want (refund, replacement, compensation)?",
               "आप क्या चाहते हैं (रिफंड, बदलाव, मुआवज़ा)?", required=False),
        ],
        "to_en": "Before the District Consumer Disputes Redressal Commission\n{district}",
        "to_hi": "ज़िला उपभोक्ता विवाद प्रतितोष आयोग के समक्ष\n{district}",
    },
}


class DraftError(ValueError):
    def __init__(self, code: str, field_key: str = ""):
        self.code, self.field = code, field_key
        super().__init__(f"{code}:{field_key}")


@dataclass
class Draft:
    template: str
    language: str
    title: str
    to: str
    subject: str
    salutation: str
    body: List[str]
    closing: str
    sender: List[str]
    place_date: str
    enclosures: List[str] = field(default_factory=list)
    provisions: List[Dict] = field(default_factory=list)
    generated: bool = True

    def to_dict(self) -> Dict:
        return asdict(self)


def public_templates() -> List[Dict]:
    out = []
    for key, tpl in TEMPLATES.items():
        out.append({
            "id": key,
            "title_en": tpl["title_en"], "title_hi": tpl["title_hi"],
            "description_en": tpl["description_en"], "description_hi": tpl["description_hi"],
            "fields": tpl["fields"] + COMMON_FIELDS,
            "anchors": [f"{s.upper()} {u} {n}" for s, u, n in tpl["anchors"]],
        })
    return out


def _clean(value) -> str:
    text = re.sub(r"[\x00-\x08\x0b-\x1f]", "", str(value or "")).strip()
    return text


def validate(template_id: str, values: Dict) -> Dict:
    if template_id not in TEMPLATES:
        raise DraftError("unknown_template")
    tpl = TEMPLATES[template_id]
    clean = {}
    for spec in tpl["fields"] + COMMON_FIELDS:
        value = _clean(values.get(spec["key"], ""))
        limit = FACTS_MAX_CHARS if spec["kind"] == "longtext" else FIELD_MAX_CHARS
        if len(value) > limit:
            raise DraftError("too_long", spec["key"])
        if spec["required"] and not value:
            raise DraftError("missing", spec["key"])
        clean[spec["key"]] = value
    return clean


SYSTEM = """You draft formal letters for Indian citizens. Write in {language}, in a polite, formal,
clear style that an official will take seriously.

Rules:
- Use ONLY the facts given by the user. Never invent names, dates, amounts, addresses or events.
  If a detail is missing, write around it; do not add placeholders like [date].
- You may refer to the law ONLY through the official provisions given as evidence (cite them as
  e.g. "Section 173 of the Bharatiya Nagarik Suraksha Sanhita, 2023"). Do not cite any other law.
- "subject": one line.
- "body": 3-6 short paragraphs: who the writer is, the facts in order, the legal basis, and the
  specific request. Do not include the addressee, salutation, closing or signature: they are added
  separately.
- "enclosures": a short list of documents the user should attach (e.g. copy of bill), only ones
  that fit the facts.

Return ONLY one JSON object: {{"subject": str, "body": [str], "enclosures": [str]}}"""

TEMPLATE_GOALS = {
    "police_complaint": "A complaint to the Superintendent of Police because the police station refused to "
                        "register an FIR for a cognizable offence; request that the SP investigate or direct "
                        "registration of the FIR under BNSS Section 173(4).",
    "rti_application": "An application under Section 6(1) of the RTI Act, 2005 requesting the information "
                       "below; mention the fee (Rs 10, or exemption if BPL) and that a reply is due within "
                       "30 days under Section 7(1).",
    "consumer_complaint": "A consumer complaint under Section 35 of the Consumer Protection Act, 2019 before "
                          "the District Commission about defective goods / deficiency in service, asking for "
                          "the relief stated.",
}


def _date_text(code: str) -> str:
    today = _dt.date.today()
    return today.strftime("%d/%m/%Y")


def draft_letter(engine, template_id: str, values: Dict, language: str) -> Draft:
    clean = validate(template_id, values)
    tpl = TEMPLATES[template_id]
    code = lang_code(language)
    evidence = [e for e in (engine.provision_retriever.lookup(*a) for a in tpl["anchors"]) if e is not None]
    blocks = "\n\n".join(e.context_block(i) for i, e in enumerate(evidence, start=1))
    facts = "\n".join(f"- {spec['label_en']}: {clean[spec['key']]}"
                      for spec in tpl["fields"] if clean.get(spec["key"]))
    language_name = "Hindi (Devanagari script)" if code == "hi" else "English"
    messages = [
        ("system", SYSTEM.format(language=language_name)),
        ("human", f"LETTER TYPE: {TEMPLATE_GOALS[template_id]}\n\nEVIDENCE (official text):\n{blocks}\n\n"
                  f"WRITER: {clean['name']}\n\nFACTS GIVEN BY THE USER:\n{facts}\n\n"
                  f"Letter language: {language_name}. Return the JSON object only."),
    ]
    data = call_json(engine, messages, language)
    body = strings(data.get("body"), 8)
    if not body:
        from .llm_json import LLMUnavailable
        raise LLMUnavailable("bad_output")

    fmt = {k: v for k, v in clean.items()}
    to = tpl[f"to_{code}"].format(**fmt)
    sender = [clean["name"], *clean["address"].splitlines()]
    if clean.get("phone"):
        sender.append(("फ़ोन: " if code == "hi" else "Phone: ") + clean["phone"])
    if clean.get("email"):
        sender.append(("ईमेल: " if code == "hi" else "Email: ") + clean["email"])
    place = clean.get("district") or ""
    place_date = (f"स्थान: {place}    दिनांक: {_date_text(code)}" if code == "hi"
                  else f"Place: {place}    Date: {_date_text(code)}")
    return Draft(
        template=template_id,
        language=language,
        title=tpl[f"title_{code}"],
        to=to,
        subject=str(data.get("subject", "")).strip() or tpl[f"title_{code}"],
        salutation="महोदय/महोदया," if code == "hi" else "Respected Sir/Madam,",
        body=body,
        closing="भवदीय/भवदीया," if code == "hi" else "Yours faithfully,",
        sender=sender,
        place_date=place_date,
        enclosures=strings(data.get("enclosures"), 5),
        provisions=[e.to_source(i) for i, e in enumerate(evidence, start=1)],
    )
