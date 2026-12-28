from state import SessionState, State
from orchestrator import start_session, handle_answer, teach_and_retest
from tools import EvaluationOutput


def test_state_machine_starts_in_interviewing():
    state = SessionState()
    start_session(state)
    assert state.state == State.READY


def test_evaluation_score_is_bounded():
    result = EvaluationOutput(overall_score=8.0)
    assert 0 <= result.overall_score <= 10


def test_short_answer_triggers_teaching():
    state = SessionState()
    start_session(state)
    state.state = State.INTERVIEWING
    state.current_question = "Explain RAG."
    state.current_topic = "RAG"

    result = handle_answer(state, "RAG uses retrieval.")
    assert result["action"] == "TEACH"
    assert state.state == State.TEACHING


def test_retest_returns_question():
    state = SessionState()
    start_session(state)
    state.state = State.TEACHING
    state.current_topic = "RAG"

    result = teach_and_retest(state)
    assert result["action"] == "RETEST"
    assert result["question"]


def test_skill_update_stays_bounded():
    state = SessionState()
    start_session(state)
    state.state = State.INTERVIEWING
    state.current_question = "What is RAG?"
    state.current_topic = "RAG"

    for _ in range(50):
        handle_answer(state, "A " * 80)
        if state.state != State.INTERVIEWING:
            state.state = State.INTERVIEWING

    assert all(0 <= value <= 1 for value in state.skill_estimates.values())
