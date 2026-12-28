from state import SessionState
from questions import TOPIC_SKILL_MAP


def update_skill(state: SessionState, topic: str, score: float) -> None:
    skill = TOPIC_SKILL_MAP.get(topic, topic)
    if skill not in state.skill_estimates:
        return

    delta = (score - 5.0) / 50.0
    state.skill_estimates[skill] = round(
        max(0.0, min(1.0, state.skill_estimates[skill] + delta)), 2
    )

    if score < 4:
        state.consecutive_weak += 1
        if topic not in state.weak_topics:
            state.weak_topics.append(topic)
    elif score >= 7:
        state.consecutive_weak = 0
        if topic not in state.strong_topics:
            state.strong_topics.append(topic)
    else:
        state.consecutive_weak = 0


def get_weakest(state: SessionState, n: int = 2):
    return sorted(state.skill_estimates.items(), key=lambda item: item[1])[:n]


def get_strongest(state: SessionState, n: int = 2):
    return sorted(
        state.skill_estimates.items(), key=lambda item: item[1], reverse=True
    )[:n]
