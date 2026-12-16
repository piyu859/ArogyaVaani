"""FastAPI backend for ArogyaVaani — Voice-First Healthcare Access Assistant."""

from __future__ import annotations

from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from conversation_engine import build_patient_summary, process_conversation_turn, store
from ivr_simulator import ivr_store, process_ivr_step
from safety_engine import check_urgency, list_emergency_categories
from sarvam_service import check_sarvam_configuration, synthesize_speech, transcribe_audio

load_dotenv()

app = FastAPI(
    title="ArogyaVaani API",
    description="Voice-first multilingual healthcare access assistant (Kannada & English)",
    version="1.1.0",
)

# CORS: the frontend calls the API with plain fetch (no cookies/credentials), so
# credentials are disabled. Allow the deployed Vercel frontend explicitly, plus
# local development origins (Docker nginx on :8080 and the static dev server on
# :5500). Keep this an explicit allow-list rather than "*".
ALLOWED_ORIGINS = [
    "https://arogyavaani-frontend-zeta.vercel.app",
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

OFFICIAL_ESANJEEVANI_URL = "https://esanjeevani.mohfw.gov.in/"
MAX_AUDIO_BYTES = 10 * 1024 * 1024  # 10 MB safety limit


class ConversationMessageRequest(BaseModel):
    message: str = Field(default="", max_length=2000)
    session_id: Optional[str] = Field(default=None, max_length=120)
    language: str = Field(default="en", max_length=16)
    channel: str = Field(default="smartphone", max_length=32)


class ConversationResetRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=120)
    language: str = Field(default="en", max_length=16)
    channel: str = Field(default="smartphone", max_length=32)


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2500)
    language: str = Field(default="kn", max_length=16)


class IVRStepRequest(BaseModel):
    call_id: Optional[str] = Field(default=None, max_length=120)
    dtmf_digit: Optional[str] = Field(default=None, max_length=4)
    spoken_text: Optional[str] = Field(default=None, max_length=1000)
    language: str = Field(default="kn", max_length=16)


class IVRResetRequest(BaseModel):
    call_id: str = Field(..., min_length=1, max_length=120)
    language: str = Field(default="kn", max_length=16)


class SafetyCheckRequest(BaseModel):
    symptoms: str = Field(default="", max_length=2000)
    language: str = Field(default="en", max_length=16)


@app.get("/")
def home():
    return {
        "message": "Welcome to ArogyaVaani",
        "tagline": "Your Voice. Your Language. Your Health.",
        "status": "running",
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "project": "ArogyaVaani",
        "safety_engine": "deterministic_rules_active",
        "sarvam": check_sarvam_configuration(),
    }


@app.get("/api/config/status")
def config_status():
    return {
        "project": "ArogyaVaani",
        "supported_languages": ["kn", "en"],
        "sarvam": check_sarvam_configuration(),
        "ivr_mode": "simulated_demonstration",
        "emergency_number": "112",
        "official_esanjeevani_url": OFFICIAL_ESANJEEVANI_URL,
    }


@app.get("/api/pathways")
def get_pathways(language: str = "en"):
    lang = "kn" if language.lower().startswith("kn") else "en"
    return {
        "language": lang,
        "smartphone": {
            "title": "Smartphone Voice Assistant & eSanjeevani" if lang == "en" else "ಸ್ಮಾರ್ಟ್‌ಫೋನ್ ಧ್ವನಿ ಸಹಾಯಕ ಮತ್ತು eSanjeevani",
            "esanjeevani_url": OFFICIAL_ESANJEEVANI_URL,
            "privacy_notice": (
                "ArogyaVaani never asks for eSanjeevani passwords, OTPs, or Aadhaar numbers."
                if lang == "en"
                else "ಆರೋಗ್ಯವಾಣಿ ಎಂದಿಗೂ eSanjeevani ಪಾಸ್‌ವರ್ಡ್, OTP ಅಥವಾ ಆಧಾರ್ ಸಂಖ್ಯೆಯನ್ನು ಕೇಳುವುದಿಲ್ಲ."
            ),
        },
        "keypad": {
            "simulated": True,
            "title": "Keypad Phone Helpline (Simulated IVR)" if lang == "en" else "ಕೀಪ್ಯಾಡ್ ಫೋನ್ ಸಹಾಯವಾಣಿ (ಸಿಮ್ಯುಲೇಟೆಡ್ IVR)",
            "guidance": (
                "No live telephone number is active in this demo. Keypad callers are directed to PHCs, Ayushman Arogya Mandirs, or ASHA workers."
                if lang == "en"
                else "ಈ ಪ್ರದರ್ಶನದಲ್ಲಿ ಲೈವ್ ಫೋನ್ ಸಂಖ್ಯೆ ಇಲ್ಲ. ಕೀಪ್ಯಾಡ್ ಬಳಕೆದಾರರನ್ನು PHC, ಆಯುಷ್ಮಾನ್ ಆರೋಗ್ಯ ಮಂದಿರ ಅಥವಾ ಆಶಾ ಕಾರ್ಯಕರ್ತರಿಗೆ ಮಾರ್ಗದರ್ಶನ ಮಾಡಲಾಗುತ್ತದೆ."
            ),
        },
        "emergency": {
            "emergency_number": "112",
            "categories": list_emergency_categories(lang),
        },
    }


@app.post("/api/safety/check")
def safety_check(payload: SafetyCheckRequest):
    return check_urgency(payload.symptoms, language=payload.language)


@app.post("/api/conversation/message")
def conversation(payload: ConversationMessageRequest):
    return process_conversation_turn(
        user_message=payload.message,
        session_id=payload.session_id,
        language=payload.language,
        channel=payload.channel,
    )


@app.post("/api/conversation/reset")
def reset_conversation(payload: ConversationResetRequest):
    session = store.reset(
        session_id=payload.session_id,
        language=payload.language,
        channel=payload.channel,
    )
    return {
        "reset": True,
        "session_id": session["session_id"],
        "language": session["language"],
        "channel": session["channel"],
        "summary": build_patient_summary(session),
    }


@app.get("/api/conversation/summary/{session_id}")
def get_summary(session_id: str):
    session = store.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    return build_patient_summary(session)


@app.delete("/api/conversation/session/{session_id}")
def delete_session(session_id: str):
    """Delete a session and its symptom data (used by the frontend 'New Chat')."""
    return {"deleted": store.delete(session_id)}


@app.post("/api/voice/stt")
async def voice_stt(
    audio: UploadFile = File(...),
    language: str = Form(default="kn"),
):
    # Read in bounded chunks so an oversized upload is rejected before the whole
    # body is buffered in memory (D10). Reads at most one chunk past the limit.
    chunks = []
    total = 0
    while True:
        chunk = await audio.read(1024 * 1024)
        if not chunk:
            break
        total += len(chunk)
        if total > MAX_AUDIO_BYTES:
            raise HTTPException(status_code=413, detail="Audio file too large (max 10 MB).")
        chunks.append(chunk)
    audio_bytes = b"".join(chunks)

    result = await transcribe_audio(
        audio_bytes=audio_bytes,
        filename=audio.filename or "recording.webm",
        content_type=audio.content_type or "audio/webm",
        language=language,
    )
    return result


@app.post("/api/voice/tts")
async def voice_tts(payload: TTSRequest):
    return await synthesize_speech(text=payload.text, language=payload.language)


@app.post("/api/ivr/step")
def ivr_step(payload: IVRStepRequest):
    return process_ivr_step(
        call_id=payload.call_id,
        dtmf_digit=payload.dtmf_digit,
        spoken_text=payload.spoken_text,
        language=payload.language,
    )


@app.post("/api/ivr/reset")
def ivr_reset(payload: IVRResetRequest):
    call = ivr_store.reset(call_id=payload.call_id, language=payload.language)
    return process_ivr_step(call_id=call["call_id"], language=call["language"])
