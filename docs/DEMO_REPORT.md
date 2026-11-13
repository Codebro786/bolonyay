# BoloNyay viva demo report

Generated 2026-11-14 00:21 by `scripts/demo_check.py` from live runs (real retrieval, real LLM). Nothing in this report is hardcoded.


## Summary

| Scenario | Lang | Applied provisions | Follow-ups | Time | Result |
|---|---|---|---|---|---|
| arrest | en | Article 22, BNSS Section 47, BNSS Section 58 | 3 | 3.4s | PASS |
| arrest | hi | Article 22, BNSS Section 58, BNSS Section 48, BNSS Section 36 | 3 | 2.7s | PASS |
| fir_theft | en | BNS Section 303, BNSS Section 173 | 3 | 3.1s | PASS |
| fir_theft | hi | BNSS Section 173, BNS Section 303 | 3 | 4.1s | PASS |
| job_fraud | en | BNS Section 318, BNS Section 336, BNS Section 335 | 3 | 18.0s | PASS |
| job_fraud | hi | BNS Section 318, BNS Section 336, BNS Section 335 | 3 | 12.5s | PASS |
| dowry | en | BNS Section 85, BNS Section 115, BNS Section 80, BSA Section 118 | 3 | 2.7s | PASS |
| dowry | hi | BNS Section 85, BNSS Section 219 | 3 | 21.0s | PASS |
| bail | en | BNSS Section 482, BNSS Section 480 | 3 | 40.0s | PASS |
| bail | hi | BNSS Section 482, BNSS Section 480, Article 22 | 3 | 15.2s | PASS |
| electronic_evidence | en | BSA Section 63, BNS Section 351 | 3 | 17.6s | PASS |
| electronic_evidence | hi | BSA Section 63, BNS Section 351 | 3 | 13.1s | PASS |
| school_caste | en | Article 15, Article 21A | 3 | 11.4s | PASS |
| school_caste | hi | Article 21A, Article 15 | 2 | 5.2s | PASS |
| consumer | en | BNSS Section 202 | 3 | 16.5s | PASS |
| consumer | hi | BNSS Section 202 | 3 | 11.0s | PASS |

## Arrest without production before a Magistrate (English)

**Question:** The police arrested my brother last night without telling him why, and he has still not been produced before a magistrate. What are his rights?

**Retrieved:** Article 22, BNSS Section 47, BNSS Section 58, BNSS Section 349  
**Applied (verified):** Article 22, BNSS Section 47, BNSS Section 58  
**Unverified citations:** none  
**Outside corpus:** —  
**Time:** 3.4s — **PASS**

**Summary:** Your brother was arrested without being told the grounds and has not yet been produced before a magistrate, violating constitutional and statutory safeguards.

- *Article 22* — Article 22(1) requires that a person arrested be informed of the grounds and allowed legal counsel; Article 22(2) mandates production before a magistrate within 24 hours.
- *BNSS Section 47* — Section 47(1) obliges the arresting officer to communicate full particulars of the offence at the time of arrest.
- *BNSS Section 58* — Section 58 prohibits detention for more than 24 hours without a magistrate’s special order.

**Follow-up questions:** Exact time and place of arrest. / Whether the offence is bailable or non‑bailable. / If any magistrate has issued a special order under BNSS Section 187.

**Next steps:**
1. Ask the police immediately for a written statement of the grounds of arrest and request access to a lawyer.
2. If no magistrate has been approached, file a written complaint with the senior officer or Superintendent of Police demanding production before the nearest magistrate within the statutory period.
3. If the police fail to comply, approach the magistrate’s court directly with a petition for habeas corpus, citing Article 22 and BNSS Sections 47 and 58.
4. Contact a legal aid service or District Legal Services Authority (helpline 15100) for free counsel.

## गिरफ्तारी के बाद मजिस्ट्रेट के सामने पेशी नहीं (Hindi)

**Question:** पुलिस ने मेरे भाई को कल रात बिना कारण बताए गिरफ्तार कर लिया और अब तक मजिस्ट्रेट के सामने पेश नहीं किया। उसके क्या अधिकार हैं?

**Retrieved:** Article 22, BNSS Section 58, BNSS Section 48, BNSS Section 36  
**Applied (verified):** Article 22, BNSS Section 58, BNSS Section 48, BNSS Section 36  
**Unverified citations:** none  
**Outside corpus:** —  
**Time:** 2.7s — **PASS**

**Summary:** पुलिस ने आपके भाई को बिना कारण बताए गिरफ्तार किया और 24 घंटे के भीतर मजिस्ट्रेट के सामने पेश नहीं किया है, जिससे उनके कई संवैधानिक और विधायी अधिकार उल्लंघित हुए हैं।

- *Article 22* — धारा (1) के तहत गिरफ्तार व्यक्ति को कारण बताने और वकील से मिलने का अधिकार है, तथा धारा (2) के अनुसार 24 घंटे के भीतर मजिस्ट्रेट के सामने पेश किया जाना चाहिए।
- *BNSS Section 58* — धारा 58 यह निर्धारित करती है कि बिना विशेष आदेश के पुलिस को गिरफ्तार किए व्यक्ति को 24 घंटे से अधिक हिरासत में नहीं रखना चाहिए।
- *BNSS Section 48* — धारा 48 के अनुसार पुलिस को तुरंत ही गिरफ्तारी की सूचना परिवार या मित्र को देनी होती है और गिरफ्तार व्यक्ति को उसके अधिकारों के बारे में सूचित करना अनिवार्य है।
- *BNSS Section 36* — धारा 36 में पुलिस अधिकारी को गिरफ्तारी के समय व्यक्ति को उसके अधिकारों के बारे में सूचित करने और उचित दस्तावेज़ीकरण करने का दायित्व है।

**Follow-up questions:** गिरफ्तारी का सटीक समय और स्थान / क्या वारंट के आधार पर गिरफ्तारी हुई थी / गिरफ्तारी के बाद पुलिस स्टेशन से दूरी कितनी है

**Next steps:**
1. तुरंत एक वकील से संपर्क करें और लिखित में habeas corpus याचिका दायर करने की तैयारी करें।
2. निकटतम मजिस्ट्रेट के पास जाकर गिरफ्तारी की रिपोर्ट प्रस्तुत करें और रिहाई का आदेश मांगें।
3. पुलिस स्टेशन में Section 48 के तहत सूचना न मिलने की लिखित शिकायत दर्ज करें।
4. यदि पुलिस सहयोग नहीं करती, तो जिला कानूनी सहायता प्राधिकरण (DLSSA) या हेल्पलाइन 15100 पर शिकायत करें।

## Phone stolen, police refuse FIR (English)

**Question:** My mobile phone was stolen at the bus stand and the police station refused to register my FIR.

**Retrieved:** BNSS Section 173, BNS Section 303, Article 22, BNSS Section 39  
**Applied (verified):** BNS Section 303, BNSS Section 173  
**Unverified citations:** none  
**Outside corpus:** —  
**Time:** 3.1s — **PASS**

**Summary:** Theft of a mobile phone is a cognizable offence under BNS Section 303. BNSS Section 173 requires police to record any information about such offences, whether given orally or electronically, and to register a FIR. Refusal to register violates this statutory duty.

- *BNS Section 303* — Theft of a movable property (mobile phone) without the owner's consent falls under BNS Section 303, making it a cognizable offence.
- *BNSS Section 173* — BNSS Section 173 mandates that any information relating to a cognizable offence must be recorded by the officer in charge and a FIR must be entered, irrespective of where the offence occurred.

**Follow-up questions:** Did you give your information orally or electronically? / Did the officer give any reason for refusing to record the information? / Do you have any written or electronic proof of your attempt to lodge the FIR?

**Next steps:**
1. Return to the police station and request that the officer record your information under BNSS Section 173; ask for the entry to be signed by you.
2. If refusal persists, approach the Superintendent of Police (SP) in writing, citing BNSS Section 173 and BNS Section 303, and request registration of the FIR.
3. If the SP does not act, file a complaint with the District Legal Services Authority or the State Police Complaints Authority, and consider sending a legal notice to the police station.
4. Simultaneously, you may approach the nearest Magistrate under Section 156 of the Code of Criminal Procedure (renumbered in BNSS) for a direction to register the FIR.

## फोन चोरी, थाने ने एफआईआर से मना किया (Hindi)

**Question:** बस स्टैंड पर मेरा मोबाइल फोन चोरी हो गया और थाने ने मेरी एफआईआर दर्ज करने से मना कर दिया।

**Retrieved:** BNSS Section 173, BNS Section 303, BSA Section 12, BNS Section 212  
**Applied (verified):** BNSS Section 173, BNS Section 303  
**Unverified citations:** none  
**Outside corpus:** —  
**Time:** 4.1s — **PASS**

**Summary:** बस स्टैंड पर आपका मोबाइल चोरी हुआ है और पुलिस ने FIR दर्ज करने से इनकार किया है। चोरी एक दण्डनीय अपराध है और BNSS की धारा 173 के अनुसार किसी भी संज्ञानात्मक अपराध की सूचना को लिखित रूप में दर्ज किया जाना अनिवार्य है।

- *BNSS Section 173* — BNSS धारा 173 के अनुसार, संज्ञानात्मक अपराध की कोई भी सूचना, चाहे मौखिक हो या इलेक्ट्रॉनिक, पुलिस अधिकारी को लिखित रूप में दर्ज करनी अनिवार्य है, और यह सूचना शिकायतकर्ता द्वारा हस्ताक्षरित होनी चाहिए।
- *BNS Section 303* — BNS धारा 303 के तहत मोबाइल फोन की चोरी को ‘चोरी’ के रूप में परिभाषित किया गया है, जिससे यह एक संज्ञानात्मक अपराध बनता है, जिसके लिए FIR दर्ज की जानी चाहिए।

**Follow-up questions:** क्या आपने सूचना मौखिक दी या लिखित/इलेक्ट्रॉनिक रूप से? / क्या कोई गवाह या CCTV फुटेज उपलब्ध है? / क्या आप पहले किसी वरिष्ठ अधिकारी को शिकायत कर चुके हैं?

**Next steps:**
1. स्थानीय पुलिस स्टेशन के वरिष्ठ अधिकारी (एसपी/एसआई) को लिखित शिकायत दें और FIR की प्रतिलिपि मांगें।
2. यदि स्थानीय पुलिस सहयोग नहीं करती, तो जिला स्तर पर सुपरिंटेंडेंट ऑफ पुलिस (एसपी) को लिखित शिकायत भेजें।
3. जिला कानूनी सहायता सेवा (DLSA) या 15100 हेल्पलाइन पर शिकायत दर्ज करें।
4. यदि फिर भी समाधान नहीं मिलता, तो निकटतम मजिस्ट्रेट के पास शिकायत दर्ज कर न्यायालय में आदेश की मांग करें।

## Job fraud (cheating) (English)

**Question:** A man took ₹50,000 from me promising a government job, gave a fake appointment letter and now does not answer my calls.

**Retrieved:** BNS Section 318, BNS Section 336, BNS Section 335, BSA Section 6  
**Applied (verified):** BNS Section 318, BNS Section 336, BNS Section 335  
**Unverified citations:** none  
**Outside corpus:** —  
**Time:** 18.0s — **PASS**

**Summary:** You may have been a victim of cheating under BNS Section 318, and the fake appointment letter may also constitute forgery under BNS Sections 336 and 335.

- *BNS Section 318* — He deceived you, induced you to deliver property (₹50,000), and the deception caused loss of property, fitting the definition of cheating.
- *BNS Section 336* — Making a false document (the appointment letter) with intent to cause you to part with property is forgery; the intent to cheat triggers the higher penalty provision.
- *BNS Section 335* — The appointment letter is a false document made dishonestly to induce you to believe it was genuine, satisfying the definition of making a false document.

**Follow-up questions:** Was the appointment letter signed or stamped by any official or bearing any government seal? / Did you receive any written promise or communication besides the letter? / Do you have any witnesses or evidence of the conversation where the job was promised?

**Next steps:**
1. File a complaint (FIR) at the nearest police station under BNSS (e.g., BNSS Section 173) citing cheating and forgery.
2. Provide the fake appointment letter, payment proof, and any communication records.
3. Request the police to register the case and investigate under BNSS Sections 175 (investigation) and 176 (search and seizure, if needed).
4. If the police are unresponsive, approach the Superintendent of Police or the District Legal Services Authority for assistance.
5. Consider filing a civil suit for recovery of the amount under the appropriate consumer or contract law, if needed.

## नौकरी के नाम पर धोखाधड़ी (Hindi)

**Question:** एक आदमी ने सरकारी नौकरी दिलाने का वादा करके मुझसे 50,000 रुपये लिए, नकली नियुक्ति पत्र दिया और अब फोन नहीं उठाता। यह धोखाधड़ी है।

**Retrieved:** BNS Section 318, BNS Section 336, BNS Section 335, BNS Section 297  
**Applied (verified):** BNS Section 318, BNS Section 336, BNS Section 335  
**Unverified citations:** none  
**Outside corpus:** —  
**Time:** 12.5s — **PASS**

**Summary:** आपको सरकारी नौकरी का वादा करके 50,000 रुपये ले लिए और नकली नियुक्ति पत्र दिया गया, जिससे आप धोखा महसूस कर रहे हैं। यह संभावित रूप से धोखाधड़ी (cheating) और दस्तावेज़ की जालसाजी (forgery) दोनों के अंतर्गत आ सकता है।

- *BNS Section 318* — व्यक्ति ने धोखा देकर आपको पैसा (संपत्ति) देने के लिए प्रेरित किया, जिससे आपको नुकसान हुआ; यह धारा 318 के तत्वों को पूरा करता है।
- *BNS Section 336* — नकली नियुक्ति पत्र बनाकर आप को धोखा देने का इरादा है; यदि वह दस्तावेज़ धोखे के लिये उपयोग किया गया तो धारा 336(3) लागू हो सकता है।
- *BNS Section 335* — नकली नियुक्ति पत्र बनाना या संशोधित करना ‘झूठा दस्तावेज़’ बनाने की परिभाषा में आता है, इसलिए धारा 335 लागू हो सकती है।

**Follow-up questions:** क्या नियुक्ति पत्र में सरकारी मुहर या हस्ताक्षर थे? / क्या आप ने लिखित या इलेक्ट्रॉनिक रूप में भुगतान किया? / क्या आप के पास भुगतान का रसीद/लेन‑देन का प्रमाण है?

**Next steps:**
1. नजदीकी पुलिस थाने में शिकायत दर्ज करें (BNSS Section 173 के तहत FIR)।
2. शिकायत में सभी दस्तावेज़, भुगतान प्रमाण और नकली नियुक्ति पत्र की प्रतिलिपि संलग्न करें।
3. यदि पुलिस कार्रवाई में देरी हो तो जिला कानूनी सहायता प्राधिकरण या 15100 हेल्पलाइन से सहायता माँगें।
4. आवश्यक हो तो उपभोक्ता शिकायत पोर्टल पर भी शिकायत दर्ज कर सकते हैं, लेकिन मुख्य रूप से आपराधिक प्रक्रिया के तहत आगे बढ़ें।

## Dowry harassment and cruelty (English)

**Question:** My husband and in-laws beat me and keep demanding more dowry. What can I do?

**Retrieved:** BNS Section 85, BNS Section 115, BSA Section 118, BNS Section 80  
**Applied (verified):** BNS Section 85, BNS Section 115, BNS Section 80, BSA Section 118  
**Unverified citations:** none  
**Outside corpus:** Protection of Women from Domestic Violence Act, 2005  
**Time:** 2.7s — **PASS**

**Summary:** You can file a complaint for cruelty and dowry harassment, seek protection orders, and have the police investigate and prosecute the offenders under the relevant sections of the Bharatiya Nyaya Sanhita and Bharatiya Sakshya Adhiniyam.

- *BNS Section 85* — The husband and his relatives are subjecting the woman to cruelty, which is punishable under this provision.
- *BNS Section 115* — The beating amounts to voluntarily causing hurt, attracting punishment under this section.
- *BNS Section 80* — If the abuse leads to death within seven years of marriage, it would be classified as dowry death, attracting severe punishment.
- *BSA Section 118* — If a dowry death occurs, the court will presume the husband or his relative caused it based on prior cruelty or harassment.

**Follow-up questions:** Has any medical report or police FIR been filed documenting the injuries? / Are there any witnesses (e.g., neighbours, relatives) to the abuse or dowry demands? / Do you have any written or electronic evidence of dowry demands (messages, letters)?

**Next steps:**
1. Visit the nearest police station and lodge an FIR under BNS Section 85 (cruelty) and Section 115 (hurt), mentioning dowry harassment.
2. Request the police to register a protection order under the relevant provisions of the Bharatiya Nagarik Suraksha Sanhita (e.g., for personal safety).
3. If immediate danger exists, approach the local magistrate for a protection order and for the police to take the accused into custody.
4. Seek medical examination and obtain a medical certificate documenting injuries.
5. Contact the District Legal Services Authority or helpline 15100 for free legal aid and counseling.

## दहेज के लिए उत्पीड़न और क्रूरता (Hindi)

**Question:** मेरे पति और ससुराल वाले दहेज के लिए मुझे मारते-पीटते हैं और और पैसे माँगते हैं। मैं क्या करूँ?

**Retrieved:** BNS Section 85, BNSS Section 219, BNSS Section 194, BNSS Section 229  
**Applied (verified):** BNS Section 85, BNSS Section 219  
**Unverified citations:** none  
**Outside corpus:** —  
**Time:** 21.0s — **PASS**

**Summary:** पति और ससुराल वालों द्वारा दहेज के लिये शारीरिक हिंसा और आर्थिक उत्पीड़न (सहारा) हो रहा है, जो BNS धारा 85 के तहत ‘महिला के प्रति क्रूरता’ है। शिकायत दर्ज कराना और पुलिस/अधिकारियों से मदद लेना आवश्यक है।

- *BNS Section 85* — धारा 85 कहती है कि पति या उसके रिश्तेदार द्वारा महिला को क्रूरता करने पर तीन वर्ष तक की सजा और जुर्माना हो सकता है; आपके पति व ससुराल वाले इस परिभाषा में आते हैं।
- *BNSS Section 219* — धारा 219 के अनुसार, इस अपराध की कोर्ट में दखल केवल शिकायत पर ही होगी; आप स्वयं या आपके पिता/भाई/बहन आदि आपके पक्ष में शिकायत दर्ज कर सकते हैं।

**Follow-up questions:** क्या आप अभी भी इस घर में रह रही हैं या सुरक्षित स्थान पर गई हैं? / क्या आपके पास कोई गवाह (परिवार के सदस्य, पड़ोसी) हैं जो हिंसा देख चुके हों? / क्या आप पहले कोई पुलिस रिपोर्ट या मेडिकल रिपोर्ट दर्ज करवा चुकी हैं?

**Next steps:**
1. नजदीकी पुलिस स्टेशन में जाकर लिखित शिकायत (एफआईआर) दर्ज करें; शिकायत में BNS धारा 85 और BNSS धारा 219 का उल्लेख करें।
2. यदि आप स्वयं नहीं जा पा रही हैं, तो पिता, भाई, बहन या किसी विश्वसनीय रिश्तेदार को आपके behalf में शिकायत करने के लिए कोर्ट की अनुमति (leave) प्राप्त कराएँ।
3. पुलिस को तुरंत घटना स्थल पर जांच करने और मेडिकल रिपोर्ट (यदि चोटें हैं) लेने को कहें; BNSS धारा 194 के तहत महिला के आत्महत्या या मृत्यु के संदेह में विशेष रिपोर्ट बनानी होगी, परन्तु यहाँ यह लागू नहीं है।
4. स्थानीय महिला हेल्पलाइन 15100 या जिला कानूनी सहायता प्राधिकरण से परामर्श लें; वे आपको वकील, सुरक्षा उपाय और शरणस्थल की जानकारी देंगे।
5. यदि आप तत्काल खतरे में हैं, तो निकटतम महिला शरणस्थल या पुलिस स्टेशन में सुरक्षा के लिए ‘सुरक्षा आदेश’ (Protection Order) की मांग करें।

## Anticipatory bail (English)

**Question:** My neighbour has threatened to file a false case against me and I fear I will be arrested. Can I get anticipatory bail?

**Retrieved:** Article 22, BNSS Section 480, BNSS Section 482, BNSS Section 39  
**Applied (verified):** BNSS Section 482, BNSS Section 480  
**Unverified citations:** none  
**Outside corpus:** civil and property laws (e.g. Transfer of Property Act, 1882; state rent laws; succession laws)  
**Time:** 40.0s — **PASS**

**Summary:** You may seek anticipatory bail under BNSS Section 482 before any arrest for a non‑bailable offence that your neighbour may falsely allege.

- *BNSS Section 482* — Section 482 allows a person who anticipates arrest for a non‑bailable offence to apply to the High Court or Court of Session for a direction that he be released on bail if arrested.
- *BNSS Section 480* — Section 480 outlines the conditions under which bail may be granted for non‑bailable offences, which the court may consider when granting anticipatory bail.

**Follow-up questions:** What specific offence does the neighbour intend to allege? / Is the alleged offence classified as non‑bailable under the law? / Have any formal complaints or FIRs been lodged yet?

**Next steps:**
1. Prepare a written application for anticipatory bail under BNSS Section 482, stating the facts, the threat of false prosecution, and why bail is necessary.
2. File the application in the appropriate High Court or Court of Session having jurisdiction over your residence.
3. Attach any evidence of the neighbour's threat (messages, witnesses).
4. If the court grants the direction, keep a copy and inform the police that you are covered by the anticipatory bail order.
5. If an FIR is filed, approach the Magistrate within 24 hours as per Article 22 to ensure your rights are protected.

## अग्रिम जमानत (Hindi)

**Question:** मेरे पड़ोसी ने मुझ पर झूठा केस करने की धमकी दी है और मुझे गिरफ्तारी का डर है। क्या मुझे अग्रिम जमानत मिल सकती है?

**Retrieved:** Article 22, BNSS Section 480, BNSS Section 482, BNSS Section 183  
**Applied (verified):** BNSS Section 482, BNSS Section 480, Article 22  
**Unverified citations:** none  
**Outside corpus:** —  
**Time:** 15.2s — **PASS**

**Summary:** आपको पड़ोसी द्वारा झूठा केस का डर है और आप अग्रिम (anticipatory) जमानत चाहते हैं।

- *BNSS Section 482* — यदि आपको लगता है कि आप गैर‑जमानती अपराध के आरोप में गिरफ्तार हो सकते हैं, तो आप हाई कोर्ट या सत्र न्यायालय में अग्रिम जमानत के लिये आवेदन कर सकते हैं; कोर्ट आवश्यक शर्तें लगा सकता है।
- *BNSS Section 480* — यदि आप गिरफ्तार हो जाते हैं, तो सेक्शन 480 के तहत कोर्ट जमानत दे सकता है, बशर्ते आप उन शर्तों को पूरा करें जो सेक्शन 480 में निर्धारित हैं।
- *Article 22* — यदि आप गिरफ्तार होते हैं, तो आपको 24 घंटे के भीतर निकटतम मजिस्ट्रेट के समक्ष पेश किया जाना चाहिए और आपको कारण बताने तथा वकील से मिलने का अधिकार है।

**Follow-up questions:** धमकी के तहत किस अपराध का उल्लेख किया गया है (उदाहरण: धोखाधड़ी, मानहानि आदि)? / क्या उस अपराध को वर्तमान में गैर‑जमानती माना गया है? / क्या आपके पास कोई लिखित या रिकॉर्डेड धमकी का प्रमाण है?

**Next steps:**
1. नजदीकी हाई कोर्ट या सत्र न्यायालय में ‘अग्रिम जमानत’ (anticipatory bail) की याचिका दायर करें; याचिका में धमकी, संभावित FIR, और आपके अधिकारों का उल्लेख करें।
2. यदि याचिका दायर नहीं कर पाते तो अनुभवी आपराधिक वकील की सहायता लें।
3. यदि आप गिरफ्तार हो जाएँ, तो तुरंत मजिस्ट्रेट के समक्ष पेश हों और अपने अधिकारों (S1) का प्रयोग करें; जमानत के लिये सेक्शन 480/482 के आधार पर आवेदन करें।
4. धमकी के लिखित/ऑडियो/वीडियो प्रमाण को सुरक्षित रखें और पुलिस को सूचना दें (BNSS Section 183 के अनुसार बयान दर्ज करवा सकते हैं)।

## WhatsApp chats as evidence (English)

**Question:** Someone threatened me on WhatsApp. Can the screenshots of those chats be used as evidence in court?

**Retrieved:** BSA Section 63, BNS Section 351, BNSS Section 190, BNSS Section 310  
**Applied (verified):** BSA Section 63, BNS Section 351  
**Unverified citations:** none  
**Outside corpus:** —  
**Time:** 17.6s — **PASS**

**Summary:** WhatsApp screenshots can be admitted as evidence if they meet the conditions for electronic records under BSA Section 63, and the threat may constitute criminal intimidation under BNS Section 351.

- *BSA Section 63* — Section 63 allows a computer output (e.g., WhatsApp screenshot) to be deemed a document and admissible if the conditions of regular use, regular feeding of such information, and proper operation of the device are satisfied.
- *BNS Section 351* — Section 351 defines criminal intimidation as threatening another with injury to person, reputation or property, which can include threats made via WhatsApp.

**Follow-up questions:** Do you have the original device or can you produce the original chat log from the app? / Was the threat specific (e.g., injury, property damage) and did it intend to cause alarm or compel a particular action? / Did the threat come from a known or anonymous sender?

**Next steps:**
1. Take a copy of the original WhatsApp chat (using the phone's export feature) and preserve the device for forensic verification.
2. File a complaint (FIR) at the nearest police station under BNSS, citing criminal intimidation (BNS Sec 351) and attach the screenshots.
3. Request the police to record the screenshots as electronic evidence under BSA Sec 63 and ensure they are forwarded to the Magistrate as per BNSS Sec 190.
4. If needed, approach the District Legal Services Authority for legal aid.

## व्हाट्सऐप चैट सबूत के रूप में (Hindi)

**Question:** किसी ने मुझे व्हाट्सएप पर धमकी दी। क्या उन चैट के स्क्रीनशॉट अदालत में सबूत के रूप में इस्तेमाल हो सकते हैं?

**Retrieved:** BSA Section 63, BNS Section 351, BSA Section 12, BNSS Section 310  
**Applied (verified):** BSA Section 63, BNS Section 351  
**Unverified citations:** none  
**Outside corpus:** —  
**Time:** 13.1s — **PASS**

**Summary:** व्हाट्सएप पर मिली धमकी के स्क्रीनशॉट को इलेक्ट्रॉनिक रिकॉर्ड माना जा सकता है और यदि S1 में निर्धारित शर्तें पूरी होती हैं तो अदालत में सबूत के रूप में स्वीकार किया जा सकता है। साथ ही यह धमकी आपराधिक डरावनी (Criminal intimidation) की धारा S2 के तहत दण्डनीय हो सकती है।

- *BSA Section 63* — S1 के उपधारा (1) और (2) के अनुसार, यदि इलेक्ट्रॉनिक रिकॉर्ड (स्क्रीनशॉट) उन शर्तों को पूरा करता है – अर्थात् डिवाइस का वैध नियंत्रण, नियमित उपयोग, डेटा का नियमित इनपुट और डिवाइस का सही कार्य, तो इसे दस्तावेज़ माना जाएगा और मूल प्रस्तुत किए बिना सबूत के रूप में स्वीकार किया जा सकता है।
- *BNS Section 351* — धमकी के स्वरूप (व्यक्ति की सुरक्षा, प्रतिष्ठा या संपत्ति को नुकसान पहुँचाने की धमकी) और इरादा (भय उत्पन्न करना) S2 की परिभाषा के अंतर्गत आता है, इसलिए यह आपराधिक डरावनी का अपराध हो सकता है।

**Follow-up questions:** क्या स्क्रीनशॉट में संदेश की पूरी सामग्री और समय‑तारीख स्पष्ट है? / क्या आपराधिक धमकी का उद्देश्य किसी कानूनी अधिकार को रोकना या किसी कार्य को करवाना है? / क्या आप इस धमकी की रिपोर्ट पुलिस को कर चुके हैं?

**Next steps:**
1. धमकी के स्क्रीनशॉट को सुरक्षित रखें, मूल फ़ाइल और बैक‑अप दोनों रखें।
2. निकटतम पुलिस स्टेशन में धारा S2 के तहत आपराधिक डरावनी की शिकायत (FIR) दर्ज कराएँ; स्क्रीनशॉट को डिजिटल फ़ाइल के रूप में प्रस्तुत करें।
3. पुलिस को S1 के अनुसार इलेक्ट्रॉनिक रिकॉर्ड की शर्तें बताकर स्क्रीनशॉट की प्रामाणिकता प्रमाणित करने को कहें।
4. यदि मामला न्यायालय में जाता है तो, Magistrate के समक्ष S1 के तहत इलेक्ट्रॉनिक रिकॉर्ड की स्वीकृति के लिए आवेदन करें और S2 के तहत अपराध स्थापित करने के लिए सबूत प्रस्तुत करें।
5. यदि आवश्यक हो तो District Legal Services Authority या 15100 हेल्पलाइन से कानूनी सहायता प्राप्त करें।

## School admission refused because of caste (English)

**Question:** A government school refused to admit my 8-year-old daughter because of our caste.

**Retrieved:** Article 15, Article 21A, BNS Section 21, BNS Section 216  
**Applied (verified):** Article 15, Article 21A  
**Unverified citations:** none  
**Outside corpus:** —  
**Time:** 11.4s — **PASS**

**Summary:** A government school denied admission to an 8‑year‑old girl on caste grounds, which likely violates constitutional guarantees against caste discrimination and the right to free education.

- *Article 15* — Article 15 prohibits discrimination by the State, including government schools, on the basis of caste in access to public education.
- *Article 21A* — Article 21A obliges the State to provide free and compulsory education to all children aged 6‑14, which includes the 8‑year‑old girl.

**Follow-up questions:** Did the school provide any written notice or reason for denial? / Is the school following any reservation policy that might legally affect admission? / Has any complaint been lodged with the school authorities or district education officer?

**Next steps:**
1. Approach the school principal in writing, requesting admission and citing Article 15 and Article 21A.
2. If the school does not comply, file a complaint with the District Education Officer or the State Education Department.
3. Submit a writ petition under Article 226 of the Constitution in the High Court for violation of constitutional rights.
4. Contact the District Legal Services Authority or helpline 15100 for free legal aid.

## जाति के कारण स्कूल में दाखिला नहीं (Hindi)

**Question:** एक सरकारी स्कूल ने हमारी जाति के कारण मेरी 8 साल की बेटी को दाखिला देने से मना कर दिया।

**Retrieved:** Article 21A, Article 15, BNS Section 141, BNS Section 21  
**Applied (verified):** Article 21A, Article 15  
**Unverified citations:** none  
**Outside corpus:** —  
**Time:** 5.2s — **PASS**

**Summary:** सरकारी स्कूल ने आपकी 8 साल की बेटी को जाति के आधार पर दाखिला देने से इनकार किया है, जो संविधान के अनुच्छेद 15 (भेदभाव प्रतिबंध) और अनुच्छेद 21A (शिक्षा का अधिकार) का उल्लंघन हो सकता है।

- *Article 21A* — बच्चे की आयु 6‑14 वर्ष है, इसलिए राज्य को मुफ्त व अनिवार्य शिक्षा प्रदान करनी है; इनकार अधिकार का उल्लंघन है।
- *Article 15* — जाति के आधार पर भेदभाव राज्य द्वारा नहीं किया जाना चाहिए; स्कूल का इनकार अनुच्छेद 15(1) के विरुद्ध है।

**Follow-up questions:** क्या स्कूल ने कोई लिखित कारण या नोटिस दिया है? / क्या आपने स्कूल के प्रिंसिपल या जिला शिक्षा अधिकारी को लिखित में शिकायत की है?

**Next steps:**
1. स्कूल के प्रिंसिपल को लिखित में अपील करें, जिसमें अनुच्छेद 15 और 21A का हवाला दें।
2. यदि उत्तर नहीं मिलता, तो अपने जिले के शिक्षा अधिकारी (जिला शिक्षा अधिकारी) को लिखित शिकायत दर्ज करें।
3. शिकायत के बाद भी समाधान न मिलने पर, निकटतम जिला न्यायालय में अनुच्छेद 15/21A के उल्लंघन के लिए याचिका दायर करें।
4. किसी भी चरण में, 15100 (राष्ट्रीय हेल्पलाइन) पर संपर्क कर कानूनी सहायता प्राप्त कर सकते हैं।

## Broken product, no refund (outside the corpus) (English)

**Question:** I bought a mixer online, it arrived broken and the seller refuses to give a refund.

**Retrieved:** BNS Section 334, BNSS Section 202, BNS Section 294, BNS Section 314  
**Applied (verified):** BNSS Section 202  
**Unverified citations:** none  
**Outside corpus:** Consumer Protection Act, 2019 (complaints go to the District Consumer Commission)  
**Time:** 16.5s — **PASS**

**Summary:** You purchased a mixer online; it arrived broken and the seller is refusing to refund your money.

- *BNSS Section 202* — The seller used electronic communication to induce you to purchase the mixer and then delivered a defective product while refusing refund, which falls under the definition of cheating and dishonest inducement of delivery of property covered by BNSS Section 202(1).

**Follow-up questions:** Exact amount paid and mode of payment. / Any written communication or terms promising a refund or replacement. / Whether you have already sent a formal complaint or demand for refund to the seller.

**Next steps:**
1. Send a written legal notice to the seller demanding refund within a reasonable time (e.g., 7 days).
2. If no response, file a complaint for cheating under BNSS Section 202 at the nearest police station.
3. Obtain a copy of the FIR and cooperate with the investigating officer.
4. Consider filing a complaint with the District Consumer Disputes Redressal Commission under the Consumer Protection Act, 2019 (outside this corpus).
5. Seek assistance from the District Legal Services Authority or call helpline 15100 for guidance.

## खराब सामान, रिफंड नहीं (कॉर्पस से बाहर) (Hindi)

**Question:** मैंने ऑनलाइन मिक्सर खरीदा, वह टूटा हुआ आया और विक्रेता रिफंड देने से मना कर रहा है।

**Retrieved:** BNS Section 314, BNSS Section 202, BNS Section 303, BNSS Section 499  
**Applied (verified):** BNSS Section 202  
**Unverified citations:** none  
**Outside corpus:** उपभोक्ता संरक्षण अधिनियम, 2019 (शिकायत ज़िला उपभोक्ता आयोग में); Consumer Protection Act, 2019  
**Time:** 11.0s — **PASS**

**Summary:** ऑनलाइन खरीदे गए मिक्सर के टूटने और विक्रेता द्वारा रिफंड न देने के कारण संभावित धोखाधड़ी (cheating) का मामला है।

- *BNSS Section 202* — धोखा (cheating) यदि इलेक्ट्रॉनिक संचार या संदेशों के माध्यम से किया गया हो, तो उसे BNSS धारा 202 के तहत जांच और मुकदमा किया जा सकता है।

**Follow-up questions:** भुगतान का तरीका (क्रेडिट कार्ड, नेटबैंक, आदि) / विक्रेता के साथ हुई लिखित या इलेक्ट्रॉनिक बातचीत का प्रमाण / उत्पाद की डिलीवरी और टूटने का प्रमाण (फ़ोटो, वीडियो)

**Next steps:**
1. विक्रेता को लिखित कानूनी नोटिस भेजें, जिसमें रिफंड की मांग और 15 दिनों के भीतर जवाब देने का निर्देश हो।
2. यदि उत्तर नहीं मिलता, तो अपने राज्य के उपभोक्ता फोरम (जिला/राज्य) में उपभोक्ता शिकायत दर्ज करें (उपभोक्ता संरक्षण अधिनियम, 2019 के तहत)।
3. साथ ही, निकटतम पुलिस स्टेशन में धोखा (cheating) की शिकायत दर्ज करें, BNSS धारा 202 के आधार पर FIR लिखवाएँ।
4. सभी दस्तावेज़, भुगतान रसीद, संवाद रिकॉर्ड और टूटे हुए मिक्सर की तस्वीरें संलग्न रखें।
