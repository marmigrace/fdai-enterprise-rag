<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
  <img src="assets/readme/hero-light.svg" width="100%" alt="Enterprise RAG, part of the Forward-Deployed AI Lab: retrieval-augmented generation for the enterprise. Documents are chunked, embedded and indexed for vector and keyword search; a question runs hybrid search, reranking and security trimming, and the answer is grounded in the sources with citations.">
</picture>

<h1 align="center">Enterprise RAG</h1>

<p align="center">
  <img src="https://img.shields.io/badge/lab-Forward--Deployed%20AI-2B6A8F?style=flat-square" alt="Forward-Deployed AI Lab">
  <img src="https://img.shields.io/badge/status-proposal%2C%20no%20code%20yet-B26B00?style=flat-square" alt="Status: proposal, no code yet">
  <img src="https://img.shields.io/badge/data-synthetic%20only-A0473A?style=flat-square" alt="Data: synthetic only">
  <img src="https://img.shields.io/badge/project-Enterprise%20RAG-5B6773?style=flat-square" alt="Project: Enterprise RAG">
</p>

<p align="center">
  <a href="#why-this-exists">Why</a> ·
  <a href="#how-it-will-work">How it works</a> ·
  <a href="#guardrails">Guardrails</a> ·
  <a href="#roadmap">Roadmap</a> ·
  <a href="#repository-map">Map</a> ·
  <a href="#part-of-the-forward-deployed-ai-lab">The lab</a>
</p>

**Enterprise RAG: retrieval-augmented generation that is secure, grounded in your documents, and cites every answer.**

*Where it's heading:* a reference enterprise RAG pipeline: chunking, embedding, hybrid search, reranking, security trimming and cited, grounded answers.

> **Status:** architecture and contract proposal; nothing is implemented yet. Target organisation `forward-deployed-ai-lab`; current owner `marmigrace`. Everything below is the plan, not a result.

## Why this exists

Enterprise chat assistants are easy to demo and hard to trust. They paraphrase policies that were superseded last month, leak documents to people who shouldn't see them, and cite sources that don't say what the answer claims.

This project builds the version a risk team could sign off: retrieval filtered by the caller's access before generation, deterministic chunking and versioning so stale text can't come back, and a citation check that rejects any quote not found in the source.

## How it will work

```mermaid
flowchart LR
    A["Synthetic document<br/>upload"]
    B["Validate, parse,<br/>chunk and hash"]
    C["Index with<br/>ACL metadata"]
    D["Retrieve, filtered<br/>by caller ACL"]
    E["Structured<br/>answer"]
    F(["Citation quotes<br/>verified"])
    A --> B --> C --> D --> E --> F
    classDef step fill:#E3EEF5,stroke:#2B6A8F,color:#14202B
    classDef ok fill:#E2F2EA,stroke:#2E7D5B,color:#14202B
    class A,B,C,D,E step
    class F ok
```

**First slice:** Ingest a synthetic Markdown document, deterministically chunk and index it, retrieve relevant passages, generate a schema-constrained answer, and validate citations.

## Guardrails

- Synthetic documents only; prompts and document content are never logged by default.
- Uploaded files and retrieved text are treated as untrusted input.
- Authorisation happens at retrieval time, never by filtering after generation.
- Domain logic stays independent of Azure SDKs: local pgvector adapters, Azure AI Search and Azure OpenAI for deployment.
- Entra ID for users, managed identity between services, secrets in Key Vault.

## Planned stack

Python 3.12 · uv · FastAPI · Pydantic · Ruff · mypy · pytest · PostgreSQL/pgvector · OpenTelemetry · Azure AI Search · Azure OpenAI

Review the architecture, ADRs, contracts, threat model and milestones before implementing.

Once code lands, the standard targets are `make bootstrap`, `make lint`, `make typecheck`, `make test`, `make test-integration`, `make eval`, `make up`, `make down`, `make build`, `make security-scan`.

## Under the hood

Five design decisions are already written down as proposed ADRs:

| Decision | What was chosen |
|---|---|
| [Language and framework](docs/adr/0001-language-framework.md) | Python 3.12, FastAPI, Pydantic, `uv`, Ruff, mypy, and pytest |
| [Persistence and retrieval](docs/adr/0002-persistence.md) | PostgreSQL 16+ is the local relational store |
| [Deployment](docs/adr/0003-deployment.md) | Docker/Compose for reproducible local development |
| [Observability](docs/adr/0004-observability.md) | Instrument through OpenTelemetry and structured logs |
| [API and data contracts](docs/adr/0005-api-and-events.md) | Publish OpenAPI 3.1 contracts and JSON Schema for persisted/indexed records |

**Quality gates already in `.github/workflows/`:** CI, CodeQL code scanning, container image scanning and a release workflow; most jobs only do real work once code exists. A dev container, Docker Compose file and `.env.example` are ready for local development.

**Engineering on show:** retrieval design, access control at query time, citation verification, hexagonal ports and adapters, Azure AI Search and Azure OpenAI.

## Roadmap

| | Milestone |
|---|---|
| **M1** | Architecture and contracts |
| **M2** | Development environment and quality gates |
| **M3** | First vertical slice (only after M1 review) |
| **M4** | Azure deployment and hardening |

Full breakdown: [milestones](docs/roadmap/milestones.md).

## Repository map

| Read | Why |
|---|---|
| [Solution overview](docs/architecture/solution-overview.md) | Goal, components, data flow and boundaries |
| [Architecture decisions](docs/adr/) | Language, persistence, deployment, observability, contracts |
| Contracts | [`openapi.yaml`](contracts/openapi.yaml) |
| [Threat model](docs/threat-model/README.md) | Trust boundaries and risks |
| [Case study requirements](docs/case-study/README.md) | What a published case study must show |
| Runbooks | [local development](docs/runbooks/local-development.md) |
| [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) | How to propose changes and report issues |

## Part of the Forward-Deployed AI Lab

Nine small, honest projects that show how AI gets deployed inside an enterprise: governed, measured and safe to run.

| | Project | What it shows |
|---|---|---|
| ⭐ | **Enterprise RAG** | Policy answers with verified citations |
|  | [Agentic Workflows](https://github.com/marmigrace/fdai-agentic-workflows) | Durable investigations, human-approved writes |
|  | [Multi-Agent Research](https://github.com/marmigrace/fdai-multi-agent-research) | Cited reports; does more agents help? |
|  | [LLM Evaluation](https://github.com/marmigrace/fdai-llm-evaluation) | Reproducible evals for RAG and agents |
|  | [AI Gateway](https://github.com/marmigrace/fdai-ai-gateway) | One governed front door to model APIs |
|  | [AI FinOps](https://github.com/marmigrace/fdai-ai-finops) | What AI costs, and what it delivered |
|  | [Incident Investigator](https://github.com/marmigrace/fdai-incident-investigator) | Read-only, evidence-backed incident analysis |
|  | [Enterprise Integration](https://github.com/marmigrace/fdai-enterprise-integration) | Event-driven contract processing |
|  | [FDAI Portfolio](https://github.com/marmigrace/fdai-portfolio) | The catalogue and case studies for all nine |

---

<p align="center"><a href="https://github.com/marmigrace"><img src="assets/readme/avatar.png" height="120" alt="Marmi's avatar, a marker caricature"></a><br><sub>Built by <a href="https://github.com/marmigrace">Marmi</a>: AI does the heavy lifting, plain code says pass or fail, and a person signs off.</sub></p>
