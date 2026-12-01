"""Structured symptom collection and patient summary generation for ArogyaVaani.

Handles multilingual (Kannada and English) structured intake without diagnosing
or prescribing, and halts immediately when deterministic safety rules detect
potential emergency warning signs.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import time
import uuid

from safety_engine import check_urgency


STEP_ORDER = ("chief_complaint", "duration", "severity", "context", "completed")

# Keep symptom data only for the duration of an active conversation.
SESSION_TTL_SECONDS = 2 * 60 * 60  # 2 hours
MAX_SESSIONS = 500

PROMPTS = {
    "en": {
        "ask_chief_complaint": (
            "Namaskara! I am ArogyaVaani. I can help organize your health concern and guide you "
            "to public healthcare services, though I cannot diagnose or prescribe medicines. "
            "What main symptom or health concern are you experiencing today?"
        ),
        "ask_duration": (
            "Thank you. How long have you had this symptom (for example: started today, "
            "2-3 days, or more than a week)?"
        ),
        "ask_severity": (
            "Is this symptom mild, moderate, or severe, and is it affecting daily activities "
            "such as eating, sleeping, or walking?"
        ),
        "ask_context": (
            "Are there any other symptoms (such as fever, cough, dizziness, or rash) or "
            "relevant details like age group? Please do not share passwords, OTPs, or Aadhaar numbers."
        ),
        "completed_smartphone": (
            "Thank you. I have prepared your structured symptom summary below for a doctor or "
            "health worker. I cannot diagnose your condition. You can now use the official "
            "eSanjeevani portal for teleconsultation or visit your nearest Primary Health Centre (PHC)."
        ),
        "completed_keypad": (
            "Thank you. I have recorded your symptoms for a health worker. Please visit your "
            "nearest Primary Health Centre (PHC), Ayushman Arogya Mandir, or contact your local "
            "ASHA worker for assisted teleconsultation."
        ),
        "uncertain_followup": (
            "Could you describe your specific symptom (for example: fever, body pain, cough, "
            "or stomach discomfort)? If it is an emergency, please call 112 immediately."
        ),
    },
    "kn": {
        "ask_chief_complaint": (
            "ನಮಸ್ಕಾರ! ನಾನು ಆರೋಗ್ಯವಾಣಿ. ನಾನು ರೋಗ ನಿರ್ಣಯ ಮಾಡುವುದಿಲ್ಲ ಅಥವಾ ಔಷಧಿ ಸೂಚಿಸುವುದಿಲ್ಲ, "
            "ಆದರೆ ನಿಮ್ಮ ಆರೋಗ್ಯ ಸಮಸ್ಯೆಯನ್ನು ಸಂಗ್ರಹಿಸಿ ಸರಿಯಾದ ಸೇವೆಗೆ ಮಾರ್ಗದರ್ಶನ ನೀಡುತ್ತೇನೆ. "
            "ಇಂದು ನಿಮಗೆ ಯಾವ ಮುಖ್ಯ ಆರೋಗ್ಯ ತೊಂದರೆ ಅಥವಾ ಲಕ್ಷಣವಿದೆ?"
        ),
        "ask_duration": (
            "ಧನ್ಯವಾದಗಳು. ಈ ತೊಂದರೆ ಎಷ್ಟು ದಿನಗಳಿಂದ ಇದೆ? (ಉದಾಹರಣೆಗೆ: ಇಂದಿನಿಂದ, 2-3 ದಿನಗಳಿಂದ, ಅಥವಾ ಒಂದು ವಾರಕ್ಕೂ ಹೆಚ್ಚು)"
        ),
        "ask_severity": (
            "ಈ ತೊಂದರೆ ಸ್ವಲ್ಪಮಟ್ಟಿಗೆ ಇದೆಯೇ, ಮಧ್ಯಮವಾಗಿದೆಯೇ ಅಥವಾ ತೀವ್ರವಾಗಿದೆಯೇ? "
            "ಇದು ಊಟ, ನಿದ್ರೆ ಅಥವಾ ನಡೆದಾಡುವುದಕ್ಕೆ ತೊಂದರೆ ಕೊಡುತ್ತಿದೆಯೇ?"
        ),
        "ask_context": (
            "ಜ್ವರ, ಕೆಮ್ಮು, ತಲೆಸುತ್ತು ಮುಂತಾದ ಬೇರೆ ಲಕ್ಷಣಗಳಿವೆಯೇ ಅಥವಾ ವಯಸ್ಸಿನ ವಿವರ ಹಂಚಿಕೊಳ್ಳಲು ಬಯಸುತ್ತೀರಾ? "
            "ದಯವಿಟ್ಟು OTP, ಪಾಸ್‌ವರ್ಡ್ ಅಥವಾ ಆಧಾರ್ ಸಂಖ್ಯೆಯನ್ನು ಹಂಚಿಕೊಳ್ಳಬೇಡಿ."
        ),
        "completed_smartphone": (
            "ಧನ್ಯವಾದಗಳು. ವೈದ್ಯರು ಅಥವಾ ಆರೋಗ್ಯ ಕಾರ್ಯಕರ್ತರಿಗೆ ತೋರಿಸಲು ನಿಮ್ಮ ಲಕ್ಷಣಗಳ ಸಾರಾಂಶ ಸಿದ್ಧವಾಗಿದೆ. "
            "ನಾನು ರೋಗ ನಿರ್ಣಯ ಮಾಡುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ಅಧಿಕೃತ eSanjeevani ಪೋರ್ಟಲ್ ಮೂಲಕ ವೈದ್ಯರನ್ನು ಸಂಪರ್ಕಿಸಿ "
            "ಅಥವಾ ಹತ್ತಿರದ ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರಕ್ಕೆ (PHC) ಭೇಟಿ ನೀಡಿ."
        ),
        "completed_keypad": (
            "ಧನ್ಯವಾದಗಳು. ನಿಮ್ಮ ಮಾಹಿತಿಯನ್ನು ದಾಖಲಿಸಲಾಗಿದೆ. ಸಹಾಯದೊಂದಿಗೆ ವೈದ್ಯರ ಸಲಹೆ ಪಡೆಯಲು "
            "ದಯವಿಟ್ಟು ಹತ್ತಿರದ ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರ (PHC), ಆಯುಷ್ಮಾನ್ ಆರೋಗ್ಯ ಮಂದಿರ ಅಥವಾ ಆಶಾ ಕಾರ್ಯಕರ್ತರನ್ನು ಸಂಪರ್ಕಿಸಿ."
        ),
        "uncertain_followup": (
            "ದಯವಿಟ್ಟು ನಿಮ್ಮ ತೊಂದರೆಯನ್ನು ಸ್ವಲ್ಪ ಸ್ಪಷ್ಟವಾಗಿ ತಿಳಿಸಿ (ಉದಾಹರಣೆಗೆ: ಜ್ವರ, ಕೆಮ್ಮು, ಹೊಟ್ಟೆ ನೋವು). "
            "ತುರ್ತು ಪರಿಸ್ಥಿತಿಯಾಗಿದ್ದರೆ ತಕ್ಷಣ 112 ಗೆ ಕರೆ ಮಾಡಿ."
        ),
    },
}


class ConversationStore:
    """In-memory session store for hackathon demonstration (privacy-conscious, non-persistent)."""

    def __init__(self) -> None:
        self._sessions: Dict[str, Dict[str, Any]] = {}

    def _prune(self, now: float) -> None:
        """Drop stale sessions so symptom data is not retained indefinitely."""
        expired = [
            sid
            for sid, session in self._sessions.items()
            if now - session.get("_last_seen", now) > SESSION_TTL_SECONDS
        ]
        for sid in expired:
            del self._sessions[sid]
        if len(self._sessions) > MAX_SESSIONS:
            oldest = sorted(self._sessions.items(), key=lambda item: item[1].get("_last_seen", 0.0))
            for sid, _ in oldest[: len(self._sessions) - MAX_SESSIONS]:
                del self._sessions[sid]

    def get_or_create(
        self,
        session_id: Optional[str] = None,
        language: str = "en",
        channel: str = "smartphone",
    ) -> Dict[str, Any]:
        lang = "kn" if language and language.lower().startswith("kn") else "en"
        chan = "keypad_ivr" if channel == "keypad_ivr" else "smartphone"
        sid = session_id or str(uuid.uuid4())
        now = time.time()
        self._prune(now)

        if sid not in self._sessions:
            self._sessions[sid] = {
                "session_id": sid,
                "language": lang,
                "channel": chan,
                "step": "chief_complaint",
                "emergency_triggered": False,
                "safety": None,
                "answers": {
                    "chief_complaint": "",
                    "duration": "",
                    "severity": "",
                    "context": "",
                },
                "history": [],
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "_last_seen": now,
            }
        else:
            self._sessions[sid]["language"] = lang
            if channel:
                self._sessions[sid]["channel"] = chan
            self._sessions[sid]["_last_seen"] = now
        return self._sessions[sid]

    def reset(self, session_id: str, language: str = "en", channel: str = "smartphone") -> Dict[str, Any]:
        if session_id in self._sessions:
            del self._sessions[session_id]
        return self.get_or_create(session_id=session_id, language=language, channel=channel)

    def get(self, session_id: str) -> Optional[Dict[str, Any]]:
        session = self._sessions.get(session_id)
        if session and time.time() - session.get("_last_seen", 0.0) > SESSION_TTL_SECONDS:
            del self._sessions[session_id]
            return None
        return session

    def delete(self, session_id: str) -> bool:
        return self._sessions.pop(session_id, None) is not None


store = ConversationStore()


def build_patient_summary(session: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a structured, clinician-friendly summary from session state."""
    lang = session.get("language", "en")
    answers = session.get("answers", {})
    safety = session.get("safety") or {
        "level": "uncertain",
        "emergency": False,
        "emergency_number": "112",
        "matched_rules": [],
        "clinician_review_required": True,
    }

    if safety.get("level") == "emergency":
        recommended_pathway = (
            "EMERGENCY: Immediate emergency care — Call 112 (India) or go to nearest emergency department."
            if lang == "en"
            else "ತುರ್ತು: ತಕ್ಷಣ ವೈದ್ಯಕೀಯ ಸಹಾಯ ಪಡೆಯಿರಿ — 112 ಗೆ ಕರೆ ಮಾಡಿ ಅಥವಾ ಹತ್ತಿರದ ತುರ್ತು ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ."
        )
    elif session.get("channel") == "keypad_ivr":
        recommended_pathway = (
            "Primary Health Centre (PHC) / Ayushman Arogya Mandir / ASHA worker assisted teleconsultation."
            if lang == "en"
            else "ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರ (PHC) / ಆಯುಷ್ಮಾನ್ ಆರೋಗ್ಯ ಮಂದಿರ / ಆಶಾ ಕಾರ್ಯಕರ್ತರ ಸಹಾಯದಿಂದ ವೈದ್ಯರ ಸಲಹೆ."
        )
    else:
        recommended_pathway = (
            "Official eSanjeevani teleconsultation (https://esanjeevani.mohfw.gov.in/) or nearest PHC."
            if lang == "en"
            else "ಅಧಿಕೃತ eSanjeevani ಪೋರ್ಟಲ್ (https://esanjeevani.mohfw.gov.in/) ಅಥವಾ ಹತ್ತಿರದ PHC."
        )

    return {
        "session_id": session["session_id"],
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "language": lang,
        "channel": session.get("channel", "smartphone"),
        "urgency_level": safety.get("level", "uncertain"),
        "emergency_detected": bool(safety.get("emergency", False)),
        "matched_safety_rules": safety.get("matched_rules", []),
        "reported_symptoms": {
            "chief_complaint": answers.get("chief_complaint") or "Not yet provided",
            "duration": answers.get("duration") or "Not yet provided",
            "severity_and_impact": answers.get("severity") or "Not yet provided",
            "additional_context": answers.get("context") or "Not yet provided",
        },
        "recommended_pathway": recommended_pathway,
        "clinical_disclaimer": (
            "Patient-reported intake summary generated by ArogyaVaani for healthcare professional review. "
            "Not a medical diagnosis or prescription."
        ),
        "privacy_notice": "No OTPs, passwords, or voice recordings are retained.",
    }


def process_conversation_turn(
    user_message: str,
    session_id: Optional[str] = None,
    language: str = "en",
    channel: str = "smartphone",
) -> Dict[str, Any]:
    """Process one user turn with deterministic safety check before any intake logic."""
    session = store.get_or_create(session_id=session_id, language=language, channel=channel)
    lang = session["language"]
    text = (user_message or "").strip()

    # Deterministic safety check runs on EVERY message first (never bypassed).
    safety_result = check_urgency(text, language=lang)
    session["safety"] = safety_result
    session["updated_at"] = datetime.now(timezone.utc).isoformat()

    if text:
        session["history"].append(
            {
                "role": "user",
                "text": text,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )

    # 1. Emergency override — stop normal conversation immediately.
    if safety_result["level"] == "emergency":
        session["emergency_triggered"] = True
        if not session["answers"]["chief_complaint"]:
            session["answers"]["chief_complaint"] = text
        else:
            existing = session["answers"]["context"]
            session["answers"]["context"] = f"{existing}; {text}".strip("; ")
        session["step"] = "emergency_halted"
        reply = safety_result["message"]
        session["history"].append(
            {
                "role": "assistant",
                "text": reply,
                "safety_level": "emergency",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )
        return {
            "session_id": session["session_id"],
            "language": lang,
            "channel": session["channel"],
            "user_message": text,
            "safety": safety_result,
            "reply": reply,
            "step": session["step"],
            "emergency_halted": True,
            "summary": build_patient_summary(session),
        }

    # If emergency was already triggered in this session, keep emergency posture until reset.
    if session.get("emergency_triggered"):
        reply = MESSAGES_EMERGENCY_CONTINUE[lang]
        return {
            "session_id": session["session_id"],
            "language": lang,
            "channel": session["channel"],
            "user_message": text,
            "safety": {
                "level": "emergency",
                "emergency": True,
                "emergency_number": "112",
                "matched_rules": session["safety"].get("matched_rules", []),
                "message": reply,
                "clinician_review_required": True,
            },
            "reply": reply,
            "step": "emergency_halted",
            "emergency_halted": True,
            "summary": build_patient_summary(session),
        }

    # 2. Uncertain / empty input — do not advance as low risk; ask for clarification.
    if safety_result["level"] == "uncertain":
        if session["step"] == "chief_complaint":
            reply = f"{safety_result['message']} {PROMPTS[lang]['uncertain_followup']}"
        else:
            # On later steps (e.g. short duration like "2d"), allow non-empty answers >= 1 char if step > 0,
            # unless text itself is empty.
            if not text:
                reply = safety_result["message"]
                return _finalize_reply(session, text, safety_result, reply)
            # Short duration/severity answers are valid intake responses, still evaluated with caution
            return _advance_intake_step(session, text, safety_result)

        return _finalize_reply(session, text, safety_result, reply)

    # 3. Non-emergency specific response -> advance structured symptom intake.
    return _advance_intake_step(session, text, safety_result)


MESSAGES_EMERGENCY_CONTINUE = {
    "en": (
        "Emergency warning signs were already detected in this session. Please call 112 "
        "immediately or go to the nearest emergency hospital. Reset the session only if "
        "you are starting a new non-emergency inquiry."
    ),
    "kn": (
        "ಈ ಸಂಭಾಷಣೆಯಲ್ಲಿ ಈಗಾಗಲೇ ತುರ್ತು ಲಕ್ಷಣಗಳು ಪತ್ತೆಯಾಗಿವೆ. ದಯವಿಟ್ಟು ತಕ್ಷಣ 112 ಗೆ ಕರೆ ಮಾಡಿ "
        "ಅಥವಾ ಹತ್ತಿರದ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ. ಹೊಸ ಸಾಮಾನ್ಯ ವಿಚಾರಣೆಗಾಗಿ ಮಾತ್ರ ಸೆಷನ್ ಮರುಹೊಂದಿಸಿ."
    ),
}


def _advance_intake_step(
    session: Dict[str, Any],
    text: str,
    safety_result: Dict[str, Any],
) -> Dict[str, Any]:
    lang = session["language"]
    current_step = session["step"]

    # Re-evaluate combined symptoms across turns so compound red flags are never missed.
    if current_step == "chief_complaint":
        session["answers"]["chief_complaint"] = text
        session["step"] = "duration"
        reply = PROMPTS[lang]["ask_duration"]
    elif current_step == "duration":
        session["answers"]["duration"] = text
        session["step"] = "severity"
        reply = PROMPTS[lang]["ask_severity"]
    elif current_step == "severity":
        session["answers"]["severity"] = text
        session["step"] = "context"
        reply = PROMPTS[lang]["ask_context"]
    elif current_step == "context":
        session["answers"]["context"] = text
        session["step"] = "completed"
        reply = (
            PROMPTS[lang]["completed_keypad"]
            if session["channel"] == "keypad_ivr"
            else PROMPTS[lang]["completed_smartphone"]
        )
    else:
        # Already completed: append extra notes and keep non-diagnostic clinical guidance
        prev = session["answers"]["context"]
        session["answers"]["context"] = f"{prev}; {text}".strip("; ")
        reply = safety_result["message"]

    # Check combined narrative for safety as well
    combined_text = " ".join(v for v in session["answers"].values() if v)
    combined_safety = check_urgency(combined_text, language=lang)
    if combined_safety["level"] == "emergency":
        session["emergency_triggered"] = True
        session["safety"] = combined_safety
        session["step"] = "emergency_halted"
        reply = combined_safety["message"]
        return _finalize_reply(session, text, combined_safety, reply, emergency_halted=True)

    # Never classify a completed or partial symptom intake as "low_risk"
    effective_safety = {
        "level": "needs_assessment",
        "emergency": False,
        "emergency_number": "112",
        "matched_rules": [],
        "message": safety_result["message"],
        "clinician_review_required": True,
    }
    session["safety"] = effective_safety
    return _finalize_reply(session, text, effective_safety, reply, emergency_halted=False)


def _finalize_reply(
    session: Dict[str, Any],
    text: str,
    safety_result: Dict[str, Any],
    reply: str,
    emergency_halted: bool = False,
) -> Dict[str, Any]:
    session["history"].append(
        {
            "role": "assistant",
            "text": reply,
            "safety_level": safety_result["level"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )
    return {
        "session_id": session["session_id"],
        "language": session["language"],
        "channel": session["channel"],
        "user_message": text,
        "safety": safety_result,
        "reply": reply,
        "step": session["step"],
        "emergency_halted": emergency_halted,
        "summary": build_patient_summary(session),
    }
