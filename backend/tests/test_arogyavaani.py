"""Tests for ArogyaVaani deterministic safety, conversation intake, IVR simulation, and API routes."""

from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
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
import sarvam_service  # noqa: E402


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

        def __init__(self):
            self._buffer = b"dummy-audio"

        async def read(self, size=-1):
            if size is None or size < 0:
                data, self._buffer = self._buffer, b""
                return data
            chunk, self._buffer = self._buffer[:size], self._buffer[size:]
            return chunk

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


# --- Sarvam integration: offline request/response mapping ---
# These tests monkeypatch the SDK client. They prove our request shape and
# response/error parsing without a real API key or any live network call.

class _FakeSTTResponse:
    def __init__(self, transcript, language_code="kn-IN", request_id="req-stt"):
        self.transcript = transcript
        self.language_code = language_code
        self.request_id = request_id


class _FakeTTSResponse:
    def __init__(self, audios, request_id="req-tts"):
        self.audios = audios
        self.request_id = request_id


class _FakeSDKClient:
    def __init__(self, *, stt=None, tts=None, exc=None):
        self._stt = stt
        self._tts = tts
        self._exc = exc
        self.captured = {}
        self.speech_to_text = SimpleNamespace(transcribe=self._transcribe)
        self.text_to_speech = SimpleNamespace(convert=self._convert)

    async def _transcribe(self, **kwargs):
        self.captured["stt"] = kwargs
        if self._exc is not None:
            raise self._exc
        return self._stt

    async def _convert(self, **kwargs):
        self.captured["tts"] = kwargs
        if self._exc is not None:
            raise self._exc
        return self._tts


def _patch_sdk_client(monkeypatch, fake):
    monkeypatch.setattr(sarvam_service, "_get_client", lambda api_key: fake)


def test_sarvam_stt_request_and_response_mapping(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "test-key")
    monkeypatch.delenv("SARVAM_STT_MODEL", raising=False)
    fake = _FakeSDKClient(stt=_FakeSTTResponse("ಜ್ವರ ಇದೆ", "kn-IN"))
    _patch_sdk_client(monkeypatch, fake)

    result = _run_coro_sync(sarvam_service.transcribe_audio(b"audio", language="kn"))
    assert result["success"] is True
    assert result["provider"] == "sarvam_ai"
    assert result["transcript"] == "ಜ್ವರ ಇದೆ"
    kwargs = fake.captured["stt"]
    assert kwargs["model"] == "saaras:v4"
    assert kwargs["mode"] == "transcribe"
    assert kwargs["language_code"] == "kn-IN"
    assert kwargs["file"][0] == "recording.webm"


def test_sarvam_stt_strips_codec_parameters_from_content_type(monkeypatch):
    # Chrome MediaRecorder sends "audio/webm;codecs=opus"; Sarvam only allows "audio/webm".
    monkeypatch.setenv("SARVAM_API_KEY", "test-key")
    fake = _FakeSDKClient(stt=_FakeSTTResponse("hello", "en-IN"))
    _patch_sdk_client(monkeypatch, fake)

    result = _run_coro_sync(
        sarvam_service.transcribe_audio(
            b"webm-bytes",
            filename="recording.webm",
            content_type="audio/webm;codecs=opus",
            language="en",
        )
    )
    assert result["success"] is True
    assert result["transcript"] == "hello"
    file_name, file_bytes, file_content_type = fake.captured["stt"]["file"]
    assert file_name == "recording.webm"
    assert file_bytes == b"webm-bytes"
    assert file_content_type == "audio/webm"


def test_normalize_audio_content_type_variants():
    assert sarvam_service.normalize_audio_content_type("audio/webm;codecs=opus") == "audio/webm"
    assert sarvam_service.normalize_audio_content_type("AUDIO/WAV; charset=binary") == "audio/wav"
    assert sarvam_service.normalize_audio_content_type("audio/mp4;codecs=mp4a.40.2") == "audio/mp4"
    assert sarvam_service.normalize_audio_content_type("") == "audio/webm"
    assert sarvam_service.normalize_audio_content_type(None) == "audio/webm"


def test_sarvam_tts_request_and_response_mapping(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "test-key")
    monkeypatch.delenv("SARVAM_TTS_MODEL", raising=False)
    fake = _FakeSDKClient(tts=_FakeTTSResponse(["QUJD"]))
    _patch_sdk_client(monkeypatch, fake)

    result = _run_coro_sync(sarvam_service.synthesize_speech("ನಮಸ್ಕಾರ", language="kn"))
    assert result["success"] is True
    assert result["audio_base64"] == "QUJD"
    assert result["mime_type"] == "audio/wav"
    kwargs = fake.captured["tts"]
    assert kwargs["language_code"] == "kn-IN"
    assert kwargs["model"] == "bulbul:v4-flash"
    assert kwargs["speaker"] == "chaitra_kn_conversation"


def test_sarvam_stt_error_surfaces_message(monkeypatch):
    from sarvamai.core.api_error import ApiError

    monkeypatch.setenv("SARVAM_API_KEY", "test-key")
    err = ApiError(
        status_code=400,
        body={"error": {"code": "invalid_request_error", "message": "bad audio"}},
    )
    fake = _FakeSDKClient(exc=err)
    _patch_sdk_client(monkeypatch, fake)

    result = _run_coro_sync(sarvam_service.transcribe_audio(b"x", language="en"))
    assert result["success"] is False
    assert "bad audio" in result["error"]


def test_sarvam_error_redacts_api_key(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "secret-key-123")
    fake = _FakeSDKClient(exc=RuntimeError("failed with key secret-key-123"))
    _patch_sdk_client(monkeypatch, fake)

    result = _run_coro_sync(sarvam_service.transcribe_audio(b"x", language="en"))
    assert result["success"] is False
    assert "secret-key-123" not in result["error"]
    assert "[redacted]" in result["error"]


def test_sarvam_tts_unexpected_error_does_not_crash(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "test-key")
    fake = _FakeSDKClient(exc=RuntimeError("boom"))
    _patch_sdk_client(monkeypatch, fake)

    result = _run_coro_sync(sarvam_service.synthesize_speech("hi", language="en"))
    assert result["success"] is False
    assert result["audio_base64"] is None
    assert "boom" in result["error"]


def test_voice_stt_rejects_oversized_upload_without_full_read():
    class OversizedUpload:
        filename = "big.webm"
        content_type = "audio/webm"

        def __init__(self):
            self.bytes_read = 0

        async def read(self, size=-1):
            # Emit 1 MB chunks forever; the endpoint must stop past the 10 MB cap.
            chunk = b"x" * (1024 * 1024)
            self.bytes_read += len(chunk)
            return chunk

    upload = OversizedUpload()
    with pytest.raises(HTTPException) as exc_info:
        _run_coro_sync(voice_stt(audio=upload, language="en"))
    assert exc_info.value.status_code == 413
    # Rejected early: at most one 1 MB chunk beyond the 10 MB limit was read.
    assert upload.bytes_read <= 12 * 1024 * 1024
