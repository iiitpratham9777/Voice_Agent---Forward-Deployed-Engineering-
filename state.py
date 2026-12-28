from dataclasses import dataclass, field
from enum import Enum
import time


class State(str, Enum):
    IDLE = "idle"
    DISCOVERY = "discovery"
    PLANNING = "planning"
    READY = "ready"
    INTERVIEWING = "interviewing"
    EVALUATING = "evaluating"
    TEACHING = "teaching"
    RETESTING = "retesting"
    SUMMARY = "summary"
    ERROR = "error"


class Mode(str, Enum):
    ASSESS = "assess"
    TEACH = "teach"
    PRACTICE = "practice"
    RETEST = "retest"


DEFAULT_SKILLS = {
    "Python": 0.50,
    "ML": 0.50,
    "Deep Learning": 0.50,
    "LLM": 0.50,
    "RAG": 0.50,
    "Agents": 0.50,
    "System Design": 0.50,
    "Communication": 0.50,
}


@dataclass
class SessionState:
    state: State = State.IDLE
    mode: Mode = Mode.ASSESS
    target_role: str = "AI Engineer"
    planned_minutes: int = 20
    started_at: float | None = None
    skill_estimates: dict[str, float] = field(
        default_factory=lambda: DEFAULT_SKILLS.copy()
    )
    current_topic: str = "RAG"
    current_question: str = ""
    current_difficulty: str = "medium"
    consecutive_weak: int = 0
    questions_asked: int = 0
    preferred_language: str = "auto"
    current_language: str = "en"
    weak_topics: list[str] = field(default_factory=list)
    strong_topics: list[str] = field(default_factory=list)
    events: list[dict] = field(default_factory=list)
    last_evaluation: dict | None = None
    plan: list[str] = field(default_factory=list)

    def start(self) -> None:
        if self.started_at is None:
            self.started_at = time.time()

    def time_remaining_minutes(self) -> float:
        if self.started_at is None:
            return float(self.planned_minutes)
        elapsed = (time.time() - self.started_at) / 60
        return max(0.0, self.planned_minutes - elapsed)

    def should_compress(self) -> bool:
        return self.time_remaining_minutes() < self.planned_minutes * 0.25
