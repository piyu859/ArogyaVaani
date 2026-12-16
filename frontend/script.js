/* ArogyaVaani Frontend Application
 * Multilingual (Kannada & English) voice-first healthcare navigation assistant.
 * Connects to the local FastAPI backend when served locally, Docker nginx's
 * same-origin /api proxy on :8080, or the deployed backend on Vercel.
 */

// Backend API base URL.
// - Deployed frontend (Vercel): the FastAPI service deployed on Vercel.
// - Docker/Nginx (:8080 or :80): same-origin `/api`, proxied to backend:8000.
// - Local dev (localhost/127.0.0.1 other ports, or file://): the local FastAPI
//   server on :8000 so voice STT/TTS work end-to-end.
const VERCEL_BACKEND_URL = 'https://arogya-vaani-azure.vercel.app';
const LOCAL_BACKEND_URL = 'http://127.0.0.1:8000';
const IS_VERCEL_HOST = /(^|\.)vercel\.app$/i.test(window.location.hostname);
const IS_DOCKER_NGINX =
  !IS_VERCEL_HOST && ['80', '8080'].includes(window.location.port);
const IS_LOCAL_HOST =
  window.location.protocol === 'file:' ||
  ['localhost', '127.0.0.1', '::1', '[::1]'].includes(window.location.hostname);
const BACKEND_BASE_URL = IS_VERCEL_HOST
  ? VERCEL_BACKEND_URL
  : IS_DOCKER_NGINX
  ? window.location.origin
  : IS_LOCAL_HOST
  ? LOCAL_BACKEND_URL
  : VERCEL_BACKEND_URL;
const API_BASE = `${BACKEND_BASE_URL}/api`;

const I18N = {
  en: {
    top_emergency_text:
      'Emergency signs (chest pain, trouble breathing, unconsciousness, stroke, heavy bleeding, seizures)? Do not wait.',
    call_112_now: 'Call 112 Now',
    emergency_guide_btn: 'Emergency Pathway',
    brand_name: 'ArogyaVaani',
    tagline: 'Your Voice. Your Language. Your Health.',
    not_ai_doctor_badge: 'Assistance Only • Not an AI Doctor',
    hero_heading: 'Voice-first healthcare navigation in your language',
    hero_sub:
      'Designed for rural communities, elderly citizens, and first-time digital users. Speak your health concern to organize symptoms, connect to public healthcare, or get immediate emergency guidance.',
    pathway_1_badge: 'Pathway 1',
    pathway_1_title: 'Smartphone Users',
    pathway_1_desc: 'Voice assistant, symptom summary, eSanjeevani & tutorials',
    pathway_2_badge: 'Pathway 2 • Simulated',
    pathway_2_title: 'Keypad Phone Helpline',
    pathway_2_desc: 'Simulated voice IVR directing to PHC & ASHA workers',
    pathway_3_badge: 'Pathway 3 • Urgent',
    pathway_3_title: 'Emergency (Call 112)',
    pathway_3_desc: 'Deterministic red-flag detection & immediate 112 guidance',
    emergency_detected_chip: 'EMERGENCY WARNING SIGNS DETECTED',
    emergency_alert_heading: 'Stop Routine Assistant — Seek Immediate Medical Care',
    call_112_large: 'CALL 112 (INDIA)',
    emergency_no_delay_note: 'ArogyaVaani never delays emergency care for AI processing.',
    start_new_inquiry: 'Start New Non-Emergency Inquiry',
    assistant_title: 'Voice & Symptom Assistant',
    assistant_subtitle: 'Tap the microphone to speak in Kannada or English, or type below.',
    auto_speak_on: 'Spoken Replies: ON',
    auto_speak_off: 'Spoken Replies: OFF',
    reset_btn: 'New Chat',
    step_1: '1. Main Symptom',
    step_2: '2. Duration',
    step_3: '3. Severity',
    step_4: '4. Other Details',
    step_5: '5. Summary',
    mic_ready: 'Tap Microphone to Speak',
    mic_listening: 'Listening... Tap again to stop',
    mic_processing: 'Processing speech...',
    mic_helper: 'Speak clearly in Kannada or English',
    quick_examples_label: 'Try an example:',
    chat_placeholder: 'Or type your symptoms here (e.g. fever for 2 days)...',
    type_symptom_label: 'Type your symptom or answer',
    send_btn: 'Send',
    summary_title: 'Patient Symptom Summary',
    summary_subtitle: 'For doctors, PHC staff & ASHA workers',
    urgency_pending: 'In Progress',
    urgency_assessment: 'Needs Clinical Assessment',
    urgency_uncertain: 'Uncertain — Human Review',
    urgency_emergency: 'EMERGENCY — CALL 112',
    sum_chief: 'Main Symptom',
    sum_duration: 'Duration',
    sum_severity: 'Severity & Impact',
    sum_context: 'Additional Context',
    sum_pathway: 'Recommended Next Step',
    sum_pathway_default: 'Complete questions or consult a healthcare professional.',
    summary_disclaimer: 'General assistance summary only — not a medical diagnosis or prescription.',
    copy_summary_btn: 'Copy Summary',
    copied_summary_btn: 'Copied!',
    print_summary_btn: 'Print',
    official_gov_badge: 'Official Government Telemedicine',
    esanjeevani_title: 'Connect to eSanjeevani',
    esanjeevani_desc:
      'Use the official Ministry of Health & Family Welfare portal for free doctor teleconsultation from your smartphone.',
    privacy_title: 'Your Privacy & Safety:',
    privacy_body:
      'ArogyaVaani NEVER collects eSanjeevani OTPs, passwords, or Aadhaar details. You log in directly on the official portal.',
    open_esanjeevani_btn: 'Open Official eSanjeevani Portal ↗',
    tutorials_tag: 'Interactive Regional-Language Guides',
    tutorials_title: 'Step-by-Step Healthcare Tutorials (Kannada & English)',
    tutorials_subtitle: 'Tap "Listen" on any guide to hear spoken instructions in your selected language.',
    sim_badge: 'SIMULATED DEMONSTRATION',
    sim_notice:
      'No live phone number or telecom line is connected in this prototype. This simulator demonstrates how basic keypad phone users interact via voice IVR.',
    ivr_sim_label: 'SIMULATED CALL',
    ivr_listen_btn: '🔊 Hear Prompt',
    ivr_restart_btn: '↻ Restart Call',
    ivr_caller_speech_label: 'Simulate Caller Voice Response (when prompted to speak):',
    ivr_speak_btn: 'Speak',
    ivr_speech_placeholder: 'e.g. Fever for 2 days / ಜ್ವರ',
    ivr_send_speech: 'Reply',
    keypad_guidance_title: 'How Keypad Phone Users Get Care',
    keypad_guidance_intro:
      'Basic keypad phones cannot open websites or watch online videos. Therefore, the IVR helpline provides spoken-only navigation to offline human support:',
    kp_point_1_title: 'Primary Health Centres (PHC) & Ayushman Arogya Mandirs:',
    kp_point_1_body: 'Visit your nearest government health centre for in-person checkups or assisted teleconsultation.',
    kp_point_2_title: 'ASHA & Community Health Workers:',
    kp_point_2_body: 'Local ASHA workers can use their tablet/smartphone to connect keypad phone users to eSanjeevani doctors.',
    kp_point_3_title: 'Immediate Emergency Escalation (112):',
    kp_point_3_body: 'Pressing 9 or speaking red-flag symptoms immediately instructs the caller to hang up and dial 112.',
    ivr_transcript_title: 'Simulated IVR Call Transcript',
    ivr_log_empty: 'Call log will appear here as you press keys or speak.',
    em_pathway_tag: 'PATHWAY 3 • ZERO AI DELAY',
    em_pathway_heading: 'Immediate Emergency Guidance — Call 112',
    em_pathway_sub:
      'ArogyaVaani uses deterministic, clinician-reviewable safety rules (not an LLM) to detect life-threatening warning signs immediately. When an emergency is suspected, all routine intake stops.',
    em_signs_title: 'Recognized Emergency Warning Signs',
    em_signs_sub:
      'If you or someone near you has any of these symptoms, seek emergency hospital care or call 112 right now:',
    em_tester_title: 'Deterministic Safety Rule Check (Demo)',
    em_tester_sub:
      'Test how the deterministic backend safety engine evaluates English or Kannada inputs without waiting for an AI model:',
    em_test_placeholder: 'e.g. chest pain / ಉಸಿರಾಡಲು ಕಷ್ಟ / mild fever',
    em_test_label: 'Enter symptom to check safety rules',
    em_check_btn: 'Check Safety Rule',
    footer_disclaimer:
      'ArogyaVaani is an informational & navigation prototype for the India Runs on Voice Hackathon. It does not diagnose diseases, prescribe medicines, or replace qualified doctors. Clinical rules require review by medical professionals before real-world deployment.',
    footer_emergency: 'India Emergency Helpline: <strong>112</strong>',
    welcome_chat:
      'Namaskara! I am ArogyaVaani. I cannot diagnose diseases or prescribe medicines, but I can help record your symptoms and guide you to eSanjeevani or public healthcare. What main symptom are you experiencing today?',
    voice_sarvam_ready: 'Voice: Sarvam AI + Browser Ready',
    voice_browser_fallback: 'Voice: Browser + Text Input (No API Key)',
    voice_backend_offline: 'Backend Offline — Check FastAPI Server',
    listen_btn: '🔊 Listen',
    replay_btn: '🔊 Listen',
  },
  kn: {
    top_emergency_text:
      'ತುರ್ತು ಲಕ್ಷಣಗಳಿವೆಯೇ (ಎದೆ ನೋವು, ಉಸಿರಾಟದ ತೊಂದರೆ, ಪ್ರಜ್ಞೆ ತಪ್ಪುವುದು, ಪಾರ್ಶ್ವವಾಯು, ತೀವ್ರ ರಕ್ತಸ್ರಾವ, ಫಿಟ್ಸ್)? ತಡಮಾಡಬೇಡಿ.',
    call_112_now: 'ಈಗಲೇ 112 ಗೆ ಕರೆ ಮಾಡಿ',
    emergency_guide_btn: 'ತುರ್ತು ಮಾರ್ಗದರ್ಶನ',
    brand_name: 'ಆರೋಗ್ಯವಾಣಿ (ArogyaVaani)',
    tagline: 'ನಿಮ್ಮ ಧ್ವನಿ. ನಿಮ್ಮ ಭಾಷೆ. ನಿಮ್ಮ ಆರೋಗ್ಯ.',
    not_ai_doctor_badge: 'ಸಹಾಯ ಮಾತ್ರ • AI ವೈದ್ಯರಲ್ಲ',
    hero_heading: 'ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿ ಧ್ವನಿ-ಆಧಾರಿತ ಆರೋಗ್ಯ ಮಾರ್ಗದರ್ಶನ',
    hero_sub:
      'ಗ್ರಾಮೀಣ ಸಮುದಾಯಗಳು, ಹಿರಿಯ ನಾಗರಿಕರು ಮತ್ತು ಸ್ಮಾರ್ಟ್‌ಫೋನ್ ಬಳಕೆಯಲ್ಲಿ ತೊಂದರೆ ಇರುವವರಿಗಾಗಿ ರೂಪಿಸಲಾಗಿದೆ. ನಿಮ್ಮ ಆರೋಗ್ಯ ತೊಂದರೆಯನ್ನು ಹೇಳಿ, ಸಾರಾಂಶ ಪಡೆಯಿರಿ ಅಥವಾ ತುರ್ತು ಸಹಾಯ ಪಡೆಯಿರಿ.',
    pathway_1_badge: 'ಮಾರ್ಗ 1',
    pathway_1_title: 'ಸ್ಮಾರ್ಟ್‌ಫೋನ್ ಬಳಕೆದಾರರು',
    pathway_1_desc: 'ಧ್ವನಿ ಸಹಾಯಕ, ಲಕ್ಷಣ ಸಾರಾಂಶ, eSanjeevani ಮತ್ತು ಮಾರ್ಗದರ್ಶಿ',
    pathway_2_badge: 'ಮಾರ್ಗ 2 • ಸಿಮ್ಯುಲೇಟೆಡ್',
    pathway_2_title: 'ಕೀಪ್ಯಾಡ್ ಫೋನ್ ಸಹಾಯವಾಣಿ',
    pathway_2_desc: 'PHC ಮತ್ತು ಆಶಾ ಕಾರ್ಯಕರ್ತರಿಗೆ ಮಾರ್ಗದರ್ಶಿಸುವ IVR ಪ್ರದರ್ಶನ',
    pathway_3_badge: 'ಮಾರ್ಗ 3 • ತುರ್ತು',
    pathway_3_title: 'ತುರ್ತು ಸಹಾಯ (112 ಕರೆ)',
    pathway_3_desc: 'ತಕ್ಷಣದ ಅಪಾಯ ಪತ್ತೆ ಮತ್ತು 112 ತುರ್ತು ಮಾರ್ಗದರ್ಶನ',
    emergency_detected_chip: 'ತುರ್ತು ಅಪಾಯದ ಲಕ್ಷಣಗಳು ಪತ್ತೆಯಾಗಿವೆ',
    emergency_alert_heading: 'ಸಾಮಾನ್ಯ ಸಹಾಯ ನಿಲ್ಲಿಸಿ — ತಕ್ಷಣ ವೈದ್ಯಕೀಯ ಚಿಕಿತ್ಸೆ ಪಡೆಯಿರಿ',
    call_112_large: '112 ಗೆ ಕರೆ ಮಾಡಿ (ಭಾರತ)',
    emergency_no_delay_note: 'ಆರೋಗ್ಯವಾಣಿ ತುರ್ತು ಚಿಕಿತ್ಸೆಯನ್ನು AI ಪ್ರಕ್ರಿಯೆಗಾಗಿ ವಿಳಂಬ ಮಾಡುವುದಿಲ್ಲ.',
    start_new_inquiry: 'ಹೊಸ ಸಾಮಾನ್ಯ ವಿಚಾರಣೆ ಪ್ರಾರಂಭಿಸಿ',
    assistant_title: 'ಧ್ವನಿ ಮತ್ತು ಲಕ್ಷಣ ಸಹಾಯಕ',
    assistant_subtitle: 'ಕನ್ನಡ ಅಥವಾ ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಮಾತನಾಡಲು ಮೈಕ್ರೊಫೋನ್ ಒತ್ತಿರಿ, ಅಥವಾ ಕೆಳಗೆ ಟೈಪ್ ಮಾಡಿ.',
    auto_speak_on: 'ಧ್ವನಿ ಉತ್ತರ: ಆನ್',
    auto_speak_off: 'ಧ್ವನಿ ಉತ್ತರ: ಆಫ್',
    reset_btn: 'ಹೊಸ ಸಂಭಾಷಣೆ',
    step_1: '1. ಮುಖ್ಯ ಲಕ್ಷಣ',
    step_2: '2. ಅವಧಿ',
    step_3: '3. ತೀವ್ರತೆ',
    step_4: '4. ಇತರ ವಿವರ',
    step_5: '5. ಸಾರಾಂಶ',
    mic_ready: 'ಮಾತನಾಡಲು ಮೈಕ್ರೊಫೋನ್ ಒತ್ತಿರಿ',
    mic_listening: 'ಕೇಳಿಸಿಕೊಳ್ಳುತ್ತಿದೆ... ನಿಲ್ಲಿಸಲು ಮತ್ತೆ ಒತ್ತಿರಿ',
    mic_processing: 'ಧ್ವನಿಯನ್ನು ಪರಿಶೀಲಿಸುತ್ತಿದೆ...',
    mic_helper: 'ಕನ್ನಡ ಅಥವಾ ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಸ್ಪಷ್ಟವಾಗಿ ಮಾತನಾಡಿ',
    quick_examples_label: 'ಉದಾಹರಣೆ ಪ್ರಯತ್ನಿಸಿ:',
    chat_placeholder: 'ಅಥವಾ ನಿಮ್ಮ ಲಕ್ಷಣಗಳನ್ನು ಇಲ್ಲಿ ಟೈಪ್ ಮಾಡಿ (ಉದಾ: ೨ ದಿನಗಳಿಂದ ಜ್ವರ)...',
    type_symptom_label: 'ನಿಮ್ಮ ಲಕ್ಷಣ ಅಥವಾ ಉತ್ತರವನ್ನು ಟೈಪ್ ಮಾಡಿ',
    send_btn: 'ಕಳುಹಿಸಿ',
    summary_title: 'ರೋಗಿಯ ಲಕ್ಷಣಗಳ ಸಾರಾಂಶ',
    summary_subtitle: 'ವೈದ್ಯರು, PHC ಸಿಬ್ಬಂದಿ ಮತ್ತು ಆಶಾ ಕಾರ್ಯಕರ್ತರಿಗಾಗಿ',
    urgency_pending: 'ಪ್ರಗತಿಯಲ್ಲಿದೆ',
    urgency_assessment: 'ವೈದ್ಯಕೀಯ ತಪಾಸಣೆ ಅಗತ್ಯ',
    urgency_uncertain: 'ಅಸ್ಪಷ್ಟ — ವೈದ್ಯರ ಪರಿಶೀಲನೆ ಅಗತ್ಯ',
    urgency_emergency: 'ತುರ್ತು — 112 ಗೆ ಕರೆ ಮಾಡಿ',
    sum_chief: 'ಮುಖ್ಯ ಲಕ್ಷಣ',
    sum_duration: 'ಎಷ್ಟು ದಿನಗಳಿಂದ',
    sum_severity: 'ತೀವ್ರತೆ ಮತ್ತು ಪರಿಣಾಮ',
    sum_context: 'ಹೆಚ್ಚುವರಿ ವಿವರ',
    sum_pathway: 'ಶಿಫಾರಸು ಮಾಡಿದ ಮುಂದಿನ ಹಂತ',
    sum_pathway_default: 'ಪ್ರಶ್ನೆಗಳನ್ನು ಪೂರ್ಣಗೊಳಿಸಿ ಅಥವಾ ವೈದ್ಯರನ್ನು ಸಂಪರ್ಕಿಸಿ.',
    summary_disclaimer: 'ಸಾಮಾನ್ಯ ಸಹಾಯ ಸಾರಾಂಶ ಮಾತ್ರ — ಇದು ವೈದ್ಯಕೀಯ ರೋಗ ನಿರ್ಣಯ ಅಥವಾ ಔಷಧಿ ಚೀಟಿಯಲ್ಲ.',
    copy_summary_btn: 'ಸಾರಾಂಶ ನಕಲಿಸಿ',
    copied_summary_btn: 'ನಕಲಿಸಲಾಗಿದೆ!',
    print_summary_btn: 'ಮುದ್ರಿಸಿ',
    official_gov_badge: 'ಅಧಿಕೃತ ಸರ್ಕಾರಿ ಟೆಲಿಮೆಡಿಸಿನ್',
    esanjeevani_title: 'eSanjeevani ಗೆ ಸಂಪರ್ಕಿಸಿ',
    esanjeevani_desc:
      'ನಿಮ್ಮ ಸ್ಮಾರ್ಟ್‌ಫೋನ್ ಮೂಲಕ ಉಚಿತ ವೈದ್ಯರ ಸಲಹೆಗಾಗಿ ಅಧಿಕೃತ ಕೇಂದ್ರ ಆರೋಗ್ಯ ಸಚಿವಾಲಯದ ಪೋರ್ಟಲ್ ಬಳಸಿ.',
    privacy_title: 'ನಿಮ್ಮ ಗೌಪ್ಯತೆ ಮತ್ತು ಸುರಕ್ಷತೆ:',
    privacy_body:
      'ಆರೋಗ್ಯವಾಣಿ ಎಂದಿಗೂ eSanjeevani OTP, ಪಾಸ್‌ವರ್ಡ್ ಅಥವಾ ಆಧಾರ್ ವಿವರಗಳನ್ನು ಕೇಳುವುದಿಲ್ಲ. ನೀವು ನೇರವಾಗಿ ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಲಾಗಿನ್ ಆಗುತ್ತೀರಿ.',
    open_esanjeevani_btn: 'ಅಧಿಕೃತ eSanjeevani ಪೋರ್ಟಲ್ ತೆರೆಯಿರಿ ↗',
    tutorials_tag: 'ಪ್ರಾದೇಶಿಕ ಭಾಷಾ ಮಾರ್ಗದರ್ಶಿಗಳು',
    tutorials_title: 'ಹಂತ-ಹಂತದ ಆರೋಗ್ಯ ಮಾರ್ಗದರ್ಶಿಗಳು (ಕನ್ನಡ ಮತ್ತು ಇಂಗ್ಲಿಷ್)',
    tutorials_subtitle: 'ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿ ಧ್ವನಿ ಸೂಚನೆಗಳನ್ನು ಕೇಳಲು "ಕೇಳಿ" ಬಟನ್ ಒತ್ತಿರಿ.',
    sim_badge: 'ಸಿಮ್ಯುಲೇಟೆಡ್ ಪ್ರದರ್ಶನ',
    sim_notice:
      'ಈ ಪ್ರೋಟೋಟೈಪ್‌ನಲ್ಲಿ ಲೈವ್ ಫೋನ್ ಸಂಖ್ಯೆ ಸಂಪರ್ಕಗೊಂಡಿಲ್ಲ. ಸಾಮಾನ್ಯ ಕೀಪ್ಯಾಡ್ ಫೋನ್ ಬಳಕೆದಾರರು ಧ್ವನಿ IVR ಮೂಲಕ ಹೇಗೆ ಸಹಾಯ ಪಡೆಯುತ್ತಾರೆ ಎಂಬುದನ್ನು ಇದು ತೋರಿಸುತ್ತದೆ.',
    ivr_sim_label: 'ಸಿಮ್ಯುಲೇಟೆಡ್ ಕರೆ',
    ivr_listen_btn: '🔊 ಧ್ವನಿ ಕೇಳಿ',
    ivr_restart_btn: '↻ ಕರೆ ಮರುಪ್ರಾರಂಭಿಸಿ',
    ivr_caller_speech_label: 'ಕರೆ ಮಾಡಿದವರ ಧ್ವನಿ ಉತ್ತರವನ್ನು ಪರೀಕ್ಷಿಸಿ:',
    ivr_speak_btn: 'ಮಾತನಾಡಿ',
    ivr_speech_placeholder: 'ಉದಾ: ೨ ದಿನಗಳಿಂದ ಜ್ವರ / chest pain',
    ivr_send_speech: 'ಉತ್ತರಿಸಿ',
    keypad_guidance_title: 'ಕೀಪ್ಯಾಡ್ ಫೋನ್ ಬಳಕೆದಾರರಿಗೆ ಆರೋಗ್ಯ ಸೇವೆ',
    keypad_guidance_intro:
      'ಸಾಮಾನ್ಯ ಕೀಪ್ಯಾಡ್ ಫೋನ್‌ಗಳಲ್ಲಿ ವೆಬ್‌ಸೈಟ್ ಅಥವಾ ಆನ್‌ಲೈನ್ ವೀಡಿಯೊ ನೋಡಲು ಸಾಧ್ಯವಿಲ್ಲ. ಆದ್ದರಿಂದ IVR ಧ್ವನಿಯ ಮೂಲಕವೇ ಆಫ್‌ಲೈನ್ ಸಹಾಯಕ್ಕೆ ಮಾರ್ಗದರ್ಶಿಸುತ್ತದೆ:',
    kp_point_1_title: 'ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರ (PHC) ಮತ್ತು ಆಯುಷ್ಮಾನ್ ಆರೋಗ್ಯ ಮಂದಿರ:',
    kp_point_1_body: 'ವೈದ್ಯಕೀಯ ತಪಾಸಣೆ ಅಥವಾ ಸಹಾಯದೊಂದಿಗೆ ಟೆಲಿಕನ್ಸಲ್ಟೇಶನ್‌ಗಾಗಿ ಹತ್ತಿರದ ಸರ್ಕಾರಿ ಆರೋಗ್ಯ ಕೇಂದ್ರಕ್ಕೆ ಭೇಟಿ ನೀಡಿ.',
    kp_point_2_title: 'ಆಶಾ ಮತ್ತು ಸಮುದಾಯ ಆರೋಗ್ಯ ಕಾರ್ಯಕರ್ತರು:',
    kp_point_2_body: 'ಸ್ಥಳೀಯ ಆಶಾ ಕಾರ್ಯಕರ್ತರು ತಮ್ಮ ಟ್ಯಾಬ್ಲೆಟ್/ಫೋನ್ ಮೂಲಕ ಕೀಪ್ಯಾಡ್ ಬಳಕೆದಾರರನ್ನು eSanjeevani ವೈದ್ಯರೊಂದಿಗೆ ಸಂಪರ್ಕಿಸಬಲ್ಲರು.',
    kp_point_3_title: 'ತಕ್ಷಣದ ತುರ್ತು ಸಹಾಯ (112):',
    kp_point_3_body: '9 ಒತ್ತಿದರೆ ಅಥವಾ ಅಪಾಯದ ಲಕ್ಷಣಗಳನ್ನು ಹೇಳಿದರೆ ತಕ್ಷಣ ಕರೆ ಕಡಿತಗೊಳಿಸಿ 112 ಗೆ ಕರೆ ಮಾಡಲು ಸೂಚಿಸಲಾಗುತ್ತದೆ.',
    ivr_transcript_title: 'ಸಿಮ್ಯುಲೇಟೆಡ್ IVR ಕರೆ ವಿವರ',
    ivr_log_empty: 'ನೀವು ಕೀಲಿ ಒತ್ತಿದಾಗ ಅಥವಾ ಮಾತನಾಡಿದಾಗ ಕರೆ ವಿವರ ಇಲ್ಲಿ ಕಾಣಿಸುತ್ತದೆ.',
    em_pathway_tag: 'ಮಾರ್ಗ 3 • ಶೂನ್ಯ AI ವಿಳಂಬ',
    em_pathway_heading: 'ತಕ್ಷಣದ ತುರ್ತು ಮಾರ್ಗದರ್ಶನ — 112 ಗೆ ಕರೆ ಮಾಡಿ',
    em_pathway_sub:
      'ಆರೋಗ್ಯವಾಣಿ ಜೀವಕ್ಕೆ ಅಪಾಯ ತರುವ ಲಕ್ಷಣಗಳನ್ನು ತಕ್ಷಣ ಗುರುತಿಸಲು ನೇರ Python ಸುರಕ್ಷತಾ ನಿಯಮಗಳನ್ನು ಬಳಸುತ್ತದೆ (AI ಮಾದರಿಗಾಗಿ ಕಾಯುವುದಿಲ್ಲ).',
    em_signs_title: 'ಗುರುತಿಸಲಾಗುವ ತುರ್ತು ಅಪಾಯದ ಲಕ್ಷಣಗಳು',
    em_signs_sub: 'ನಿಮಗೆ ಅಥವಾ ನಿಮ್ಮ ಹತ್ತಿರದವರಿಗೆ ಈ ಲಕ್ಷಣಗಳಿದ್ದರೆ ತಕ್ಷಣ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ ಅಥವಾ 112 ಗೆ ಕರೆ ಮಾಡಿ:',
    em_tester_title: 'ಸುರಕ್ಷತಾ ನಿಯಮ ಪರೀಕ್ಷೆ (ಡೆಮೊ)',
    em_tester_sub: 'ಕನ್ನಡ ಅಥವಾ ಇಂಗ್ಲಿಷ್ ಲಕ್ಷಣಗಳನ್ನು ನೇರವಾಗಿ ಪರೀಕ್ಷಿಸಿ:',
    em_test_placeholder: 'ಉದಾ: ಎದೆ ನೋವು / difficulty breathing / ಜ್ವರ',
    em_test_label: 'ಸುರಕ್ಷತಾ ನಿಯಮ ಪರಿಶೀಲಿಸಲು ಲಕ್ಷಣವನ್ನು ನಮೂದಿಸಿ',
    em_check_btn: 'ಸುರಕ್ಷತೆ ಪರೀಕ್ಷಿಸಿ',
    footer_disclaimer:
      'ಆರೋಗ್ಯವಾಣಿ ಮಾಹಿತಿ ಮತ್ತು ಮಾರ್ಗದರ್ಶನ ಪ್ರೋಟೋಟೈಪ್ ಆಗಿದೆ. ಇದು ರೋಗ ನಿರ್ಣಯ ಮಾಡುವುದಿಲ್ಲ ಅಥವಾ ಔಷಧಿ ಸೂಚಿಸುವುದಿಲ್ಲ. ನೈಜ ಬಳಕೆಗೆ ಮುನ್ನ ವೈದ್ಯಕೀಯ ತಜ್ಞರ ಪರಿಶೀಲನೆ ಅಗತ್ಯ.',
    footer_emergency: 'ಭಾರತ ತುರ್ತು ಸಹಾಯವಾಣಿ: <strong>112</strong>',
    welcome_chat:
      'ನಮಸ್ಕಾರ! ನಾನು ಆರೋಗ್ಯವಾಣಿ. ನಾನು ರೋಗ ನಿರ್ಣಯ ಮಾಡುವುದಿಲ್ಲ ಅಥವಾ ಔಷಧಿ ಸೂಚಿಸುವುದಿಲ್ಲ, ಆದರೆ ನಿಮ್ಮ ಲಕ್ಷಣಗಳನ್ನು ದಾಖಲಿಸಿ eSanjeevani ಅಥವಾ ಸಾರ್ವಜನಿಕ ಆರೋಗ್ಯ ಸೇವೆಗೆ ಮಾರ್ಗದರ್ಶನ ನೀಡುತ್ತೇನೆ. ಇಂದು ನಿಮಗೆ ಯಾವ ಮುಖ್ಯ ತೊಂದರೆ ಇದೆ?',
    voice_sarvam_ready: 'ಧ್ವನಿ: Sarvam AI + ಬ್ರೌಸರ್ ಸಿದ್ಧ',
    voice_browser_fallback: 'ಧ್ವನಿ: ಬ್ರೌಸರ್ + ಟೆಕ್ಸ್ಟ್ ಇನ್‌ಪುಟ್ (API Key ಇಲ್ಲ)',
    voice_backend_offline: 'ಸರ್ವರ್ ಸಂಪರ್ಕವಿಲ್ಲ — FastAPI ಪರಿಶೀಲಿಸಿ',
    listen_btn: '🔊 ಕೇಳಿ',
    replay_btn: '🔊 ಕೇಳಿ',
  },
};

const QUICK_EXAMPLES = {
  en: [
    { label: 'Fever & cough', text: 'I have fever and cough' },
    { label: '2 days duration', text: 'Started 2 days ago' },
    { label: 'Chest pain (Emergency)', text: 'Severe chest pain', danger: true },
    { label: 'Not feeling well (Uncertain)', text: 'Not feeling well' },
  ],
  kn: [
    { label: 'ಜ್ವರ ಮತ್ತು ಕೆಮ್ಮು', text: 'ನನಗೆ ಜ್ವರ ಮತ್ತು ಕೆಮ್ಮು ಇದೆ' },
    { label: '೨ ದಿನಗಳಿಂದ', text: '೨ ದಿನಗಳಿಂದ ಇದೆ' },
    { label: 'ತೀವ್ರ ಎದೆ ನೋವು (ತುರ್ತು)', text: 'ತೀವ್ರ ಎದೆ ನೋವು', danger: true },
    { label: 'ಹುಷಾರಿಲ್ಲ (ಅಸ್ಪಷ್ಟ)', text: 'ಹುಷಾರಿಲ್ಲ' },
  ],
};

const TUTORIALS = {
  en: [
    {
      title: '1. Registering on Official eSanjeevani',
      steps: [
        'Tap "Open Official eSanjeevani Portal" above.',
        'Choose Patient Registration and verify your mobile number directly on the government site.',
        'Never share OTPs or passwords with any third-party app or caller.',
      ],
      speech:
        'Guide one: How to register on official eSanjeevani. Tap Open Official eSanjeevani Portal, enter your mobile number directly on the government website, and never share your OTP with anyone else.',
    },
    {
      title: '2. Preparing for Your Video Consultation',
      steps: [
        'Keep your ArogyaVaani Symptom Summary visible or copied.',
        'Sit in a well-lit quiet area with any old prescriptions or medicine strips nearby.',
        'Tell the doctor your main symptom, duration, and any ongoing medicines.',
      ],
      speech:
        'Guide two: Preparing for your doctor call. Keep your symptom summary ready, sit in a quiet place with your previous prescriptions nearby, and explain your main symptom and duration.',
    },
    {
      title: '3. When to Call 112 Immediately',
      steps: [
        'Do not wait for an online consultation during severe chest pain or breathing trouble.',
        'Watch for stroke signs: face drooping, arm weakness, or slurred speech.',
        'Call 112 right away for unconsciousness, heavy bleeding, or seizures.',
      ],
      speech:
        'Guide three: When to call 112 immediately. Never wait for online chat if someone has chest pain, difficulty breathing, unconsciousness, stroke signs, severe bleeding, or seizures. Call 112 immediately.',
    },
  ],
  kn: [
    {
      title: '೧. ಅಧಿಕೃತ eSanjeevani ಯಲ್ಲಿ ನೋಂದಣಿ ಮಾಡುವುದು ಹೇಗೆ',
      steps: [
        'ಮೇಲಿರುವ "ಅಧಿಕೃತ eSanjeevani ಪೋರ್ಟಲ್ ತೆರೆಯಿರಿ" ಬಟನ್ ಒತ್ತಿರಿ.',
        'ರೋಗಿ ನೋಂದಣಿ ಆಯ್ಕೆಮಾಡಿ ಸರ್ಕಾರಿ ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿಯೇ ನಿಮ್ಮ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯನ್ನು ದೃಢೀಕರಿಸಿ.',
        'OTP ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್ ಅನ್ನು ಬೇರೆ ಯಾರಿಗೂ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.',
      ],
      speech:
        'ಮಾರ್ಗದರ್ಶಿ ಒಂದು: ಅಧಿಕೃತ eSanjeevani ಪೋರ್ಟಲ್ ತೆರೆಯಿರಿ. ಸರ್ಕಾರಿ ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿಯೇ ನಿಮ್ಮ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ ನಮೂದಿಸಿ. ನಿಮ್ಮ OTP ಅನ್ನು ಯಾರಿಗೂ ನೀಡಬೇಡಿ.',
    },
    {
      title: '೨. ವೈದ್ಯರ ವೀಡಿಯೊ ಸಮಾಲೋಚನೆಗೆ ಸಿದ್ಧತೆ',
      steps: [
        'ಆರೋಗ್ಯವಾಣಿಯಲ್ಲಿ ತಯಾರಾದ ಲಕ್ಷಣಗಳ ಸಾರಾಂಶವನ್ನು ಹತ್ತಿರ ಇಟ್ಟುಕೊಳ್ಳಿ.',
        'ಶಾಂತವಾದ ಮತ್ತು ಬೆಳಕಿರುವ ಸ್ಥಳದಲ್ಲಿ ಕುಳಿತು ಹಳೆಯ ಔಷಧಿ ಚೀಟಿಗಳನ್ನು ಇಟ್ಟುಕೊಳ್ಳಿ.',
        'ನಿಮ್ಮ ಮುಖ್ಯ ತೊಂದರೆ ಮತ್ತು ಅದು ಎಷ್ಟು ದಿನಗಳಿಂದ ಇದೆ ಎಂಬುದನ್ನು ವೈದ್ಯರಿಗೆ ತಿಳಿಸಿ.',
      ],
      speech:
        'ಮಾರ್ಗದರ್ಶಿ ಎರಡು: ವೈದ್ಯರೊಂದಿಗೆ ಮಾತನಾಡುವಾಗ ನಿಮ್ಮ ಲಕ್ಷಣಗಳ ಸಾರಾಂಶ ಮತ್ತು ಹಳೆಯ ಔಷಧಿ ಚೀಟಿಗಳನ್ನು ಹತ್ತಿರ ಇಟ್ಟುಕೊಳ್ಳಿ.',
    },
    {
      title: '೩. ಯಾವಾಗ ತಕ್ಷಣ 112 ಗೆ ಕರೆ ಮಾಡಬೇಕು',
      steps: [
        'ತೀವ್ರ ಎದೆ ನೋವು ಅಥವಾ ಉಸಿರಾಟದ ತೊಂದರೆ ಇದ್ದಾಗ ಆನ್‌ಲೈನ್ ಸಲಹೆಗಾಗಿ ಕಾಯಬೇಡಿ.',
        'ಮುಖ ಜೋತು ಬೀಳುವುದು, ಒಂದು ಬದಿ ದೌರ್ಬಲ್ಯ ಅಥವಾ ಮಾತು ತೊದಲಿದರೆ ತಕ್ಷಣ ಗಮನಿಸಿ.',
        'ಪ್ರಜ್ಞೆ ತಪ್ಪಿದರೆ, ರಕ್ತ ನಿಲ್ಲದಿದ್ದರೆ ಅಥವಾ ಫಿಟ್ಸ್ ಬಂದರೆ ತಕ್ಷಣ 112 ಗೆ ಕರೆ ಮಾಡಿ.',
      ],
      speech:
        'ಮಾರ್ಗದರ್ಶಿ ಮೂರು: ಎದೆ ನೋವು, ಉಸಿರಾಟದ ತೊಂದರೆ, ಪ್ರಜ್ಞೆ ತಪ್ಪುವುದು, ಪಾರ್ಶ್ವವಾಯು ಲಕ್ಷಣಗಳು, ರಕ್ತಸ್ರಾವ ಅಥವಾ ಫಿಟ್ಸ್ ಇದ್ದರೆ ತಕ್ಷಣ 112 ಗೆ ಕರೆ ಮಾಡಿ.',
    },
  ],
};

const state = {
  language: 'en',
  activePathway: 'smartphone',
  sessionId: `av-${Math.random().toString(36).slice(2, 10)}`,
  ivrCallId: `ivr-${Math.random().toString(36).slice(2, 10)}`,
  autoSpeak: true,
  sarvamConfigured: false,
  isRecording: false,
  mediaRecorder: null,
  audioChunks: [],
  speechRecognition: null,
  currentAudio: null,
  summary: null,
  emergencyHalted: false,
  recordLimitTimer: null,
};

const el = (id) => document.getElementById(id);

/* ---------------- Initialization ---------------- */
document.addEventListener('DOMContentLoaded', () => {
  bindEvents();
  applyLanguage('en');
  addAssistantBubble(I18N.en.welcome_chat, 'needs_assessment');
  fetchBackendStatus();
  fetchEmergencyCategories();
  initIVRCall();
});

function bindEvents() {
  el('langEnBtn').addEventListener('click', () => switchLanguage('en'));
  el('langKnBtn').addEventListener('click', () => switchLanguage('kn'));

  document.querySelectorAll('.pathway-tab').forEach((btn) => {
    btn.addEventListener('click', () => switchPathway(btn.dataset.pathway));
  });

  el('jumpToEmergencyBtn').addEventListener('click', () => switchPathway('emergency'));

  el('toggleAutoSpeakBtn').addEventListener('click', () => {
    state.autoSpeak = !state.autoSpeak;
    updateAutoSpeakLabel();
    if (!state.autoSpeak) stopAnyPlayback();
  });

  el('resetConversationBtn').addEventListener('click', resetSmartphoneConversation);
  el('resetFromEmergencyBtn').addEventListener('click', resetSmartphoneConversation);

  el('mainMicBtn').addEventListener('click', () => handleMicClick('smartphone'));

  el('chatForm').addEventListener('submit', (e) => {
    e.preventDefault();
    const input = el('chatInput');
    const text = input.value.trim();
    if (!text) return;
    input.value = '';
    sendConversationMessage(text);
  });

  el('copySummaryBtn').addEventListener('click', copySummaryToClipboard);
  el('printSummaryBtn').addEventListener('click', () => window.print());

  // Keypad IVR controls
  document.querySelectorAll('.dtmf-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      playDtmfBeep(btn.dataset.digit);
      sendIVRStep({ dtmf_digit: btn.dataset.digit });
    });
  });

  el('ivrResetBtn').addEventListener('click', initIVRCall);
  el('ivrPlayPromptBtn').addEventListener('click', () => {
    const promptText = el('ivrScreenText').textContent.trim();
    if (promptText) speakText(promptText, state.language);
  });
  el('ivrSendSpeechBtn').addEventListener('click', () => {
    const input = el('ivrSpeechInput');
    const val = input.value.trim();
    if (!val) return;
    input.value = '';
    sendIVRStep({ spoken_text: val });
  });
  el('ivrMicBtn').addEventListener('click', () => handleMicClick('ivr'));

  // Pathway 3 deterministic tester
  el('safetyTestForm').addEventListener('submit', (e) => {
    e.preventDefault();
    const text = el('safetyTestInput').value.trim();
    runSafetyTest(text);
  });
}

/* ---------------- Language & Pathway Switching ---------------- */
function switchLanguage(lang) {
  state.language = lang === 'kn' ? 'kn' : 'en';
  el('langEnBtn').classList.toggle('active', state.language === 'en');
  el('langKnBtn').classList.toggle('active', state.language === 'kn');
  applyLanguage(state.language);
  fetchEmergencyCategories();
}

function applyLanguage(lang) {
  const dict = I18N[lang];
  document.documentElement.lang = lang === 'kn' ? 'kn' : 'en';

  document.querySelectorAll('[data-i18n]').forEach((node) => {
    const key = node.dataset.i18n;
    if (dict[key] !== undefined) {
      if (key === 'footer_emergency') {
        node.innerHTML = dict[key];
      } else {
        node.textContent = dict[key];
      }
    }
  });

  document.querySelectorAll('[data-i18n-placeholder]').forEach((node) => {
    const key = node.dataset.i18nPlaceholder;
    if (dict[key] !== undefined) {
      node.placeholder = dict[key];
    }
  });

  updateAutoSpeakLabel();
  renderQuickChips();
  renderTutorials();
  renderEmergencyDemoChips();
  updateVoiceStatusPill();
}

function updateAutoSpeakLabel() {
  const dict = I18N[state.language];
  const btn = el('toggleAutoSpeakBtn');
  btn.setAttribute('aria-pressed', String(state.autoSpeak));
  btn.querySelector('span[data-i18n]').textContent = state.autoSpeak
    ? dict.auto_speak_on
    : dict.auto_speak_off;
}

function switchPathway(pathway) {
  state.activePathway = pathway;
  const map = {
    smartphone: { tab: 'tabSmartphone', panel: 'panelSmartphone' },
    keypad: { tab: 'tabKeypad', panel: 'panelKeypad' },
    emergency: { tab: 'tabEmergency', panel: 'panelEmergency' },
  };
  Object.entries(map).forEach(([key, ids]) => {
    const isActive = key === pathway;
    el(ids.tab).classList.toggle('active', isActive);
    el(ids.tab).setAttribute('aria-selected', String(isActive));
    el(ids.panel).classList.toggle('active', isActive);
  });
}

/* ---------------- Backend Status & Pathways ---------------- */
async function fetchBackendStatus() {
  try {
    const res = await fetch(`${API_BASE}/config/status`);
    if (!res.ok) throw new Error('Status check failed');
    const data = await res.json();
    state.sarvamConfigured = Boolean(data.sarvam && data.sarvam.configured);
    updateVoiceStatusPill(true);
    // Show a clear notice when Sarvam key is absent so the user knows why voice is limited
    if (!state.sarvamConfigured && data.sarvam && data.sarvam.ui_message) {
      showVoiceNotConfiguredNotice(data.sarvam.ui_message);
    }
  } catch {
    state.sarvamConfigured = false;
    updateVoiceStatusPill(false);
  }
}

function updateVoiceStatusPill(online = true) {
  const pill = el('voiceStatusPill');
  const dict = I18N[state.language];
  if (!online) {
    pill.textContent = dict.voice_backend_offline;
    pill.classList.remove('online');
    return;
  }
  pill.classList.add('online');
  pill.textContent = state.sarvamConfigured ? dict.voice_sarvam_ready : dict.voice_browser_fallback;
}

/* Show a dismissible one-time notice when Sarvam AI voice is not yet configured.
 * This is displayed ONLY when SARVAM_API_KEY is absent from the backend environment.
 * Text input remains fully functional without any API key. */
function showVoiceNotConfiguredNotice(message) {
  // Avoid duplicate banners
  if (el('voiceNotConfiguredNotice')) return;

  const notice = document.createElement('div');
  notice.id = 'voiceNotConfiguredNotice';
  notice.setAttribute('role', 'status');
  notice.setAttribute('aria-live', 'polite');
  notice.style.cssText = [
    'background:#fff8e1',
    'border:1.5px solid #f9a825',
    'border-radius:10px',
    'padding:12px 16px',
    'margin:12px 0 4px',
    'display:flex',
    'align-items:flex-start',
    'gap:10px',
    'font-size:0.93rem',
    'color:#5d4037',
    'position:relative',
  ].join(';');

  notice.innerHTML = `
    <span style="font-size:1.3rem;line-height:1" aria-hidden="true">ℹ️</span>
    <span style="flex:1">${escapeHtml(message)}</span>
    <button
      type="button"
      aria-label="Dismiss notice"
      style="background:none;border:none;cursor:pointer;font-size:1.1rem;color:#8d6e63;padding:0 2px;line-height:1;flex-shrink:0"
      onclick="this.closest('#voiceNotConfiguredNotice').remove()"
    >✕</button>
  `;

  // Insert above the conversation box so it is visible without scrolling
  const convBox = el('conversationBox');
  if (convBox && convBox.parentNode) {
    convBox.parentNode.insertBefore(notice, convBox);
  }
}

async function fetchEmergencyCategories() {
  try {
    const res = await fetch(`${API_BASE}/pathways?language=${state.language}`);
    if (!res.ok) return;
    const data = await res.json();
    const grid = el('redFlagsGrid');
    grid.innerHTML = '';
    (data.emergency?.categories || []).forEach((item) => {
      const div = document.createElement('div');
      div.className = 'red-flag-item';
      div.textContent = `⚠ ${item.label}`;
      grid.appendChild(div);
    });
  } catch {
    // Graceful static fallback if offline
  }
}

/* ---------------- Smartphone Conversation ---------------- */
function renderQuickChips() {
  const container = el('quickPromptChips');
  container.innerHTML = '';
  QUICK_EXAMPLES[state.language].forEach((item) => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = `chip-btn${item.danger ? ' chip-danger' : ''}`;
    btn.textContent = item.label;
    btn.addEventListener('click', () => sendConversationMessage(item.text));
    container.appendChild(btn);
  });
}

function renderTutorials() {
  const grid = el('tutorialsGrid');
  const dict = I18N[state.language];
  grid.innerHTML = '';
  TUTORIALS[state.language].forEach((tut) => {
    const card = document.createElement('article');
    card.className = 'tutorial-card';
    const stepsHtml = tut.steps.map((s) => `<li>${escapeHtml(s)}</li>`).join('');
    card.innerHTML = `
      <div>
        <h4>${escapeHtml(tut.title)}</h4>
        <ol class="tutorial-steps">${stepsHtml}</ol>
      </div>
      <button type="button" class="btn-secondary">${dict.listen_btn}</button>
    `;
    card.querySelector('button').addEventListener('click', () => speakText(tut.speech, state.language));
    grid.appendChild(card);
  });
}

async function sendConversationMessage(text) {
  hideFeedback();
  addUserBubble(text);
  setChatBusy(true);

  try {
    const res = await fetch(`${API_BASE}/conversation/message`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: text,
        session_id: state.sessionId,
        language: state.language,
        channel: 'smartphone',
      }),
    });

    if (!res.ok) throw new Error(`Server returned ${res.status}`);
    const data = await res.json();

    updateStepper(data.step);
    updateSummaryCard(data.summary);

    if (data.emergency_halted) {
      state.emergencyHalted = true;
      showEmergencyOverride(data.safety);
      addAssistantBubble(data.reply, 'emergency');
    } else {
      addAssistantBubble(data.reply, data.safety?.level || 'needs_assessment');
    }

    if (state.autoSpeak) {
      speakText(data.reply, data.language || state.language);
    }
  } catch (err) {
    showFeedback(
      state.language === 'kn'
        ? 'ಸರ್ವರ್ ಸಂಪರ್ಕಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು FastAPI ಬ್ಯಾಕೆಂಡ್ ಚಾಲನೆಯಲ್ಲಿದೆಯೇ ಪರಿಶೀಲಿಸಿ.'
        : 'Could not reach the ArogyaVaani backend. Please check that FastAPI is running.',
      true
    );
  } finally {
    setChatBusy(false);
  }
}

async function resetSmartphoneConversation() {
  stopAnyPlayback();
  hideFeedback();
  state.emergencyHalted = false;
  el('emergencyAlertPanel').classList.add('hidden');
  el('conversationBox').innerHTML = '';
  const previousSessionId = state.sessionId;
  state.sessionId = `av-${Math.random().toString(36).slice(2, 10)}`;
  updateStepper('chief_complaint');
  resetSummaryCard();
  addAssistantBubble(I18N[state.language].welcome_chat, 'needs_assessment');

  try {
    // Delete the old session so symptom data is not retained in backend memory.
    await fetch(`${API_BASE}/conversation/session/${encodeURIComponent(previousSessionId)}`, {
      method: 'DELETE',
    });
  } catch {
    // Local reset already complete; stale sessions are also pruned by the backend TTL.
  }
}

function addUserBubble(text) {
  const box = el('conversationBox');
  const div = document.createElement('div');
  div.className = 'chat-msg user';
  div.innerHTML = `<span>${escapeHtml(text)}</span>`;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

function addAssistantBubble(text, safetyLevel) {
  const box = el('conversationBox');
  const div = document.createElement('div');
  const isEmergency = safetyLevel === 'emergency';
  div.className = `chat-msg ${isEmergency ? 'emergency' : 'assistant'}`;

  const textSpan = document.createElement('span');
  textSpan.textContent = text;
  div.appendChild(textSpan);

  const meta = document.createElement('div');
  meta.className = 'msg-meta';
  const label = document.createElement('span');
  label.textContent = isEmergency ? '⚠ 112 Safety Alert' : 'ArogyaVaani';
  const replay = document.createElement('button');
  replay.type = 'button';
  replay.className = 'replay-btn';
  replay.textContent = I18N[state.language].replay_btn;
  replay.addEventListener('click', () => speakText(text, state.language));

  meta.appendChild(label);
  meta.appendChild(replay);
  div.appendChild(meta);

  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

function updateStepper(currentStep) {
  const order = ['chief_complaint', 'duration', 'severity', 'context', 'completed'];
  const idx = order.indexOf(currentStep);
  document.querySelectorAll('#intakeStepper .step-pill').forEach((pill, i) => {
    pill.classList.remove('active', 'done');
    if (currentStep === 'emergency_halted') return;
    if (i < idx) pill.classList.add('done');
    else if (i === idx) pill.classList.add('active');
  });
}

function showEmergencyOverride(safety) {
  const panel = el('emergencyAlertPanel');
  panel.classList.remove('hidden');
  el('emergencyAlertMessage').textContent = safety.message;

  const rulesBox = el('emergencyMatchedRules');
  rulesBox.innerHTML = '';
  (safety.matched_rules || []).forEach((r) => {
    const tag = document.createElement('span');
    tag.className = 'rule-tag';
    tag.textContent = `${r.rule_id}: ${r.label}`;
    rulesBox.appendChild(tag);
  });

  panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/* ---------------- Patient Summary Card ---------------- */
function updateSummaryCard(summary) {
  if (!summary) return;
  state.summary = summary;
  const rep = summary.reported_symptoms || {};
  el('sumChief').textContent = rep.chief_complaint || '—';
  el('sumDuration').textContent = rep.duration || '—';
  el('sumSeverity').textContent = rep.severity_and_impact || '—';
  el('sumContext').textContent = rep.additional_context || '—';
  el('sumPathway').textContent = summary.recommended_pathway || '—';

  const badge = el('summaryUrgencyBadge');
  badge.className = 'urgency-badge';
  const dict = I18N[state.language];
  if (summary.urgency_level === 'emergency') {
    badge.classList.add('badge-emergency');
    badge.textContent = dict.urgency_emergency;
  } else if (summary.urgency_level === 'uncertain') {
    badge.classList.add('badge-assessment');
    badge.textContent = dict.urgency_uncertain;
  } else {
    badge.classList.add('badge-assessment');
    badge.textContent = dict.urgency_assessment;
  }
}

function resetSummaryCard() {
  state.summary = null;
  el('sumChief').textContent = '—';
  el('sumDuration').textContent = '—';
  el('sumSeverity').textContent = '—';
  el('sumContext').textContent = '—';
  el('sumPathway').textContent = I18N[state.language].sum_pathway_default;
  const badge = el('summaryUrgencyBadge');
  badge.className = 'urgency-badge badge-neutral';
  badge.textContent = I18N[state.language].urgency_pending;
}

async function copySummaryToClipboard() {
  const s = state.summary;
  const lines = [
    'ArogyaVaani — Patient-Reported Symptom Summary (Non-Diagnostic)',
    `Urgency Level: ${s ? s.urgency_level : 'in_progress'}`,
    `Main Symptom: ${el('sumChief').textContent}`,
    `Duration: ${el('sumDuration').textContent}`,
    `Severity & Impact: ${el('sumSeverity').textContent}`,
    `Additional Context: ${el('sumContext').textContent}`,
    `Recommended Pathway: ${el('sumPathway').textContent}`,
    'Disclaimer: General navigation summary only. Not a diagnosis or prescription.',
  ].join('\n');

  try {
    await navigator.clipboard.writeText(lines);
    const btn = el('copySummaryBtn');
    const orig = I18N[state.language].copy_summary_btn;
    btn.textContent = I18N[state.language].copied_summary_btn;
    setTimeout(() => {
      btn.textContent = orig;
    }, 1800);
  } catch {
    showFeedback('Copy failed — you can use Print instead.', true);
  }
}

/* ---------------- Voice Input (Sarvam STT + Web Speech Fallback) ---------------- */
function handleMicClick(targetChannel) {
  if (state.isRecording) {
    stopVoiceCapture();
    return;
  }
  startVoiceCapture(targetChannel);
}

// Sarvam REST STT targets clips under ~30s; cap recording to stay within limits.
const MAX_RECORD_MS = 25000;

async function startVoiceCapture(targetChannel) {
  hideFeedback();

  // Prefer Sarvam AI backend recording when configured & MediaRecorder is available
  if (state.sarvamConfigured && navigator.mediaDevices && window.MediaRecorder) {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      state.audioChunks = [];
      const recorder = new MediaRecorder(stream);
      state.mediaRecorder = recorder;
      state.isRecording = true;
      setMicUI('listening');

      recorder.ondataavailable = (ev) => {
        if (ev.data.size > 0) state.audioChunks.push(ev.data);
      };

      recorder.onstop = async () => {
        if (state.recordLimitTimer) {
          clearTimeout(state.recordLimitTimer);
          state.recordLimitTimer = null;
        }
        stream.getTracks().forEach((t) => t.stop());
        state.isRecording = false;
        setMicUI('processing');
        const blob = new Blob(state.audioChunks, { type: recorder.mimeType || 'audio/webm' });
        await submitAudioToSarvam(blob, targetChannel);
        setMicUI('ready');
      };

      recorder.start();
      // Respect Sarvam REST STT duration limits (endpoint targets clips under ~30s).
      state.recordLimitTimer = setTimeout(() => {
        if (state.mediaRecorder && state.mediaRecorder.state === 'recording') {
          showFeedback(
            state.language === 'kn'
              ? 'ಧ್ವನಿ ಮಿತಿ (25 ಸೆಕೆಂಡ್) ತಲುಪಿದೆ. ಸಂಸ್ಕರಿಸಲಾಗುತ್ತಿದೆ...'
              : 'Recording limit reached (25s). Processing your speech...',
            false
          );
          state.mediaRecorder.stop();
        }
      }, MAX_RECORD_MS);
      return;
    } catch {
      // Fall through to browser speech or show permission guidance
    }
  }

  // Fallback: Browser Web Speech API
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRec) {
    showFeedback(
      state.language === 'kn'
        ? 'ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಧ್ವನಿ ಗುರುತಿಸುವಿಕೆ ಲಭ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ಕೆಳಗಿನ ಟೈಪ್ ಬಾಕ್ಸ್ ಬಳಸಿ.'
        : 'Browser voice input is not supported here. Please use the text box below.',
      true
    );
    return;
  }

  try {
    const rec = new SpeechRec();
    state.speechRecognition = rec;
    rec.lang = state.language === 'kn' ? 'kn-IN' : 'en-IN';
    rec.interimResults = false;
    rec.maxAlternatives = 1;

    state.isRecording = true;
    setMicUI('listening');

    rec.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript?.trim() || '';
      state.isRecording = false;
      setMicUI('ready');
      if (transcript) {
        if (targetChannel === 'ivr') {
          sendIVRStep({ spoken_text: transcript });
        } else {
          sendConversationMessage(transcript);
        }
      }
    };

    rec.onerror = (event) => {
      state.isRecording = false;
      setMicUI('ready');
      const msg =
        event.error === 'not-allowed'
          ? state.language === 'kn'
            ? 'ಮೈಕ್ರೊಫೋನ್ ಅನುಮತಿ ನಿರಾಕರಿಸಲಾಗಿದೆ. ದಯವಿಟ್ಟು ಬ್ರೌಸರ್ ಅನುಮತಿ ನೀಡಿ ಅಥವಾ ಟೈಪ್ ಮಾಡಿ.'
            : 'Microphone permission denied. Please allow mic access or type below.'
          : state.language === 'kn'
          ? 'ಧ್ವನಿ ಸ್ಪಷ್ಟವಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ ಅಥವಾ ಟೈಪ್ ಮಾಡಿ.'
          : 'Could not capture speech clearly. Please try again or type below.';
      showFeedback(msg, true);
    };

    rec.onend = () => {
      state.isRecording = false;
      setMicUI('ready');
    };

    rec.start();
  } catch {
    state.isRecording = false;
    setMicUI('ready');
    showFeedback('Could not start microphone. Please use the text box below.', true);
  }
}

function stopVoiceCapture() {
  if (state.recordLimitTimer) {
    clearTimeout(state.recordLimitTimer);
    state.recordLimitTimer = null;
  }
  if (state.mediaRecorder && state.mediaRecorder.state !== 'inactive') {
    state.mediaRecorder.stop();
  }
  if (state.speechRecognition) {
    try {
      state.speechRecognition.stop();
    } catch {
      // ignore
    }
  }
  state.isRecording = false;
  setMicUI('ready');
}

async function submitAudioToSarvam(blob, targetChannel) {
  try {
    const form = new FormData();
    form.append('audio', blob, 'recording.webm');
    form.append('language', state.language);

    const res = await fetch(`${API_BASE}/voice/stt`, { method: 'POST', body: form });
    const data = await res.json();

    if (data.success && data.transcript) {
      if (targetChannel === 'ivr') {
        sendIVRStep({ spoken_text: data.transcript });
      } else {
        sendConversationMessage(data.transcript);
      }
    } else {
      showFeedback(data.error || 'Could not transcribe audio. Please type below.', true);
    }
  } catch {
    showFeedback('Voice upload failed. Please use the text input below.', true);
  }
}

function setMicUI(mode) {
  const btn = el('mainMicBtn');
  const label = el('micStateLabel');
  const dict = I18N[state.language];

  btn.classList.remove('listening', 'busy');
  if (mode === 'listening') {
    btn.classList.add('listening');
    label.textContent = dict.mic_listening;
  } else if (mode === 'processing') {
    btn.classList.add('busy');
    label.textContent = dict.mic_processing;
  } else {
    label.textContent = dict.mic_ready;
  }
}

/* ---------------- Spoken Output (Sarvam TTS + Web Speech Fallback) ---------------- */
async function speakText(text, language = 'en') {
  if (!text) return;
  stopAnyPlayback();

  if (state.sarvamConfigured) {
    try {
      const res = await fetch(`${API_BASE}/voice/tts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, language }),
      });
      const data = await res.json();
      if (data.success && data.audio_base64) {
        const audio = new Audio(`data:${data.mime_type || 'audio/wav'};base64,${data.audio_base64}`);
        state.currentAudio = audio;
        await audio.play();
        return;
      }
    } catch {
      // Fallback to browser TTS below
    }
  }

  if ('speechSynthesis' in window) {
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = language === 'kn' ? 'kn-IN' : 'en-IN';
    utter.rate = 0.96;
    window.speechSynthesis.speak(utter);
  }
}

function stopAnyPlayback() {
  if (state.currentAudio) {
    state.currentAudio.pause();
    state.currentAudio = null;
  }
  if ('speechSynthesis' in window) {
    window.speechSynthesis.cancel();
  }
}

/* ---------------- Simulated Keypad IVR ---------------- */
async function initIVRCall() {
  state.ivrCallId = `ivr-${Math.random().toString(36).slice(2, 10)}`;
  try {
    const res = await fetch(`${API_BASE}/ivr/reset`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ call_id: state.ivrCallId, language: state.language }),
    });
    if (!res.ok) return;
    const data = await res.json();
    renderIVRState(data, false);
  } catch {
    el('ivrScreenText').textContent =
      'Simulated IVR offline. Start FastAPI backend to test keypad IVR flow.';
  }
}

async function sendIVRStep({ dtmf_digit = null, spoken_text = null }) {
  try {
    const res = await fetch(`${API_BASE}/ivr/step`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        call_id: state.ivrCallId,
        dtmf_digit,
        spoken_text,
        language: state.language,
      }),
    });
    if (!res.ok) throw new Error('IVR error');
    const data = await res.json();
    renderIVRState(data, state.autoSpeak);
  } catch {
    el('ivrScreenText').textContent = 'Could not reach IVR simulator backend.';
  }
}

function renderIVRState(data, shouldSpeak) {
  el('ivrStateLabel').textContent = data.state || 'active';
  el('ivrScreenText').textContent = data.spoken_prompt || '';

  const logBox = el('ivrLogBox');
  if (Array.isArray(data.log) && data.log.length > 0) {
    logBox.innerHTML = '';
    data.log.forEach((entry) => {
      const div = document.createElement('div');
      div.className = 'ivr-log-entry';
      div.innerHTML = `<strong>${escapeHtml(entry.input)}</strong><br><span>${escapeHtml(entry.prompt)}</span>`;
      logBox.appendChild(div);
    });
    logBox.scrollTop = logBox.scrollHeight;
  } else {
    logBox.innerHTML = `<p class="muted-text">${escapeHtml(I18N[state.language].ivr_log_empty)}</p>`;
  }

  if (data.emergency_halted && data.safety) {
    showEmergencyOverride(data.safety);
  }

  if (shouldSpeak && data.spoken_prompt) {
    speakText(data.spoken_prompt, data.language || state.language);
  }
}

function playDtmfBeep(digit) {
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    const freqMap = {
      '1': 697, '2': 770, '3': 852,
      '4': 740, '5': 810, '6': 890,
      '7': 780, '8': 860, '9': 941,
      '*': 640, '0': 920, '#': 960,
    };
    osc.frequency.value = freqMap[digit] || 800;
    gain.gain.value = 0.06;
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + 0.09);
  } catch {
    // Ignore audio context restrictions
  }
}

/* ---------------- Pathway 3 Safety Rule Tester ---------------- */
function renderEmergencyDemoChips() {
  const container = el('emergencyDemoChips');
  container.innerHTML = '';
  const samples =
    state.language === 'kn'
      ? [
          { label: 'ತೀವ್ರ ಎದೆ ನೋವು', text: 'ತೀವ್ರ ಎದೆ ನೋವು ಇದೆ', danger: true },
          { label: 'ಉಸಿರಾಡಲು ಕಷ್ಟ', text: 'ಉಸಿರಾಡಲು ಕಷ್ಟ ಆಗುತ್ತಿದೆ', danger: true },
          { label: 'ಸಾಮಾನ್ಯ ಜ್ವರ', text: '೨ ದಿನಗಳಿಂದ ಜ್ವರ ಇದೆ', danger: false },
          { label: 'ಹುಷಾರಿಲ್ಲ (ಅಸ್ಪಷ್ಟ)', text: 'ಹುಷಾರಿಲ್ಲ', danger: false },
        ]
      : [
          { label: 'Chest pain', text: 'Severe chest pain', danger: true },
          { label: 'Cannot breathe', text: 'Difficulty breathing', danger: true },
          { label: 'Face drooping', text: 'Face drooping and slurred speech', danger: true },
          { label: 'Mild fever', text: 'Mild fever since yesterday', danger: false },
        ];

  samples.forEach((s) => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = `chip-btn${s.danger ? ' chip-danger' : ''}`;
    btn.textContent = s.label;
    btn.addEventListener('click', () => {
      el('safetyTestInput').value = s.text;
      runSafetyTest(s.text);
    });
    container.appendChild(btn);
  });
}

async function runSafetyTest(text) {
  const box = el('safetyTestResult');
  try {
    const res = await fetch(`${API_BASE}/safety/check`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ symptoms: text, language: state.language }),
    });
    const data = await res.json();
    box.className = `safety-result-box ${data.level}`;
    const rulesText = (data.matched_rules || []).map((r) => `${r.rule_id} (${r.label})`).join(', ');
    box.innerHTML = `
      <div><strong>Level:</strong> ${escapeHtml(data.level)}</div>
      ${rulesText ? `<div><strong>Triggered Rules:</strong> ${escapeHtml(rulesText)}</div>` : ''}
      <div style="margin-top:6px;">${escapeHtml(data.message)}</div>
    `;
    box.classList.remove('hidden');
    if (state.autoSpeak) speakText(data.message, state.language);
  } catch {
    box.className = 'safety-result-box uncertain';
    box.textContent = 'Could not reach safety engine endpoint.';
    box.classList.remove('hidden');
  }
}

/* ---------------- Helpers ---------------- */
function setChatBusy(busy) {
  el('sendMsgBtn').disabled = busy;
  el('chatInput').disabled = busy;
}

function showFeedback(message, isError = false) {
  const banner = el('voiceFeedbackBanner');
  banner.textContent = message;
  banner.classList.toggle('error', isError);
  banner.classList.remove('hidden');
}

function hideFeedback() {
  el('voiceFeedbackBanner').classList.add('hidden');
}

function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}
