"""Simulated Telephone IVR Helpline Engine for Basic Keypad Phone Users.

IMPORTANT: This module powers a hackathon demonstration simulator. It does NOT
connect to a live PSTN telephone number or telecom carrier. Every response
explicitly marks `simulated: true` and directs keypad users only to offline /
assisted public healthcare channels (PHCs, Ayushman Arogya Mandirs, ASHA
workers, and 112 for emergencies) — never to websites or online videos.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional
import time
import uuid

from safety_engine import check_urgency


# Keep call data only for the duration of an active call.
IVR_TTL_SECONDS = 2 * 60 * 60  # 2 hours
MAX_CALLS = 500


IVR_COPY = {
    "en": {
        "welcome": (
            "[SIMULATED IVR HELPLINE] Welcome to ArogyaVaani Audio Helpline. "
            "Press 1 for Kannada, Press 2 for English, or Press 9 immediately for Emergency guidance."
        ),
        "main_menu": (
            "English selected. Press 1 to speak your health concern, "
            "Press 2 to hear nearest PHC & ASHA worker guidance, "
            "Press 9 for Emergency (112), or Press 0 to repeat."
        ),
        "listen_prompt": (
            "Please speak your main health symptom clearly after the tone. "
            "Remember, I cannot diagnose diseases or prescribe medicines."
        ),
        "phc_guidance": (
            "For assisted teleconsultation without a smartphone, please visit your nearest "
            "Primary Health Centre (PHC), Ayushman Arogya Mandir (Health & Wellness Centre), "
            "or contact your village ASHA worker. They can connect you to a doctor on your behalf. "
            "Press 1 to speak a symptom, or Press 9 for Emergency."
        ),
        "symptom_recorded": (
            "Thank you for sharing your symptom. Based on general navigation rules, "
            "I cannot diagnose your condition. Please visit your nearest Primary Health Centre (PHC) "
            "or speak with your local ASHA worker for a free assisted doctor consultation. "
            "If symptoms worsen, call 112 immediately. Press 0 to return to the main menu."
        ),
        "unclear_speech": (
            "I could not understand your symptom clearly. Please speak your symptom again "
            "(for example: fever, cough, or stomach pain), or visit your nearest PHC or ASHA worker. "
            "If this is urgent, hang up and call 112 immediately."
        ),
        "invalid_key": (
            "Invalid key pressed. Press 1 to speak your symptom, Press 2 for PHC & ASHA guidance, "
            "Press 9 for Emergency (112), or Press * to restart."
        ),
        "emergency_override": (
            "URGENT IVR SAFETY ALERT: Potential emergency warning signs detected. "
            "This helpline cannot provide emergency medical treatment. "
            "Please hang up and call 112 immediately, or ask someone nearby to take you to the nearest hospital."
        ),
        "call_ended": (
            "Call ended. Thank you for using ArogyaVaani. "
            "If this is an emergency, call 112 immediately."
        ),
    },
    "kn": {
        "welcome": (
            "[ಸಿಮ್ಯುಲೇಟೆಡ್ IVR ಸಹಾಯವಾಣಿ] ಆರೋಗ್ಯವಾಣಿ ದೂರವಾಣಿ ಸಹಾಯವಾಣಿಗೆ ಸ್ವಾಗತ. "
            "ಕನ್ನಡಕ್ಕಾಗಿ 1 ಒತ್ತಿರಿ, ಇಂಗ್ಲಿಷ್‌ಗಾಗಿ 2 ಒತ್ತಿರಿ, ಅಥವಾ ತುರ್ತು ಮಾರ್ಗದರ್ಶನಕ್ಕಾಗಿ ತಕ್ಷಣ 9 ಒತ್ತಿರಿ."
        ),
        "main_menu": (
            "ಕನ್ನಡ ಆಯ್ಕೆಯಾಗಿದೆ. ನಿಮ್ಮ ಆರೋಗ್ಯ ಸಮಸ್ಯೆಯನ್ನು ಹೇಳಲು 1 ಒತ್ತಿರಿ, "
            "ಹತ್ತಿರದ PHC ಮತ್ತು ಆಶಾ ಕಾರ್ಯಕರ್ತರ ಮಾರ್ಗದರ್ಶನಕ್ಕಾಗಿ 2 ಒತ್ತಿರಿ, "
            "ತುರ್ತು ಸಹಾಯಕ್ಕಾಗಿ (112) 9 ಒತ್ತಿರಿ, ಅಥವಾ ಪುನಃ ಕೇಳಲು 0 ಒತ್ತಿರಿ."
        ),
        "listen_prompt": (
            "ದಯವಿಟ್ಟು ಶಬ್ದದ ನಂತರ ನಿಮ್ಮ ಮುಖ್ಯ ಆರೋಗ್ಯ ತೊಂದರೆಯನ್ನು ಸ್ಪಷ್ಟವಾಗಿ ಹೇಳಿ. "
            "ನಾನು ರೋಗ ನಿರ್ಣಯ ಮಾಡುವುದಿಲ್ಲ ಅಥವಾ ಔಷಧಿ ಸೂಚಿಸುವುದಿಲ್ಲ."
        ),
        "phc_guidance": (
            "ಸ್ಮಾರ್ಟ್‌ಫೋನ್ ಇಲ್ಲದೆ ವೈದ್ಯರ ಸಲಹೆ ಪಡೆಯಲು, ದಯವಿಟ್ಟು ನಿಮ್ಮ ಹತ್ತಿರದ ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರ (PHC), "
            "ಆಯುಷ್ಮಾನ್ ಆರೋಗ್ಯ ಮಂದಿರ ಅಥವಾ ಗ್ರಾಮದ ಆಶಾ ಕಾರ್ಯಕರ್ತರನ್ನು ಸಂಪರ್ಕಿಸಿ. "
            "ಅವರು ನಿಮ್ಮ ಪರವಾಗಿ ವೈದ್ಯರೊಂದಿಗೆ ಸಂಪರ್ಕ ಕಲ್ಪಿಸಬಲ್ಲರು. "
            "ಲಕ್ಷಣ ಹೇಳಲು 1 ಒತ್ತಿರಿ, ಅಥವಾ ತುರ್ತು ಸಹಾಯಕ್ಕೆ 9 ಒತ್ತಿರಿ."
        ),
        "symptom_recorded": (
            "ನಿಮ್ಮ ಸಮಸ್ಯೆಯನ್ನು ಹಂಚಿಕೊಂಡಿದ್ದಕ್ಕೆ ಧನ್ಯವಾದಗಳು. ನಾನು ರೋಗ ನಿರ್ಣಯ ಮಾಡಲು ಸಾಧ್ಯವಿಲ್ಲ. "
            "ಸಹಾಯದೊಂದಿಗೆ ವೈದ್ಯರ ಸಲಹೆ ಪಡೆಯಲು ದಯವಿಟ್ಟು ಹತ್ತಿರದ ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರ (PHC) "
            "ಅಥವಾ ಆಶಾ ಕಾರ್ಯಕರ್ತರನ್ನು ಭೇಟಿ ಮಾಡಿ. ತೊಂದರೆ ಹೆಚ್ಚಾದರೆ ತಕ್ಷಣ 112 ಗೆ ಕರೆ ಮಾಡಿ. "
            "ಮುಖ್ಯ ಮೆನುಗೆ ಹಿಂತಿರುಗಲು 0 ಒತ್ತಿರಿ."
        ),
        "unclear_speech": (
            "ನಿಮ್ಮ ಸಮಸ್ಯೆ ಸ್ಪಷ್ಟವಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ (ಉದಾಹರಣೆಗೆ: ಜ್ವರ, ಕೆಮ್ಮು, ಹೊಟ್ಟೆ ನೋವು), "
            "ಅಥವಾ ಹತ್ತಿರದ PHC / ಆಶಾ ಕಾರ್ಯಕರ್ತರನ್ನು ಸಂಪರ್ಕಿಸಿ. ತುರ್ತು ಇದ್ದರೆ ತಕ್ಷಣ 112 ಗೆ ಕರೆ ಮಾಡಿ."
        ),
        "invalid_key": (
            "ತಪ್ಪಾದ ಕೀಲಿ ಒತ್ತಲಾಗಿದೆ. ಲಕ್ಷಣ ಹೇಳಲು 1 ಒತ್ತಿರಿ, PHC/ಆಶಾ ಮಾರ್ಗದರ್ಶನಕ್ಕೆ 2 ಒತ್ತಿರಿ, "
            "ತುರ್ತು ಸಹಾಯಕ್ಕೆ 9 ಒತ್ತಿರಿ, ಅಥವಾ ಮರುಪ್ರಾರಂಭಿಸಲು * ಒತ್ತಿರಿ."
        ),
        "emergency_override": (
            "ತುರ್ತು IVR ಸುರಕ್ಷತಾ ಎಚ್ಚರಿಕೆ: ಗಂಭೀರ ತುರ್ತು ಲಕ್ಷಣಗಳು ಕಂಡುಬಂದಿವೆ. "
            "ದಯವಿಟ್ಟು ತಕ್ಷಣ ಕರೆ ಕಡಿತಗೊಳಿಸಿ 112 ಗೆ ಕರೆ ಮಾಡಿ ಅಥವಾ ಹತ್ತಿರದ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ."
        ),
        "call_ended": (
            "ಕರೆ ಕೊನೆಗೊಂಡಿದೆ. ಆರೋಗ್ಯವಾಣಿ ಬಳಸಿದ್ದಕ್ಕೆ ಧನ್ಯವಾದಗಳು. "
            "ಇದು ತುರ್ತು ಪರಿಸ್ಥಿತಿಯಾದರೆ ತಕ್ಷಣ 112 ಗೆ ಕರೆ ಮಾಡಿ."
        ),
    },
}


class IVRSessionStore:
    def __init__(self) -> None:
        self._calls: Dict[str, Dict[str, Any]] = {}

    def _prune(self, now: float) -> None:
        """Drop stale calls so caller speech is not retained indefinitely."""
        expired = [
            cid
            for cid, call in self._calls.items()
            if now - call.get("_last_seen", now) > IVR_TTL_SECONDS
        ]
        for cid in expired:
            del self._calls[cid]
        if len(self._calls) > MAX_CALLS:
            oldest = sorted(self._calls.items(), key=lambda item: item[1].get("_last_seen", 0.0))
            for cid, _ in oldest[: len(self._calls) - MAX_CALLS]:
                del self._calls[cid]

    def get_or_create(self, call_id: Optional[str] = None, language: str = "kn") -> Dict[str, Any]:
        lang = "kn" if language and language.lower().startswith("kn") else "en"
        cid = call_id or f"sim-ivr-{uuid.uuid4().hex[:8]}"
        now = time.time()
        self._prune(now)
        if cid not in self._calls:
            self._calls[cid] = {
                "call_id": cid,
                "language": lang,
                "state": "language_select",
                "emergency_triggered": False,
                "last_symptom": "",
                "safety": None,
                "log": [],
                "started_at": datetime.now(timezone.utc).isoformat(),
                "_last_seen": now,
            }
        else:
            self._calls[cid]["_last_seen"] = now
        return self._calls[cid]

    def reset(self, call_id: str, language: str = "kn") -> Dict[str, Any]:
        if call_id in self._calls:
            del self._calls[call_id]
        return self.get_or_create(call_id=call_id, language=language)


ivr_store = IVRSessionStore()


def process_ivr_step(
    call_id: Optional[str] = None,
    dtmf_digit: Optional[str] = None,
    spoken_text: Optional[str] = None,
    language: str = "kn",
) -> Dict[str, Any]:
    """Advance the simulated telephone IVR call based on DTMF digit or caller speech."""
    call = ivr_store.get_or_create(call_id=call_id, language=language)
    digit = (dtmf_digit or "").strip()
    speech = (spoken_text or "").strip()

    # Global restart key '*'
    if digit == "*":
        call = ivr_store.reset(call["call_id"], language=language)
        prompt = IVR_COPY[call["language"]]["welcome"]
        return _ivr_response(call, prompt, action="restarted")

    # Global emergency key '9'
    if digit == "9":
        call["emergency_triggered"] = True
        call["state"] = "emergency"
        call["safety"] = {
            "level": "emergency",
            "emergency": True,
            "emergency_number": "112",
            "matched_rules": [{"rule_id": "IVR_KEY_9", "label": "Caller pressed 9 for Emergency"}],
        }
        prompt = IVR_COPY[call["language"]]["emergency_override"]
        call["log"].append({"input": "DTMF:9", "prompt": prompt})
        return _ivr_response(call, prompt, action="emergency_halted")

    # Once an emergency is detected, keep repeating emergency guidance until '*'.
    # This prevents another key from silently returning the caller to a normal menu.
    if call["emergency_triggered"]:
        prompt = IVR_COPY[call["language"]]["emergency_override"]
        logged_input = f"DTMF:{digit}" if digit else (f"VOICE:{speech}" if speech else "INPUT")
        call["log"].append({"input": logged_input, "prompt": prompt})
        return _ivr_response(call, prompt, action="emergency_halted")

    # Hang-up key '#'
    if digit == "#":
        call["state"] = "ended"
        prompt = IVR_COPY[call["language"]]["call_ended"]
        call["log"].append({"input": "DTMF:#", "prompt": prompt})
        return _ivr_response(call, prompt, action="call_ended")

    # Always run deterministic safety check if spoken_text is supplied
    if speech:
        safety = check_urgency(speech, language=call["language"])
        call["safety"] = safety
        if safety["level"] == "emergency":
            call["emergency_triggered"] = True
            call["state"] = "emergency"
            call["last_symptom"] = speech
            prompt = safety["message"]
            call["log"].append({"input": f"VOICE:{speech}", "prompt": prompt})
            return _ivr_response(call, prompt, action="emergency_halted")

        if safety["level"] == "uncertain":
            prompt = IVR_COPY[call["language"]]["unclear_speech"]
            call["log"].append({"input": f"VOICE:{speech}", "prompt": prompt})
            return _ivr_response(call, prompt, action="clarify_speech")

        call["last_symptom"] = speech
        call["state"] = "completed_guidance"
        prompt = IVR_COPY[call["language"]]["symptom_recorded"]
        call["log"].append({"input": f"VOICE:{speech}", "prompt": prompt})
        return _ivr_response(call, prompt, action="assisted_referral")

    # Initial welcome when neither digit nor speech is passed
    if not digit:
        prompt = IVR_COPY[call["language"]]["welcome"]
        return _ivr_response(call, prompt, action="awaiting_language_dtmf")

    # State-driven DTMF handling
    if call["state"] == "language_select":
        if digit == "1":
            call["language"] = "kn"
            call["state"] = "main_menu"
            prompt = IVR_COPY["kn"]["main_menu"]
        elif digit == "2":
            call["language"] = "en"
            call["state"] = "main_menu"
            prompt = IVR_COPY["en"]["main_menu"]
        else:
            prompt = IVR_COPY[call["language"]]["welcome"]
        call["log"].append({"input": f"DTMF:{digit}", "prompt": prompt})
        return _ivr_response(call, prompt, action="menu_prompt")

    # Main menu or post-guidance navigation
    lang = call["language"]
    if digit == "1":
        call["state"] = "listening_symptom"
        prompt = IVR_COPY[lang]["listen_prompt"]
        action = "awaiting_caller_speech"
    elif digit == "2":
        call["state"] = "phc_guidance"
        prompt = IVR_COPY[lang]["phc_guidance"]
        action = "phc_asha_guidance"
    elif digit == "0":
        call["state"] = "main_menu"
        prompt = IVR_COPY[lang]["main_menu"]
        action = "menu_prompt"
    else:
        prompt = IVR_COPY[lang]["invalid_key"]
        action = "invalid_key"

    call["log"].append({"input": f"DTMF:{digit}", "prompt": prompt})
    return _ivr_response(call, prompt, action=action)


def _ivr_response(call: Dict[str, Any], prompt: str, action: str) -> Dict[str, Any]:
    return {
        "simulated": True,
        "disclaimer": (
            "Simulated Keypad IVR demonstration only. No live telephone number or carrier line is active."
        ),
        "call_id": call["call_id"],
        "language": call["language"],
        "state": call["state"],
        "action": action,
        "emergency_halted": bool(call["emergency_triggered"]),
        "emergency_number": "112",
        "spoken_prompt": prompt,
        "last_symptom": call["last_symptom"],
        "safety": call["safety"],
        "log": call["log"][-8:],
    }
