"""What BoloNyay 1.0's verified texts do NOT cover.

The corpus is the Constitution, BNS, BNSS and BSA. Many everyday disputes are
governed by other laws. When a question touches one of these areas the answer
says so plainly, names the governing law, and still shows any genuinely
relevant provisions from the four texts (e.g. cheating under BNS for a
fraudulent seller). Phase B: remove an entry when its Act is added to the corpus.
"""

import re
from typing import Dict, List

UNSUPPORTED_AREAS = [
    {
        "id": "consumer",
        "keywords": ["consumer", "defective", "refund", "replacement", "warranty", "guarantee card",
                     "deficiency in service", "e-commerce", "online order", "shopkeeper refused",
                     "उपभोक्ता", "रिफंड", "खराब सामान", "वारंटी", "पैसे वापस"],
        "law_en": "Consumer Protection Act, 2019 (complaints go to the District Consumer Commission)",
        "law_hi": "उपभोक्ता संरक्षण अधिनियम, 2019 (शिकायत ज़िला उपभोक्ता आयोग में)",
    },
    {
        "id": "family",
        "keywords": ["divorce", "custody", "alimony", "marriage registration", "adoption",
                     "तलाक", "बच्चे की कस्टडी", "विवाह पंजीकरण", "गोद"],
        "law_en": "personal and family laws (e.g. Hindu Marriage Act, 1955; Special Marriage Act, 1954)",
        "law_hi": "पारिवारिक/व्यक्तिगत कानून (जैसे हिंदू विवाह अधिनियम, 1955; विशेष विवाह अधिनियम, 1954)",
    },
    {
        "id": "property",
        "keywords": ["land dispute", "property dispute", "tenant", "landlord", "rent", "eviction",
                     "registry", "mutation", "inheritance", "will ", "ज़मीन", "जमीन", "किराया",
                     "किरायेदार", "मकान मालिक", "बेदखल", "विरासत", "वसीयत"],
        "law_en": "civil and property laws (e.g. Transfer of Property Act, 1882; state rent laws; succession laws)",
        "law_hi": "दीवानी व संपत्ति कानून (जैसे संपत्ति अंतरण अधिनियम, 1882; राज्य किराया कानून; उत्तराधिकार कानून)",
    },
    {
        "id": "labour",
        "keywords": ["salary", "wages", "unpaid", "provident fund", " pf ", "gratuity", "terminated",
                     "fired", "overtime", "वेतन", "तनख्वाह", "मजदूरी", "पीएफ", "नौकरी से निकाल"],
        "law_en": "labour laws (e.g. Code on Wages, 2019; Industrial Relations Code, 2020) — "
                  "the Constitution's Article 23 covers only forced labour",
        "law_hi": "श्रम कानून (जैसे वेतन संहिता, 2019; औद्योगिक संबंध संहिता, 2020) — "
                  "संविधान का अनुच्छेद 23 केवल बेगार/जबरन श्रम पर लागू होता है",
    },
    {
        "id": "rti",
        "keywords": ["rti", "right to information", "सूचना का अधिकार", "आरटीआई"],
        "law_en": "Right to Information Act, 2005",
        "law_hi": "सूचना का अधिकार अधिनियम, 2005",
    },
    {
        "id": "cyber",
        "keywords": ["upi fraud", "online fraud", "hacked", "hacking", "otp", "cyber", "phishing",
                     "साइबर", "ऑनलाइन धोखाधड़ी", "हैक", "ओटीपी"],
        "law_en": "Information Technology Act, 2000 (report at cybercrime.gov.in or helpline 1930)",
        "law_hi": "सूचना प्रौद्योगिकी अधिनियम, 2000 (cybercrime.gov.in या हेल्पलाइन 1930 पर शिकायत)",
    },
    {
        "id": "domestic_violence",
        "keywords": ["domestic violence", "घरेलू हिंसा"],
        "law_en": "Protection of Women from Domestic Violence Act, 2005 (civil protection orders)",
        "law_hi": "घरेलू हिंसा से महिलाओं का संरक्षण अधिनियम, 2005 (सुरक्षा आदेश)",
    },
    {
        "id": "child_sexual_abuse",
        "keywords": ["pocso", "child sexual", "बाल यौन"],
        "law_en": "Protection of Children from Sexual Offences (POCSO) Act, 2012",
        "law_hi": "पॉक्सो अधिनियम, 2012 (बच्चों का यौन अपराधों से संरक्षण)",
    },
    {
        "id": "motor",
        "keywords": ["accident claim", "challan", "driving licence", "driving license", "insurance claim",
                     "दुर्घटना मुआवजा", "चालान", "ड्राइविंग लाइसेंस"],
        "law_en": "Motor Vehicles Act, 1988 (accident claims go to the Motor Accident Claims Tribunal)",
        "law_hi": "मोटर वाहन अधिनियम, 1988 (दुर्घटना दावे मोटर दुर्घटना दावा न्यायाधिकरण में)",
    },
]


def unsupported_areas(query: str) -> List[Dict]:
    """Areas of law the query touches that BoloNyay's four texts do not cover."""
    text = f" {(query or '').lower()} "
    found = []
    for area in UNSUPPORTED_AREAS:
        for keyword in area["keywords"]:
            pattern = re.escape(keyword) if not keyword.isascii() else r"(?<![a-z])" + re.escape(keyword.strip()) + r"(?![a-z])"
            if re.search(pattern, text):
                found.append(area)
                break
    return found
