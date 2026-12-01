# ArogyaVaani

**Your Voice. Your Language. Your Health.**

ArogyaVaani is a multilingual, voice-first healthcare access assistant built for the **India Runs on Voice Hackathon**. It helps rural communities, elderly citizens, and people with limited digital literacy navigate public healthcare services in **Kannada** and **English**.

> **Important Safety & Clinical Notice**
> ArogyaVaani is an informational and healthcare-navigation assistant—**not an AI doctor**. It does **not** diagnose diseases, prescribe medicines, or replace qualified healthcare professionals. Emergency escalation relies on **deterministic, clinician-reviewable Python safety rules**, never on LLM judgment. All clinical escalation rules must be reviewed by qualified healthcare professionals before real-world deployment.

---

## Three Healthcare Pathways

1. **Pathway 1 — Smartphone Users**
   - Bilingual **Kannada (`ಕನ್ನಡ`)** and **English** interface with voice input, spoken responses, and text input fallback.
   - Structured symptom collection (Main Symptom, Duration, Severity & Impact, Context) generating a **Patient Symptom Summary** for doctors, PHC staff, and ASHA workers.
   - Direct link to the official Government of India teleconsultation portal: [https://esanjeevani.mohfw.gov.in/](https://esanjeevani.mohfw.gov.in/).
   - Built-in interactive **Regional-Language Tutorials** (with spoken audio playback).
   - **Privacy-first:** Never collects eSanjeevani passwords, OTPs, or Aadhaar numbers, and does not retain voice recordings.

2. **Pathway 2 — Basic Keypad Phone Users (Simulated Demonstration)**
   - Dedicated **simulated telephone IVR helpline** with tactile DTMF keypad (`1-9`, `*`, `0`, `#`) and simulated caller voice input.
   - Directs keypad callers exclusively to offline/assisted care: **Primary Health Centres (PHCs)**, **Ayushman Arogya Mandirs**, or local **ASHA workers** for assisted teleconsultation.
   - Clearly labeled as a **Simulated Demonstration** — no live telephone number or carrier line is active.

3. **Pathway 3 — Emergency Users (Call 112)**
   - Deterministic safety rules check every user input (Kannada and English) for emergency warning signs: severe breathing difficulty, unconsciousness, severe chest pain, stroke signs, severe bleeding, seizures, poisoning/anaphylaxis.
   - Immediately halts routine conversation and instructs the user to seek urgent medical care and call **112** (India emergency helpline), with zero AI delay.
   - Uncertain or incomplete descriptions are referred for human clinical assessment and are never classified as low risk.

---

## Architecture & Project Structure

```text
ArogyaVaani/
├── backend/
│   ├── main.py                  # FastAPI routes (health, conversation, voice, IVR, safety)
│   ├── safety_engine.py         # Deterministic bilingual emergency & uncertainty rules
│   ├── conversation_engine.py   # Structured symptom intake & clinician summary generator
│   ├── ivr_simulator.py         # Simulated keypad telephone IVR state machine
│   ├── sarvam_service.py        # Sarvam AI STT/TTS integration with graceful fallback
│   ├── tests/
│   │   └── test_arogyavaani.py  # Pytest suite for safety, intake, IVR, and voice fallback
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── index.html               # Responsive bilingual UI (3 pathways + summary)
│   ├── style.css                # Accessible mobile-friendly healthcare styling
│   ├── script.js                # Voice capture, TTS playback, IVR keypad, API integration
│   ├── nginx.conf               # Reverse proxy (/api/ -> backend:8000)
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
├── .dockerignore
├── PROJECT_CONTEXT.md
├── DECISIONS.md
└── TASKS.md
```

---

## Running Locally (Without Docker)

### 1. Configure Environment (Optional Sarvam AI Voice)
Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

- If you have a **Sarvam AI** API key, set `SARVAM_API_KEY=...` inside `.env` (kept strictly on the backend).
- If `SARVAM_API_KEY` is omitted, ArogyaVaani automatically falls back to browser Web Speech (`SpeechRecognition` / `speechSynthesis`) and full text input.

### 2. Start Backend (FastAPI)

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Backend API will be available at `http://127.0.0.1:8000` (interactive docs at `/docs`).

### 3. Start Frontend

In a second terminal from the repository root:

```bash
cd frontend
python -m http.server 5500
```

Open `http://127.0.0.1:5500` in your browser.

---

## Running with Docker Compose

1. Create `.env` from `.env.example` (even if leaving `SARVAM_API_KEY` blank):
   ```bash
   cp .env.example .env
   ```
2. Build and start both containers:
   ```bash
   docker compose up --build
   ```
3. Open `http://localhost:8080` in your browser. Nginx serves the frontend and proxies `/api/*` requests to `backend:8000`.

---

## Running Tests

```bash
.\.venv\Scripts\python -m pytest backend/tests -v
```
