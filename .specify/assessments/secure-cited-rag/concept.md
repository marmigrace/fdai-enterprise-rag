# Concept: Trusted policy answers, shown as a measured case study

- **Slug**: secure-cited-rag
- **Created**: 2026-12-17
- **Recommended option**: B, local hybrid search with permissions

Appetites are rough assumptions. The owner has not said how much time is available.

## Options

### Option A: Keyword search only

- **Sketch**: Each person asks a question and sees only passages they may read, found by keyword search, with each quote checked.
- **Appetite**: small (days)
- **Trade-offs**: Wins an early, measurable result with few parts. Loses hybrid retrieval, so it shows less of the skill and may miss reworded questions.
- **Rabbit holes**: Writing enough synthetic policies and golden questions to make the measures mean something.

### Option B: Local hybrid search with permissions

- **Sketch**: The same experience, with keyword and meaning-based search combined, a permission filter before ranking and a cited answer with a quote check. It runs on the owner's machine with no interface and is scored on 30 golden questions.
- **Appetite**: medium (weeks)
- **Trade-offs**: Wins the slice the owner chose and a measured case study. Costs more setup, new dependencies, and local models whose quality is unknown.
- **Rabbit holes**: Choosing local models. Filtered vector search returning too few results. Judging faithfulness. Building a real sign-in system.

### Option C: Do not build; extend an existing sample

- **Sketch**: Take a public cited-RAG sample and write up its access control and measures.
- **Appetite**: small to medium (assumption)
- **Trade-offs**: Wins speed. Shows less of the path from vague problem to answer. The sample reviewed in research needs Azure and can incur charges, which breaks the no-spend limit.
- **Rabbit holes**: Learning someone else's code and infrastructure.

## Recommendation

Option B. It matches the owner's chosen slice and every success metric. Build it in the order of Option A first: record the keyword-only result, then add meaning-based search and report the difference. That gives an early stopping point and a measured reason for hybrid search.

## Out of Scope (for the recommended option)

- User interface, Azure, paid model calls.
- A real identity provider. The two people are test identities.
- File types other than Markdown.
- Reranking, until a measure shows it is needed. The standard lists it as a default, so record this as a deviation.
- A second retrieval backend.

## Assumptions to Validate

- A free local model can produce embeddings and answers well enough on the owner's machine.
- The synthetic policy set is large and similar enough that recall@5 of 0.8 is not trivially met.
- Test identities are enough to show permission filtering to a reviewer.
- The owner can give several weeks.
- The written review that the roadmap requires before the first slice (milestone M1) can happen.
