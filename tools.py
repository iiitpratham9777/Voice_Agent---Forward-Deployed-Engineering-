from typing import Literal
from pydantic import BaseModel, Field, field_validator
import random

from questions import QUESTIONS


class SelectQuestionInput(BaseModel):
    topic: str
    difficulty: Literal["easy", "medium", "hard"] = "medium"


class SelectQuestionOutput(BaseModel):
    question: str
    topic: str
    difficulty: str


def select_question(inp: SelectQuestionInput, state):
    bank = QUESTIONS.get(inp.topic, QUESTIONS["RAG"])
    pool = bank.get(inp.difficulty, bank["medium"])
    question = random.choice(pool)

    state.current_question = question
    state.current_topic = inp.topic
    state.current_difficulty = inp.difficulty

    return SelectQuestionOutput(
        question=question,
        topic=inp.topic,
        difficulty=inp.difficulty,
    )


class EvaluateInput(BaseModel):
    question: str
    answer: str
    topic: str


class EvaluationOutput(BaseModel):
    overall_score: float = Field(ge=0, le=10)
    dimensions: dict[str, float] = Field(default_factory=dict)
    strengths: list[str] = Field(default_factory=list)
    missing_points: list[str] = Field(default_factory=list)
    next_action: Literal["INTERVIEWING", "TEACHING", "RETEST"] = "INTERVIEWING"

    @field_validator("overall_score")
    @classmethod
    def round_score(cls, value):
        return round(value, 1)


def evaluate_answer(inp: EvaluateInput) -> EvaluationOutput:
    # Local deterministic fallback. Replace this function with a structured
    # LLM judge later; keep the same Pydantic contract.
    answer = inp.answer.strip()
    words = len(answer.split())

    if not answer:
        score = 0.0
        missing = ["No answer detected", "Give at least one concrete explanation"]
        action = "TEACHING"
    elif words < 10:
        score = 2.5
        missing = ["Answer is too brief", "Add reasoning and a concrete example"]
        action = "TEACHING"
    elif words < 30:
        score = 5.0
        missing = ["Be more specific", "Add a technical trade-off or example"]
        action = "INTERVIEWING"
    elif words < 60:
        score = 7.0
        missing = ["Consider deeper trade-offs"]
        action = "INTERVIEWING"
    else:
        score = 8.5
        missing = []
        action = "INTERVIEWING"

    return EvaluationOutput(
        overall_score=score,
        dimensions={
            "completeness": round(min(10, score + 0.5), 1),
            "clarity": score,
            "depth": round(max(0, score - 0.5), 1),
            "communication": score,
        },
        strengths=["You addressed the question"] if score >= 5 else [],
        missing_points=missing,
        next_action=action,
    )
