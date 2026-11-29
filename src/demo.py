"""Viva demonstration scenarios.

These are only *questions* plus the provisions a correct retrieval must find.
Answers are never stored here: the demo runs the real pipeline live. The test
suite checks the expected retrieval for both languages, and
scripts/demo_check.py runs the full pipeline (with the LLM) and writes a report.
"""

DEMO_SCENARIOS = [
    {
        "id": "arrest",
        "title_en": "Arrest without production before a Magistrate",
        "title_hi": "गिरफ्तारी के बाद मजिस्ट्रेट के सामने पेशी नहीं",
        "query_en": "The police arrested my brother last night without telling him why, and he has still not been "
                    "produced before a magistrate. What are his rights?",
        "query_hi": "पुलिस ने मेरे भाई को कल रात बिना कारण बताए गिरफ्तार कर लिया और अब तक मजिस्ट्रेट के सामने पेश नहीं "
                    "किया। उसके क्या अधिकार हैं?",
        "expect_any": [("coi", "22"), ("bnss", "58"), ("bnss", "47")],
    },
    {
        "id": "fir_theft",
        "title_en": "Phone stolen, police refuse FIR",
        "title_hi": "फोन चोरी, थाने ने एफआईआर से मना किया",
        "query_en": "My mobile phone was stolen at the bus stand and the police station refused to register my FIR.",
        "query_hi": "बस स्टैंड पर मेरा मोबाइल फोन चोरी हो गया और थाने ने मेरी एफआईआर दर्ज करने से मना कर दिया।",
        "expect_any": [("bnss", "173"), ("bns", "303")],
    },
    {
        "id": "job_fraud",
        "title_en": "Job fraud (cheating)",
        "title_hi": "नौकरी के नाम पर धोखाधड़ी",
        "query_en": "A man took ₹50,000 from me promising a government job, gave a fake appointment letter and "
                    "now does not answer my calls.",
        "query_hi": "एक आदमी ने सरकारी नौकरी दिलाने का वादा करके मुझसे 50,000 रुपये लिए, नकली नियुक्ति पत्र दिया और "
                    "अब फोन नहीं उठाता। यह धोखाधड़ी है।",
        "expect_any": [("bns", "318"), ("bns", "319"), ("bns", "336")],
    },
    {
        "id": "dowry",
        "title_en": "Dowry harassment and cruelty",
        "title_hi": "दहेज के लिए उत्पीड़न और क्रूरता",
        "query_en": "My husband and in-laws beat me and keep demanding more dowry. What can I do?",
        "query_hi": "मेरे पति और ससुराल वाले दहेज के लिए मुझे मारते-पीटते हैं और और पैसे माँगते हैं। मैं क्या करूँ?",
        "expect_any": [("bns", "85"), ("bns", "86"), ("bns", "80")],
    },
    {
        "id": "bail",
        "title_en": "Anticipatory bail",
        "title_hi": "अग्रिम जमानत",
        "query_en": "My neighbour has threatened to file a false case against me and I fear I will be arrested. "
                    "Can I get anticipatory bail?",
        "query_hi": "मेरे पड़ोसी ने मुझ पर झूठा केस करने की धमकी दी है और मुझे गिरफ्तारी का डर है। क्या मुझे अग्रिम जमानत मिल सकती है?",
        "expect_any": [("bnss", "482")],
    },
    {
        "id": "electronic_evidence",
        "title_en": "WhatsApp chats as evidence",
        "title_hi": "व्हाट्सऐप चैट सबूत के रूप में",
        "query_en": "Someone threatened me on WhatsApp. Can the screenshots of those chats be used as evidence in court?",
        "query_hi": "किसी ने मुझे व्हाट्सएप पर धमकी दी। क्या उन चैट के स्क्रीनशॉट अदालत में सबूत के रूप में इस्तेमाल हो सकते हैं?",
        "expect_any": [("bsa", "63"), ("bsa", "61")],
    },
    {
        "id": "school_caste",
        "title_en": "School admission refused because of caste",
        "title_hi": "जाति के कारण स्कूल में दाखिला नहीं",
        "query_en": "A government school refused to admit my 8-year-old daughter because of our caste.",
        "query_hi": "एक सरकारी स्कूल ने हमारी जाति के कारण मेरी 8 साल की बेटी को दाखिला देने से मना कर दिया।",
        "expect_any": [("coi", "15"), ("coi", "21A"), ("coi", "29")],
    },
    {
        "id": "consumer",
        "title_en": "Broken product, no refund",
        "title_hi": "खराब सामान, रिफंड नहीं",
        "query_en": "I bought a mixer online, it arrived broken and the seller refuses to give a refund.",
        "query_hi": "मैंने ऑनलाइन मिक्सर खरीदा, वह टूटा हुआ आया और विक्रेता रिफंड देने से मना कर रहा है।",
        "expect_any": [("cpa", "35"), ("cpa", "34"), ("cpa", "2")],
    },
    {
        "id": "rti",
        "title_en": "RTI application not answered",
        "title_hi": "आरटीआई का जवाब नहीं मिला",
        "query_en": "I filed an RTI application with the municipal office 45 days ago and got no reply. What can I do?",
        "query_hi": "मैंने 45 दिन पहले नगर निगम में आरटीआई आवेदन दिया था, पर कोई जवाब नहीं आया। मैं क्या करूँ?",
        "expect_any": [("rti", "7"), ("rti", "19"), ("rti", "6")],
    },
    {
        "id": "outside",
        "title_en": "UPI fraud (outside the corpus)",
        "title_hi": "यूपीआई धोखाधड़ी (कॉर्पस से बाहर)",
        "query_en": "Someone called pretending to be from my bank, took my OTP and stole money through UPI fraud.",
        "query_hi": "किसी ने बैंक वाला बनकर फोन किया, मेरा ओटीपी लिया और यूपीआई से पैसे निकाल लिए। यह साइबर धोखाधड़ी है।",
        "expect_any": [("bns", "318"), ("bns", "319"), ("bns", "303")],
        "expect_unsupported": "cyber",
    },
]


def scenario_query(scenario, language_code: str) -> str:
    return scenario["query_hi"] if language_code == "hi" else scenario["query_en"]
