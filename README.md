<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
  <img src="assets/readme/hero-light.svg" width="100%" alt="Enterprise RAG, part of the Forward-Deployed AI Lab: retrieval-augmented generation for the enterprise. Documents are chunked, embedded and indexed for vector and keyword search; a question runs hybrid search, reranking and security trimming, and the answer is grounded in the sources with citations.">
</picture>

<h1 align="center">Enterprise RAG</h1>

<p align="center">
  <img src="https://img.shields.io/badge/lab-Forward--Deployed%20AI-2B6A8F?style=flat-square" alt="Forward-Deployed AI Lab">
  <img src="https://img.shields.io/badge/status-first%20slice%2C%20local%20stubs-B26B00?style=flat-square" alt="Status: first slice, local stubs">
  <img src="https://img.shields.io/badge/data-synthetic%20only-A0473A?style=flat-square" alt="Data: synthetic only">
  <img src="https://img.shields.io/badge/project-Enterprise%20RAG-5B6773?style=flat-square" alt="Project: Enterprise RAG">
</p>

**Enterprise RAG: retrieval-augmented generation that is secure and grounded in your documents, with a citation for every answer.**

It's heading towards a reference enterprise RAG pipeline with chunking, embedding, hybrid search, reranking, security trimming and cited, grounded answers. If it can't point to the paragraph, it doesn't get to sound confident.

**Status:** Active. The architecture and contracts are a proposal. A first local slice (FDAI-03) runs on synthetic data with stub generation and embedding: see [the slice design](docs/architecture/rag-slice.md). There is no API server, no reranking and no real model yet.

The target organisation is `forward-deployed-ai-lab` and the current owner is `marmigrace`. Everything below is a plan unless the slice design says it is built.

## Contents

- [Why this exists](#why-this-exists)
- [How it will work](#how-it-will-work)
- [Guardrails](#guardrails)
- [Planned stack](#planned-stack)
- [Roadmap](#roadmap)
- [Getting started](#getting-started)
- [Repository map](#repository-map)
- [Under the hood](#under-the-hood)
- [Contributing](#contributing)
- [Licence](#licence)
- [Part of the Forward-Deployed AI Lab](#part-of-the-forward-deployed-ai-lab)

## Why this exists

Enterprise chat assistants are easy to demo and hard to trust. They paraphrase policies that were superseded last month and leak documents to people who shouldn't see them. They also cite sources that don't say what the answer claims.

This project will filter retrieval by the caller's access before generation. It will use deterministic chunking and versioning so stale text can't come back, and a citation check that rejects any quote not found in the source.

## How it will work

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/readme-flow-dark.excalidraw.svg">
  <img alt="Flow from left to right: a synthetic document is uploaded, then validated, parsed, chunked and hashed, then indexed with access-control metadata, then retrieved filtered by the caller's access, then a structured answer, with citation quotes verified." src="./docs/diagrams/readme-flow-light.excalidraw.svg">
</picture>

The first slice will ingest a synthetic Markdown document, deterministically chunk and index it, retrieve relevant passages, generate a schema-constrained answer and validate citations.

## Guardrails

- Synthetic documents only. Prompts and document content are never logged by default.
- Uploaded files and retrieved text are treated as untrusted input.
- Authorisation happens at retrieval time, never by filtering after generation.
- Domain logic stays independent of Azure SDKs: local pgvector adapters, Azure AI Search and Azure OpenAI for deployment.
- Entra ID for users, managed identity between services, secrets in Key Vault.

## Planned stack

Python 3.12, uv, FastAPI, Pydantic, Ruff, mypy, pytest, PostgreSQL/pgvector, OpenTelemetry, Azure AI Search and Azure OpenAI.

## Roadmap

| | Milestone |
|---|---|
| **M1** | Architecture and contracts |
| **M2** | Development environment and quality gates |
| **M3** | First vertical slice (only after M1 review) |
| **M4** | Azure deployment and hardening |

The full breakdown is in the [milestones](docs/roadmap/milestones.md).

## Getting started

Needs Python 3.12 and [uv](https://docs.astral.sh/uv/). No network service, model or cloud account is used.

```sh
uv sync                                                  # pinned by uv.lock
PYTHONPATH=src uv run python -m fdai_rag ask "How many days of annual leave do staff get?"
PYTHONPATH=src uv run python -m fdai_rag ask --roles hr "What is the grade 5 salary band?"
PYTHONPATH=src uv run python -m fdai_rag eval            # baseline vs hybrid metrics
PYTHONPATH=src uv run python -m fdai_rag eval --write    # refresh docs/evaluation/report.md
python3 scripts/check.py                                 # all local checks
```

The latest results are in the [evaluation report](docs/evaluation/report.md). They come from stubs on a small synthetic set and are not a model benchmark. The standard targets are `make bootstrap`, `make lint`, `make typecheck`, `make test`, `make eval`; `make test-integration`, `make up`, `make down`, `make build` and `make security-scan` have nothing to run yet.

## Repository map

| Read | Why |
|---|---|
| [Solution overview](docs/architecture/solution-overview.md) | Goal, components, data flow and boundaries |
| [Architecture decisions](docs/adr/) | Language, persistence, deployment, observability, contracts |
| [Slice design](docs/architecture/rag-slice.md) | What FDAI-03 built, what it proves, what is blocked |
| Contracts | [`openapi.yaml`](contracts/openapi.yaml) |
| [Evaluation report](docs/evaluation/report.md) | Reproducible baseline-vs-hybrid metrics |
| [Threat model](docs/threat-model/README.md) | Trust boundaries and risks |
| [Case study requirements](docs/case-study/README.md) | What a published case study must show |
| Runbooks | [local development](docs/runbooks/local-development.md) |
| [Contributing](CONTRIBUTING.md) and [Security](SECURITY.md) | How to propose changes and report issues |

## Under the hood

Five design decisions are already written down as proposed ADRs:

| Decision | What was chosen |
|---|---|
| [Language and framework](docs/adr/0001-language-framework.md) | Python 3.12, FastAPI, Pydantic, `uv`, Ruff, mypy, and pytest |
| [Persistence and retrieval](docs/adr/0002-persistence.md) | PostgreSQL 16+ is the local relational store |
| [Deployment](docs/adr/0003-deployment.md) | Docker/Compose for reproducible local development |
| [Observability](docs/adr/0004-observability.md) | Instrument through OpenTelemetry and structured logs |
| [API and data contracts](docs/adr/0005-api-and-events.md) | Publish OpenAPI 3.1 contracts and JSON Schema for persisted/indexed records |

The quality gates already in `.github/workflows/` are CI, CodeQL code scanning, container image scanning and a release workflow. Most jobs only do real work once code exists. A dev container, Docker Compose file and `.env.example` are ready for local development.

## Contributing

Changes start with an issue. Open a pull request that closes it, and run `make lint typecheck test` before you push. Read [AGENTS.md](AGENTS.md) for the agent instructions and [CONTRIBUTING.md](CONTRIBUTING.md) for the contribution rules. To report a suspected vulnerability, follow [SECURITY.md](SECURITY.md).

## Licence

No licence is granted. All rights reserved.

## Part of the Forward-Deployed AI Lab

Nine small, honest projects that show how AI gets deployed inside an enterprise.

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

<p align="center"><img src="assets/readme/obie-and-yuki.png" width="120" alt="Cartoon sticker of two long-haired dachshunds peeking over a laptop that shows a green tick: Yuki, cream with red speckles, on the left and Obie, black and tan, on the right. AI-generated with Gemini."><br><sub>Code review by Yuki (left) and Obie (right). Their approval process is mostly snacks. Illustration AI-generated with Gemini.</sub></p>

<p align="center"><a href="https://github.com/marmigrace"><img src="assets/readme/avatar.png" height="120" alt="Marmi's avatar, a marker caricature"></a><br><sub>Built by <a href="https://github.com/marmigrace">Marmi</a>: AI does the heavy lifting, plain code says pass or fail, and a person signs off.</sub></p>
