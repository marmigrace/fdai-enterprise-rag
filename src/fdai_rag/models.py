"""Domain models. Standard library only; no cloud SDKs."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


@dataclass(frozen=True)
class Principal:
    """A caller. Synthetic identifiers only; real identity is out of scope for this slice."""

    user_id: str
    roles: frozenset[str]


@dataclass(frozen=True)
class Document:
    doc_id: str
    title: str
    version: int
    allowed_roles: frozenset[str]
    body: str


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    version: int
    title: str
    section: str
    text: str
    allowed_roles: frozenset[str]
    content_hash: str
    suspicious: bool = False


@dataclass(frozen=True)
class SearchHit:
    chunk: Chunk
    score: float
    rank: int


@dataclass(frozen=True)
class Citation:
    doc_id: str
    version: int
    chunk_id: str
    quote: str


@dataclass(frozen=True)
class ContextPassage:
    """What a model may see: authorised, current, not quarantined."""

    chunk_id: str
    doc_id: str
    version: int
    text: str


@dataclass(frozen=True)
class GenerationRequest:
    question: str
    context: tuple[ContextPassage, ...]


@dataclass(frozen=True)
class GenerationResponse:
    abstained: bool
    answer: str
    citations: tuple[Citation, ...] = ()


AnswerStatus = Literal["answered", "abstained", "refused_invalid_citation", "refused_ungrounded"]


@dataclass(frozen=True)
class Answer:
    status: AnswerStatus
    text: str
    citations: tuple[Citation, ...] = ()
    context_chunk_ids: tuple[str, ...] = ()
    quarantined_chunk_ids: tuple[str, ...] = ()
    reason: str = ""


@dataclass
class IngestResult:
    doc_id: str
    status: Literal["created", "updated", "unchanged"]
    chunk_ids: list[str] = field(default_factory=list)
