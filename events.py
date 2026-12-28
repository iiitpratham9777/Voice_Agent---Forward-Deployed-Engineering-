import time
from state import SessionState


def log_event(
    state: SessionState,
    event_type: str,
    metadata: dict | None = None,
) -> None:
    state.events.append(
        {
            "event": event_type,
            "timestamp": time.time(),
            "metadata": metadata or {},
        }
    )
    # Keep demo memory bounded.
    if len(state.events) > 100:
        del state.events[:-100]
