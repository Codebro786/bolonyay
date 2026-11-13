# BoloNyay Roadmap

Legend: ✅ done · 🔄 in progress · ⏳ next · 💤 later · ⚠️ blocked

## Phase A — BoloNyay 1.0 (this semester)

| # | Task | Status |
|---|---|---|
| A1 | Provision-level corpus framework (registry, parsers, provision store, citation chunks) | ✅ 1,563 provisions from 4 sources |
| A2 | Verified citations: exact lookup, labelled retrieval, citation validation of every answer | ✅ Includes related-provision verification and invalid-`[S#]` rejection |
| A3 | BNS, BNSS, BSA from India Code | ✅ 1,059 Sections. Schedules not parsed |
| A4 | Statutory text vs simplified explanation | ✅ Separate cards: explanation, then verbatim official text |
| A5 | Situational reasoning: facts, issues, application, missing facts, next steps, outcomes; follow-ups | ✅ One structured LLM call; bilingual |
| A6 | Hindi/English: detection, answers, UI, errors, speech | ✅ Identical string keys enforced by tests |
| A7 | Voice-first experience | ✅ Prominent mic, auto-send, auto-play, replay, error handling. ☐ Real-phone checklist (DEPLOYMENT.md) |
| A8 | Polished mobile-friendly UI | ✅ Verified at 375 px |
| A9 | Viva demo mode (8 scenarios × 2 languages, live) + `scripts/demo_check.py` report | ✅ |
| A10 | Prebuilt, fingerprint-validated index; tests; deployment docs | ✅ ☐ First Streamlit Cloud (Linux) run |
| A11 | *Optional:* RTI Act 2005, Consumer Protection Act 2019 | 💤 Coverage notes already name them |

**Blocking public release:** written permission or licence confirmation from the original NyayaAI author (see README, Credits).

## Phase B — Next semester (extension points prepared, not implemented)

| Feature | Extension point |
|---|---|
| More Central and State laws | Add an entry to `data/corpus.json` (`kind`, `jurisdiction`, `parser`) and a parser in `src/corpus/parsers/` |
| Court judgments and case-law search | New `kind: "judgment"` + judgment parser producing `Provision`-like units (para-level); citation patterns in `src/citations.py` |
| Hybrid RAG and reranking | `ProvisionRetriever.search` in `src/retrieval.py`; add BM25 and cross-encoder strategies there; callers only see `Evidence` |
| Better or alternative embeddings | `src/embeddings.py` model registry (fingerprint triggers re-index) |
| Regional Indian languages | `ui/strings.py` + TTS/STT language maps; e5 embeddings are multilingual; topic hints per language |
| Legal document upload and summarisation | A user-upload parser producing provisions in a per-session store (never mixed into the official corpus) |
| Guided legal procedures and user accounts | Separate module; Streamlit auth / external store. Out of the RAG core |

## Known limitations
- BNSS Chapter V and BSA Chapter III headings are missing from the PDFs' text layer; affected Sections are labelled "Chapter IV–V (heading missing from PDF text)" rather than guessed.
- The Hindi editions on India Code are scanned images (17–76 MB); only the English texts are indexed. Hindi answers are generated from the English official text.
- Retrieval quality is measured on 22 scenarios (12 Constitution, 10 criminal law; all pass). This is a smoke test, not a benchmark.
- Topic hints cover common Fundamental Rights and criminal-law scenarios only (English, Hindi; romanised Hindi relies on semantic search). They nominate provisions, and the text is always fetched from the official PDF.
- Article 238 / Part VII is omitted in the official text and therefore has no provision entry.
- The prebuilt index was built and load-tested on Windows (fresh venv, clean clone). Loading on Streamlit Cloud (Linux) is not yet verified. If it fails, the app shows the exact error and does not rebuild.
- Groq free tiers allow few answers per minute; heavy use shows the official provisions with a "try again" notice.
- Voice auto-play depends on the browser's autoplay policy; the player is always shown as a fallback.
- The LLM may suggest "related" provisions whose numbers exist but are not relevant. Their real headings are shown so the mismatch is visible.
