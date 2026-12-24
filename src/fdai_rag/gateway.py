"""Local stub interfaces for FDAI-01 (AI gateway) and FDAI-02 (evaluation).

Neither upstream contract is merged. These Protocols are this repository's own
placeholder boundary so the real clients can be swapped in later. They are not
the FDAI-01 or FDAI-02 contracts and must be reconciled when those land.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from .models import Citation, GenerationRequest, GenerationResponse
from .text import tokenize

MIN_COVERAGE = 0.6


class ModelGateway(Protocol):
    """Placeholder for the FDAI-01 gateway: one governed generation call."""

    def generate(self, request: GenerationRequest) -> GenerationResponse: ...


@dataclass(frozen=True)
class EvaluationRecord:
    """Placeholder for an FDAI-02 evaluation record. Never carries document text."""

    query_id: str
    mode: str
    outcome: str
    metrics: dict[str, float] = field(default_factory=dict)


class EvaluationSink(Protocol):
    def record(self, record: EvaluationRecord) -> None: ...


class InMemoryEvaluationSink:
    def __init__(self) -> None:
        self.records: list[EvaluationRecord] = []

    def record(self, record: EvaluationRecord) -> None:
        self.records.append(record)


def _sentences(text: str) -> list[str]:
    out: list[str] = []
    for para in text.split("\n"):
        out.extend(s.strip() for s in para.replace("? ", ". ").split(". ") if s.strip())
    return out


class ExtractiveStubGateway:
    """Deterministic stand-in for a model. It copies the best-matching sentence.

    It ignores any instruction found in context text. It is a test double, not a
    quality benchmark for any real model.
    """

    def generate(self, request: GenerationRequest) -> GenerationResponse:
        q_terms = set(tokenize(request.question))
        if not q_terms:
            return GenerationResponse(abstained=True, answer="")
        best: tuple[float, str, Citation] | None = None
        for p in request.context:
            for sentence in _sentences(p.text):
                s_terms = set(tokenize(sentence))
                coverage = len(q_terms & s_terms) / len(q_terms)
                if best is None or coverage > best[0]:
                    best = (coverage, sentence, Citation(p.doc_id, p.version, p.chunk_id, sentence))
        if best is None or best[0] < MIN_COVERAGE:
            return GenerationResponse(abstained=True, answer="")
        return GenerationResponse(False, best[1], (best[2],))
