r"""Minimal Sarvam AI API smoke test using the official `sarvamai` SDK.

Run from the repository root AFTER adding your real key to .env:

    .\.venv\Scripts\python.exe backend\sarvam_smoke_test.py

It makes real network calls to Sarvam and prints the ACTUAL outputs:
  1. Text-to-Speech (bulbul:v4-flash) for Kannada and English -> saves WAV files.
  2. Speech-to-Text (saaras:v4, mode=transcribe) on those WAV files.

If SARVAM_API_KEY is missing/blank it refuses to run and exits with code 2,
so we never pretend the tests succeeded.
"""

from __future__ import annotations

import asyncio
import base64
import os
import sys
import tempfile
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

from sarvamai import AsyncSarvamAI  # noqa: E402

TTS_MODEL = "bulbul:v4-flash"
STT_MODEL = "saaras:v4"
SPEAKERS = {
    "kn-IN": "chaitra_kn_conversation",
    "en-IN": "simran_en_customer",
}
SAMPLES = {
    "kn-IN": "ನಮಸ್ಕಾರ. ನನಗೆ ಎರಡು ದಿನಗಳಿಂದ ಜ್ವರ ಇದೆ.",
    "en-IN": "Hello. I have had a mild fever for two days.",
}


def _redact(text: str, secret: str) -> str:
    """Ensure the API key never appears in any printed output."""
    if secret and secret in text:
        return text.replace(secret, "[redacted]")
    return text


async def run() -> int:
    api_key = (os.getenv("SARVAM_API_KEY") or "").strip()
    if not api_key:
        print("=" * 64)
        print("SARVAM_API_KEY is not configured.")
        print("Add your real key to this line in D:\\ArogyaVaani\\.env :")
        print("    SARVAM_API_KEY=your_real_key_here")
        print("Then re-run: .\\.venv\\Scripts\\python.exe backend\\sarvam_smoke_test.py")
        print("Refusing to run so we do not pretend the API tests succeeded.")
        print("=" * 64)
        return 2

    client = AsyncSarvamAI(api_subscription_key=api_key)
    out_dir = Path(tempfile.gettempdir()) / "arogyavaani_sarvam_smoke"
    out_dir.mkdir(exist_ok=True)
    print(f"Output directory: {out_dir}\n")

    all_ok = True
    for lang_code, text in SAMPLES.items():
        lang = "kn" if lang_code.startswith("kn") else "en"
        wav_path = out_dir / f"tts_{lang}.wav"

        # --- Text-to-Speech ---
        print(f"--- Text-to-Speech [{lang}] model={TTS_MODEL} speaker={SPEAKERS[lang_code]} ---")
        try:
            tts = await client.text_to_speech.convert(
                text=text,
                language_code=lang_code,
                speaker=SPEAKERS[lang_code],
                model=TTS_MODEL,
                output_audio_codec="wav",
                speech_sample_rate=16000,
            )
            audio_b64 = tts.audios[0] if tts.audios else None
            if not audio_b64:
                print(f"[TTS {lang}] FAILED: no audio returned\n")
                all_ok = False
                continue
            audio_bytes = base64.b64decode(audio_b64)
            wav_path.write_bytes(audio_bytes)
            print(f"[TTS {lang}] OK  request_id={tts.request_id}")
            print(f"          speaker={SPEAKERS[lang_code]}  bytes={len(audio_bytes)}")
            print(f"          saved WAV -> {wav_path}\n")
        except Exception as exc:  # surface the real API error, do not hide it
            print(f"[TTS {lang}] FAILED: {_redact(f'{type(exc).__name__}: {exc}', api_key)}\n")
            all_ok = False
            continue

        # --- Speech-to-Text (reuse the generated WAV as the sample audio) ---
        print(f"--- Speech-to-Text [{lang}] model={STT_MODEL} mode=transcribe language={lang_code} ---")
        try:
            with wav_path.open("rb") as fh:
                stt = await client.speech_to_text.transcribe(
                    file=fh,
                    model=STT_MODEL,
                    mode="transcribe",
                    language_code=lang_code,
                )
            print(f"[STT {lang}] OK  request_id={stt.request_id}  language_code={stt.language_code}")
            print(f"          transcript={stt.transcript!r}\n")
        except Exception as exc:
            print(f"[STT {lang}] FAILED: {_redact(f'{type(exc).__name__}: {exc}', api_key)}\n")
            all_ok = False

    print("=" * 64)
    print("RESULT:", "ALL TESTS PASSED" if all_ok else "SOME TESTS FAILED (see above)")
    print("=" * 64)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(run()))
