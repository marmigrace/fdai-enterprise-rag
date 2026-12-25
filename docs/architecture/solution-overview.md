# Solution overview

## Goal
Answer questions over synthetic policy/procedure documents with source-verifiable citations, while preserving document ACLs and version lifecycle.

## Status
The first slice is built: synthetic Markdown documents, deterministic chunking, an in-memory index with role filters, stub embedding and generation, and citation checks. The [slice design](rag-slice.md) describes it. The sections below describe the full design. Planned, not built: the FastAPI API, the demonstration UI, PDF, DOCX and HTML parsing, PostgreSQL with pgvector, the Azure adapters, Entra ID and Key Vault.

## Components
FastAPI answer/search API; ingestion worker for parsing, normalization, deterministic chunking and indexing; optional demonstration UI. Domain/application logic depends on typed retrieval, storage, embedding, and generation ports. Local adapters use PostgreSQL/pgvector; Azure adapters use AI Search hybrid retrieval, Blob Storage and Azure OpenAI structured outputs.

## Data flow
Synthetic document upload -> validate/parse -> normalize/chunk -> hash and version -> index with ACL metadata -> retrieval applies caller ACL filters -> structured generation -> citation quote validation -> response with trace and usage metadata. Deletion/supersession prevents stale chunks from retrieval.

## Boundaries and risks
Treat uploaded files and retrieved text as untrusted input. Separate caller identity from document principals. Never rely on post-generation filtering for authorization. Do not log prompts/content by default. Apply upload limits, parser isolation, timeouts, bounded retries and concurrency. Azure identity is Entra ID for users and managed identity between services; secrets belong in Key Vault.

## Evidence so far
The [evaluation report](../evaluation/report.md) is a small test of the pipeline on synthetic data. It is not a benchmark, and no benchmark results are claimed.
