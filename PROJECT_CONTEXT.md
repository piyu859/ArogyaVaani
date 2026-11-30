ArogyaVaani – Project Context

1. Project Overview

Project Name: ArogyaVaani
Tagline: Your Voice. Your Language. Your Health.

ArogyaVaani is a multilingual, voice-first healthcare access assistant designed to help rural communities, elderly people, and people with limited digital literacy access basic healthcare guidance and existing public healthcare services.

It is an assistance and navigation tool, NOT an AI doctor.

2. Problem Statement

Many people face difficulties accessing healthcare because of language barriers, low digital literacy, complicated online processes, and limited awareness of available public healthcare services.

ArogyaVaani aims to reduce these barriers through simple voice-based interaction in regional languages.

3. Target Users

- Rural communities
- Elderly people
- People with limited literacy
- People who are unfamiliar with smartphones and online healthcare services
- Kannada-speaking users

4. Three Main Healthcare Pathways

Pathway 1: Smartphone Users

- Provide a voice-based assistant.
- Support Kannada and English initially.
- Ask structured questions about the user's symptoms.
- Explain how to access eSanjeevani.
- Provide a link to the official eSanjeevani portal.
- Provide regional-language video tutorials explaining registration and consultation.
- Never collect OTPs, passwords, or government portal credentials.

Official portal: https://esanjeevani.mohfw.gov.in/

Pathway 2: Basic Keypad Phone Users

- Provide a dedicated telephone helpline concept.
- Use voice-based IVR interaction.
- Allow callers to explain their health concerns verbally.
- Provide spoken guidance.
- Direct users to the nearest appropriate government health facility or ASHA/community health worker for assisted teleconsultation.

Important: Keypad phone users cannot access the website or watch online video tutorials.

If live telephony is not implemented, clearly label the helpline as a demonstration or simulation.

Pathway 3: Emergency Users

Recognise potential emergency warning signs such as:

- Severe breathing difficulty
- Unconsciousness
- Severe chest pain
- Stroke warning signs
- Severe uncontrolled bleeding
- Seizures

Stop the normal conversation and immediately advise emergency medical care.

India emergency number: 112.

Never delay emergency advice for AI processing or routine consultation.

5. Safety Principles

- Do not diagnose diseases.
- Do not prescribe medicines.
- Do not replace doctors or qualified healthcare professionals.
- Use deterministic, clinician-reviewable safety rules for urgency classification.
- Refer uncertain or unclear cases for human clinical assessment.
- Do not classify uncertain cases as low risk.
- Explain that the application provides general assistance, not medical diagnosis.

All clinical escalation rules must be reviewed by qualified healthcare professionals before real-world deployment.

6. Technology Stack

Frontend

- HTML
- CSS
- JavaScript
- Responsive design
- Voice interaction

Backend

- Python
- FastAPI
- Structured conversation handling
- Safety engine

AI and Speech

- Sarvam AI for Indian-language speech-to-text and text-to-speech, subject to current API availability.
- Optional LLM for conversational understanding.
- Deterministic Python rules for safety decisions.

Deployment

- Docker
- Docker Compose
- Git
- GitHub

7. Architecture

The application has two possible access channels:

1. Smartphone web application.
2. Keypad-phone telephone helpline.

Both channels should use a shared backend for conversation handling and safety checks.

The keypad-phone channel may be simulated for the hackathon if live telephony integration is unavailable.

8. Main Features

- Kannada and English language selection.
- Voice-first interaction.
- Speech-to-text.
- Text-to-speech.
- Structured symptom questions.
- Safety and urgency classification.
- Emergency escalation.
- Patient-reported symptom summary.
- eSanjeevani navigation.
- Public healthcare referral guidance.
- Privacy-conscious design.

9. Development Rules

- Keep frontend and backend code separate.
- Write clean, readable, beginner-friendly code.
- Never expose API keys in frontend JavaScript.
- Store secrets in environment variables.
- Never commit ".env" to GitHub.
- Clearly label simulated features.
- Do not invent hospital availability or government integrations.
- Test every important feature.
- Keep documentation updated.

10. Hackathon Goal

Build a functional, attractive, reliable prototype demonstrating how voice technology can make healthcare information and existing public healthcare pathways easier to access for people across India.