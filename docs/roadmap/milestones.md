# Proposed milestones and issue breakdown

## M1 — Architecture and contracts
1. Review solution overview, trust boundaries, ADRs, OpenAPI and chunk schema.
2. Define synthetic evaluation set and expected citations.
3. Approve local/deployed adapter interfaces and threat model.

## M2 — Development environment and quality gates
1. Add Python package configuration, dev container, Compose dependencies and standard Make targets.
2. Add lint, type-check, unit/contract tests, security scans and container build workflows.
3. Add synthetic fixtures and developer/runbook documentation.

## M3 — First vertical slice (only after M1 review)
1. Parse one synthetic Markdown document and chunk deterministically.
2. Index/retrieve through local pgvector adapter with retrieval-time ACL filters.
3. Generate schema-constrained answer and validate citation quotes.
4. Add unit, integration, contract, and evaluation tests; publish measured baseline.

## M4 — Azure deployment and hardening
Add Azure Search/Blob/OpenAI adapters, managed identity, Bicep deployment, operational runbooks and reproducible evaluation. Do not claim results until measured.