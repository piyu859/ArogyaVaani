"""Sarvam AI Speech-to-Text and Text-to-Speech integration for ArogyaVaani.

Uses the official `sarvamai` Python SDK (``AsyncSarvamAI``):
  - Speech-to-Text: model ``saaras:v4``, mode ``transcribe`` (Kannada + English)
  - Text-to-Speech: model ``bulbul:v4-flash`` with language-specific speakers

Reads SARVAM_API_KEY exclusively from backend environment variables.
When credentials are unavailable or an upstream request fails, returns a
structured fallback status so the frontend can gracefully use browser Web Speech
or text input without failing silently or exposing secrets.
"""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from sarvamai import AsyncSarvamAI

load_dotenv()

LANGUAGE_MAP = {
    "en": "en-IN",
    "en-in": "en-IN",
    "kn": "kn-IN",
    "kn-in": "kn-IN",
}

# Speakers are model-specific. Defaults below are valid for `bulbul:v4-flash`
# (see https://docs.sarvam.ai/api-reference-docs/text-to-speech/convert).
DEFAULT_TTS_SPEAKERS = {
    "en-IN": os.getenv("SARVAM_TTS_SPEAKER_EN", "simran_en_customer"),
    "kn-IN": os.getenv("SARVAM_TTS_SPEAKER_KN", "chaitra_kn_conversation"),
}

STT_MODEL = "saaras:v4"
TTS_MODEL = "bulbul:v4-flash"

# One SDK client per API key (AsyncSarvamAI has no context manager/close).
_client: Optional[AsyncSarvamAI] = None
_client_key: Optional[str] = None


def get_sarvam_api_key() -> str:
    return (os.getenv("SARVAM_API_KEY") or "").strip()


def normalize_sarvam_language(language: str | None) -> str:
    if not language:
        return "en-IN"
    return LANGUAGE_MAP.get(language.strip().lower(), "kn-IN" if "kn" in language.lower() else "en-IN")


def normalize_audio_content_type(content_type: str | None) -> str:
    """Return the bare MIME type Sarvam accepts (drop codec parameters).

    Browsers' MediaRecorder sends e.g. ``audio/webm;codecs=opus``, which Sarvam
    rejects with ``Invalid file type``; its API allows the base ``audio/webm``.
    """
    base = (content_type or "").split(";", 1)[0].strip().lower()
    return base or "audio/webm"


def _get_client(api_key: str) -> AsyncSarvamAI:
    """Return a cached AsyncSarvamAI client for the given API key."""
    global _client, _client_key
    if _client is None or _client_key != api_key:
        _client = AsyncSarvamAI(api_subscription_key=api_key, timeout=30.0)
        _client_key = api_key
    return _client


def _sdk_error_detail(exc: Exception, api_key: str) -> str:
    """Turn a Sarvam SDK error into a short message that never echoes the API key.

    Only the structured ``.body`` is used (never ``str(exc)`` for API errors,
    which can include request headers that contain the key).
    """
    status = getattr(exc, "status_code", None)
    body = getattr(exc, "body", None)
    detail = ""
    if isinstance(body, dict):
        error = body.get("error") if isinstance(body.get("error"), dict) else body
        if isinstance(error, dict):
            code = str(error.get("code") or "").strip()
            message = str(error.get("message") or "").strip()
            if message:
                detail = f"Sarvam error ({code}): {message}" if code else f"Sarvam error: {message}"
    if not detail:
        if status is not None:
            detail = f"Sarvam API error (status {status})."
        else:
            message = str(exc).strip()
            detail = f"Sarvam API error: {type(exc).__name__}" + (f": {message}" if message else "")
    if api_key and api_key in detail:
        detail = detail.replace(api_key, "[redacted]")
    return detail


def check_sarvam_configuration() -> Dict[str, Any]:
    api_key = get_sarvam_api_key()
    if not api_key:
        return {
            "configured": False,
            "provider": "sarvam_ai",
            "fallback": "browser_web_speech",
            "ui_message": (
                "Voice service is not configured yet. "
                "You can use text input for now. "
                "To enable Sarvam AI voice, add SARVAM_API_KEY to the backend .env file."
            ),
            "message": "Sarvam API key is not configured; using browser speech/text fallback.",
        }

    return {
        "configured": True,
        "provider": "sarvam_ai",
        "fallback": "browser_web_speech",
        "ui_message": "Sarvam AI voice (STT + TTS) is active.",
        "message": "Sarvam API key is configured on backend.",
    }


async def transcribe_audio(
    audio_bytes: bytes,
    filename: str = "recording.webm",
    content_type: str = "audio/webm",
    language: str = "kn",
) -> Dict[str, Any]:
    """Transcribe audio bytes via Sarvam AI (saaras:v4, mode=transcribe)."""
    api_key = get_sarvam_api_key()
    lang_code = normalize_sarvam_language(language)

    if not api_key:
        return {
            "success": False,
            "provider": "fallback",
            "configured": False,
            "language_code": lang_code,
            "transcript": "",
            "error": "Sarvam API key is not configured on backend.",
        }

    if not audio_bytes:
        return {
            "success": False,
            "provider": "sarvam_ai",
            "configured": True,
            "language_code": lang_code,
            "transcript": "",
            "error": "Empty audio payload received.",
        }

    try:
        client = _get_client(api_key)
        response = await client.speech_to_text.transcribe(
            file=(
                filename or "recording.webm",
                audio_bytes,
                normalize_audio_content_type(content_type),
            ),
            model=os.getenv("SARVAM_STT_MODEL", STT_MODEL),
            mode="transcribe",
            language_code=lang_code,
        )
    except Exception as exc:  # noqa: BLE001 - always return a structured fallback, never raise
        return {
            "success": False,
            "provider": "sarvam_ai",
            "configured": True,
            "language_code": lang_code,
            "transcript": "",
            "error": _sdk_error_detail(exc, api_key),
        }

    transcript = (getattr(response, "transcript", "") or "").strip()
    return {
        "success": bool(transcript),
        "provider": "sarvam_ai",
        "configured": True,
        "language_code": getattr(response, "language_code", None) or lang_code,
        "transcript": transcript,
        "error": "" if transcript else "No speech transcript returned.",
    }


async def synthesize_speech(text: str, language: str = "kn") -> Dict[str, Any]:
    """Synthesize speech via Sarvam AI (bulbul:v4-flash)."""
    api_key = get_sarvam_api_key()
    lang_code = normalize_sarvam_language(language)
    cleaned_text = (text or "").strip()

    if not cleaned_text:
        return {
            "success": False,
            "provider": "none",
            "configured": bool(api_key),
            "language_code": lang_code,
            "audio_base64": None,
            "error": "No text provided for speech synthesis.",
        }

    if not api_key:
        return {
            "success": False,
            "provider": "fallback",
            "configured": False,
            "language_code": lang_code,
            "audio_base64": None,
            "error": "Sarvam API key is not configured; use browser speech synthesis fallback.",
        }

    speaker = DEFAULT_TTS_SPEAKERS.get(lang_code, "simran_en_customer")
    try:
        client = _get_client(api_key)
        response = await client.text_to_speech.convert(
            text=cleaned_text[:2400],
            language_code=lang_code,
            speaker=speaker,
            model=os.getenv("SARVAM_TTS_MODEL", TTS_MODEL),
            pace=0.95,
            output_audio_codec="wav",
        )
    except Exception as exc:  # noqa: BLE001 - always return a structured fallback, never raise
        return {
            "success": False,
            "provider": "sarvam_ai",
            "configured": True,
            "language_code": lang_code,
            "audio_base64": None,
            "error": _sdk_error_detail(exc, api_key),
        }

    audios = getattr(response, "audios", None) or []
    audio_b64 = audios[0] if audios else None
    return {
        "success": bool(audio_b64),
        "provider": "sarvam_ai",
        "configured": True,
        "language_code": lang_code,
        "audio_base64": audio_b64,
        "mime_type": "audio/wav",
        "error": "" if audio_b64 else "No audio generated.",
    }
