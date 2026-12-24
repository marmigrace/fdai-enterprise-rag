"""Citation validation against the exact authorised, current source."""

from __future__ import annotations

from .index import InMemoryIndex
from .models import Citation, Principal

MIN_QUOTE_CHARS = 8


def validate_citation(
    citation: Citation,
    index: InMemoryIndex,
    principal: Principal,
    allowed_chunk_ids: frozenset[str],
) -> str | None:
    """Return None if valid, else the reason. Checked against the live index, not the model."""
    if citation.chunk_id not in allowed_chunk_ids:
        return "chunk was not in the authorised context"
    chunk = index.get_chunk(citation.chunk_id)
    if chunk is None:
        return "chunk no longer exists"
    if not chunk.allowed_roles & principal.roles:
        return "caller not authorised for chunk"
    if chunk.doc_id != citation.doc_id or chunk.version != citation.version:
        return "document or version mismatch"
    if len(citation.quote.strip()) < MIN_QUOTE_CHARS:
        return "quote too short"
    if citation.quote not in chunk.text:
        return "quote not found in source"
    return None
