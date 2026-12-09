# fdai-enterprise-rag

Secure policy and procedure assistant for synthetic documents, hybrid retrieval, and answers with verifiable citations.

**Status:** Architecture and contract proposal; no application vertical slice yet. **Portfolio target:** `forward-deployed-ai-lab`; current repository owner: `marmigrace`.

## Proposed first slice
Ingest a synthetic Markdown document, deterministically chunk and index it, retrieve relevant passages, generate a schema-constrained answer, and validate citations. Domain logic stays independent of Azure SDKs. Local retrieval uses PostgreSQL/pgvector; deployment adapters target Azure AI Search and Azure OpenAI.

## Quality gates
Use Python 3.12, `uv`, FastAPI, Pydantic, Ruff, mypy, pytest, PostgreSQL, and OpenTelemetry. Run `make bootstrap`, `make lint`, `make typecheck`, `make test`, `make test-integration`, `make eval`, `make up`, `make down`, `make build`, and `make security-scan` as the implementation lands.

See `docs/architecture/solution-overview.md`, `docs/adr/`, `contracts/openapi.yaml`, and `docs/roadmap/milestones.md`. Synthetic data only; never log prompts or document content by default.