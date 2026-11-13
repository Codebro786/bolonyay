# BoloNyay architecture

BoloNyay (बोलो न्याय) is a Streamlit app that answers real-life legal situations in Hindi or English.
Every answer is grounded in four verified official texts: the Constitution of India, the BNS, the BNSS and the BSA.

```
 Voice (mic) ──► Groq Whisper ──► text ─┐
 Typed text ────────────────────────────┤
                                        ▼
                      language detection (src/language.py)
                                        ▼
          LangGraph agent workflow (src/agentic.py)
   ┌──────────────┬───────────┬────────────────────┬──────────────┬──────────────────────────┐
   │ Orchestrator │ Planner   │ Retrieval          │ Analysis +   │ Reasoning & citation     │
   │ scope/greet  │           │ src/retrieval.py   │ Verification │ checker (src/reasoning)  │
   └──────────────┴───────────┴────────────────────┴──────────────┴──────────────────────────┘
                                        │ exact citation · topic hints · semantic search
                                        ▼
        Provision store + Chroma index (index/, validated at startup)
                                        ▲
        Parsers (src/corpus/parsers) ◄── official PDFs (data/, checksummed in corpus.json)
                                        ▼
          Structured answer ──► UI cards (ui/components.py) ──► gTTS speech (ui/voice.py)
```

## Modules

| Path | Responsibility |
|---|---|
| `app.py` | Streamlit page: language toggle, voice panel, chat, viva-demo sidebar, index-error page |
| `ui/strings.py` | Every user-visible string in English and Hindi (identical keys, enforced by tests) |
| `ui/components.py` | Escaped HTML rendering: structured answer, provision cards (explanation vs official text), sources, trace, progress |
| `ui/voice.py` | Recording validation, transcription wrapper (never raises), speech synthesis in the answer language |
| `ui/theme.py` | CSS: brand, Devanagari typography, mobile rules |
| `src/language.py` | Hindi/English detection (Devanagari ratio + romanised-Hindi words) |
| `src/agentic.py` | LangGraph workflow, progress events, bilingual greeting and out-of-scope replies |
| `src/retrieval.py` | `ProvisionRetriever`: exact citations → topic hints → semantic search; returns whole provisions (`Evidence`) |
| `src/topic_hints.py` | Curated English/Hindi keywords that nominate provisions; every target is checked by tests |
| `src/citations.py` | Finds "Article 21", "BNSS Section 58", "धारा 303 …" in text; shared by retrieval and answer checking |
| `src/reasoning.py` | Situational reasoning prompt, tolerant JSON parsing, citation validation, fallbacks, markdown/speech rendering |
| `src/coverage.py` | Areas of law not in the corpus (consumer, family, property, labour, RTI, cyber …), named in both languages |
| `src/demo.py` | Viva scenarios: questions and expected provisions only, never answers |
| `src/engine.py` | Embeddings, Chroma, LLM client, Whisper; index fingerprint, manifest, validated loading |
| `src/corpus/` | Source registry, parsers (Constitution, India Code Acts), provision store, chunking |
| `scripts/build_index.py` | Rebuild or `--check` the prebuilt index |
| `scripts/demo_check.py` | Live end-to-end run of every viva scenario → `docs/DEMO_REPORT.md` |

## Situational reasoning

1. **Understand.** The question's language is detected. For a follow-up answer (after BoloNyay asked for missing facts), the earlier narrative and the questions are prepended.
2. **Retrieve.** The retriever returns up to 5 complete official provisions, in this order:
   - exact citations in the question;
   - topic hints (everyday wording such as "FIR", "दहेज", "WhatsApp");
   - semantic matches (`intfloat/multilingual-e5-small`).
3. **Reason (one LLM call).** The model receives the provisions as `[S1]…[Sn]` and returns JSON:
   - `facts`, `assumptions` and `issues`;
   - `applicable`: which `[S#]` applies and why;
   - `missing_facts`, `next_steps` and `possible_outcomes`;
   - `related` and `not_covered`.

   One call keeps BoloNyay within Groq free-tier limits.
4. **Validate.**
   - Only real `[S#]` labels survive in `applicable`.
   - Every Article or Section named anywhere in the answer is checked against the retrieved evidence.
   - Each `related` provision is looked up in the corpus, and its real heading is shown.
   - Anything that cannot be verified is listed under "Could not be verified".
5. **Render.**
   - The explanation (written by the LLM, in the user's language) is shown separately from the official text, which is taken **verbatim** from the corpus and labelled "Official text (English)".
   - Missing facts appear as follow-up questions, and outcomes are labelled "not guaranteed".
   - Areas outside the corpus are named, with their governing law.
6. **Fallbacks.**
   - No API key, a rate limit or a model error: the retrieved official provisions are shown without generated text, with a bilingual notice.
   - Invalid JSON: the text is shown and its citations are still checked.

## Legal corpus and index

- `data/corpus.json` registers each official PDF with its SHA-256, official source URL and edition.
- Parsers turn PDFs into `Provision`s (Article, Section or Schedule) with exact headings, Part or Chapter, and pages:
  - 492 Articles and 12 Schedules;
  - 358 BNS Sections, 531 BNSS Sections and 170 BSA Sections.
- `index/` holds the prebuilt Chroma index and `provisions.json`, plus a manifest:
  - PDF hashes, embedding model, chunking, parser version, HNSW settings;
  - `chromadb` and `chroma-hnswlib` versions and the schema version.
- At startup the index is validated and copied to `chroma_db/`. A mismatch raises `IndexUnavailableError`, and the app shows the reason. Rebuilding is opt-in.

## Phase B extension points

| Feature | Where |
|---|---|
| More Central and State laws | Add the PDF and a `corpus.json` entry (+ a parser if the format differs); remove its `coverage.py` entry; rebuild the index |
| Judgments / case law | New `kind: "judgment"` parser producing paragraph-level provisions; citation patterns in `src/citations.py` |
| Hybrid search and reranking | `ProvisionRetriever.search` (callers only see `Evidence`) |
| Regional languages | `src/language.py`, `ui/strings.py`, `HEADINGS` in `src/reasoning.py`, TTS/STT codes in `ui/voice.py` |
| Document upload | A per-session parser and store, never mixed into the official index |
| Accounts and guided procedures | Separate module; out of the RAG core |
