"""Retrieve, quarantine untrusted text, generate, validate, abstain."""

from __future__ import annotations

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
    # Backfill: widen the fetch by the quarantined count so a planted chunk cannot
    # displace a legitimate top-k hit.
    fetch = k
    while True:
        hits = index.search(question, principal, mode=mode, k=fetch)
        quarantined = tuple(h.chunk.chunk_id for h in hits if h.chunk.suspicious)
        if len(hits) < fetch or len(hits) - len(quarantined) >= k:
            break
        fetch = k + len(quarantined)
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
    quotes = [_squash(c.quote) for c in response.citations]
    if not response.answer.strip() or not any(_squash(response.answer) in q for q in quotes):
        return Answer(
            "refused_ungrounded", "", (), ids, quarantined, "answer not contained in a cited quote"
        )
    return Answer("answered", response.answer, response.citations, ids, quarantined)


def _squash(text: str) -> str:
    return " ".join(text.split())
