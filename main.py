import time
import uuid
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from events import log_event
from orchestrator import (
    build_plan,
    end_session,
    handle_answer,
    start_session,
    teach_and_retest,
    transition,
)
from state import SessionState, State
from tools import select_question, SelectQuestionInput

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="CampusOps", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

SESSIONS: dict[str, SessionState] = {}


def serialize_state(session_id: str, state: SessionState) -> dict:
    return {
        "session_id": session_id,
        "state": state.state.value,
        "mode": state.mode.value,
        "target_role": state.target_role,
        "planned_minutes": state.planned_minutes,
        "remaining_minutes": round(state.time_remaining_minutes(), 2),
        "topic": state.current_topic,
        "difficulty": state.current_difficulty,
        "question": state.current_question,
        "questions_asked": state.questions_asked,
        "skill_estimates": state.skill_estimates,
        "weak_topics": state.weak_topics,
        "strong_topics": state.strong_topics,
        "last_evaluation": state.last_evaluation,
        "plan": state.plan,
    }


def make_session(target_role="AI Engineer", minutes=20, language="auto"):
    state = SessionState(
        target_role=target_role or "AI Engineer",
        planned_minutes=max(5, min(int(minutes or 20), 60)),
        preferred_language=language or "auto",
    )
    state.start()
    start_session(state)
    transition(state, "confirm")
    state.plan = build_plan(state)

    # First question.
    q = select_question(
        SelectQuestionInput(topic="RAG", difficulty="medium"), state
    )
    log_event(state, "SESSION_STARTED", {"role": state.target_role})
    log_event(state, "QUESTION_SELECTED", {"topic": q.topic, "difficulty": q.difficulty})
    return state


@app.get("/")
async def root():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/health")
async def health():
    return {"status": "ok", "sessions": len(SESSIONS)}


@app.get("/api/session/{session_id}")
async def get_session(session_id: str):
    state = SESSIONS.get(session_id)
    if not state:
        return {"error": "session not found"}
    return serialize_state(session_id, state)


@app.get("/api/session/{session_id}/summary")
async def get_summary(session_id: str):
    state = SESSIONS.get(session_id)
    if not state:
        return {"error": "session not found"}
    return end_session(state)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    session_id = websocket.query_params.get("session_id") or str(uuid.uuid4())

    state = SESSIONS.get(session_id)
    if state is None:
        state = make_session(
            target_role=websocket.query_params.get("role"),
            minutes=websocket.query_params.get("minutes"),
            language=websocket.query_params.get("language"),
        )
        SESSIONS[session_id] = state

    await websocket.send_json(
        {
            "type": "session",
            "message": "CampusOps session started.",
            "state": serialize_state(session_id, state),
        }
    )
    await websocket.send_json(
        {
            "type": "agent",
            "text": (
                "Hi! I'm CampusOps. We'll run an adaptive AI Engineer interview. "
                f"First question: {state.current_question}"
            ),
        }
    )

    try:
        while True:
            payload = await websocket.receive_json()
            action = payload.get("action")

            if action == "answer":
                answer = (payload.get("text") or "").strip()
                if not answer:
                    await websocket.send_json(
                        {"type": "error", "message": "I didn't receive an answer."}
                    )
                    continue

                result = handle_answer(state, answer)
                log_event(
                    state,
                    "ANSWER_EVALUATED",
                    {"score": result.get("score"), "action": result.get("action")},
                )

                if result["action"] == "TEACH":
                    text = (
                        result["message"]
                        + " "
                        + "I'll teach the key idea, then give you a short retest."
                    )
                    await websocket.send_json(
                        {"type": "evaluation", "result": result}
                    )
                    await websocket.send_json({"type": "agent", "text": text})
                elif result["action"] == "NEXT_QUESTION":
                    await websocket.send_json(
                        {"type": "evaluation", "result": result}
                    )
                    await websocket.send_json(
                        {
                            "type": "agent",
                            "text": (
                                f"Good. Score {result['score']}/10. "
                                f"Next question: {result['question']}"
                            ),
                        }
                    )
                else:
                    await websocket.send_json(
                        {"type": "error", "message": result.get("message", "Unknown error")}
                    )

                await websocket.send_json(
                    {"type": "state", "state": serialize_state(session_id, state)}
                )

            elif action == "retest":
                result = teach_and_retest(state)
                await websocket.send_json({"type": "agent", "text": result["teaching"]})
                await websocket.send_json(
                    {
                        "type": "agent",
                        "text": f"Retest question: {result['question']}",
                    }
                )
                # The retest is represented by the normal answer route after
                # moving back to INTERVIEWING.
                state.state = State.INTERVIEWING
                await websocket.send_json(
                    {"type": "state", "state": serialize_state(session_id, state)}
                )

            elif action == "stop":
                summary = end_session(state)
                await websocket.send_json({"type": "summary", "summary": summary})
                await websocket.send_json(
                    {"type": "agent", "text": "Session complete. Here's your revision plan."}
                )

            elif action == "repeat":
                await websocket.send_json(
                    {"type": "agent", "text": state.current_question or "No active question."}
                )

            elif action == "language":
                language = payload.get("language", "auto")
                state.preferred_language = language
                state.current_language = "hi" if language == "hi" else "en"
                await websocket.send_json(
                    {
                        "type": "agent",
                        "text": f"Language preference changed to {language}.",
                    }
                )

            elif action == "ping":
                await websocket.send_json({"type": "pong", "time": time.time()})

            else:
                await websocket.send_json(
                    {"type": "error", "message": f"Unknown action: {action}"}
                )

    except WebSocketDisconnect:
        log_event(state, "SESSION_DISCONNECTED")
