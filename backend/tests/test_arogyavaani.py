"""Tests for ArogyaVaani deterministic safety, conversation intake, IVR simulation, and API routes."""

from io import BytesIO
from pathlib import Path
import sys

from fastapi import HTTPException, UploadFile
import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from main import (  # noqa: E402
    ConversationMessageRequest,
    ConversationResetRequest,
    IVRResetRequest,
    IVRStepRequest,
    SafetyCheckRequest,
    TTSRequest,
    app,
    config_status,
    conversation,
    delete_session,
    get_pathways,
    get_summary,
    health_check,
    home,
    ivr_reset,
    ivr_step,
    reset_conversation,
    safety_check,
    voice_stt,
    voice_tts,
)
from safety_engine import check_urgency  # noqa: E402


def _run_coro_sync(coro):
    """Drive an async function without opening a Windows Proactor socketpair."""
    try:
        coro.send(None)
    except StopIteration as exc:
        return exc.value
    raise RuntimeError("Coroutine yielded unexpectedly")


def test_app_routes_registered():
    paths = {route.path for route in app.routes}
    expected = {
        "/",
        "/api/health",
        "/api/config/status",
        "/api/pathways",
        "/api/safety/check",
        "/api/conversation/message",
        "/api/conversation/reset",
        "/api/conversation/summary/{session_id}",
        "/api/conversation/session/{session_id}",
        "/api/voice/stt",
        "/api/voice/tts",
        "/api/ivr/step",
        "/api/ivr/reset",
    }
    assert expected.issubset(paths)


def test_health_and_config_endpoints():
    assert home()["status"] == "running"

    health = health_check()
    assert health["status"] == "healthy"
    assert health["safety_engine"] == "deterministic_rules_active"

    cfg = config_status()
    assert cfg["emergency_number"] == "112"
    assert cfg["official_esanjeevani_url"] == "https://esanjeevani.mohfw.gov.in/"
    assert "kn" in cfg["supported_languages"]
    assert "en" in cfg["supported_languages"]

    kn_pathways = get_pathways(language="kn")
    assert kn_pathways["language"] == "kn"
    assert kn_pathways["keypad"]["simulated"] is True
    assert len(kn_pathways["emergency"]["categories"]) >= 6


def test_deterministic_safety_english_and_kannada_emergencies():
    en_cases = [
        "My father has severe chest pain and sweating",
        "She has difficulty breathing since morning",
        "He became unconscious and is not waking up",
        "Face drooping and slurred speech",
        "Severe bleeding that won't stop",
        "Having seizures right now",
    ]
    for symptom in en_cases:
        res = safety_check(SafetyCheckRequest(symptoms=symptom, language="en"))
        assert res["level"] == "emergency"
        assert res["emergency"] is True
        assert "112" in res["message"]
        assert len(res["matched_rules"]) >= 1

    kn_cases = [
        "ತೀವ್ರ ಎದೆ ನೋವು ಇದೆ",
        "ಉಸಿರಾಡಲು ಕಷ್ಟ ಆಗುತ್ತಿದೆ",
        "ಅವರು ಪ್ರಜ್ಞೆ ತಪ್ಪಿದೆ",
        "ರಕ್ತ ನಿಲ್ಲುತ್ತಿಲ್ಲ",
        "ಫಿಟ್ಸ್ ಬಂದಿದೆ",
    ]
    for symptom in kn_cases:
        res = check_urgency(symptom, language="kn")
        assert res["level"] == "emergency"
        assert res["emergency"] is True
        assert "112" in res["message"]


def test_uncertain_cases_never_classified_low_risk():
    for vague in ["", "   ", "not feeling well", "pain", "ಹುಷಾರಿಲ್ಲ", "ನೋವು"]:
        res = check_urgency(vague, language="en")
        assert res["level"] == "uncertain"
        assert res["clinician_review_required"] is True

    mild = check_urgency("Mild fever and cough since yesterday", language="en")
    assert mild["level"] == "needs_assessment"
    assert mild["emergency"] is False


def test_structured_conversation_and_emergency_halt():
    sid = "test-session-1"
    reset_conversation(ConversationResetRequest(session_id=sid, language="en", channel="smartphone"))

    r1 = conversation(ConversationMessageRequest(session_id=sid, language="en", message="Fever and sore throat"))
    assert r1["step"] == "duration"
    assert r1["emergency_halted"] is False

    r2 = conversation(ConversationMessageRequest(session_id=sid, language="en", message="2 days"))
    assert r2["step"] == "severity"

    r3 = conversation(ConversationMessageRequest(session_id=sid, language="en", message="Moderate, feeling weak"))
    assert r3["step"] == "context"

    r4 = conversation(ConversationMessageRequest(session_id=sid, language="en", message="Age 64, mild cough"))
    assert r4["step"] == "completed"
    assert r4["summary"]["reported_symptoms"]["chief_complaint"] == "Fever and sore throat"
    assert r4["summary"]["reported_symptoms"]["duration"] == "2 days"
    assert "eSanjeevani" in r4["summary"]["recommended_pathway"]

    summary = get_summary(sid)
    assert summary["reported_symptoms"]["chief_complaint"] == "Fever and sore throat"

    # Emergency interrupts immediately on a Kannada session
    sid_em = "test-session-em"
    reset_conversation(ConversationResetRequest(session_id=sid_em, language="kn", channel="smartphone"))
    em = conversation(ConversationMessageRequest(session_id=sid_em, language="kn", message="ತೀವ್ರ ಎದೆ ನೋವು"))
    assert em["emergency_halted"] is True
    assert em["step"] == "emergency_halted"
    assert "112" in em["reply"]


def test_simulated_keypad_ivr_workflow():
    call_id = "test-call-01"
    start = ivr_reset(IVRResetRequest(call_id=call_id, language="kn"))
    assert start["simulated"] is True
    assert "1" in start["spoken_prompt"]

    menu = ivr_step(IVRStepRequest(call_id=call_id, dtmf_digit="2"))
    assert menu["language"] == "en"
    assert menu["state"] == "main_menu"

    phc = ivr_step(IVRStepRequest(call_id=call_id, dtmf_digit="2"))
    prompt_lower = phc["spoken_prompt"].lower()
    assert "phc" in prompt_lower or "asha" in prompt_lower
    assert "http" not in prompt_lower

    ivr_step(IVRStepRequest(call_id=call_id, dtmf_digit="1"))
    em = ivr_step(IVRStepRequest(call_id=call_id, spoken_text="My mother cannot breathe"))
    assert em["emergency_halted"] is True
    assert "112" in em["spoken_prompt"]


def test_sarvam_fallback_when_no_key(monkeypatch):
    monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    tts = _run_coro_sync(voice_tts(TTSRequest(text="Namaskara", language="kn")))
    assert tts["configured"] is False
    assert tts["provider"] == "fallback"

    class DummyUpload:
        filename = "sample.webm"
        content_type = "audio/webm"

        async def read(self):
            return b"dummy-audio"

    stt = _run_coro_sync(voice_stt(audio=DummyUpload(), language="kn"))
    assert stt["configured"] is False
    assert stt["provider"] == "fallback"


def test_delete_session_removes_symptom_data():
    sid = "test-delete-session"
    reset_conversation(ConversationResetRequest(session_id=sid, language="en", channel="smartphone"))
    conversation(ConversationMessageRequest(session_id=sid, language="en", message="private symptom"))
    assert get_summary(sid)["reported_symptoms"]["chief_complaint"] == "private symptom"

    result = delete_session(sid)
    assert result["deleted"] is True

    with pytest.raises(HTTPException) as exc_info:
        get_summary(sid)
    assert exc_info.value.status_code == 404

    # Deleting an unknown session is a no-op, not an error.
    assert delete_session(sid)["deleted"] is False


def test_ivr_emergency_is_sticky_until_restart():
    call_id = "test-call-sticky"
    ivr_reset(IVRResetRequest(call_id=call_id, language="kn"))
    ivr_step(IVRStepRequest(call_id=call_id, dtmf_digit="2"))

    em = ivr_step(IVRStepRequest(call_id=call_id, dtmf_digit="9"))
    assert em["emergency_halted"] is True
    assert em["state"] == "emergency"

    # Another key must not silently return the caller to a normal menu.
    after = ivr_step(IVRStepRequest(call_id=call_id, dtmf_digit="0"))
    assert after["emergency_halted"] is True
    assert after["state"] == "emergency"
    assert "112" in after["spoken_prompt"]

    # '*' is the documented way to restart.
    restarted = ivr_step(IVRStepRequest(call_id=call_id, dtmf_digit="*"))
    assert restarted["emergency_halted"] is False
    assert restarted["state"] == "language_select"


def test_ivr_hash_ends_call():
    call_id = "test-call-end"
    ivr_reset(IVRResetRequest(call_id=call_id, language="en"))
    ivr_step(IVRStepRequest(call_id=call_id, dtmf_digit="2"))

    ended = ivr_step(IVRStepRequest(call_id=call_id, dtmf_digit="#"))
    assert ended["state"] == "ended"
    assert ended["action"] == "call_ended"
    assert "112" in ended["spoken_prompt"]
