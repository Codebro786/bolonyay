# Viva day guide — BoloNyay 1.0

## 30 minutes before
1. Open the live link (or run `streamlit run app.py` locally) and wait for the first page; a sleeping cloud app needs ~1 minute to wake.
2. Ask one question so the model and audio are warm.
3. Have the local laptop copy ready as a backup (microphone works on `http://localhost:8501`).
4. Phone: open the link in Chrome/Safari (not inside WhatsApp), allow the microphone once.
5. **Pace the questions ~30 seconds apart.** The free Groq key allows ~8,000 tokens/minute (≈ 2 full answers per minute); rapid-fire questions slow down to 15–40 s. Talk through each answer before asking the next.

## Suggested 8-minute demonstration
| # | Show | How | Talking point |
|---|---|---|---|
| 1 | Welcome screen, Hindi toggle | Switch **English ↔ हिन्दी** | Every label, error and answer is bilingual; Devanagari typography |
| 2 | Situational reasoning (English) | Sidebar → **Arrest without production** → ▶ English | Facts → issues → *Article 22, BNSS 58/47* → follow-up questions → next steps → outcomes "not guaranteed" |
| 3 | Grounding | Open **Official text** on a provision card; open **All retrieved provisions** | Explanation is written by the AI; the official text is shown verbatim from the Government PDF with page and source link |
| 4 | Voice in Hindi | Tap the mic, say: *"मेरा फोन चोरी हो गया और थाने ने एफआईआर लिखने से मना कर दिया"* | Whisper transcription → automatic answer in Hindi → spoken reply (BNS 303, BNSS 173) |
| 5 | Follow-up | Answer one of the ❓ questions by typing | The follow-up is combined with the earlier story |
| 6 | Honesty about coverage | Sidebar → **Broken product, no refund** | No provision is forced; names the Consumer Protection Act 2019 as outside the corpus |
| 7 | Under the hood | **How BoloNyay reached this answer** expander | LangGraph agents, retrieval method per provision (exact / topic / semantic), citation checker |

## Key numbers
- Corpus: Constitution (492 Articles, 12 Schedules), BNS 358, BNSS 531, BSA 170 Sections = 1,563 provisions, 5,866 chunks.
- Prebuilt, fingerprint-validated index (42.5 MB); cold start ~36 s.
- 139 automated tests; 16/16 live demo runs passed (English + Hindi), recorded in `docs/DEMO_REPORT.md`.
- Model: `openai/gpt-oss-120b` on Groq, automatic fallback to `openai/gpt-oss-20b`.

## Likely questions
- **How do you stop hallucinated sections?** The model may cite only retrieved evidence labels `[S1…]`; every Article/Section in the answer is checked against the corpus; non-existent ones are listed under "Could not be verified".
- **Why not IPC/CrPC?** They were replaced by BNS/BNSS/BSA from 1 July 2024; the prompt warns the model about renumbering.
- **Hindi statute text?** India Code's Hindi editions are scanned images, so the official text is shown in English while explanations are in Hindi.
- **Limitations:** four texts only; no case law; BNSS First Schedule not parsed; Groq free-tier limits.

## If something goes wrong
| Symptom | Do this |
|---|---|
| "Model busy" notice | Wait 30–60 s and ask again; official provisions are still shown |
| Microphone blocked | Show typing instead; explain HTTPS/permission handling |
| Cloud app error | Switch to the local laptop copy |
