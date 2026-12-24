"""Retrieve, quarantine untrusted text, generate, validate, abstain."""

from __future__ import annotations

import re

from .citations import validate_citation
from .gateway import ModelGateway
from .index import InMemoryIndex, Mode
from .models import Answer, ContextPassage, GenerationRequest, Principal


def answer_question(
    question: str,
    principal: Principal,
    index: InMemoryIndex,
    gateway: ModelGateway,
    mode: Mode = "hybrid",
    k: int = 3,
) -> Answer:
    """Authorisation and version filtering happen inside `index.search`, before this
    function sees any text. Suspicious chunks are dropped before the gateway call.
    """
    # Backfill: fetch k plus every quarantinable chunk the caller can see, in one bounded
    # search, so planted chunks cannot displace legitimate top-k hits.
    hits = index.search(question, principal, mode=mode, k=k + index.suspicious_count(principal))
    quarantined = tuple(h.chunk.chunk_id for h in hits if h.chunk.suspicious)
    usable = [h.chunk for h in hits if not h.chunk.suspicious][:k]
    if not usable:
        return Answer("abstained", "", quarantined_chunk_ids=quarantined, reason="no support")
    context = tuple(ContextPassage(c.chunk_id, c.doc_id, c.version, c.text) for c in usable)
    response = gateway.generate(GenerationRequest(question, context))
    ids = tuple(c.chunk_id for c in context)
    if response.abstained:
        return Answer("abstained", "", (), ids, quarantined, "no support")
    if not response.citations:
        return Answer("refused_invalid_citation", "", (), ids, quarantined, "no citations")
    allowed = frozenset(ids)
    for cit in response.citations:
        problem = validate_citation(cit, index, principal, allowed)
        if problem:
            return Answer("refused_invalid_citation", "", (), ids, quarantined, problem)
    if not any(_grounded(response.answer, c.quote) for c in response.citations):
        return Answer(
            "refused_ungrounded", "", (), ids, quarantined, "answer not contained in a cited quote"
        )
    return Answer("answered", response.answer, response.citations, ids, quarantined)


MIN_ANSWER_CHARS = 12
MIN_QUOTE_FRACTION = 0.6


def _grounded(answer: str, quote: str) -> bool:
    """Answer must sit on word boundaries inside the quote and cover most of it.

    This blocks fragments ("five", "Staff must"). It cannot catch a long truncation
    that flips meaning; see docs/architecture/rag-slice.md.
    """
    a, q = _squash(answer), _squash(quote)
    if len(a) < MIN_ANSWER_CHARS or len(a) < MIN_QUOTE_FRACTION * len(q):
        return False
    return re.search(rf"(?<!\w){re.escape(a)}(?!\w)", q) is not None


def _squash(text: str) -> str:
    return " ".join(text.split())
