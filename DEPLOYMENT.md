# Deploying BoloNyay to the public internet

This guide publishes BoloNyay at a public HTTPS address like `https://<name>.streamlit.app`, which works on phones and desktops. It uses **GitHub** for the code and **Streamlit Community Cloud** (free) for hosting.

Nothing here happens automatically. You run every step yourself.

---

## 0. Before you start

- A GitHub account.
- A Groq API key from <https://console.groq.com/keys>.
- This project working locally (`streamlit run app.py`).

> **Licensing check:** this code is derived from NyayaAI by Pranali Patil (`github.com/krishn0/NyayaAI`), which has **no license file**. Before you make your repository or app public, get the original author's permission or confirm the license terms. Keep the credit in `README.md`.

---

## 1. Create your GitHub repository

The local checkout's `origin` still points to the original author's repository (`krishn0/NyayaAI`). **Do not push there.** Create your own:

1. Go to <https://github.com/new>.
2. Name it, for example `bolonyay`.
3. Choose **Private** for now. Community Cloud can deploy from a private repository. You can make it public later.
4. Do **not** tick "Add a README", ".gitignore" or "license", since the project already has them.
5. Click **Create repository** and copy its URL.

## 2. Upload the project safely

Run these from the project folder.

**a. Confirm that no secrets will be uploaded.** None of `.env`, `.streamlit/secrets.toml`, `.venv*/` or `chroma_db/` may appear in the output:

```bash
git status --short
```

```bash
git check-ignore -v .env .streamlit/secrets.toml chroma_db
```

Each of those paths should be listed as ignored. If `git status` ever shows `.env` or `secrets.toml`, **stop and do not commit**.

**b. Point the repository at your new GitHub repo.** This keeps the original as `upstream`:

```bash
git remote rename origin upstream
```

```bash
git remote add origin https://github.com/<your-username>/bolonyay.git
```

**c. Commit and push:**

```bash
git add -A
```

```bash
git status --short
```

Review that list once more, then:

```bash
git commit -m "Prepare BoloNyay for Streamlit Community Cloud"
```

```bash
git push -u origin main
```

The upload is about 10 MB. Most of it is the 3.3 MB Constitution PDF and two images.

## 3. Connect GitHub to Streamlit Community Cloud

1. Open <https://share.streamlit.io> and **Continue with GitHub**.
2. Authorize Streamlit. If your repository is private, allow access to private repositories when asked.

## 4. Create the app and choose `app.py`

1. Click **Create app**, then **Deploy a public app from GitHub** (or "Yup, I have an app").
2. Fill in:
   - **Repository:** `<your-username>/bolonyay`
   - **Branch:** `main`
   - **Main file path:** `app.py`
   - **App URL:** choose a subdomain, for example `bolonyay`. This becomes `https://bolonyay.streamlit.app`.
3. Open **Advanced settings**.
   - **Python version: 3.11**. The dependencies are pinned and tested for 3.11. Changing it later requires deleting and redeploying the app.

## 5. Add `GROQ_API_KEY` and `GROQ_MODEL` as secrets

In the same **Advanced settings** dialog, or later under **App → ⋮ → Settings → Secrets**, paste:

```toml
GROQ_API_KEY = "your-real-groq-key"
GROQ_MODEL = "openai/gpt-oss-120b"
```

- Use TOML format, with values in quotes.
- Secrets are stored encrypted by Streamlit and never appear in your repository.
- The app reads them through `st.secrets` (see `src/config.py`) and never displays them.
- Leave `ENABLE_EVALUATION` unset on the public site.

## 6. Deploy and get your public URL

Click **Deploy**. On the first deploy, expect the following:

| Phase | Typical duration |
| :--- | :--- |
| Installing dependencies (CPU PyTorch, LangChain, ChromaDB…) | 3–8 min |
| First page load: download the embedding model (~470 MB) and load the prebuilt legal index from `index/` (no rebuild) | **~36 s** cold (measured in a fresh venv with an empty model cache; the cloud's CPU and network speed may differ), **~8 s** warm |
| Every later visit while the app is awake | a few seconds |

During the first load, the page shows *"Loading the legal knowledge base…"*. If it instead shows *"BoloNyay's legal index is missing or does not match"*, see **Regenerating the legal index** below.

Your public URL is the one shown in the browser, `https://<subdomain>.streamlit.app`. It uses HTTPS, which browsers require for microphone access.

**Visibility:** under **App → Settings → Sharing**, set "Who can view this app" to **Everyone** to make it public. Do this only once you are ready.

## 7. Updating the live app

Every push to the `main` branch redeploys the app automatically:

```bash
git add -A
```

```bash
git commit -m "Describe your change"
```

```bash
git push
```

- Code or UI changes: the app picks them up within a minute or two.
- `requirements.txt` changes: dependencies are reinstalled, which takes a few minutes.
- Changing a legal PDF, `data/corpus.json`, a parser, chunking, the embedding model or the `chromadb` / `chroma-hnswlib` versions: **regenerate the index before pushing** (next section). The app will not rebuild it by itself.

## Regenerating the legal index

The vector index is prebuilt and committed in `index/` (about 42 MB; the largest file is about 31 MB, under GitHub's 100 MB limit). On startup the app copies it into a writable folder (`chroma_db/`, git-ignored). It then checks the fingerprint in `index/index_fingerprint.json` against the current code and corpus, and loads the index. **It never starts a rebuild on its own.** A full build takes about 4 minutes on a 12-core PC and an estimated 15–25 minutes on Streamlit Cloud.

The manifest (`index/index_fingerprint.json`) records:
- the SHA-256 of every source PDF;
- the embedding model and chunking settings;
- the parser version and HNSW settings;
- the `chromadb` and `chroma-hnswlib` versions and the index schema version;
- provision and chunk counts, build time and build environment.

**Regenerate whenever any of these change:**

| You changed… | Example |
| :--- | :--- |
| A legal PDF or `data/corpus.json` | New official edition of an Act; a new Act added |
| Parser logic | Anything in `src/corpus/parsers/`. Also bump `PARSER_VERSION` in `src/engine.py` |
| Chunking | `src/corpus/chunking.py` (bump `CHUNKING_VERSION`) |
| Embedding model | `src/embeddings.py` or the `EMBEDDING_MODEL` setting |
| Database versions | `chromadb` or `chroma-hnswlib` in `requirements.txt` |

**Steps** (Python 3.11, with `requirements-dev.txt` installed):

```bash
python scripts/build_index.py --check
```

This prints exactly what is out of date. Then rebuild:

```bash
python scripts/build_index.py
```

```bash
pytest
```

Then commit the updated `index/` folder together with the change that required it. Chunk IDs are deterministic (`bnss:Section:58#0`), so a rebuild from the same inputs reproduces the same content. The binary files will still differ byte-for-byte, because Chroma assigns new internal IDs.

**Emergency rebuild on the server.** Add `ALLOW_INDEX_REBUILD = "true"` to Streamlit Secrets. The error page then offers a **Rebuild** button. The result lasts only until the app restarts, so commit a proper `index/` afterwards and remove the secret.

## 8. Troubleshooting

| Symptom | Cause / fix |
| :--- | :--- |
| `Error installing requirements` | Open **Manage app → logs**. Make sure Python 3.11 was selected. If not, delete the app and redeploy with 3.11. |
| "BoloNyay's legal index is missing or does not match this version of the app" | The page lists the exact reason (for example `chromadb: index has '0.5.23', code expects …`). Regenerate the index locally and push (see **Regenerating the legal index**). Check that `index/` is in the repository: `git ls-files index`. |
| Stuck on "Loading the legal knowledge base" for more than 5 min | Usually the first-time embedding-model download. Check the logs. If the app hit its memory limit, the logs say so. Reboot once from **Manage app → ⋮ → Reboot**. |
| "Legal corpus file missing" (during a rebuild) | A PDF in `data/` was not pushed. Check `git ls-files data`. `.gitignore` allows every PDF in `data/`. |
| "Checksum mismatch" | The PDF changed but `data/corpus.json` did not. Update the `sha256`. |
| Answers say "language model is busy or temporarily unavailable" | Groq rate limit or outage. Wait a minute. Check usage at console.groq.com. |
| Answers say "No hosted LLM API key is configured" | The `GROQ_API_KEY` secret is missing or misspelled. Fix it in **Settings → Secrets**. The app restarts by itself. |
| "Voice input is not available right now" | Same as above: no `GROQ_API_KEY`. |
| App shows "This app has gone to sleep" | Free apps sleep after a period with no visitors. Click the wake-up button. The next load rebuilds the index (see step 6). |
| `Oh no. Error running app` right after editing secrets | The TOML is malformed. Make sure every value is in quotes. |

## 9. API usage and protecting credentials

**Credentials**

- Never paste a key into code, an issue, a commit message, or a screenshot. Keys belong only in `.env` (local, git-ignored) or Streamlit Secrets.
- If a key is ever exposed, revoke it immediately at console.groq.com, create a new one, and update the Streamlit secret.
- `.env.example` and `.streamlit/secrets.toml.example` contain placeholders only.
- If a real key was ever committed, deleting the file is not enough, because it stays in git history. Revoke the key.

**Controlling usage on a public site.** Each question makes **one** Groq chat call, and each voice question adds one Whisper call. The app limits usage as follows:

- Questions are capped at 2,000 characters.
- Voice recordings are capped at 20 MB, roughly 2 minutes. Groq's limit is 25 MB.
- The evaluation panel, which makes ~10 calls per click, is hidden unless `ENABLE_EVALUATION = "true"`.
- If Groq rejects a call, for example because of a rate limit, the user sees retrieved sources plus a "try again" message instead of a crash.

On Groq's free tier, heavy traffic hits per-minute limits. Users then see the official provisions with a bilingual "model busy, try again in a minute" notice, not a crash.

**Rough capacity** on the free tier, for planning. These are estimates, so check your own limits in the Groq console:
- Each question uses about 3–4k input tokens and up to 1,200 (English) or 2,200 (Hindi) output tokens.
- With the project's key (`openai/gpt-oss-120b`: 8,000 tokens/minute, 1,000 requests/day) that is about **two full answers per minute** across all users. The fallback model has its own separate limits.
- For a public launch or a viva with an audience, use a model or tier with higher limits, or set a smaller `GROQ_MAX_TOKENS`.

Watch usage in the Groq console. If you move to a paid Groq plan, set a spending limit there.

**Privacy and data handling.**
- BoloNyay stores nothing on a server. Conversations live in the browser session and disappear when the tab closes.
- Third parties do receive data: Groq gets voice recordings (transcription), and questions plus retrieved legal text (answers); Google gets answer text (gTTS speech).
- The app shows this notice in the sidebar in both languages.
- Do not log requests in production.

---

## Voice and mobile: what has and has not been tested

**Verified before this release (on a local Windows PC):**

- Speech-to-text through the app's Groq Whisper code path, in **English and Hindi**. Synthetic speech was transcribed accurately, and Hindi came back in Devanagari.
- Text-to-speech: Hindi answers are spoken in Hindi and English in English. The app was clicked through in the browser, and a 92-second Hindi answer played.
- Too-short, too-long, empty and failed recordings produce a translated message instead of an error, and the recorder resets for the next attempt (unit-tested).
- Questions asked by voice are answered aloud automatically, where the browser allows autoplay; otherwise the player is shown.
- At phone width (375 px): no horizontal scrolling, readable Devanagari, and the mic panel at the top of the empty chat.

**Not yet tested. Check these on the live HTTPS URL before announcing the app:**

| Test | Android Chrome | iPhone Safari | Desktop Chrome/Edge |
| :--- | :---: | :---: | :---: |
| Microphone permission prompt appears | ☐ | ☐ | ☐ |
| Record → transcript appears (English) | ☐ | ☐ | ☐ |
| Record → transcript appears (Hindi) | ☐ | ☐ | ☐ |
| Deny permission → app still works by typing | ☐ | ☐ | ☐ |
| "Listen" plays audio | ☐ | ☐ | ☐ |
| Layout readable at phone width | ☐ | ☐ | — |

Notes:

- Browsers allow the microphone **only over HTTPS**. The `*.streamlit.app` URL qualifies, but a plain `http://192.168.x.x` LAN address does not.
- If permission is denied, Streamlit's recorder shows its own message. The app tells users to enable the microphone in site settings or type instead.
- In-app browsers, such as links opened inside WhatsApp or Instagram, often block the microphone. Ask users to open the link in Chrome or Safari.
- On iPhone, audio playback must start from a tap, which the "Listen" button provides.

---

## Hosting limits and the legal corpus

Streamlit Community Cloud gives each app modest, shared resources: roughly up to 2 vCPU and about 2.7 GB RAM. Check Streamlit's current documentation for exact figures. Its disk is **ephemeral**. It survives normal use, but is wiped when the app sleeps, reboots, or is redeployed.

How BoloNyay works within these limits:

- **Memory:** measured locally at about 1.1 GB steady and 1.5 GB peak (PyTorch + embedding model + Chroma).
- **No downloads per session:** the model and index are loaded once per server process with `st.cache_resource` and shared by all visitors.
- **No re-embedding at startup:** the prebuilt index in `index/` is validated by fingerprint and loaded. A mismatch shows an error rather than starting a long rebuild.
- **No runtime download of legal documents:** the official PDFs (about 8 MB) ship in the repo, because the official sites block or throttle automated downloads. Their official URLs and checksums are recorded in `data/corpus.json`.
- **Cost of a cold start:** copying and validating the prebuilt index takes seconds. Most of the cold start is downloading and loading the embedding model.

**Alternatives considered** (not implemented):

| Option | Cost | Trade-off |
| :--- | :--- | :--- |
| Build the index on the server at first start | Free | 15–25 min cold start after every sleep or redeploy. Rejected |
| Store the prebuilt index on Hugging Face Hub and download it at startup | Free for public datasets | Keeps git smaller. Adds a network dependency at startup |
| Hosted vector DB (Chroma Cloud, Pinecone, Qdrant Cloud…) | Free tiers exist, paid beyond limits; check current pricing | Persistent. Adds another account, secret and code changes |
| Paid hosting with a persistent disk (Render, Railway, a VM…) | Typically a few USD per month and up; check current pricing | Index built once. More setup than Community Cloud |


## Web app (Docker / Hugging Face Spaces)

The `Dockerfile` builds the React site and serves it with the API on one port (7860).

**Hugging Face Spaces (free, 16 GB RAM):**
1. At huggingface.co, create a new Space and choose **Docker** as the SDK (Blank template).
2. In the Space, open **Settings → Variables and secrets** and add the secret `GROQ_API_KEY`.
3. Push this repository to the Space: `git remote add space https://huggingface.co/spaces/<user>/bolonyay` then `git push space main`. The Space README needs the header `sdk: docker` and `app_port: 7860`.
4. The first build takes about 10 minutes. After that, the site starts in about 30 seconds.

**Any Docker host:**
```bash
docker build -t bolonyay .
docker run -p 7860:7860 -e GROQ_API_KEY=... bolonyay
```

Fair-use limits per visitor (in `backend/server.py`, `LIMITS`): 8 questions, 3 documents and 4 letters per minute.
