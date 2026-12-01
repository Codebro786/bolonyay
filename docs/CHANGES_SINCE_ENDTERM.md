# BoloNyay: changes after the 7th-semester end-term evaluation

This document lists what changed in BoloNyay between the end-term evaluation
(7th semester) and the start of the 8th semester. It is written for the
project guide, the evaluators and the YUKTI portal update.

Merged in pull request #1 (`claude/pensive-gates-738ui2` → `main`).

---

## 1. Problem found in the evaluation: Hindi answers failed

**What happened:** Asking a question in Hindi showed an error instead of an answer.

**Root cause (measured):** Hindi text in Devanagari needs about 3 times more AI
tokens than the same answer in English. The app limited every answer to
1,000 output tokens, so Hindi answers were cut off halfway (`finish_reason =
length`) and could not be read. Several Hindi questions in a row also hit the
Groq free tier's per-minute limit.

**Fix:**
- Each language now has its own token budget: English 1,200 and Hindi 2,200 (`src/engine.py`).
- An old `GROQ_MAX_TOKENS = "1000"` setting can no longer lower the Hindi budget.
- Rate-limited requests are retried automatically, and a backup model is used if the main one is busy.

**Result:** All 8 Hindi demo scenarios now finish correctly. Before the fix, they
used 520 to 1,000+ tokens and at least one was cut off.

---

## 2. Two new laws in the verified corpus

| Law | Source | Provisions |
|---|---|---|
| Right to Information Act, 2005 | India Code (official PDF) | 31 Sections |
| Consumer Protection Act, 2019 | India Code (official PDF) | 107 Sections |

- Total corpus: **6 laws, 1,701 provisions, 6,515 indexed chunks** (before: 4 laws, 1,563 provisions).
- RTI and consumer questions, which earlier said "outside BoloNyay's laws", are now answered with exact Sections, such as RTI s. 6, 7 and 19 and CPA s. 34 and 35.
- New demo scenarios: an unanswered RTI application, and UPI fraud (which shows the "outside the verified laws" path for the IT Act).
- The parser now repairs words split by the PDF text layer ("Req uest" → "Request").

---

## 3. Better search and citation accuracy

- **Hybrid retrieval:** BM25 keyword search (`src/bm25.py`) is combined with semantic search using reciprocal-rank fusion (`src/retrieval.py`). This catches exact legal terms such as "anticipatory bail" or "first appeal".
- **Bug fixed:** the topic keyword "fir" also matched "first", so RTI "first appeal" questions wrongly pulled in the FIR section.
- **Citations on real documents:**
  - Dotted abbreviations used on FIR forms ("B.N.S.S.") are recognised.
  - Hindi abbreviations (बीएनएस, बीएनएसएस, बीएसए) are recognised.
  - Section numbers next to the repealed IPC or CrPC are no longer read as BNS or BNSS numbers.

---

## 4. New professional website (BoloNyay 2.0)

The Streamlit interface was replaced by a full website. The Streamlit app still
works as a fallback.

- **Frontend:** React + TypeScript (Vite), in `frontend/`.
- **Backend:** a FastAPI web API in `backend/server.py` that reuses the same tested legal engine in `src/`.
- **Design:** a civic look in navy and ivory, with serif headings, full Hindi/English interface, dark mode, a phone layout, and print styles for saving as PDF.

### Pages
1. **Ask:** type or speak a problem. Answers stream with live progress, and each answer is laid out like a lawyer's memo:
   - verified citations, with the official text on demand;
   - follow-up questions with an "Answer" button;
   - numbered next steps;
   - Listen, Copy, Save as PDF and Share buttons.
2. **Explain a document (new feature):** upload an FIR, legal notice or court order as a PDF or text file. It shows:
   - a plain-language summary;
   - dates and deadlines;
   - what to do next;
   - the laws the document cites, verified against the corpus;
   - a warning when the document cites repealed IPC or CrPC sections.
3. **Draft a letter (new feature):** formal letters in English or Hindi, ready to print:
   - a complaint to the Superintendent of Police when an FIR is refused (BNSS s. 173(4));
   - an RTI application (RTI s. 6);
   - a consumer complaint to the District Commission (CPA s. 35).

   The AI writes only the subject and the body. Names, addresses and dates are inserted exactly as the user types them.
4. **Browse the law (new feature):** all 1,701 provisions, grouped by Part or Chapter, with search and the verbatim official text.
5. **About:** how an answer is made, the laws covered, and the limits.

### Safety and privacy
- Each visitor has fair-use limits (questions, documents and letters per minute) to protect the free Groq quota.
- Uploaded files are read in memory only and are never stored.

---

## 5. Deployment and testing

- **Deployment:** a `Dockerfile` builds the website and the API into one image for Hugging Face Spaces or any Docker host. See `DEPLOYMENT.md`.
- **Tests:** **173 automated tests pass** (139 at the end-term), including 11 new web-API tests that use a scripted AI model.
- **Browser checks:** desktop, 390 px phone width, Hindi, dark mode, and end-to-end flows (a Hindi answer, a document explanation and a consumer letter).

---

## 6. Files added or changed (main ones)

| Area | Files |
|---|---|
| Hindi fix | `src/engine.py`, `src/agentic.py` |
| New laws | `data/rti_2005.pdf`, `data/cpa_2019.pdf`, `data/corpus.json`, `index/` (rebuilt) |
| Search and citations | `src/bm25.py` (new), `src/retrieval.py`, `src/citations.py`, `src/topic_hints.py`, `src/coverage.py` |
| Document explainer | `src/documents.py` (new) |
| Letter drafter | `src/drafting.py` (new), `src/llm_json.py` (new) |
| Web API | `backend/server.py` (new) |
| Website | `frontend/` (new) |
| Deployment and docs | `Dockerfile`, `README.md`, `DEPLOYMENT.md`, `CHANGELOG.md` |
| Tests | `tests/test_api.py` (new), updated corpus and coverage tests |

---

## 7. Voice fix: Hindi speech with the site set to English (1 Dec 2026)

**Problem (found on the live site):** with the language switch on English (the default),
speaking Hindi produced unrelated English text. Whisper was forced to the UI language,
so it "translated" the speech and echoed its own prompt ("Indian legal language…"),
and the answer was useless.

**Fix (`src/engine.py`, `transcribe_audio`):** Whisper first detects the spoken language.
Hindi (or Hindi that Whisper labels Urdu) is transcribed again with `language="hi"` so the
text is in Devanagari. The UI language is only a tie-breaker when detection fails.

**Verified with real speech audio:** Hindi speech and English speech, each with the UI set to
Hindi and to English. All four combinations now give the correct text.

---

## 8. Redesign: Apple-style monochrome, AMOLED black, Liquid Glass (1 Dec 2026)

**Why:** the earlier look (navy and ivory with serif headings, and the original green Streamlit
theme) still read as a generic AI-made page. The new rules are written down in `CLAUDE.md`
("UI rules") so every future change follows them.

- **Colours:** light canvas `#F5F5F7`. Dark mode is **pure black `#000000`**, so AMOLED phone
  screens switch those pixels off (better contrast, less battery). One accent colour, system
  blue `#007AFF` (`#0A84FF` in dark mode). No purple, indigo or violet anywhere.
- **Liquid Glass** (`backdrop-filter: blur(24px) saturate(180%)`, translucent fill, specular rim)
  only on floating chrome: the header, the prompt bar, the language pill and the phone tab bar.
  Answers and official legal text stay on solid cards so they are easy to read.
- **Type:** the system font (SF Pro on Apple devices), with Noto Sans Devanagari for Hindi on
  Android and Windows. Display text tracked at -0.02em; every tap target at least 44 px.
- **Motion (React site):** `motion` (Framer Motion) with one spring (stiffness 380, damping 30,
  mass 0.8) for message arrivals, the official-text reveal and the nav and segmented-control
  indicators. The Speak button morphs into the voice bar with a live waveform (`layoutId`).
  Reduced-motion settings are respected.
- **Streamlit app** (`ui/theme.py` rewritten on the same tokens): glass header pill, glass chat
  bar, blue user bubbles, solid answer cards, a segmented language switch, and the toolbar kept
  on one row on phones. The emoji icons were removed.
- **Tooling:**
  - Anthropic's `frontend-design` skill is installed in `.claude/skills/`.
  - A `PostToolUse` hook (`.claude/hooks/no-ai-slop.mjs`, set up in `.claude/settings.json`)
    rejects any UI file containing `purple-`, `indigo-`, `violet-`, `fuchsia-` or `bg-clip-text`.
- **Checks:** all 173 tests pass (two theme tests updated for the new labels and colours). The
  React build is clean, and every frontend file passes the hook. Screenshots were checked in
  light and dark mode, at desktop and 390 px phone width, with a live Hindi answer, and with no
  horizontal scrolling.

---

## 9. README screenshots and welcome text (1 Dec 2026)

- The README now has real screenshots, on laptop and phone, in light mode and AMOLED-black
  dark mode, including a live Hindi answer. Earlier it only had placeholders. The images are
  in `docs/screenshots/`.
- The Streamlit welcome text and the "Covers" line (English and Hindi) now list all six laws.
  They still said four after the RTI and Consumer Protection Acts were added.

---

## 10. Microphone in the chat bar, dark-mode legibility (1 Dec 2026)

**Problem (reported by the user):** in dark mode the microphone icon and some text could
barely be seen, and the microphone sat in a separate panel far from where you type.

**Why:** Streamlit draws its own widgets (the recorder, the chat placeholder, captions) with
its light-theme colours, so on the pure-black theme they became dark-on-black.

**Fix (`app.py`, `ui/theme.py`):**
- The separate "Speak your problem" panel is gone. The microphone is now a **56 px round
  button next to the chat box** in the bottom bar, with a 28 px icon. It is blue when idle
  and turns red with a stop icon while recording. The question is sent automatically after
  you stop.
- Dark-mode colours were set explicitly for the chat placeholder, captions, spinners, alerts,
  chat avatars, expander arrows and buttons.
- A solid fade behind the bottom bar stops the page text from showing through the chat box.
- Voice errors and the microphone-permission hint now appear above the chat bar, only when
  they are needed.

**Checked:** laptop and 390 px phone in dark mode, including a real recording (fake
microphone playing Hindi speech) through to the Hindi answer. All 173 tests pass (two app
tests now check the chat bar instead of the old panel title).

---

## Still pending for the 8th semester (always the last section)

- Host the new website publicly (Hugging Face Spaces) and update the YUKTI entry with its link.
- Read photos and scanned documents (OCR); only text-based PDFs work now.
- Add more laws: the IT Act 2000, the Domestic Violence Act 2005, and labour codes.
- Add case law (Supreme Court judgments).
- Test voice input on real phones.
