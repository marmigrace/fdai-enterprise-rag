<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
  <img src="assets/readme/hero-light.svg" width="100%" alt="Enterprise RAG, part of the Forward-Deployed AI Lab: retrieval-augmented generation for the enterprise. Documents are chunked, embedded and indexed for vector and keyword search; a question runs hybrid search, reranking and security trimming, and the answer is grounded in the sources with citations.">
</picture>

<h1 align="center">Enterprise RAG</h1>

<p align="center">
  <img src="https://img.shields.io/badge/lab-Forward--Deployed%20AI-14202B?style=flat-square" alt="Forward-Deployed AI Lab">
  <img src="https://img.shields.io/badge/status-first%20slice%2C%20local%20stubs-2B6A8F?style=flat-square" alt="Status: first slice, local stubs">
  <img src="https://img.shields.io/badge/data-synthetic%20only-5B6773?style=flat-square" alt="Data: synthetic only">
</p>

**Enterprise RAG: retrieval-augmented generation that is secure and grounded in your documents, with a citation for every answer.**

**Status:** Active. The first slice works locally: it indexes synthetic policies, searches only what the caller's role may read, and answers with a checked quote or not at all. The embedding and the model are stubs, so the results say nothing about real retrieval or answer quality. There is no API server, no reranking and no real model yet.

*Where it's heading:* a reference enterprise RAG pipeline with hybrid search, reranking, security trimming and cited, grounded answers. If it can't point to the paragraph, it doesn't get to sound confident.

## Contents

- [Why this exists](#why-this-exists)
- [How it works](#how-it-works)
- [Guardrails](#guardrails)
- [Stack](#stack)
- [Roadmap](#roadmap)
- [Getting started](#getting-started)
- [Repository map](#repository-map)
- [Checks](#checks)
- [Contributing](#contributing)
- [Security](#security)
- [Licence](#licence)
- [Part of the Forward-Deployed AI Lab](#part-of-the-forward-deployed-ai-lab)

## Why this exists

As a systems analyst, part of my job was keeping requirements traceable, so anyone could follow a feature back to what was asked for.

I expect the same from an AI assistant. If it can't show me the paragraph, it's an opinion with good grammar.

Enterprise chat assistants are easy to demo and hard to trust. They paraphrase policies that were superseded last month and leak documents to people who shouldn't see them. They also cite sources that don't say what the answer claims.

This project filters by the caller's role before it searches, so restricted text never reaches the model. It keeps only the current version of each document. It refuses an answer when the quote behind it isn't in the source.

**What it shows:** access control before search, checked citations and knowing when not to answer.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/readme-flow-dark.excalidraw.svg">
  <img alt="Flow from left to right: a synthetic document is uploaded, then validated, parsed, chunked and hashed, then indexed with access-control metadata, then retrieved filtered by the caller's access, then a structured answer, with citation quotes verified." src="./docs/diagrams/readme-flow-light.excalidraw.svg">
</picture>

The diagram shows the full design. This is what exists today:

| Step | Today | Planned |
|---|---|---|
| Documents | 11 synthetic Markdown policies | PDF, DOCX and HTML |
| Chunking | Deterministic, by section, with a version and a SHA-256 hash | |
| Index | In memory | PostgreSQL with pgvector, once an image is vetted and pinned. Azure AI Search after that |
| Search | Keyword search and a stub embedding, merged into one ranking. Filtered by role first | Real embeddings. Reranking, if approved |
| Answer | A stub that copies a sentence from the source, or abstains | A real model through the AI gateway |
| Citation check | Document, version, role and exact quote | |
| Access | A role name given on the command line | Entra ID |

## Guardrails

- Synthetic documents only. Records sent for evaluation never carry prompts or document text.
- Uploaded files and retrieved text are treated as untrusted input. Chunks that look like prompt injection are held back from the model. The filter is a set of patterns, so a reworded attack can pass it.
- Authorisation happens at retrieval time, never by filtering after generation.
- Search, storage and generation stay independent of Azure SDKs.

## Stack

**In use:** Python 3.12, uv, pytest, Ruff and mypy. The slice has no runtime dependencies.

**Planned:** FastAPI, Pydantic, PostgreSQL with pgvector, OpenTelemetry, Azure AI Search, Azure OpenAI, Entra ID and Key Vault.

## Roadmap

| | Milestone | State |
|---|---|---|
| **M1** | Architecture and contracts | Written. The ADRs are still marked Proposed |
| **M2** | Development environment and quality gates | Built, except the container image |
| **M3** | First vertical slice | Built with an in-memory index and stubs. pgvector is still to come |
| **M4** | Azure deployment and hardening | Planned |

The full breakdown is in the [milestones](docs/roadmap/milestones.md).

## Getting started

You need [uv](https://docs.astral.sh/uv/). It installs Python 3.12 and the pinned dependencies for you. After that, the slice runs offline: no model, database or cloud account.

```sh
uv sync --all-extras
export PYTHONPATH=src
uv run python -m fdai_rag ask "How many days of annual leave do staff get?"
uv run python -m fdai_rag ask "What is the grade 5 salary band?"
uv run python -m fdai_rag ask --roles hr "What is the grade 5 salary band?"
```

The first question is answered with a citation. The second abstains, because the salary policy is restricted. The third gives the HR role and gets the answer.

`uv run python -m fdai_rag eval` compares keyword, stub-embedding and hybrid search. The committed [evaluation report](docs/evaluation/report.md) covers 26 questions over 23 chunks. It is a small test of the pipeline, not a benchmark.

## Repository map

| Read | Why |
|---|---|
| [`src/fdai_rag/`](src/fdai_rag/) and [`tests/`](tests/) | The pipeline and its tests |
| [`data/`](data/) | The synthetic policies and the evaluation questions |
| [Slice design](docs/architecture/rag-slice.md) | What is built, what it proves and what is blocked |
| [Evaluation report](docs/evaluation/report.md) | The measured results and their limits |
| [Solution overview](docs/architecture/solution-overview.md) | Goal, components, data flow and boundaries |
| [Architecture decisions](docs/adr/) | Proposed decisions on language, persistence, deployment, observability and contracts |
| Contracts | [`openapi.yaml`](contracts/openapi.yaml), a proposal. No API is built yet |
| [Threat model](docs/threat-model/README.md) | Trust boundaries and risks |
| [Case study requirements](docs/case-study/README.md) | What a published case study must show |
| [Local development](docs/runbooks/local-development.md) | How to run the slice, and its limits |
| [Contributing](CONTRIBUTING.md) and [Security](SECURITY.md) | How to propose changes and report issues |

## Checks

```sh
python3 scripts/check.py
```

This checks local Markdown links, lint, types and tests. CI repeats the lint, type and test steps on every pull request, and adds a dependency audit and a secret scan. CodeQL and container scanning are started by hand.

## Contributing

This is a solo-maintained repository. Raise an issue first, then open a pull request that closes it. Read [AGENTS.md](AGENTS.md) and [CONTRIBUTING.md](CONTRIBUTING.md) before you start.

## Security

Report a suspected vulnerability privately, as [SECURITY.md](SECURITY.md) describes.

## Licence

The code and documentation are released under the [MIT License](LICENSE).

The artwork is not. The portrait (`assets/readme/avatar.png`, and where it appears in the two hero banners) and the picture of the dogs (`assets/readme/obie-and-yuki.jpg`) are all rights reserved, so please leave them out of anything you reuse.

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

<p align="center">
  <img src="assets/readme/obie-and-yuki.jpg" width="420" alt="Watercolour: Yuki, cream with red speckles, lies down to study a page through a magnifying glass while Obie, black and tan, holds it by a bookshelf.">
  <br><sub>Obie fetches the page. Yuki checks it says what Obie claims. Illustration AI-generated with Gemini.</sub>
</p>

<p align="center"><a href="https://github.com/marmigrace"><img src="assets/readme/avatar.png" height="120" alt="Marmi's avatar, a marker caricature"></a><br><sub>Built by <a href="https://github.com/marmigrace">Marmi</a>: AI does the heavy lifting, plain code says pass or fail, and a person signs off.</sub></p>
