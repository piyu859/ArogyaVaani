ArogyaVaani – Technical Decisions

1. Frontend

Decision: HTML, CSS and JavaScript.

Reason: Simple, lightweight and suitable for our hackathon prototype.

2. Backend

Decision: Python with FastAPI.

Reason: Easy API development and integration with Python-based safety logic.

3. Speech Technology

Decision: Sarvam AI for speech-to-text and text-to-speech, subject to API availability and testing.

Reason: Designed for Indian languages.

4. Healthcare Safety

Decision: Deterministic Python safety rules.

Reason: Emergency escalation should not depend only on an LLM response.

5. Smartphone Access

Decision: Provide direct navigation to the official eSanjeevani portal and regional-language tutorials.

Reason: Avoid unauthorised access to government systems or user credentials.

6. Keypad Phone Access

Decision: Design a separate telephone IVR pathway.

Reason: Basic keypad phones cannot use the web application.

Hackathon demonstration may simulate the telephone experience if live telephony is unavailable.

7. Emergency Access

Decision: Advise immediate emergency care and India emergency number 112 when potential emergency warning signs are identified.

8. Containerisation

Decision: Docker and Docker Compose.

Reason: Package and run the frontend and backend consistently.

9. Version Control

Decision: Git and a public GitHub repository.

Reason: Share source code and enable reproducible setup.

10. Privacy

Decision: Store only necessary information, avoid retaining voice recordings by default, and never expose API keys.