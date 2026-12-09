# ADR 0001: Language and framework

- Status: Proposed
- Context: AI, retrieval, parsing, and evaluation ecosystems are strongest in Python.
- Decision: Python 3.12, FastAPI, Pydantic, `uv`, Ruff, mypy, and pytest; use TypeScript/Next.js only for the optional web UI.
- Alternatives: TypeScript backend; framework-specific orchestration of all domain logic.
- Consequences: Keep business logic in ordinary Python interfaces and cloud SDKs behind adapters; UI is not required for the first slice.