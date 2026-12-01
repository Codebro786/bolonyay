# ⚖️ BoloNyay (बोलो न्याय) — आपकी बात, आपके अधिकार।

**Your voice. Your rights.** BoloNyay helps people in India understand their fundamental rights. You describe a real-life problem in plain English or Hindi, by typing or speaking. BoloNyay answers with the relevant Articles of the **Constitution of India**, a simple explanation, practical next steps, and the exact source passages it relied on.

> **Disclaimer:** BoloNyay gives legal *information* for educational purposes. It is not legal advice and does not replace a qualified advocate. In urgent situations (arrest, violence, safety), contact a lawyer or your District Legal Services Authority immediately.

**Site:** https://bolonyay.streamlit.app/

---

## BoloNyay 2.0 web app

A full website (React + FastAPI) on top of the same tested legal engine:

- **Ask**: describe a problem by typing or speaking (Hindi/English). The answer is streamed with live progress and laid out like a legal memo, with verified citations, the official text on demand, follow-up questions, next steps, Listen, Copy, Save as PDF and Share.
- **Explain a document**: upload an FIR, legal notice or court order (PDF/.txt). You get a plain-language summary, dates and deadlines, what to do, the laws it cites (verified), and a warning when it cites repealed IPC/CrPC sections.
- **Draft a letter**: a complaint to the SP when an FIR is refused (BNSS 173(4)), an RTI application (RTI s. 6), or a consumer complaint (CPA s. 35). Names, addresses and dates are inserted exactly as typed, and the letter prints or saves to PDF with correct Hindi shaping.
- **Browse the law**: all 1,701 provisions of the six laws, searchable with hybrid (meaning + keyword) search.
- Six laws: the Constitution, BNS, BNSS, BSA, the **RTI Act 2005** and the **Consumer Protection Act 2019**.

Run locally:

```bash
pip install -r requirements.txt
cd frontend && npm ci && npm run build && cd ..
uvicorn backend.server:app --port 8000
```

Then open http://localhost:8000. To deploy, see DEPLOYMENT.md, section "Web app (Docker / Hugging Face Spaces)". The Streamlit app (`app.py`) still works as before.

## Screenshots

| Home | Answer with sources | Hindi + voice |
| :---: | :---: | :---: |
| _screenshot placeholder_ | _screenshot placeholder_ | _screenshot placeholder_ |

<!-- Save images to docs/screenshots/ and replace the placeholders, e.g.
     ![Home](docs/screenshots/home.png) -->

---

## Features

- **Situational legal reasoning.** Describe what happened in your own words. BoloNyay:
  - extracts the facts and identifies the legal issues;
  - retrieves the applicable provisions and explains how each may apply;
  - asks follow-up questions for missing facts;
  - suggests lawful next steps;
  - keeps confirmed facts, assumptions and possible outcomes (never guaranteed) separate.
- **Grounded citations only.**
  - Each applied provision shows its Act, Article or Section, heading, a simple explanation, and the **verbatim official text**, kept separate from the explanation.
  - Every Article or Section named anywhere in an answer is checked against what was retrieved. Unverifiable ones are listed as such.
- **Honest coverage.** Questions about consumer, family, property, labour, RTI, cyber and other laws outside the four texts are answered with a clear "outside BoloNyay's verified laws" note naming the governing law.
- **Hindi and English.**
  - The language is detected for every question, including romanised Hindi.
  - Answers, every UI label, the error messages and the spoken audio follow the question's language.
- **Voice first.** A prominent microphone records the question, which is transcribed (Groq Whisper) and sent automatically. The answer is read aloud in the same language, and a player allows pause and replay. Recording and permission errors are explained in plain language.
- **Viva demo mode.** The sidebar lists 8 realistic scenarios, each in English and Hindi, that run live through the real pipeline. `scripts/demo_check.py` produces a verified report.
- **Mobile-friendly design.** Devanagari typography, touch-sized buttons, 16 px inputs (no iOS zoom), and no horizontal scrolling at phone width.
- **Reliability.**
  - The prebuilt, fingerprint-validated legal index gives cold starts of about 36 s.
  - If the LLM is unavailable, the official provisions are still shown.
  - The test suite has 139 tests.

## Tech stack

| Layer | Technology |
| :--- | :--- |
| UI | Streamlit 1.41 |
| Orchestration | LangChain 0.2 + LangGraph |
| LLM | Groq `openai/gpt-oss-120b` (fallback `openai/gpt-oss-20b`), configurable via `GROQ_MODEL`; one structured call per question |
| Speech-to-text | Groq Whisper `whisper-large-v3` |
| Text-to-speech | gTTS |
| Embeddings | `intfloat/multilingual-e5-small` (CPU, English + Hindi) |
| Vector store | ChromaDB 0.5.23, prebuilt index committed in `index/` |
| Architecture | See [ARCHITECTURE.md](ARCHITECTURE.md) |

## Legal knowledge base

| Document | Edition | Official source |
| :--- | :--- | :--- |
| The Constitution of India | As on 10th September, 2026 | Legislative Department, Ministry of Law and Justice, [legislative.gov.in/constitution-of-india](https://legislative.gov.in/constitution-of-india/) |
| The Bharatiya Nyaya Sanhita, 2023 (BNS) — 358 Sections | As on the 6th October, 2025 | [India Code](https://indiacode.gov.in/act/4bb3e636-ed67-4731-8fb1-7ebfd83e1584) |
| The Bharatiya Nagarik Suraksha Sanhita, 2023 (BNSS) — 531 Sections | As on the 6th October, 2025 | [India Code](https://indiacode.gov.in/act/72592ac7-d084-4545-95d3-0c98dc49fac3) |
| The Bharatiya Sakshya Adhiniyam, 2023 (BSA) — 170 Sections | As on the 6th October, 2025 | [India Code](https://indiacode.gov.in/act/9e461245-2c13-4171-9d9d-267425c01e1d) |

- The source PDF is stored in `data/constitution.pdf`. Its metadata and SHA-256 checksum are in [`data/corpus.json`](data/corpus.json).
- The PDFs are parsed into 1,563 provisions (492 Articles, 12 Schedules and 1,059 Sections), each with its exact heading, Part or Chapter, and page, then embedded as about 5,900 citation-labelled chunks. The resulting index is **prebuilt and committed** in `index/` (~42 MB), with a manifest of every input (PDF checksums, embedding model, chunking, parser and ChromaDB versions). The app validates that manifest at startup and loads the index; it never rebuilds silently. See DEPLOYMENT.md, "Regenerating the legal index".
- Each chunk keeps its page number, title, edition and official source URL. These appear in the **Sources** panel.

## Project structure

```
.
├── app.py                         # Streamlit entrypoint
├── src/
│   ├── config.py                  # Secrets/env loading, repo-relative paths
│   ├── engine.py                  # Embeddings, ChromaDB index, LLM, Whisper STT
│   ├── agentic.py                 # LangGraph multi-agent workflow + evaluation
│   └── prompts.py                 # System and response prompts
├── ui/
│   ├── theme.py                   # CSS theme
│   ├── strings.py                 # English/Hindi UI strings
│   └── components.py              # Rendering helpers (escaped HTML)
├── index/                       # Prebuilt vector index + manifest (scripts/build_index.py)
├── scripts/build_index.py       # Rebuild or --check the prebuilt index
├── data/
│   ├── constitution.pdf           # Official corpus (see corpus.json)
│   ├── corpus.json                # Source URLs, edition, checksum
│   └── *.png                      # Images
├── .streamlit/
│   ├── config.toml                # Theme + server settings
│   └── secrets.toml.example       # Template; real secrets.toml is git-ignored
├── .env.example                   # Template for local development
├── requirements.txt               # Pinned dependencies (Python 3.11)
├── DEPLOYMENT.md                  # Step-by-step public deployment guide
└── README.md
```

## Run locally

Requires **Python 3.11** and a free [Groq API key](https://console.groq.com/keys).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then edit .env and paste your GROQ_API_KEY
streamlit run app.py
```

The first start downloads the embedding model (~470 MB) and loads the prebuilt index from `index/`. Later starts take a few seconds. If you change a PDF, parser, chunking or the embedding model, run `python scripts/build_index.py`. The app will tell you exactly what is out of date.

You can also put your credentials in `.streamlit/secrets.toml` (copy `secrets.toml.example`) instead of `.env`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest -m "not slow"     # parser, registry, citation checks (~20 s)
pytest                   # + retrieval recall and offline agent run (builds an index, ~2 min first time)
```

## Configuration

| Name | Required | Purpose |
| :--- | :--- | :--- |
| `GROQ_API_KEY` | Yes for LLM answers and voice input | Groq API key |
| `GROQ_MODEL` | No | Groq chat model (default `openai/gpt-oss-120b`; falls back to `GROQ_FALLBACK_MODEL`, default `openai/gpt-oss-20b`, on errors or rate limits) |
| `GROQ_MAX_TOKENS` | No | Max English answer tokens (default 1200). Hindi answers always get at least 2200, because Devanagari needs about 3× the tokens |
| `ENABLE_EVALUATION` | No | `true` shows the benchmark panel, which makes ~10 LLM calls per run. Leave off on a public site |
| `ALLOW_INDEX_REBUILD` | No | `true` shows a rebuild button if the index is missing or incompatible (emergency only) |
| `CHROMA_DIR` | No | Override where the generated index is stored |

The app reads these from environment variables, Streamlit secrets, or `.env`, in that order. No key is hardcoded.

## Deployment

See **[DEPLOYMENT.md](DEPLOYMENT.md)** for deploying to Streamlit Community Cloud with a public HTTPS URL.

## What BoloNyay does not cover

The four verified texts are the Constitution, BNS, BNSS and BSA. BoloNyay says clearly when a question needs another law, for example:
- the Consumer Protection Act 2019;
- family and personal laws;
- property and rent laws;
- labour codes;
- the RTI Act 2005;
- the IT Act 2000;
- the Domestic Violence Act 2005;
- the POCSO Act 2012;
- the Motor Vehicles Act 1988.

It names the governing law but does not cite its provisions. It also does not cover case law, the BNSS First Schedule (the offence classification table), or State laws.

## Viva demonstration

Open the sidebar (**🎓 Viva demo**) and run any scenario in English or Hindi:
- arrest without production before a Magistrate;
- FIR refused for theft;
- job fraud;
- dowry cruelty;
- anticipatory bail;
- WhatsApp evidence;
- school caste discrimination;
- a consumer dispute, which demonstrates the "outside the corpus" handling.

Before the viva, run `python scripts/demo_check.py` and review `docs/DEMO_REPORT.md`.

## Privacy

- Conversations live only in the browser session and are not stored by BoloNyay.
- Voice recordings are sent to Groq for transcription, questions and retrieved text are sent to Groq for the answer, and answers are sent to Google (gTTS) for speech.
- Do not enter information you do not want processed by these services.

## Credits and license


The Constitution of India text is published by the Government of India. Reproducing the text of enacted law is permitted under Section 52(1)(q) of the Indian Copyright Act, 1957.
