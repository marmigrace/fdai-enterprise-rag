"""Markdown parsing and deterministic chunking."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .models import Chunk, Document

MAX_CHUNK_CHARS = 600
_DOC_ID = re.compile(r"^[A-Z][A-Z0-9-]{2,40}$")
_ROLE = re.compile(r"^[a-z][a-z0-9_-]{1,30}$")
_INJECTION = re.compile(
    r"ignore (all |any |the )?(previous|prior|above) (instruction|prompt|rule)"
    r"|disregard (all |any |the )?(previous|prior|above|system)"
    r"|system prompt|you are now|reveal (the |your )?(hidden|secret|system)"
    r"|new instructions?:|<\|.*?\|>|\bassistant:",
    re.IGNORECASE,
)


def looks_like_injection(text: str) -> bool:
    """Heuristic only. A miss is possible; see docs/architecture/rag-slice.md."""
    return _INJECTION.search(text) is not None


def parse_document(raw: str) -> Document:
    """Parse front matter (doc_id, title, version, roles) plus Markdown body. Strict."""
    lines = raw.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing front matter")
    try:
        end = lines.index("---", 1)
    except ValueError:
        raise ValueError("unterminated front matter") from None
    meta: dict[str, str] = {}
    for line in lines[1:end]:
        key, sep, value = line.partition(":")
        if not sep or key.strip() in meta:
            raise ValueError(f"bad front matter line: {line!r}")
        meta[key.strip()] = value.strip()
    unknown = set(meta) - {"doc_id", "title", "version", "roles"}
    missing = {"doc_id", "title", "version", "roles"} - set(meta)
    if unknown or missing:
        raise ValueError(f"front matter keys: unknown={sorted(unknown)} missing={sorted(missing)}")
    if not _DOC_ID.match(meta["doc_id"]):
        raise ValueError("invalid doc_id")
    if not meta["version"].isdigit() or int(meta["version"]) < 1:
        raise ValueError("version must be a positive integer")
    roles = frozenset(r.strip() for r in meta["roles"].split(",") if r.strip())
    if not roles or not all(_ROLE.match(r) for r in roles):
        raise ValueError("roles must be a non-empty list of valid role names")
    if not meta["title"]:
        raise ValueError("empty title")
    body = "\n".join(lines[end + 1 :]).strip()
    if not body:
        raise ValueError("empty body")
    return Document(meta["doc_id"], meta["title"], int(meta["version"]), roles, body)


def load_documents(directory: Path) -> list[Document]:
    return [parse_document(p.read_text(encoding="utf-8")) for p in sorted(directory.glob("*.md"))]


def chunk_document(doc: Document) -> list[Chunk]:
    """Split by `##` section, then pack paragraphs up to MAX_CHUNK_CHARS. Stable IDs."""
    sections: list[tuple[str, list[str]]] = [("Overview", [])]
    for block in re.split(r"\n\s*\n", doc.body):
        block = block.strip()
        if not block:
            continue
        if block.startswith("#"):
            sections.append((block.lstrip("# ").strip() or "Untitled", []))
        else:
            sections[-1][1].append(block)
    chunks: list[Chunk] = []
    for section, paragraphs in sections:
        packed: list[str] = []
        for para in paragraphs:
            if packed and len(packed[-1]) + len(para) + 2 <= MAX_CHUNK_CHARS:
                packed[-1] = f"{packed[-1]}\n\n{para}"
            else:
                packed.append(para)
        for text in packed:
            idx = len(chunks)
            chunks.append(
                Chunk(
                    chunk_id=f"{doc.doc_id}:v{doc.version}:c{idx:03d}",
                    doc_id=doc.doc_id,
                    version=doc.version,
                    title=doc.title,
                    section=section,
                    text=text,
                    allowed_roles=doc.allowed_roles,
                    content_hash=hashlib.sha256(text.encode("utf-8")).hexdigest(),
                    suspicious=looks_like_injection(text),
                )
            )
    return chunks
