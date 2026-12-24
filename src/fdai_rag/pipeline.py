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
    hits = index.search(question, principal, mode=mode, k=k)
    quarantined = tuple(h.chunk.chunk_id for h in hits if h.chunk.suspicious)
    usable = [h.chunk for h in hits if not h.chunk.suspicious]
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
    return Answer("answered", response.answer, response.citations, ids, quarantined)
