# Solution overview

## Goal
Answer questions over synthetic policy/procedure documents with source-verifiable citations, while preserving document ACLs and version lifecycle.

## Components
FastAPI answer/search API; ingestion worker for parsing, normalization, deterministic chunking and indexing; optional demonstration UI. Domain/application logic depends on typed retrieval, storage, embedding, and generation ports. Local adapters use PostgreSQL/pgvector; Azure adapters use AI Search hybrid retrieval, Blob Storage and Azure OpenAI structured outputs.

## Data flow
Synthetic document upload -> validate/parse -> normalize/chunk -> hash and version -> index with ACL metadata -> retrieval applies caller ACL filters -> structured generation -> citation quote validation -> response with trace and usage metadata. Deletion/supersession prevents stale chunks from retrieval.

## Boundaries and risks
Treat uploaded files and retrieved text as untrusted input. Separate caller identity from document principals. Never rely on post-generation filtering for authorization. Do not log prompts/content by default. Apply upload limits, parser isolation, timeouts, bounded retries and concurrency. Azure identity is Entra ID for users and managed identity between services; secrets belong in Key Vault.

## First review gate
Review API/schema, ADRs, threat model and synthetic evaluation cases before implementing the first Markdown-only vertical slice. No benchmark results are claimed yet.