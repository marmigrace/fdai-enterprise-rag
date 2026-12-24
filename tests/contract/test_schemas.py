"""Schema and protected-contract checks. No YAML parser is approved, so the OpenAPI
check is a read-only text check that the proposed paths are untouched."""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path

from fdai_rag.evaluation import DATA
from fdai_rag.ingest import chunk_document, load_documents
from fdai_rag.models import Chunk

ROOT = Path(__file__).resolve().parents[2]
CHUNK_FIELDS = {
    "chunk_id": str, "doc_id": str, "version": int, "title": str, "section": str,
    "text": str, "allowed_roles": frozenset, "content_hash": str, "suspicious": bool,
}  # fmt: skip


def test_chunk_record_shape_is_pinned() -> None:
    assert {f.name for f in dataclasses.fields(Chunk)} == set(CHUNK_FIELDS)


def test_every_corpus_chunk_conforms() -> None:
    docs = [*load_documents(DATA / "corpus"), *load_documents(DATA / "corpus_history")]
    assert len(docs) >= 10
    for doc in docs:
        for c in chunk_document(doc):
            for name, typ in CHUNK_FIELDS.items():
                assert isinstance(getattr(c, name), typ), (c.chunk_id, name)
            assert c.allowed_roles and c.text.strip() and len(c.content_hash) == 64
            assert c.chunk_id.startswith(f"{c.doc_id}:v{c.version}:c")


def test_corpus_ids_unique_and_history_is_older() -> None:
    current = {d.doc_id: d.version for d in load_documents(DATA / "corpus")}
    assert len(current) == len(list((DATA / "corpus").glob("*.md")))
    for old in load_documents(DATA / "corpus_history"):
        assert old.version < current[old.doc_id]


def test_eval_query_schema() -> None:
    queries = json.loads((DATA / "eval" / "queries.json").read_text(encoding="utf-8"))
    ids = [q["id"] for q in queries]
    assert len(ids) == len(set(ids))
    keys = {
        "id",
        "question",
        "roles",
        "category",
        "expected_doc_id",
        "expected_text",
        "forbidden_doc_ids",
    }
    for q in queries:
        assert set(q) == keys
        assert q["category"] in {"answerable", "restricted", "no_support", "injection"}
        assert bool(q["expected_text"]) == (q["category"] == "answerable")


def test_published_openapi_paths_untouched() -> None:
    text = (ROOT / "contracts" / "openapi.yaml").read_text(encoding="utf-8")
    for path in (
        "/v1/documents:",
        "/v1/documents/{document_id}:",
        "/v1/search:",
        "/v1/answers:",
        "/health:",
        "/ready:",
    ):
        assert path in text


def test_no_secrets_or_real_identifiers_in_data() -> None:
    blob = " ".join(p.read_text(encoding="utf-8") for p in (DATA).rglob("*") if p.is_file()).lower()
    for needle in ("@", "password:", "api_key", "secret=", "tenant", "subscription"):
        assert needle not in blob
