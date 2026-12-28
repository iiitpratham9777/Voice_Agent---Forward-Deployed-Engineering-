from state import SessionState, State, Mode
from skill_model import update_skill, get_weakest, get_strongest
from tools import (
    SelectQuestionInput,
    select_question,
    EvaluateInput,
    evaluate_answer,
)


TRANSITIONS = {
    (State.IDLE, "start"): State.DISCOVERY,
    (State.DISCOVERY, "goal_done"): State.PLANNING,
    (State.PLANNING, "plan_ready"): State.READY,
    (State.READY, "confirm"): State.INTERVIEWING,
    (State.INTERVIEWING, "answer"): State.EVALUATING,
    (State.EVALUATING, "strong"): State.INTERVIEWING,
    (State.EVALUATING, "weak"): State.TEACHING,
    (State.TEACHING, "taught"): State.RETESTING,
    (State.RETESTING, "retest_done"): State.INTERVIEWING,
    (State.INTERVIEWING, "end"): State.SUMMARY,
}


def transition(state: SessionState, event: str) -> State:
    next_state = TRANSITIONS.get((state.state, event))
    if next_state is None:
        state.state = State.ERROR
        return state.state

    state.state = next_state
    return next_state


def start_session(state: SessionState) -> None:
    state.start()
    if state.state == State.IDLE:
        transition(state, "start")
        transition(state, "goal_done")
        transition(state, "plan_ready")


def build_plan(state: SessionState) -> list[str]:
    minutes = state.planned_minutes
    if minutes <= 10:
        return ["Rapid assessment", "Weakest skill deep dive", "Final revision plan"]
    return [
        "Rapid technical assessment",
        "Adaptive AI/LLM/RAG interview",
        "Weak-area teaching and retest",
        "Final readiness summary",
    ]


def choose_topic(state: SessionState) -> str:
    if state.should_compress():
        return get_weakest(state, 1)[0][0]

    if state.questions_asked == 0:
        return "RAG"

    # Rotate toward a weak skill after the first question.
    return get_weakest(state, 1)[0][0]


def choose_difficulty(state: SessionState, score: float | None = None) -> str:
    if score is not None:
        if score >= 8:
            return "hard"
        if score < 4:
            return "easy"

    current = state.current_difficulty
    if current == "hard":
        return "hard"
    return "medium"


def handle_answer(state: SessionState, answer: str) -> dict:
    if state.state != State.INTERVIEWING:
        return {"action": "ERROR", "message": "The session is not waiting for an answer."}

    transition(state, "answer")

    evaluation = evaluate_answer(
        EvaluateInput(
            question=state.current_question,
            answer=answer,
            topic=state.current_topic,
        )
    )
    state.last_evaluation = evaluation.model_dump()
    state.questions_asked += 1
    update_skill(state, state.current_topic, evaluation.overall_score)

    if evaluation.overall_score < 4 or state.consecutive_weak >= 2:
        transition(state, "weak")
        state.mode = Mode.TEACH
        return {
            "action": "TEACH",
            "score": evaluation.overall_score,
            "topic": state.current_topic,
            "missing": evaluation.missing_points,
            "strengths": evaluation.strengths,
            "message": (
                f"Score {evaluation.overall_score}/10. "
                f"Let's repair the weak point: "
                f"{', '.join(evaluation.missing_points[:2]) or 'core concept'}."
            ),
        }

    transition(state, "strong")
    state.mode = Mode.ASSESS

    topic = choose_topic(state)
    difficulty = choose_difficulty(state, evaluation.overall_score)
    question = select_question(
        SelectQuestionInput(topic=topic, difficulty=difficulty), state
    )

    return {
        "action": "NEXT_QUESTION",
        "score": evaluation.overall_score,
        "topic": question.topic,
        "difficulty": question.difficulty,
        "question": question.question,
        "missing": evaluation.missing_points,
        "strengths": evaluation.strengths,
    }


def teach_and_retest(state: SessionState) -> dict:
    if state.state != State.TEACHING:
        return {"action": "ERROR", "message": "Teaching is not the current state."}

    transition(state, "taught")
    state.mode = Mode.RETEST

    q = select_question(
        SelectQuestionInput(topic=state.current_topic, difficulty="easy"), state
    )

    return {
        "action": "RETEST",
        "topic": q.topic,
        "difficulty": q.difficulty,
        "question": q.question,
        "teaching": (
            f"Key idea for {state.current_topic}: explain the concept in your own "
            "words, mention the main components, then give one practical example."
        ),
    }


def end_session(state: SessionState) -> dict:
    if state.state != State.SUMMARY:
        if state.state == State.INTERVIEWING:
            transition(state, "end")
        else:
            state.state = State.SUMMARY
    return generate_summary(state)


def generate_summary(state: SessionState) -> dict:
    strong = get_strongest(state, 3)
    weak = get_weakest(state, 3)

    return {
        "strong_areas": [name for name, _ in strong],
        "weak_areas": [name for name, _ in weak],
        "questions_answered": state.questions_asked,
        "skill_estimates": state.skill_estimates,
        "recommended_revision": [
            f"30 min: {weak[0][0]}" if weak else "30 min: review core topics",
            f"20 min: {weak[1][0]}" if len(weak) > 1 else "20 min: practice mock answers",
            "10 min: speak one concise project/system-design answer aloud",
        ],
    }
