QUESTIONS = {
    "RAG": {
        "easy": [
            "What is RAG and why is it useful?",
            "What are the main components of a RAG pipeline?",
        ],
        "medium": [
            "Explain the retrieval pipeline in a RAG system.",
            "How do you choose a chunking strategy for RAG?",
            "How would you reduce hallucinations in a RAG application?",
        ],
        "hard": [
            "How would you evaluate retrieval quality separately from generation quality?",
            "Design a production RAG system with citations, filtering and fallback behavior.",
        ],
    },
    "Agents": {
        "easy": [
            "What is an AI agent?",
            "What is tool calling in an agent?",
        ],
        "medium": [
            "How does an agent differ from a normal LLM application?",
            "When would you use a multi-agent architecture?",
        ],
        "hard": [
            "Design a multi-agent system for customer support with planning, execution and verification.",
            "How would you prevent an agent from taking unsafe or unauthorized actions?",
        ],
    },
    "System Design": {
        "easy": [
            "What is horizontal scaling?",
            "What is a load balancer?",
        ],
        "medium": [
            "How would you design a rate limiter for an API?",
            "How would you store state for a WebSocket-based AI session?",
        ],
        "hard": [
            "Design a system that handles 1000 concurrent voice sessions.",
            "How would you scale STT, LLM and TTS calls while controlling cost and latency?",
        ],
    },
    "Python": {
        "easy": [
            "What is a generator in Python?",
            "What is the difference between a list and a tuple?",
        ],
        "medium": [
            "Explain Python's GIL and when multiprocessing is useful.",
            "How would you structure a production FastAPI Python project?",
        ],
        "hard": [
            "Explain async concurrency in Python and common mistakes when mixing blocking code with asyncio.",
            "How would you profile and optimize a slow Python service?",
        ],
    },
    "LLM": {
        "easy": [
            "What is a token in an LLM context?",
            "What is temperature in text generation?",
        ],
        "medium": [
            "Explain temperature and top-p sampling.",
            "How would you reduce hallucination in a production LLM application?",
        ],
        "hard": [
            "Design an evaluation strategy for an LLM application where correctness matters more than fluency.",
            "How would you implement model routing to balance latency, cost and quality?",
        ],
    },
    "ML": {
        "easy": [
            "What is overfitting?",
            "What is the purpose of a validation set?",
        ],
        "medium": [
            "How would you handle class imbalance in a classification problem?",
            "Explain precision, recall and when accuracy can be misleading.",
        ],
        "hard": [
            "Design an ML evaluation strategy for a rare-event detection system.",
            "How would you detect data drift after deploying an ML model?",
        ],
    },
    "Deep Learning": {
        "easy": [
            "What is backpropagation?",
            "Why are activation functions used?",
        ],
        "medium": [
            "What causes vanishing gradients and how can you mitigate them?",
            "How would you debug a neural network that is not learning?",
        ],
        "hard": [
            "How would you optimize a vision model for low-latency inference on limited GPU memory?",
            "Explain the trade-offs between transfer learning and training from scratch.",
        ],
    },
}

TOPIC_SKILL_MAP = {topic: topic for topic in QUESTIONS}
