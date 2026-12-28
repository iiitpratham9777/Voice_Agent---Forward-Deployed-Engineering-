# Architecture

```mermaid
flowchart LR
    U[User: Voice or Text] --> UI[Browser UI]
    UI --> WS[WebSocket]
    WS --> API[FastAPI]
    API --> ORCH[Deterministic Orchestrator]
    ORCH --> EVAL[Evaluation Tool]
    EVAL --> SKILL[Skill Model]
    SKILL --> SELECT[Question Selector]
    SELECT --> ORCH
    ORCH --> UI
    ORCH --> SUM[Session Summary]
```

The LLM/provider layer is deliberately behind a boundary. State transitions are owned by Python, not by model output.
