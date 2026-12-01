"""Every user-visible string, in English and Hindi. BoloNyay 1.0 supports only these two."""

from src.language import LANG_EN, LANG_HI

LANGUAGES = [LANG_EN, LANG_HI]

LANGUAGE_LABELS = {
    LANG_EN: "English",
    LANG_HI: "हिन्दी",
}

STRINGS = {
    LANG_EN: {
        "brand": "BoloNyay",
        "tagline": "Your voice. Your rights.",
        "tagline_hi": "आपकी बात, आपके अधिकार।",
        "welcome_title": "Tell us what happened. We'll show you the law.",
        "welcome_text": "Describe your situation in simple words, by speaking or typing, in English or Hindi. "
                        "BoloNyay finds the exact provisions of the Constitution, BNS, BNSS, BSA, the RTI Act and the "
                        "Consumer Protection Act, explains "
                        "how they may apply, and suggests lawful next steps.",
        "coverage_note": "Covers: Constitution of India · Bharatiya Nyaya Sanhita (BNS) · Bharatiya Nagarik "
                         "Suraksha Sanhita (BNSS) · Bharatiya Sakshya Adhiniyam (BSA) · Right to Information Act, 2005 · "
                         "Consumer Protection Act, 2019",
        "input_placeholder": "Describe your problem…",
        "new_chat": "New chat",
        "language": "Language",
        "disclaimer": "BoloNyay gives legal information for education, not legal advice. For your case, consult a "
                      "lawyer or the District Legal Services Authority (free legal aid helpline 15100). "
                      "In an emergency call 112.",
        "sources": "All retrieved provisions",
        "agent_trace": "How BoloNyay reached this answer",
        "play_audio": "Listen",
        "replay_hint": "Use the player to pause or replay.",
        "voice_title": "Speak your problem",
        "voice_help": "Tap the microphone, speak in English or Hindi, then tap stop. Your question is sent automatically.",
        "mic_permission": "If your browser asks, allow microphone access. If it is blocked, enable it in the site "
                          "settings (the lock icon next to the address), or type below. Voice works only on https:// links.",
        "you_said": "You said",
        "transcribing": "Listening to your recording…",
        "preparing_audio": "Preparing the spoken answer…",
        "thinking": "Understanding your situation…",
        "loading_index": "Loading the legal knowledge base…",
        "error": "Something went wrong. Please try again.",
        "voice_error": "Could not understand the recording. Please try again, speak a little louder, or type your question.",
        "voice_too_short": "The recording was too short. Hold the microphone and speak for a few seconds.",
        "voice_too_long": "The recording is too long. Please keep it under about 2 minutes.",
        "voice_unavailable": "Voice input is not available right now. Please type your question.",
        "tts_error": "Audio could not be generated right now. You can still read the answer.",
        "starter_title": "Try an example",
        "starters": [
            "The police arrested my brother last night and have not produced him before a magistrate.",
            "My phone was stolen and the police station refused to register my FIR.",
            "Someone took ₹50,000 from me promising a job and then disappeared.",
            "Can WhatsApp chats be used as evidence in court?",
        ],
        "followup_prompt": "Answer these questions to get a more precise answer:",
        "answer_followup": "Type or speak your answer below.",
        "applied_none": "None of the retrieved provisions clearly applies to this situation.",
        "show_official": "Show official text",
        "official_note": "Exact wording from the official text (English).",
        "pdf_page": "PDF page",
        "matched_by": "matched by",
        "official_source": "official source",
        "omitted": "Omitted — not in force",
        "evidence_only": "Showing official provisions only",
        "verified_badge": "✓ Verified in official text",
        "unverified_note": "These were mentioned but could not be verified in BoloNyay's official texts, so do not rely on them:",
        "intent": "Intent",
        "verification": "Verification",
        "steps": {
            "queued": "Preparing", "understand": "Understanding your situation", "guardrail": "Checking scope",
            "plan": "Planning", "retrieve": "Searching official legal texts", "analyze": "Identifying legal issues",
            "verify": "Verifying evidence", "respond": "Writing the answer",
        },
        "index_error": "BoloNyay's legal index is missing or does not match this version of the app.",
        "init_error": "BoloNyay could not start. Please try again shortly.",
        "no_result": "BoloNyay could not complete this request.",
        "theme_dark": "Dark",
        "theme_light": "Light",
        "github": "GitHub ↗",
        "privacy": "Privacy: conversations are not stored on a server and are cleared when you close the tab. "
                   "Voice recordings are sent to Groq for transcription and answers to Google for speech.",
        "footer": "Made to make legal information easier to understand.",
    },
    LANG_HI: {
        "brand": "बोलो न्याय",
        "tagline": "आपकी बात, आपके अधिकार।",
        "tagline_hi": "आपकी बात, आपके अधिकार।",
        "welcome_title": "बताइए क्या हुआ। हम आपको कानून दिखाएँगे।",
        "welcome_text": "अपनी समस्या आसान शब्दों में बोलकर या लिखकर बताइए — हिंदी या अंग्रेज़ी में। बोलो न्याय संविधान, "
                        "BNS, BNSS, BSA, सूचना का अधिकार अधिनियम और उपभोक्ता संरक्षण अधिनियम के सटीक प्रावधान खोजता है, बताता है कि वे कैसे लागू हो सकते हैं, और "
                        "कानूनी अगले कदम सुझाता है।",
        "coverage_note": "शामिल कानून: भारत का संविधान · भारतीय न्याय संहिता (BNS) · भारतीय नागरिक सुरक्षा संहिता "
                         "(BNSS) · भारतीय साक्ष्य अधिनियम (BSA) · सूचना का अधिकार अधिनियम, 2005 · "
                         "उपभोक्ता संरक्षण अधिनियम, 2019",
        "input_placeholder": "अपनी समस्या लिखें…",
        "new_chat": "नई बातचीत",
        "language": "भाषा",
        "disclaimer": "बोलो न्याय शैक्षिक कानूनी जानकारी देता है, कानूनी सलाह नहीं। अपने मामले के लिए किसी वकील या ज़िला "
                      "विधिक सेवा प्राधिकरण से संपर्क करें (मुफ़्त कानूनी सहायता हेल्पलाइन 15100)। आपात स्थिति में 112 पर कॉल करें।",
        "sources": "सभी खोजे गए प्रावधान",
        "agent_trace": "बोलो न्याय इस उत्तर तक कैसे पहुँचा",
        "play_audio": "सुनें",
        "replay_hint": "रोकने या दोबारा सुनने के लिए प्लेयर का उपयोग करें।",
        "voice_title": "बोलकर अपनी समस्या बताइए",
        "voice_help": "माइक्रोफ़ोन दबाइए, हिंदी या अंग्रेज़ी में बोलिए, फिर रोकिए। आपका सवाल अपने-आप भेज दिया जाएगा।",
        "mic_permission": "ब्राउज़र पूछे तो माइक्रोफ़ोन की अनुमति दें। अगर ब्लॉक है, तो पते के पास ताले वाले आइकन से साइट "
                          "सेटिंग में इसे चालू करें, या नीचे लिखें। आवाज़ केवल https:// लिंक पर काम करती है।",
        "you_said": "आपने कहा",
        "transcribing": "आपकी रिकॉर्डिंग सुन रहे हैं…",
        "preparing_audio": "बोला गया उत्तर तैयार हो रहा है…",
        "thinking": "आपकी स्थिति समझ रहे हैं…",
        "loading_index": "कानूनी जानकारी लोड हो रही है…",
        "error": "कुछ गलत हो गया। कृपया दोबारा कोशिश करें।",
        "voice_error": "रिकॉर्डिंग समझ नहीं आई। कृपया दोबारा कोशिश करें, थोड़ा ज़ोर से बोलें, या अपना सवाल लिखें।",
        "voice_too_short": "रिकॉर्डिंग बहुत छोटी थी। माइक्रोफ़ोन दबाकर कुछ सेकंड बोलिए।",
        "voice_too_long": "रिकॉर्डिंग बहुत लंबी है। कृपया लगभग 2 मिनट से कम रखें।",
        "voice_unavailable": "आवाज़ से सवाल पूछने की सुविधा अभी उपलब्ध नहीं है। कृपया अपना सवाल लिखें।",
        "tts_error": "अभी ऑडियो नहीं बन सका। आप उत्तर पढ़ सकते हैं।",
        "starter_title": "उदाहरण आज़माएँ",
        "starters": [
            "पुलिस ने मेरे भाई को कल रात गिरफ्तार किया और अब तक मजिस्ट्रेट के सामने पेश नहीं किया।",
            "मेरा फोन चोरी हो गया और थाने ने मेरी एफआईआर दर्ज करने से मना कर दिया।",
            "किसी ने नौकरी दिलाने के नाम पर मुझसे 50,000 रुपये ले लिए और गायब हो गया।",
            "मेरे पति और ससुराल वाले दहेज के लिए मुझे परेशान करते हैं। मैं क्या कर सकती हूँ?",
        ],
        "followup_prompt": "अधिक सटीक उत्तर के लिए इन सवालों के जवाब दें:",
        "answer_followup": "अपना जवाब नीचे लिखें या बोलें।",
        "applied_none": "खोजे गए प्रावधानों में से कोई भी इस स्थिति पर स्पष्ट रूप से लागू नहीं होता।",
        "show_official": "आधिकारिक पाठ देखें",
        "official_note": "आधिकारिक पाठ के सटीक शब्द (अंग्रेज़ी में)।",
        "pdf_page": "PDF पृष्ठ",
        "matched_by": "मिलान का तरीका",
        "official_source": "आधिकारिक स्रोत",
        "omitted": "हटाया गया — लागू नहीं",
        "evidence_only": "केवल आधिकारिक प्रावधान दिखाए जा रहे हैं",
        "verified_badge": "✓ आधिकारिक पाठ में सत्यापित",
        "unverified_note": "इनका उल्लेख हुआ, पर बोलो न्याय के आधिकारिक पाठों में इनकी पुष्टि नहीं हो सकी, इसलिए इन पर भरोसा न करें:",
        "intent": "उद्देश्य",
        "verification": "सत्यापन",
        "steps": {
            "queued": "तैयारी", "understand": "आपकी स्थिति समझना", "guardrail": "दायरा जाँचना",
            "plan": "योजना बनाना", "retrieve": "आधिकारिक कानूनी पाठ खोजना", "analyze": "कानूनी मुद्दे पहचानना",
            "verify": "साक्ष्य सत्यापित करना", "respond": "उत्तर लिखना",
        },
        "index_error": "बोलो न्याय का कानूनी इंडेक्स नहीं मिला या ऐप के इस संस्करण से मेल नहीं खाता।",
        "init_error": "बोलो न्याय शुरू नहीं हो सका। कृपया थोड़ी देर बाद कोशिश करें।",
        "no_result": "बोलो न्याय यह अनुरोध पूरा नहीं कर सका।",
        "theme_dark": "डार्क",
        "theme_light": "लाइट",
        "github": "GitHub ↗",
        "privacy": "गोपनीयता: बातचीत किसी सर्वर पर सहेजी नहीं जाती और टैब बंद करने पर मिट जाती है। आवाज़ की "
                   "रिकॉर्डिंग लिखित रूप के लिए Groq को और उत्तर आवाज़ के लिए Google को भेजे जाते हैं।",
        "footer": "कानूनी जानकारी को आसान बनाने की एक कोशिश।",
    },
}


def t(language: str) -> dict:
    return STRINGS.get(language, STRINGS[LANG_EN])
