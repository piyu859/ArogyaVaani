# ArogyaVaani

**Your Voice. Your Language. Your Health.**

ArogyaVaani ("voice of health") is a multilingual, voice-first healthcare-access assistant that helps people navigate public healthcare services in **Kannada (ಕನ್ನಡ)** and **English**. It is designed for rural communities, elderly users, and people with limited digital literacy, using simple voice and text interaction instead of complex online forms.

> **Important Safety & Clinical Notice**
> ArogyaVaani is an informational, healthcare-**navigation** assistant — **not an AI doctor**. It does **not** diagnose diseases, prescribe medicines, or replace qualified healthcare professionals. Emergency escalation is decided by **deterministic, clinician-reviewable Python rules**, never by generative judgement. All clinical escalation rules must be reviewed by qualified healthcare professionals before any real-world deployment.

---

## Table of Contents

- [Problem Statement](#problem-statement)
- [Objectives](#objectives)
- [Key Features](#key-features)
- [Technologies Used](#technologies-used)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Environment Configuration (`.env.example`)](#environment-configuration-envexample)
- [Running the Application](#running-the-application)
- [API Endpoints](#api-endpoints)
- [Sarvam AI STT/TTS Integration](#sarvam-ai-stttts-integration)
- [Testing](#testing)
- [Project Status & Limitations](#project-status--limitations)
- [Future Enhancements](#future-enhancements)
- [Contributing](#contributing)
- [License](#license)

---

## Problem Statement

Many people struggle to access basic healthcare because of:

- **Language barriers** — public-health information and portals are often English-first.
- **Low digital literacy** — complex registration and teleconsultation flows are hard to navigate.
- **Limited awareness** of available public services (PHCs, Ayushman Arogya Mandirs, ASHA workers, eSanjeevani).
- **Unclear “when is this an emergency?”** guidance, which can delay urgent care.

ArogyaVaani reduces these barriers with a simple, voice-first experience in the user's own language.

## Objectives

1. Provide an easy, **voice-first** health-information and navigation assistant in Kannada and English.
2. Collect a **structured symptom history** and produce a clear patient-reported summary for doctors, PHC staff, and ASHA workers.
3. Guide users to **existing public healthcare services** (including the official eSanjeevani portal) without handling government credentials.
4. Detect **potential emergency warning signs** with deterministic rules and immediately direct the user to **call 112**.
5. Offer an **accessible pathway for basic keypad-phone users** (simulated IVR demonstration).
6. Remain **privacy-conscious**: no passwords/OTPs/Aadhaar collection and no voice-recording retention by default.

## Key Features

- **Bilingual interface** — one-tap switching between Kannada and English across the whole UI.
- **Voice input (Speech-to-Text)** — tap the microphone to speak; audio is transcribed and sent into the conversation flow.
- **Spoken replies (Text-to-Speech)** — assistant responses can be played back aloud (toggleable “Spoken Replies”).
- **Text chat fallback** — the same workflow is fully usable by typing, no microphone required.
- **Structured symptom intake** — guided steps for **chief complaint → duration → severity & impact → context**, ending in a **Patient Symptom Summary**.
- **Patient Symptom Summary** — structured, copyable and printable summary with an urgency badge and a clinical disclaimer.
- **Deterministic safety engine** — checks every message (Kannada and English) for emergency warning signs; halts routine flow and shows an emergency panel with **112** guidance when triggered. Uncertain cases are never classified as low risk.
- **Three healthcare pathways** — Smartphone, Keypad (simulated IVR), and Emergency.
- **Simulated keypad IVR** — DTMF keypad and spoken input, prompt playback, per-call log; clearly labelled as a simulation (no live phone line).
- **Interactive regional-language tutorials** — step-by-step guides with spoken ("Listen") playback.
- **eSanjeevani navigation** — direct link to the official Government of India teleconsultation portal.
- **Graceful voice fallback** — if Sarvam AI is not configured, the app uses the browser Web Speech API and text input instead of failing.

### Three Healthcare Pathways

1. **Smartphone Users** — voice + text assistant, structured symptom summary, eSanjeevani link, and spoken-language tutorials.
2. **Basic Keypad Phone Users (Simulated Demonstration)** — a simulated telephone IVR that directs callers to PHCs, Ayushman Arogya Mandirs, or ASHA workers. **No live telephone number or carrier line is active.**
3. **Emergency Users** — deterministic warning-sign detection with immediate advice to seek emergency care and **call 112**, without waiting for AI processing.

## Technologies Used

| Layer | Technology |
| --- | --- |
| Frontend | HTML5, CSS3, vanilla JavaScript (no build step) |
| Browser APIs | `MediaRecorder`, Web Speech API (`SpeechRecognition` / `speechSynthesis`), `Audio` |
| Backend | Python 3.12, FastAPI, Uvicorn, Pydantic, `python-dotenv`, `python-multipart` |
| AI Speech | Sarvam AI via the official `sarvamai` SDK — STT (`saaras:v4`) and TTS (`bulbul:v4-flash`) |
| HTTP client (tests/integration) | `httpx` |
| Testing | `pytest` |
| Containerisation | Docker, Docker Compose, Nginx (reverse proxy) |
| Version control | Git, GitHub |

## Project Structure

```text
ArogyaVaani/
├── backend/
│   ├── main.py                  # FastAPI app + all routes (health, conversation, voice, IVR, safety)
│   ├── safety_engine.py         # Deterministic bilingual emergency & uncertainty rules
│   ├── conversation_engine.py   # Structured symptom intake + in-memory session store + summary
│   ├── ivr_simulator.py         # Simulated keypad telephone IVR state machine
│   ├── sarvam_service.py        # Sarvam AI STT/TTS integration with graceful fallback
│   ├── sarvam_smoke_test.py     # Optional live Sarvam API smoke test (needs a real key)
│   ├── tests/
│   │   └── test_arogyavaani.py  # Pytest suite (safety, intake, IVR, voice fallback, routes)
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── index.html               # Responsive bilingual UI (3 pathways, summary, tutorials, IVR)
│   ├── style.css                # Accessible, mobile-friendly healthcare styling
│   ├── script.js                # Voice capture, TTS playback, IVR keypad, API integration
│   ├── nginx.conf               # Reverse proxy: /api/ -> backend:8000
│   └── Dockerfile
├── docker-compose.yml           # backend (8000) + frontend/nginx (8080)
├── .env.example                 # Environment-variable template (no real secrets)
├── .dockerignore
├── .gitignore
├── PROJECT_CONTEXT.md
├── DECISIONS.md
├── TASKS.md
└── README.md
```

## Installation & Setup

### Prerequisites

- **Python 3.12+** (the backend Docker image uses `python:3.12-slim`).
- **pip** (bundled with Python).
- A modern browser (Chrome/Edge recommended for microphone + Web Speech APIs).
- **Optional:** Docker Desktop + Docker Compose for containerised run.
- **Optional:** A **Sarvam AI API key** to enable server-side Kannada/English STT and TTS.

> A microphone requires a **secure context**. `http://127.0.0.1` / `http://localhost` are treated as secure by browsers; a plain remote `http://` host is not.

### Create a virtual environment

```powershell
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
python -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```powershell
pip install -r backend/requirements.txt
```

### Create your environment file

```powershell
Copy-Item .env.example .env     # Windows PowerShell
# cp .env.example .env          # Linux / macOS
```

`.env` is excluded by `.gitignore` — **never commit it**. If you do not have a Sarvam AI key, you may leave `SARVAM_API_KEY` blank and the app will use the browser + text fallback.

## Environment Configuration (`.env.example`)

Copy `.env.example` to `.env` and fill in values. All variables are **optional**; the app runs without them.

| Variable | Required | Description |
| --- | --- | --- |
| `SARVAM_API_KEY` | No | Enables Sarvam AI server-side STT/TTS. Leave blank to use the browser Web Speech + text fallback. Read only on the backend. |
| `SARVAM_STT_MODEL` | No | Override the Speech-to-Text model (default `saaras:v4`). |
| `SARVAM_TTS_MODEL` | No | Override the Text-to-Speech model (default `bulbul:v4-flash`). |
| `SARVAM_TTS_SPEAKER_EN` | No | Default English TTS speaker. |
| `SARVAM_TTS_SPEAKER_KN` | No | Default Kannada TTS speaker. |
| `APP_ENV` | No | Environment label (e.g. `development`). |

> The API key is used **only by the backend** (`sarvam_service.py`, via `os.getenv`). It is never sent to the browser, and error messages are scrubbed so the key is not echoed in responses.

## Running the Application

### Option A — Run Locally (no Docker)

**1. Start the backend** (from the `backend/` directory, with the virtual environment active):

```powershell
cd backend
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

- API base URL: `http://127.0.0.1:8000`
- Interactive Swagger docs: `http://127.0.0.1:8000/docs`
- Use `--host 0.0.0.0` instead of `127.0.0.1` if you need to reach it from other devices on your network.

**2. Start the frontend** (in a second terminal, from the `frontend/` directory):

```powershell
cd frontend
python -m http.server 5500
```

Open **`http://127.0.0.1:5500`** in your browser.

> **API base resolution:** for local dev on port `5500` the frontend calls `http://127.0.0.1:8000/api` (see `API_BASE` in `frontend/script.js`). When served on port `80`/`8080` (Docker/Nginx) it calls the relative `/api` (same origin). Opening `index.html` directly from disk (`file://`) also targets `http://127.0.0.1:8000/api`.

### Option B — Run with Docker Compose

**1. Create the environment file at the repo root** (Compose reads it via `env_file`):

```powershell
Copy-Item .env.example .env     # even if SARVAM_API_KEY is left blank
```

**2. Build and start both services:**

```powershell
docker compose up --build
```

**3. Open `http://localhost:8080`.**

- Nginx serves the frontend on port `8080` and proxies `/api/*` to `backend:8000` (configured in `frontend/nginx.conf`, with `client_max_body_size 10m` for audio uploads).
- The backend is also published on `http://localhost:8000`.

**4. Stop and remove the containers when finished:**

```powershell
docker compose down
```

## API Endpoints

Base URL (local): `http://127.0.0.1:8000`. In Docker via Nginx, prefix with `/api` (e.g. `http://localhost:8080/api/...`). Interactive docs at `/docs`.

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | Welcome/status message. |
| `GET` | `/api/health` | Health check (includes safety-engine status and Sarvam configuration status). |
| `GET` | `/api/config/status` | Supported languages, Sarvam status, IVR mode (`simulated_demonstration`), emergency number (`112`), eSanjeevani URL. |
| `GET` | `/api/pathways?language=en\|kn` | Localised content for the smartphone, keypad, and emergency pathways. |
| `POST` | `/api/safety/check` | Body: `{ symptoms, language }` → deterministic urgency result. |
| `POST` | `/api/conversation/message` | Body: `{ message, session_id?, language, channel }` → assistant reply, current step, safety result, and summary. |
| `POST` | `/api/conversation/reset` | Body: `{ session_id, language?, channel? }` → reset the session and return its summary. |
| `GET` | `/api/conversation/summary/{session_id}` | Return the patient summary for a session (`404` if not found). |
| `DELETE` | `/api/conversation/session/{session_id}` | Delete a session and its symptom data ("New Chat"). |
| `POST` | `/api/voice/stt` | `multipart/form-data`: `audio` file + `language` form field → transcript (with graceful fallback status). Max **10 MB** (`413` if exceeded). |
| `POST` | `/api/voice/tts` | Body: `{ text, language }` → `audio_base64` (WAV) plus status. |
| `POST` | `/api/ivr/step` | Body: `{ call_id?, dtmf_digit?, spoken_text?, language }` → next IVR prompt/state. |
| `POST` | `/api/ivr/reset` | Body: `{ call_id, language? }` → restart the simulated IVR call. |

**Selected request constraints** (enforced by Pydantic):

- `conversation/message`: `message` ≤ 2000 chars; `session_id` ≤ 120; `language` and `channel` are free-form short strings (defaults `en` / `smartphone`).
- `voice/tts`: `text` required, 1–2500 chars.
- `ivr/step`: `spoken_text` ≤ 1000 chars; `dtmf_digit` ≤ 4 chars.
- `safety/check`: `symptoms` ≤ 2000 chars.

## Sarvam AI STT/TTS Integration

Speech features are implemented in `backend/sarvam_service.py` using the **official `sarvamai` SDK** (`AsyncSarvamAI`).

- **Speech-to-Text (`POST /api/voice/stt`)**
  - Model `saaras:v4`, mode `transcribe`; supports Kannada and English (`kn-IN`, `en-IN`).
  - Audio is read in bounded 1 MB chunks and rejected above **10 MB** before the whole body is buffered.
- **Text-to-Speech (`POST /api/voice/tts`)**
  - Model `bulbul:v4-flash` with language-specific speakers.
  - Returns base64 WAV audio, played in the browser via the native `Audio` element.
- **Frontend voice loop:** microphone → `MediaRecorder` (recording is capped at **25 s** to stay within the REST STT clip limit) → `/api/voice/stt` → transcript into `/api/conversation/message` → reply → `/api/voice/tts` → playback. Language selection in the UI drives both STT and TTS.
- **Key handling & safety:**
  - The API key is read from the backend environment (`SARVAM_API_KEY`) only; it is never exposed to the frontend.
  - SDK error messages are scrubbed so the key is never echoed back in a response.
- **Graceful fallback:** if `SARVAM_API_KEY` is not set (or an upstream call fails), `/api/config/status` reports `configured: false` and the frontend uses the browser **Web Speech API** and plain text input instead of failing.

### Optional live smoke test

With a real key configured in `.env`, you can run a live end-to-end check against Sarvam (TTS then STT for Kannada and English):

```powershell
.\.venv\Scripts\python backend\sarvam_smoke_test.py
```

It refuses to run (and exits non-zero) if `SARVAM_API_KEY` is missing, so it never fakes a passing result.

## Testing

The offline test suite covers the deterministic safety rules, structured intake, the IVR state machine, the Sarvam request/response mapping and error redaction, upload limits, and the FastAPI routes — **no API key required**.

```powershell
# Windows PowerShell (from the repository root, venv active)
.\.venv\Scripts\python -m pytest backend/tests -v
```

```bash
# Linux / macOS
python -m pytest backend/tests -v
```

Expected result: **16 tests passing**.

## Project Status & Limitations

This is a **hackathon prototype**. Known, deliberate limitations:

- The **keypad-phone IVR is a simulation** — there is **no live telephone number** or carrier line.
- Conversation sessions are stored **in memory** (per-process, 2-hour TTL, max 500 sessions) and are **not persisted**; restarting the backend clears them. This is intentionally privacy-conscious for a demo.
- There is **no authentication and no rate limiting** in this prototype — the API is intended for demonstration and is **not hardened for public production use**. Sessions are addressed only by a client-supplied `session_id` (no ownership/authorization check).
- The application provides **information and navigation only** — no diagnosis, prescriptions, or hospital-availability claims.
- Sarvam AI availability, quotas, and pricing are governed by Sarvam's API terms.

## Future Enhancements

- End-to-end Docker Compose testing and hosting behind a stable public URL.
- **Live telephony** integration for the keypad IVR pathway.
- **Clinical review and validation** of all safety rules by qualified healthcare professionals before any real deployment.
- A persistent datastore for sessions/analytics (replacing the in-memory store) with consent-aware retention.
- Support for **additional Indian languages** beyond Kannada and English.
- Expanded, localised tutorial content and guided eSanjeevani walkthroughs.
- **Authentication & authorization (D9)** for the API — all endpoints are currently unauthenticated; add API-key/bearer auth and session-ownership checks so a client can access only its own session data.
- **Rate limiting & retry throttling (D9)** — per-IP/per-key request limits with `429` + `Retry-After`, plus capped exponential backoff/jitter (and circuit breaking) for upstream Sarvam calls to protect quota and availability.
- Production hardening for public deployment (security, observability, and abuse controls).

## Contributing

Contributions that improve accessibility, safety, or language coverage are welcome.

1. Fork the repository and create a feature branch.
2. Keep the **frontend** and **backend** concerns separate; follow the existing structure and style.
3. **Never commit secrets** — keep `SARVAM_API_KEY` and any credentials in a local `.env` (git-ignored).
4. Do not add features that claim to diagnose or prescribe; keep emergency logic deterministic and clinician-reviewable.
5. Run the test suite (`python -m pytest backend/tests -v`) before opening a pull request.
6. Open a pull request describing the change and its motivation.

## License

**No license file is currently included in this repository.** Until a license is added, the source is provided for viewing and evaluation, and default copyright applies (all rights reserved). If you intend to permit reuse or redistribution, add an appropriate `LICENSE` file (for example, MIT).

---

> **Reminder:** ArogyaVaani is a navigation and information aid, not a medical device or a substitute for professional medical care. In an emergency, call **112** (India).
