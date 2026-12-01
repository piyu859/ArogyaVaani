"""Deterministic, clinician-reviewable safety engine for ArogyaVaani.

This module intentionally uses transparent, rule-based checks rather than an LLM
to classify potential emergency warning signs and uncertain inputs. All clinical
escalation rules must be reviewed by qualified healthcare professionals before
real-world deployment.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Dict, List


@dataclass(frozen=True)
class SafetyRule:
    rule_id: str
    category: str
    english_label: str
    kannada_label: str
    keywords: tuple[str, ...]


EMERGENCY_RULES: tuple[SafetyRule, ...] = (
    SafetyRule(
        rule_id="RED_FLAG_BREATHING",
        category="breathing_difficulty",
        english_label="Severe breathing difficulty",
        kannada_label="ತೀವ್ರ ಉಸಿರಾಟದ ತೊಂದರೆ",
        keywords=(
            "difficulty breathing",
            "trouble breathing",
            "cannot breathe",
            "can't breathe",
            "cant breathe",
            "hard to breathe",
            "unable to breathe",
            "shortness of breath",
            "breathless",
            "suffocating",
            "gasping for air",
            "not breathing",
            "stopped breathing",
            "usirata",
            "usiradalu kashta",
            "ಉಸಿರಾಟದ ತೊಂದರೆ",
            "ಉಸಿರಾಡಲು ಕಷ್ಟ",
            "ಉಸಿರಾಡಲು ಆಗುತ್ತಿಲ್ಲ",
            "ಉಸಿರು ಕಟ್ಟುತ್ತಿದೆ",
            "ಉಸಿರು ನಿಂತಿದೆ",
        ),
    ),
    SafetyRule(
        rule_id="RED_FLAG_UNCONSCIOUS",
        category="unconsciousness",
        english_label="Unconsciousness or unresponsiveness",
        kannada_label="ಪ್ರಜ್ಞೆ ತಪ್ಪಿರುವುದು / ಪ್ರತಿಕ್ರಿಯಿಸದಿರುವುದು",
        keywords=(
            "unconscious",
            "not conscious",
            "passed out",
            "fainted",
            "not waking up",
            "won't wake up",
            "unresponsive",
            "collapsed",
            "lost consciousness",
            "prajne tappide",
            "ಪ್ರಜ್ಞೆ ತಪ್ಪಿದೆ",
            "ಪ್ರಜ್ಞಾಹೀನ",
            "ಪ್ರಜ್ಞೆ ಇಲ್ಲ",
            "ಎಚ್ಚರವಾಗುತ್ತಿಲ್ಲ",
            "ಕುಸಿದು ಬಿದ್ದಿದ್ದಾರೆ",
            "ಮೂರ್ಛೆ ಹೋಗಿದ್ದಾರೆ",
        ),
    ),
    SafetyRule(
        rule_id="RED_FLAG_CHEST_PAIN",
        category="chest_pain",
        english_label="Severe chest pain or tightness",
        kannada_label="ತೀವ್ರ ಎದೆ ನೋವು ಅಥವಾ ಬಿಗಿತ",
        keywords=(
            "chest pain",
            "severe chest pain",
            "chest tightness",
            "chest pressure",
            "crushing chest",
            "heart attack",
            "pain in chest",
            "pain radiating to arm",
            "ede novu",
            "ಎದೆ ನೋವು",
            "ತೀವ್ರ ಎದೆ ನೋವು",
            "ಎದೆ ಬಿಗಿತ",
            "ಎದೆ ಹಿಡಿದಂತಿದೆ",
            "ಹೃದಯಾಘಾತ",
        ),
    ),
    SafetyRule(
        rule_id="RED_FLAG_STROKE",
        category="stroke_signs",
        english_label="Possible stroke warning signs",
        kannada_label="ಪಾರ್ಶ್ವವಾಯು (ಸ್ಟ್ರೋಕ್) ಲಕ್ಷಣಗಳು",
        keywords=(
            "face drooping",
            "facial droop",
            "one-sided weakness",
            "one sided weakness",
            "arm weakness",
            "leg weakness",
            "slurred speech",
            "cannot speak suddenly",
            "sudden confusion",
            "stroke",
            "paralysis",
            "paralyzed",
            "mukha jotu",
            "ಪಾರ್ಶ್ವವಾಯು",
            "ಮುಖ ಜೋತು",
            "ಮಾತು ತೊದಲುತ್ತಿದೆ",
            "ಮಾತನಾಡಲು ಆಗುತ್ತಿಲ್ಲ",
            "ಒಂದು ಬದಿ ದೌರ್ಬಲ್ಯ",
            "ಒಂದು ಕಡೆ ಶಕ್ತಿ ಇಲ್ಲ",
            "ಲಕ್ವಾ",
        ),
    ),
    SafetyRule(
        rule_id="RED_FLAG_BLEEDING",
        category="severe_bleeding",
        english_label="Severe or uncontrolled bleeding",
        kannada_label="ತೀವ್ರ ಅಥವಾ ನಿಲ್ಲದ ರಕ್ತಸ್ರಾವ",
        keywords=(
            "severe bleeding",
            "heavy bleeding",
            "uncontrolled bleeding",
            "bleeding won't stop",
            "bleeding not stopping",
            "lots of blood",
            "vomiting blood",
            "coughing blood",
            "coughing up blood",
            "raktasrava",
            "ತೀವ್ರ ರಕ್ತಸ್ರಾವ",
            "ರಕ್ತಸ್ರಾವ",
            "ರಕ್ತ ನಿಲ್ಲುತ್ತಿಲ್ಲ",
            "ಅತಿಯಾದ ರಕ್ತಸ್ರಾವ",
            "ರಕ್ತ ವಾಂತಿ",
            "ಕೆಮ್ಮುವಾಗ ರಕ್ತ",
        ),
    ),
    SafetyRule(
        rule_id="RED_FLAG_SEIZURE",
        category="seizures",
        english_label="Seizures or convulsions",
        kannada_label="ಫಿಟ್ಸ್ ಅಥವಾ ಸೆಳೆತ",
        keywords=(
            "seizure",
            "seizures",
            "convulsion",
            "convulsions",
            "fitting",
            "fits",
            "epileptic attack",
            "shaking uncontrollably",
            "ಫಿಟ್ಸ್",
            "ಸೆಳೆತ",
            "ಮೂರ್ಛೆ ರೋಗ",
            "ದೇಹ ನಡುಗುತ್ತಿದೆ",
        ),
    ),
    SafetyRule(
        rule_id="RED_FLAG_CRITICAL_TRAUMA_POISON",
        category="critical_emergency",
        english_label="Poisoning, severe burn, or severe allergic reaction",
        kannada_label="ವಿಷ ಸೇವನೆ, ತೀವ್ರ ಸುಟ್ಟ ಗಾಯ ಅಥವಾ ತೀವ್ರ ಅಲರ್ಜಿ",
        keywords=(
            "poison",
            "poisoning",
            "swallowed poison",
            "snake bite",
            "snakebite",
            "severe burn",
            "throat swelling",
            "tongue swelling",
            "anaphylaxis",
            "overdose",
            "ಹಾವು ಕಡಿತ",
            "ವಿಷ",
            "ಗಂಟಲು ಊತ",
            "ತೀವ್ರ ಸುಟ್ಟ ಗಾಯ",
        ),
    ),
)

UNCERTAIN_GENERIC_TERMS = {
    "help",
    "sick",
    "ill",
    "unwell",
    "not feeling well",
    "not well",
    "pain",
    "problem",
    "health issue",
    "something wrong",
    "idk",
    "dont know",
    "don't know",
    "unclear",
    "hello",
    "hi",
    "namaskara",
    "ನಮಸ್ಕಾರ",
    "ಸಹಾಯ",
    "ಹುಷಾರಿಲ್ಲ",
    "ಆರೋಗ್ಯ ಸರಿ ಇಲ್ಲ",
    "ನೋವು",
    "ತೊಂದರೆ",
    "ಏನೋ ಸಮಸ್ಯೆ",
    "ಗೊತ್ತಿಲ್ಲ",
}

MESSAGES = {
    "en": {
        "emergency": (
            "URGENT SAFETY ALERT: Your description includes potential emergency warning signs "
            "({signs}). Please stop using this assistant and seek immediate medical attention. "
            "In India, call 112 right away or go to the nearest emergency hospital."
        ),
        "uncertain": (
            "Your symptoms are not clear enough to assess safely. I cannot determine risk from "
            "incomplete information. Please tell me specifically what you are experiencing, or "
            "contact a doctor, PHC, or ASHA worker for clinical assessment. If this is urgent, call 112."
        ),
        "needs_assessment": (
            "Thank you for sharing. I cannot diagnose your condition or prescribe medicines. "
            "Please consult a qualified doctor (via eSanjeevani or your nearest PHC/ASHA worker) "
            "for proper clinical assessment. If symptoms worsen or emergency signs appear, call 112 immediately."
        ),
    },
    "kn": {
        "emergency": (
            "ತುರ್ತು ಸುರಕ್ಷತಾ ಎಚ್ಚರಿಕೆ: ನಿಮ್ಮ ವಿವರಣೆಯಲ್ಲಿ ಗಂಭೀರ ತುರ್ತು ಲಕ್ಷಣಗಳು ಕಂಡುಬಂದಿವೆ "
            "({signs}). ದಯವಿಟ್ಟು ತಕ್ಷಣವೇ ವೈದ್ಯಕೀಯ ಸಹಾಯ ಪಡೆಯಿರಿ. "
            "ಭಾರತದಲ್ಲಿ ತುರ್ತು ಸಹಾಯಕ್ಕಾಗಿ ತಕ್ಷಣ 112 ಗೆ ಕರೆ ಮಾಡಿ ಅಥವಾ ಹತ್ತಿರದ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ."
        ),
        "uncertain": (
            "ನಿಮ್ಮ ಲಕ್ಷಣಗಳು ಸ್ಪಷ್ಟವಾಗಿಲ್ಲ. ಅಪೂರ್ಣ ಮಾಹಿತಿಯ ಆಧಾರದ ಮೇಲೆ ಅಪಾಯವನ್ನು ಕಡಿಮೆ ಎಂದು ನಿರ್ಧರಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ. "
            "ದಯವಿಟ್ಟು ನಿಮ್ಮ ತೊಂದರೆಯನ್ನು ವಿವರಿಸಿ, ಅಥವಾ ವೈದ್ಯರು, ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರ (PHC) ಅಥವಾ ಆಶಾ ಕಾರ್ಯಕರ್ತರನ್ನು ಸಂಪರ್ಕಿಸಿ. "
            "ತುರ್ತು ಪರಿಸ್ಥಿತಿಯಾಗಿದ್ದರೆ ತಕ್ಷಣ 112 ಗೆ ಕರೆ ಮಾಡಿ."
        ),
        "needs_assessment": (
            "ಮಾಹಿತಿ ಹಂಚಿಕೊಂಡಿದ್ದಕ್ಕೆ ಧನ್ಯವಾದಗಳು. ನಾನು ರೋಗ ನಿರ್ಣಯ ಮಾಡಲು ಅಥವಾ ಔಷಧಿ ಸೂಚಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ. "
            "ಸರಿಯಾದ ವೈದ್ಯಕೀಯ ತಪಾಸಣೆಗಾಗಿ ಅರ್ಹ ವೈದ್ಯರನ್ನು (eSanjeevani ಅಥವಾ ಹತ್ತಿರದ PHC/ಆಶಾ ಕಾರ್ಯಕರ್ತರ ಮೂಲಕ) ಸಂಪರ್ಕಿಸಿ. "
            "ಲಕ್ಷಣಗಳು ತೀವ್ರವಾದರೆ ತಕ್ಷಣ 112 ಗೆ ಕರೆ ಮಾಡಿ."
        ),
    },
}


def _normalize_language(language: str | None) -> str:
    if language and language.lower().startswith("kn"):
        return "kn"
    return "en"


def _normalize_text(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", text.strip().lower())
    return cleaned


def _keyword_matches(normalized_text: str, keyword: str) -> bool:
    kw = keyword.lower()
    if kw.isascii():
        # Match whole phrases/words for ASCII to avoid partial false-positives like "fits" in "benefits"
        pattern = rf"(?<![a-z0-9]){re.escape(kw)}(?![a-z0-9])"
        return re.search(pattern, normalized_text) is not None
    return kw in normalized_text


def check_urgency(symptoms: str, language: str = "en") -> Dict:
    """Evaluate symptom text against deterministic safety rules.

    Returns a dictionary containing:
      - level: "emergency" | "uncertain" | "needs_assessment"
      - emergency: bool
      - emergency_number: "112"
      - matched_rules: list of triggered rule metadata
      - message: localized safety guidance
      - clinician_review_required: bool
    """
    lang = _normalize_language(language)

    if not symptoms or not symptoms.strip():
        return {
            "level": "uncertain",
            "emergency": False,
            "emergency_number": "112",
            "matched_rules": [],
            "message": MESSAGES[lang]["uncertain"],
            "clinician_review_required": True,
        }

    normalized = _normalize_text(symptoms)
    matched: List[Dict[str, str]] = []

    for rule in EMERGENCY_RULES:
        for kw in rule.keywords:
            if _keyword_matches(normalized, kw):
                matched.append(
                    {
                        "rule_id": rule.rule_id,
                        "category": rule.category,
                        "label": rule.kannada_label if lang == "kn" else rule.english_label,
                        "english_label": rule.english_label,
                        "kannada_label": rule.kannada_label,
                        "matched_term": kw,
                    }
                )
                break

    if matched:
        signs_text = ", ".join(item["label"] for item in matched)
        return {
            "level": "emergency",
            "emergency": True,
            "emergency_number": "112",
            "matched_rules": matched,
            "message": MESSAGES[lang]["emergency"].format(signs=signs_text),
            "clinician_review_required": True,
        }

    # Strip punctuation for uncertainty checks
    stripped = re.sub(r"[^\w\s\u0C80-\u0CFF]", "", normalized).strip()
    if len(stripped) < 3 or stripped in UNCERTAIN_GENERIC_TERMS:
        return {
            "level": "uncertain",
            "emergency": False,
            "emergency_number": "112",
            "matched_rules": [],
            "message": MESSAGES[lang]["uncertain"],
            "clinician_review_required": True,
        }

    return {
        "level": "needs_assessment",
        "emergency": False,
        "emergency_number": "112",
        "matched_rules": [],
        "message": MESSAGES[lang]["needs_assessment"],
        "clinician_review_required": True,
    }


def list_emergency_categories(language: str = "en") -> List[Dict[str, str]]:
    """Return human-readable red-flag categories for display in the Emergency pathway."""
    lang = _normalize_language(language)
    return [
        {
            "rule_id": rule.rule_id,
            "category": rule.category,
            "label": rule.kannada_label if lang == "kn" else rule.english_label,
            "english_label": rule.english_label,
            "kannada_label": rule.kannada_label,
        }
        for rule in EMERGENCY_RULES
    ]
