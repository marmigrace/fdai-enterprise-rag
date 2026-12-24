# Local development runbook

Architecture review is pending. Once approved configuration is added, bootstrap with `make bootstrap`, start PostgreSQL with `make up`, run focused tests/evaluation, and stop with `make down`. Use synthetic Markdown/PDF/DOCX/HTML only. Never log document contents or connect real tenant data.

## Running the FDAI-03 slice

The slice needs no database or container: `uv sync`, then follow Getting started in the [README](../../README.md). `make up` is not needed; the in-memory index is used until a pgvector image is vetted and pinned (see the [slice design](../architecture/rag-slice.md)).
