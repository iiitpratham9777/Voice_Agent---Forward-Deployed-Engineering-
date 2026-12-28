"""Provider boundary for real STT/LLM/TTS.

The local project intentionally does not import a provider-specific SDK here.
This keeps `uvicorn main:app` runnable with only the requirements in this repo.

When using myvoiceai/Deepgram/Gemini, implement the adapter at this boundary and
feed recognized user text into the same orchestrator methods used by demo mode.
"""

class VoiceAdapter:
    provider = "browser-demo"

    async def start(self):
        return None

    async def stop(self):
        return None
