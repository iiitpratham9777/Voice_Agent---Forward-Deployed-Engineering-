# CampusOps — Adaptive AI Interview Coach

CampusOps is a voice-first, execution-oriented AI interview coach built around a deterministic state machine and an adaptive interview loop.

Core loop:

**Assess → Evaluate → Detect weakness → Teach → Retest → Update skill → Next question**

The project is intentionally runnable in **local demo mode without external API keys**. The browser provides microphone capture, while the backend provides a text/voice-like interview flow through WebSocket messages. A provider-specific STT/TTS adapter can be added later without changing the core orchestrator.

## Features

- Deterministic state machine
- Adaptive question difficulty
- Skill model with bounded updates
- Pydantic-validated evaluation
- Time-aware session compression
- English / Hindi / Hinglish language preference
- Session summary and revision plan
- Developer event log
- WebSocket real-time session
- Browser microphone speech recognition when supported
- Text fallback for browsers without SpeechRecognition
- Pytest tests
- No API key required for local demo

## Run

### Windows PowerShell

```powershell
cd campusops
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn main:app --reload
```

Open:

http://127.0.0.1:8000

### Linux/macOS

```bash
cd campusops
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

Open http://127.0.0.1:8000

## Test

```bash
pytest -q
```

## Architecture

Browser UI
→ WebSocket
→ FastAPI
→ Deterministic Orchestrator
→ Evaluation Tool
→ Skill Model
→ Question Selector
→ Summary

The LLM must not decide state transitions. It can generate content inside a state, while Python owns the workflow.

## Real voice provider

The uploaded design recommends a ready-made voice pipeline such as myvoiceai with Deepgram STT and TTS. The core project is kept provider-neutral so the local demo remains runnable. Connect the provider at the `voice_adapter.py` boundary when the provider SDK/API contract is confirmed.

## Honest limitations

- Browser SpeechRecognition support varies by browser.
- Local mode uses deterministic heuristic evaluation, not an LLM judge.
- TTS is browser-side speech synthesis, not production streaming TTS.
- Session storage is in memory; use Redis for production.
- Skill scores are coaching estimates, not scientific measurements.
