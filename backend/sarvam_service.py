"""Sarvam AI Speech-to-Text and Text-to-Speech integration for ArogyaVaani.

Reads SARVAM_API_KEY exclusively from backend environment variables.
When credentials are unavailable or an upstream request fails, returns a
structured fallback status so the frontend can gracefully use browser Web Speech
or text input without failing silently or exposing secrets.
"""

from __future__ import annotations

import os
from typing import Any, Dict

from dotenv import load_dotenv
import httpx

load_dotenv()

SARVAM_BASE_URL = "https://api.sarvam.ai"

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


def get_sarvam_api_key() -> str:
    return (os.getenv("SARVAM_API_KEY") or "").strip()


def normalize_sarvam_language(language: str | None) -> str:
    if not language:
        return "en-IN"
    return LANGUAGE_MAP.get(language.strip().lower(), "kn-IN" if "kn" in language.lower() else "en-IN")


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
    """Transcribe audio bytes via Sarvam AI REST STT endpoint."""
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

    headers = {"api-subscription-key": api_key}
    files = {"file": (filename or "recording.webm", audio_bytes, content_type or "audio/webm")}
    data = {
        "model": os.getenv("SARVAM_STT_MODEL", "saaras:v4"),
        "language_code": lang_code,
    }

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                f"{SARVAM_BASE_URL}/speech-to-text",
                headers=headers,
                files=files,
                data=data,
            )
        if resp.status_code != 200:
            return {
                "success": False,
                "provider": "sarvam_ai",
                "configured": True,
                "language_code": lang_code,
                "transcript": "",
                "error": f"Sarvam STT returned status {resp.status_code}.",
            }
        payload = resp.json()
        transcript = (payload.get("transcript") or "").strip()
        return {
            "success": bool(transcript),
            "provider": "sarvam_ai",
            "configured": True,
            "language_code": payload.get("language_code") or lang_code,
            "transcript": transcript,
            "error": "" if transcript else "No speech transcript returned.",
        }
    except httpx.HTTPError:
        return {
            "success": False,
            "provider": "sarvam_ai",
            "configured": True,
            "language_code": lang_code,
            "transcript": "",
            "error": "Could not reach Sarvam STT service; please use text or browser voice.",
        }


async def synthesize_speech(text: str, language: str = "kn") -> Dict[str, Any]:
    """Synthesize speech via Sarvam AI REST TTS endpoint (Bulbul)."""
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

    headers = {
        "api-subscription-key": api_key,
        "Content-Type": "application/json",
    }
    payload = {
        "text": cleaned_text[:2400],
        "language_code": lang_code,
        "model": os.getenv("SARVAM_TTS_MODEL", "bulbul:v4-flash"),
        "speaker": DEFAULT_TTS_SPEAKERS.get(lang_code, "simran_en_customer"),
        "pace": 0.95,
    }

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                f"{SARVAM_BASE_URL}/text-to-speech",
                headers=headers,
                json=payload,
            )
        if resp.status_code != 200:
            return {
                "success": False,
                "provider": "sarvam_ai",
                "configured": True,
                "language_code": lang_code,
                "audio_base64": None,
                "error": f"Sarvam TTS returned status {resp.status_code}.",
            }
        data = resp.json()
        audios = data.get("audios") or []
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
    except httpx.HTTPError:
        return {
            "success": False,
            "provider": "sarvam_ai",
            "configured": True,
            "language_code": lang_code,
            "audio_base64": None,
            "error": "Could not reach Sarvam TTS service; falling back to browser voice.",
        }
