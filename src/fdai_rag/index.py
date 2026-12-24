"""In-memory index: BM25-style lexical, dense stub, and deterministic RRF fusion.

Access and version filters run first, in `_eligible`. Scoring statistics (IDF,
average length) are computed over eligible chunks only, so restricted content
cannot influence the scores a caller sees.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Literal

from .ingest import chunk_document
from .models import Chunk, Document, IngestResult, Principal, SearchHit
from .text import cosine, embed, tokenize

Mode = Literal["lexical", "dense", "hybrid"]
BM25_K1 = 1.5
BM25_B = 0.75
RRF_K = 60
CANDIDATES = 20


class VersionConflict(ValueError):
    pass


class InMemoryIndex:
    def __init__(self) -> None:
        self._docs: dict[str, Document] = {}
        self._chunks: dict[str, list[Chunk]] = {}
        self._tokens: dict[str, list[str]] = {}
        self._vectors: dict[str, list[float]] = {}

    # --- write path -------------------------------------------------------
    def ingest(self, doc: Document) -> IngestResult:
        """Create, update to a higher version, or no-op on identical content."""
        current = self._docs.get(doc.doc_id)
        new_chunks = chunk_document(doc)
        if current is not None:
            if doc.version < current.version:
                raise VersionConflict(f"{doc.doc_id}: v{doc.version} older than v{current.version}")
            if doc.version == current.version:
                if [c.content_hash for c in new_chunks] == [
                    c.content_hash for c in self._chunks[doc.doc_id]
                ] and doc.allowed_roles == current.allowed_roles:
                    return IngestResult(doc.doc_id, "unchanged", [c.chunk_id for c in new_chunks])
                raise VersionConflict(f"{doc.doc_id}: v{doc.version} content changed without bump")
            self._remove(doc.doc_id)
        self._docs[doc.doc_id] = doc
        self._chunks[doc.doc_id] = new_chunks
        for c in new_chunks:
            self._tokens[c.chunk_id] = tokenize(f"{c.title} {c.section} {c.text}")
            self._vectors[c.chunk_id] = embed(f"{c.title} {c.section} {c.text}")
        status: Literal["created", "updated"] = "created" if current is None else "updated"
        return IngestResult(doc.doc_id, status, [c.chunk_id for c in new_chunks])

    def delete(self, doc_id: str) -> bool:
        if doc_id not in self._docs:
            return False
        self._remove(doc_id)
        return True

    def _remove(self, doc_id: str) -> None:
        for c in self._chunks.pop(doc_id, []):
            self._tokens.pop(c.chunk_id, None)
            self._vectors.pop(c.chunk_id, None)
        self._docs.pop(doc_id, None)

    # --- read path --------------------------------------------------------
    def get_chunk(self, chunk_id: str) -> Chunk | None:
        for chunks in self._chunks.values():
            for c in chunks:
                if c.chunk_id == chunk_id:
                    return c
        return None

    def active_version(self, doc_id: str) -> int | None:
        doc = self._docs.get(doc_id)
        return doc.version if doc else None

    def chunk_count(self) -> int:
        return sum(len(v) for v in self._chunks.values())

    def _eligible(self, principal: Principal) -> list[Chunk]:
        """ACL and current-version filter. Only the active version of a document is stored."""
        out = [
            c
            for doc_id in sorted(self._chunks)
            for c in self._chunks[doc_id]
            if c.allowed_roles & principal.roles
        ]
        return out

    def suspicious_count(self, principal: Principal) -> int:
        return sum(c.suspicious for c in self._eligible(principal))

    def search(
        self, query: str, principal: Principal, mode: Mode = "hybrid", k: int = 5
    ) -> list[SearchHit]:
        if k < 1:
            raise ValueError("k must be >= 1")
        pool = self._eligible(principal)
        if not pool:
            return []
        # The cap scales with k and quarantined chunks so planted text cannot crowd out real hits.
        cap = max(CANDIDATES, k + sum(c.suspicious for c in pool))
        lex = self._lexical(query, pool, cap)
        dense = self._dense(query, pool, cap)
        if mode == "lexical":
            ranked = lex
        elif mode == "dense":
            ranked = dense
        else:
            ranked = _rrf([lex, dense])
        return [SearchHit(c, s, i + 1) for i, (c, s) in enumerate(ranked[:k])]

    def _lexical(self, query: str, pool: list[Chunk], cap: int) -> list[tuple[Chunk, float]]:
        q_terms = set(tokenize(query))
        n = len(pool)
        lengths = {c.chunk_id: len(self._tokens[c.chunk_id]) for c in pool}
        avg = sum(lengths.values()) / n or 1.0
        df: Counter[str] = Counter()
        for c in pool:
            df.update(set(self._tokens[c.chunk_id]) & q_terms)
        scored: list[tuple[Chunk, float]] = []
        for c in pool:
            tf = Counter(self._tokens[c.chunk_id])
            score = 0.0
            for term in q_terms:
                if tf[term] == 0:
                    continue
                idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
                denom = tf[term] + BM25_K1 * (1 - BM25_B + BM25_B * lengths[c.chunk_id] / avg)
                score += idf * tf[term] * (BM25_K1 + 1) / denom
            if score > 0:
                scored.append((c, score))
        return _sort(scored)[:cap]

    def _dense(self, query: str, pool: list[Chunk], cap: int) -> list[tuple[Chunk, float]]:
        qv = embed(query)
        scored = [(c, cosine(qv, self._vectors[c.chunk_id])) for c in pool]
        return _sort([(c, s) for c, s in scored if s > 0])[:cap]


def _sort(scored: list[tuple[Chunk, float]]) -> list[tuple[Chunk, float]]:
    return sorted(scored, key=lambda cs: (-round(cs[1], 12), cs[0].chunk_id))


def _rrf(lists: list[list[tuple[Chunk, float]]]) -> list[tuple[Chunk, float]]:
    """Reciprocal rank fusion. Ties break on chunk_id, so output is deterministic."""
    fused: dict[str, float] = {}
    by_id: dict[str, Chunk] = {}
    for ranked in lists:
        for rank, (chunk, _) in enumerate(ranked, start=1):
            by_id[chunk.chunk_id] = chunk
            fused[chunk.chunk_id] = fused.get(chunk.chunk_id, 0.0) + 1.0 / (RRF_K + rank)
    return _sort([(by_id[i], s) for i, s in fused.items()])
