# FDAI-03 slice: grounded hybrid-search RAG (local)

Status: implemented as a local slice for issue 24. Synthetic data and stubs only.

## What it does

1. Parses synthetic Markdown policies with strict front matter (`doc_id`, `title`, `version`, `roles`) from `data/corpus`.
2. Chunks deterministically by `##` section, packing paragraphs to at most 600 characters. Chunk IDs are `<doc_id>:v<version>:c<nnn>`; each chunk carries a SHA-256 content hash and the document's allowed roles.
3. Indexes in memory. Ingest creates, updates to a higher version (the old version is dropped), or is a no-op for identical content. Older versions and silent same-version edits are rejected. Delete removes every chunk.
4. Searches in three modes: BM25-style lexical, a dense baseline using a hashed token and trigram embedding stub, and hybrid (reciprocal rank fusion, k=60, ties by chunk ID). No dependency is added for any of this.
5. Answers through `answer_question`: retrieve, drop quarantined chunks, call the model stub, validate every citation, abstain or refuse.

## Security properties and where they are enforced

| Property | Where | Test |
|---|---|---|
| Role filter before scoring | `InMemoryIndex._eligible`; IDF and length statistics use eligible chunks only, so restricted text cannot shift visible scores | `tests/unit/test_index.py` |
| Only the active version is searchable | `ingest` removes the old version | `test_superseded_version_never_returned` |
| Restricted text never reaches the model | pipeline passes only search results to the gateway | `test_restricted_text_never_reaches_model_context` |
| Document text is untrusted | suspicious chunks (regex heuristic over NFKC-normalised, zero-width-stripped, whitespace-collapsed text; matches are found across the concatenation of all chunks and mapped back so every overlapped chunk is quarantined; a body-level match the chunks do not account for quarantines the whole document; Unicode tag characters quarantine the document outright) are quarantined before generation. Invisible characters are removed from stored and model-visible text. Search candidate caps scale with k plus the caller-visible quarantined count, so planted chunks cannot displace legitimate top-k hits; the stub gateway ignores instructions by construction | `test_injected_chunk_is_quarantined_before_generation` |
| Citations name the exact authorised source | `citations.validate_citation` re-checks chunk, caller role, document, version and exact quote against the live index | `tests/unit/test_pipeline.py` |
| Answer bound to quote | the answer text must sit on word boundaries inside a validated cited quote, be at least 12 characters and cover at least 60% of the quote's characters, else status `refused_ungrounded` | `test_unrelated_answer_with_valid_citation_is_refused_as_ungrounded` |
| Abstain when unsupported | stub abstains below 60 percent query-term coverage; refusals counted in the report | `test_abstains_when_no_support` |

## Stub boundary for FDAI-01 and FDAI-02

FDAI-01 (gateway) and FDAI-02 (evaluation) contracts are not merged. `src/fdai_rag/gateway.py` defines this repository's own `ModelGateway` and `EvaluationSink` protocols plus in-memory stubs. They are placeholders, not those contracts. When the real contracts land, implement the protocols against them and reconcile field names. Records sent to the sink never carry document text or prompts.

## Local store decision

`compose.yaml` references `pgvector/pgvector:pg16`, a floating tag that has not been vetted or pinned by digest. Per the owner decision, pgvector is therefore not used; the in-memory index is the local store. Compose was not changed.

## Blocked or not built

- Reranking: not approved; not built; not evaluated. "Hybrid" here means lexical plus dense fusion only.
- Any new package (Pydantic, FastAPI, a real embedding or model client, a YAML or JSON Schema validator): not approved. Models are standard-library dataclasses; there is no HTTP API, so `contracts/openapi.yaml` is untouched and still describes a proposal.
- pgvector or Postgres: blocked until the image is vetted and pinned.
- PDF, DOCX and HTML ingestion: Markdown only.

## What is not proven

- Retrieval quality on real text, real embeddings or real models. The stub embedding and extractive generator are test doubles, and the eval set is tiny and written by the same author as the corpus.
- Prompt-injection resistance in general. Quarantine is a regex heuristic; a paraphrased attack would pass it. What is shown is that flagged text never reaches the gateway and that the stub does not follow instructions.
- Citation validation proves the quote exists in an authorised, current chunk, and the extractive check proves the answer text is contained in a cited quote. Neither proves a paraphrased answer is entailed by its quote. A long truncation that keeps at least 60% of a quote can still change meaning (for example dropping a trailing exception or, with a negation near the end, the qualifier). The check blocks fragments and mid-word cuts, not semantic reversal.
- Known injection-filter misses: homoglyphs outside NFKC folding (for example Cyrillic look-alikes), instructions in other languages, matches split by HTML comments or Markdown emphasis, base64 or other encodings, and synonyms or paraphrases of the patterns. The filter is a regex heuristic, not a defence on its own.
- `InMemoryIndex.get_chunk` is a linear scan (known limit).
- Concurrency safety: the index is not thread-safe. Role names are treated as given; real identity and authorisation are out of scope and untouched.
- Latency figures are single-run wall clock on one machine over 23 chunks.
