"""Curated topic -> provision hints for everyday wording (English and Hindi).

The small embedding model misses some lay phrasings ("my speech was stopped"
matches "the Speaker"). These hints only *nominate* a provision; its official
text is then fetched by exact lookup and shown as "matched by topic", so no
legal text is ever generated from this table.

Each hint must point at a provision whose own text covers the topic.
Phase B: replace/augment with hybrid BM25 search, reranking and per-law hint files.
"""

import re
from typing import List, Tuple

# (source_id, unit, number) -> keywords (lower-case; Hindi in Devanagari)
TOPIC_HINTS = {
    ("coi", "Article", "14"): ["equality", "equal protection", "unequal", "arbitrar", "discriminat",
                               "समानता", "भेदभाव", "असमान"],
    ("coi", "Article", "15"): ["caste", "religion", "race", "gender", "place of birth", "discriminat",
                               "जाति", "धर्म", "लिंग"],
    ("coi", "Article", "19"): ["speech", "expression", "assembl", "protest", "association", "union",
                               "move freely", "reside", "profession", "occupation", "trade",
                               "बोलने", "भाषण", "अभिव्यक्ति", "सभा", "प्रदर्शन"],
    ("coi", "Article", "20"): ["same offence", "same case", "same criminal case", "again for the same", "punished twice", "twice", "double jeopardy", "witness against himself",
                               "self-incriminat", "retrospective", "दोबारा सजा", "एक ही अपराध"],
    ("coi", "Article", "21"): ["personal liberty", "liberty", "life", "detain", "custody", "स्वतंत्रता", "जीवन", "हिरासत"],
    ("coi", "Article", "21A"): ["education", "school", "admission", "शिक्षा", "स्कूल", "दाखिला", "प्रवेश"],
    ("coi", "Article", "22"): ["arrest", "detain", "custody", "magistrate", "police station", "24 hours",
                               "गिरफ्तार", "हिरासत", "मजिस्ट्रेट", "पुलिस"],
    ("coi", "Article", "23"): ["forced labour", "forced labor", "begar", "bonded", "trafficking", "unpaid",
                               "not paid", "salary", "wage", "forcing me to", "forced to work",
                               "बेगार", "बंधुआ", "वेतन", "मजदूरी", "जबरदस्ती काम", "तस्करी"],
    ("coi", "Article", "24"): ["child labour", "child labor", "child work", "factory", "mine", "hazardous",
                               "बाल श्रम", "बच्चे से काम", "कारखाने"],
    ("coi", "Article", "25"): ["worship", "practise religion", "freedom of religion", "conscience",
                               "पूजा", "धार्मिक स्वतंत्रता"],
    ("coi", "Article", "32"): ["supreme court", "writ", "habeas corpus", "enforce", "सुप्रीम कोर्ट", "उच्चतम न्यायालय", "रिट"],
    ("coi", "Article", "226"): ["high court", "हाई कोर्ट", "उच्च न्यायालय"],

    # --- Bharatiya Nagarik Suraksha Sanhita (procedure) ---
    ("bnss", "Section", "35"): ["arrest without warrant", "arrested without warrant", "बिना वारंट"],
    ("bnss", "Section", "47"): ["grounds of arrest", "reason for arrest", "why he was arrested", "without telling",
                                "गिरफ्तारी का कारण"],
    ("bnss", "Section", "58"): ["24 hours", "twenty-four hours", "magistrate", "30 hours", "48 hours",
                                "24 घंटे", "मजिस्ट्रेट"],
    ("bnss", "Section", "173"): ["fir", "first information report", "zero fir", "complaint to police",
                                 "refused to register", "एफआईआर", "प्राथमिकी", "रिपोर्ट दर्ज"],
    ("bnss", "Section", "480"): ["bail", "non-bailable", "जमानत", "ज़मानत"],
    ("bnss", "Section", "482"): ["anticipatory bail", "apprehending arrest", "अग्रिम जमानत"],

    # --- Bharatiya Nyaya Sanhita (offences) ---
    ("bns", "Section", "103"): ["murder", "killed", "हत्या"],
    ("bns", "Section", "115"): ["hurt", "beat", "beaten", "assaulted", "मारपीट", "चोट"],
    ("bns", "Section", "303"): ["theft", "stolen", "stole", "चोरी"],
    ("bns", "Section", "304"): ["snatching", "snatched", "छीन"],
    ("bns", "Section", "318"): ["cheating", "cheated", "fraud", "duped", "promising a job", "promised a job",
                               "took money promising", "took ₹", "never returned the money",
                               "धोखाधड़ी", "धोखा", "ठगी", "ठग", "नौकरी दिलाने"],
    ("bns", "Section", "336"): ["forged", "forgery", "fake document", "fake appointment letter", "fake letter",
                               "जाली", "नकली नियुक्ति पत्र", "नकली दस्तावेज"],
    ("bns", "Section", "75"): ["sexual harassment", "यौन उत्पीड़न"],
    ("bns", "Section", "78"): ["stalking", "following me", "पीछा"],
    ("bns", "Section", "80"): ["dowry death", "दहेज हत्या", "दहेज मृत्यु"],
    ("bns", "Section", "85"): ["cruelty", "dowry", "husband beats", "in-laws", "क्रूरता", "दहेज", "ससुराल"],
    ("bns", "Section", "351"): ["threat", "threatening", "intimidation", "धमकी"],
    ("bns", "Section", "356"): ["defamation", "defamed", "मानहानि"],

    # --- Bharatiya Sakshya Adhiniyam (evidence) ---
    ("bsa", "Section", "23"): ["confession to police", "confessed to police", "पुलिस के सामने इकबाल", "पुलिस के सामने कबूल"],
    ("bsa", "Section", "63"): ["electronic record", "whatsapp", "screenshot", "cctv", "email as evidence",
                               "chat", "recording as evidence",
                               "इलेक्ट्रॉनिक रिकॉर्ड", "व्हाट्सएप", "व्हाट्सऐप", "वॉट्सऐप", "स्क्रीनशॉट",
                               "सीसीटीवी", "चैट", "इलेक्ट्रॉनिक सबूत"],

    # --- Right to Information Act, 2005 ---
    ("rti", "Section", "6"): ["rti", "right to information", "file an rti", "rti application", "information from government",
                              "सूचना का अधिकार", "आरटीआई", "सूचना मांग", "सूचना माँग"],
    ("rti", "Section", "7"): ["30 days", "no reply", "not replied", "no response", "fee for information",
                              "जवाब नहीं", "30 दिन"],
    ("rti", "Section", "8"): ["exempt", "denied information", "refused information", "rejected my rti",
                              "सूचना देने से मना", "सूचना से इनकार"],
    ("rti", "Section", "19"): ["first appeal", "rti appeal", "appeal against pio", "information commission",
                               "प्रथम अपील", "सूचना आयोग"],
    ("rti", "Section", "20"): ["penalty on pio", "pio penalty", "जुर्माना पीआईओ"],

    # --- Consumer Protection Act, 2019 ---
    ("cpa", "Section", "35"): ["consumer complaint", "consumer court", "consumer forum", "defective", "refund",
                               "replacement", "warranty", "deficiency in service", "online order", "e-commerce",
                               "seller refused", "shopkeeper refused", "उपभोक्ता", "उपभोक्ता शिकायत",
                               "उपभोक्ता अदालत", "रिफंड", "खराब सामान", "टूटा हुआ", "वारंटी", "पैसे वापस"],
    ("cpa", "Section", "34"): ["district commission", "consumer court", "value of goods", "ज़िला आयोग", "जिला उपभोक्ता"],
    ("cpa", "Section", "69"): ["time limit consumer", "two years", "limitation", "दो साल", "समय सीमा"],
}


def _pattern(keyword: str) -> str:
    """Keywords match at a word start, so stems work ("arrest" -> "arrested"). Short
    ASCII keywords must be whole words: "fir" must not match "first"."""
    pattern = r"(?<!\w)" + re.escape(keyword)
    if keyword.isascii() and len(keyword) <= 4:
        pattern += r"(?!\w)"
    return pattern


def topic_matches(query: str, limit: int = 3) -> List[Tuple[str, str, str]]:
    """Return up to `limit` hinted provisions, strongest (most keyword hits) first."""
    text = query.lower()
    scored = []
    for target, keywords in TOPIC_HINTS.items():
        hits = sum(1 for kw in keywords if re.search(_pattern(kw), text))
        if hits:
            scored.append((hits, target))
    scored.sort(key=lambda item: -item[0])
    return [target for _, target in scored[:limit]]
