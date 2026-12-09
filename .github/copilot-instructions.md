# Repository instructions

Read [AGENTS.md](../AGENTS.md) first, starting with its Start here section.

Build `fdai-enterprise-rag` as a secure, independently deployable Python 3.12 service. Read `docs/architecture/solution-overview.md`, ADRs, API contract, and threat-model notes before proposing changes. Implement only reviewed vertical slices; do not generate application code before architecture/contracts are reviewed.

Keep retrieval, access control, citation validation, and orchestration in ordinary Python interfaces, independent of Azure SDKs. Use typed adapters for Azure AI Search, Azure OpenAI, Blob Storage, and PostgreSQL/pgvector. Enforce ACL filters during retrieval, exclude deleted/superseded versions, and require source-verifiable citations for factual answers. Use synthetic public-safe fixtures only.

Use `uv`, FastAPI, Pydantic, SQLAlchemy 2/Alembic when persistence is introduced, `httpx`, pytest, Ruff, mypy, and structlog. Add OpenTelemetry through the telemetry boundary. Apply timeouts, bounded retries/concurrency, redact credentials and authorization headers, and do not log prompts or document content by default. Keep `.env` untracked; update `.env.example` only with placeholders. Update contracts, tests, threat model, runbooks, and evaluation data with behavior changes. Do not invent benchmark results, prices, or security approvals.