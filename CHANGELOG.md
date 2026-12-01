# Changelog

## 2.0.0
- Fixed: Hindi answers failed (cut off at the 1,000-token limit); per-language budgets and retries.
- New React + FastAPI website: Ask (streamed), Explain a document, Draft a letter, Browse the law; bilingual; dark mode; print to PDF.
- Added the RTI Act 2005 and the Consumer Protection Act 2019 (1,701 provisions).
- Hybrid BM25 + semantic retrieval; better citation detection (B.N.S.S., Hindi abbreviations, IPC numbers).

## [1.0.0] — 2026-11-14 (not yet released)

### Added
- **Situational legal reasoning** (`src/reasoning.py`): one structured LLM call returns facts, assumptions, issues, how each retrieved provision applies, missing facts (follow-up questions), next steps, possible outcomes, related provisions and areas outside the corpus. Every citation is validated; official text is always rendered verbatim from the corpus.
- Follow-up conversations: the next message after BoloNyay asks questions is combined with the earlier narrative.
- `src/coverage.py`: bilingual "outside BoloNyay's verified laws" notes (consumer, family, property, labour, RTI, cyber, domestic violence, POCSO, motor vehicles).
- `src/language.py`: per-question Hindi/English detection (including romanised Hindi); answers and speech follow the question.
- Voice-first UI: prominent microphone, automatic send after transcription, spoken answer in the same language with replay, translated recording errors, recorder reset (`ui/voice.py`).
- New frontend: brand header, welcome hero, structured answer cards (explanation vs official text), follow-up box, translated progress steps, mobile rules (`ui/components.py`, `ui/theme.py`, `ui/strings.py`).
- Viva demo: 8 live scenarios in English and Hindi (`src/demo.py`, sidebar) and `scripts/demo_check.py` → `docs/DEMO_REPORT.md`.
- `ARCHITECTURE.md`.
- Tests: language, coverage, voice, reasoning, 16 bilingual scenario retrievals, full pipeline with a scripted LLM, LLM-failure fallback, app startup and interaction (AppTest).

### Changed
- Default model is now `openai/gpt-oss-120b` with automatic fallback to `openai/gpt-oss-20b`. The previous default, `llama-3.3-70b-versatile`, is not available on the project's Groq key, and `qwen/qwen3.8-27b` was throttled (20–110 s answers, one timeout in 16 live runs).
- A real provision named in the advice but not retrieved (e.g. BNSS Section 173 for an FIR) is shown with its official heading instead of being flagged. Only citations that do not exist are flagged.
- The LLM prompt warns that BNS/BNSS/BSA renumbered the IPC/CrPC/Evidence Act (it had suggested CrPC numbers 154/156 for FIR/investigation).
- Topic hints extended (job fraud, forgery, Hindi spellings of WhatsApp/screenshot …).
- Greeting and out-of-scope replies are bilingual.

### Fixed
- The Devanagari share counted vowel signs as extra letters (could exceed 100%).

- **Prebuilt legal index** committed in `index/` (42.5 MB; largest file 31.1 MB). Its manifest records source PDF SHA-256s, embedding model, chunking, parser version, HNSW settings, `chromadb` / `chroma-hnswlib` versions, index schema version and per-source counts.
- `scripts/build_index.py` to rebuild (in a clean temporary folder, with deterministic chunk IDs) or `--check` the index.
- Startup validates the index fingerprint and loads it. A missing or incompatible index shows the exact reason in the app instead of silently rebuilding. Rebuilding is opt-in (`ALLOW_INDEX_REBUILD`).
- `.gitattributes` keeps index files and PDFs byte-exact; `chroma-hnswlib==0.7.6` pinned.
- **BNS, BNSS and BSA (2023)** from India Code (updated text "As on the 6th October, 2025"), with an `india_code_act` parser. All 358 / 531 / 170 Sections parse verbatim with Chapters and pages. Manifest records the India Code item, bitstream and stored MD5, and the SHA-256 of each file as downloaded (India Code adds a watermark on download).
- Section references in queries and answers: "Section 35 BNSS", "BNS 103", "धारा 303 भारतीय न्याय संहिता". A Section number without an Act returns every Act's Section with that number. The citation checker verifies Sections as well as Articles.
- Topic hints for common criminal-law situations (FIR, arrest, bail, theft, cheating, cruelty/dowry, electronic evidence …), each pointing at a Section whose heading was checked against the official text.
- `GROQ_MAX_TOKENS` setting (default 1000).
- Provision-level legal corpus (`src/corpus/`): source registry (`data/corpus.json` v2), Constitution parser, provision store and citation-carrying chunks. Parses all 492 Articles (28 marked omitted) and 12 Schedules with exact headings, Parts and PDF pages.
- `src/retrieval.py`: exact citation lookup (English "Article 21", Hindi "अनुच्छेद 21"), labelled topic matches, and semantic search grouped into complete provisions.
- `src/citations.py`: post-answer check flagging any Article the answer cites that was not retrieved.
- `src/topic_hints.py`: curated English/Hindi keywords that nominate Fundamental Rights provisions. Official text is always fetched from the PDF.
- `src/embeddings.py`: embedding model registry; default `intfloat/multilingual-e5-small`.
- Test suite (`pytest`, 76 tests; `pytest -m "not slow"` for the fast 49).
- `ROADMAP.md`, `CHANGELOG.md`, `requirements-dev.txt`, `pytest.ini`.

### Changed
- Agents now work on whole official provisions instead of 400-character fragments. Verification is based on retrieved provisions, and the LLM receives labelled evidence blocks (`[S1] Constitution of India, Article 22`).
- Sources panel shows the citation, heading, edition, match method, an official-source link and the "Official statutory text" label. Omitted provisions are badged.
- Chroma index uses cosine distance with wider HNSW search (the default missed Article 24 for a child-labour query).
- Index fingerprint now includes parser version, chunking, embedding model and HNSW settings.

### Fixed
- Evidence was sent to the LLM twice (system and user message). It is now sent once, roughly halving request size.
- Groq requests were rejected on tiers that cap output tokens per minute. `max_tokens` is now set explicitly.
- "Article 22 of the Constitution" was read as "Article 22OF".
- `255.—Heading .—` (stray dash after the number) in BNS is now parsed.
- Footnotes printed above the body text dropped Articles 65–69 and others. Footnotes are now detected by font size.
- Footnote digits fused to Article numbers ("132A." → 32A, "10." read as footnote "1" + "0").
- Repealed Articles (31, 32A, 380 …) are no longer merged into neighbouring Articles.

### Removed
- Hardcoded `ARTICLE_HINTS` and regex Article extraction from retrieved snippets in `src/agentic.py`.

## 2026-11-13 — Deployment preparation
- Streamlit secrets support, cloud-safe paths, one-time index build, pinned requirements, README and DEPLOYMENT.md.
- Fixed Hindi TTS (mis-encoded language key), startup crash without `secrets.toml`, and the misleading "no API key" fallback.
