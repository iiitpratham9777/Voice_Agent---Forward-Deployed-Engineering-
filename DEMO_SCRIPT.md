# 5-Minute Demo Script

1. Open CampusOps and show the target role + time.
2. Start a session.
3. Answer the first RAG question with a very short answer.
4. Show that the deterministic evaluator sends the session into TEACHING.
5. Press Retest and answer again with a detailed response.
6. Show the skill model changing and the next question becoming harder.
7. Stop the session and show the final revision plan.
8. Explain the architecture: browser → WebSocket → FastAPI → deterministic orchestrator → evaluation → skill model → next question.
9. Explain one honest limitation: local browser speech recognition/TTS is a demo adapter; production would use streaming STT/TTS such as the provider pipeline described in the design.
