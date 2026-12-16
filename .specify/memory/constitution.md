# Enterprise RAG Constitution

Status: **draft for the owner to review**. Not ratified.

## Where the rules live

This file does not copy engineering rules. Read, in this order:

1. The [engineering standards](https://marmigrace.github.io/engineering-standards/), starting at [Start here](https://marmigrace.github.io/engineering-standards/start-here/). Retrieval work also follows [Retrieval-augmented generation](https://marmigrace.github.io/engineering-standards/ai/rag/).
2. [AGENTS.md](../../AGENTS.md) for this repository's commands, approval limits and any further layers.

If this file and the standards disagree, the standards win. Fix this file.

## Project principles

1. **Learning first.** This project exists to practise Forward Deployed Engineer skills. Each slice states the skill it practises and records what was learned.
2. **Permission before ranking.** A caller never receives, and the model never sees, a passage the caller may not read.
3. **No unverified citation.** Plain code checks every quoted passage against the indexed source text. If the check fails, the system does not present the answer as grounded.
4. **Synthetic data only.** Prompts and document content are not logged by default.
5. **Measured or not claimed.** Report quality, latency and cost only from a run that produced the figure.
6. **No spend by default.** Azure resources and paid model calls need the owner's approval first.

Write in Australian English.

## Spec Kit and delivery

Spec Kit holds assessments, specs and plans. It does not replace intake, issues, pull requests or human review from the standards. Agents never merge or release.

## Governance

The owner approves changes to this file in a reviewed pull request. Version this file with semantic versioning.

**Version**: 0.1.0 | **Ratified**: not yet | **Last Amended**: 2026-12-17
