from __future__ import annotations

import random

import pytest

from fdai_rag.index import InMemoryIndex, VersionConflict
from fdai_rag.models import Principal
from tests.conftest import EMP, HR, NOBODY, make_doc

HR_ONLY = frozenset({"hr"})


def test_create_update_unchanged_delete() -> None:
    idx = InMemoryIndex()
    assert idx.ingest(make_doc()).status == "created"
    assert idx.ingest(make_doc()).status == "unchanged"
    assert idx.ingest(make_doc(version=2, body="Totally new badge text.")).status == "updated"
    assert idx.active_version("DOC-ONE") == 2
    assert idx.delete("DOC-ONE") is True
    assert idx.delete("DOC-ONE") is False
    assert idx.chunk_count() == 0


def test_older_or_silently_changed_version_rejected() -> None:
    idx = InMemoryIndex()
    idx.ingest(make_doc(version=2))
    with pytest.raises(VersionConflict):
        idx.ingest(make_doc(version=1))
    with pytest.raises(VersionConflict):
        idx.ingest(make_doc(version=2, body="Different text without a version bump."))


def test_superseded_version_never_returned() -> None:
    idx = InMemoryIndex()
    idx.ingest(make_doc(version=1, body="The allowance is 20 days."))
    idx.ingest(make_doc(version=2, body="The allowance is 25 days."))
    hits = idx.search("allowance days", EMP)
    assert [h.chunk.version for h in hits] == [2]
    assert "20 days" not in " ".join(h.chunk.text for h in hits)
    assert idx.get_chunk("DOC-ONE:v1:c000") is None


def test_deleted_document_not_retrievable() -> None:
    idx = InMemoryIndex()
    idx.ingest(make_doc())
    idx.delete("DOC-ONE")
    for mode in ("lexical", "dense", "hybrid"):
        assert idx.search("badge front desk", EMP, mode=mode) == []  # type: ignore[arg-type]


@pytest.mark.parametrize("mode", ["lexical", "dense", "hybrid"])
def test_access_isolation(mode: str) -> None:
    idx = InMemoryIndex()
    idx.ingest(make_doc("DOC-PUB", body="Badge rules for the front desk."))
    idx.ingest(make_doc("DOC-HR", roles=HR_ONLY, body="Badge rules for the front desk, HR copy."))
    emp = {h.chunk.doc_id for h in idx.search("badge front desk", EMP, mode=mode, k=10)}  # type: ignore[arg-type]
    hr = {h.chunk.doc_id for h in idx.search("badge front desk", HR, mode=mode, k=10)}  # type: ignore[arg-type]
    assert emp == {"DOC-PUB"}
    assert hr == {"DOC-HR"}
    assert idx.search("badge front desk", NOBODY, mode=mode) == []  # type: ignore[arg-type]


def test_restricted_content_does_not_change_scores_for_other_callers() -> None:
    base = InMemoryIndex()
    base.ingest(make_doc("DOC-PUB", body="Badge rules for the front desk."))
    mixed = InMemoryIndex()
    mixed.ingest(make_doc("DOC-PUB", body="Badge rules for the front desk."))
    for i in range(5):
        mixed.ingest(
            make_doc(f"DOC-H{i}", roles=HR_ONLY, body="Badge badge badge desk desk secret.")
        )
    a = base.search("badge desk", EMP, mode="lexical")
    b = mixed.search("badge desk", EMP, mode="lexical")
    assert [(h.chunk.chunk_id, h.score) for h in a] == [(h.chunk.chunk_id, h.score) for h in b]


def test_results_independent_of_ingest_order() -> None:
    docs = [
        make_doc(f"DOC-{i:02d}", body=f"Topic {i % 3} policy text number {i} for staff.")
        for i in range(12)
    ]
    results = []
    for seed in (1, 2, 3):
        shuffled = docs[:]
        random.Random(seed).shuffle(shuffled)
        idx = InMemoryIndex()
        for d in shuffled:
            idx.ingest(d)
        results.append(
            [(h.chunk.chunk_id, h.score) for h in idx.search("topic 1 policy staff", EMP, k=8)]
        )
    assert results[0] == results[1] == results[2]


def test_search_repeatable() -> None:
    idx = InMemoryIndex()
    idx.ingest(make_doc())
    assert idx.search("badge", EMP) == idx.search("badge", EMP)


@pytest.mark.parametrize(
    "query", ["", "   ", "!!!???", "'; DROP TABLE chunks;--", "日本語 emoji 🙂", "\x00\x01"]
)
def test_odd_queries_do_not_crash(query: str) -> None:
    idx = InMemoryIndex()
    idx.ingest(make_doc())
    assert isinstance(idx.search(query, EMP), list)


def test_invalid_k_and_empty_index() -> None:
    idx = InMemoryIndex()
    assert idx.search("x", EMP) == []
    with pytest.raises(ValueError):
        idx.search("x", EMP, k=0)


def test_lexical_prefers_exact_term_and_hybrid_returns_both_signals() -> None:
    idx = InMemoryIndex()
    idx.ingest(make_doc("DOC-A", body="Zebra crossing procedure for visitors."))
    idx.ingest(make_doc("DOC-B", body="Visitors sign the register at reception."))
    assert idx.search("zebra", EMP, mode="lexical")[0].chunk.doc_id == "DOC-A"
    assert {h.chunk.doc_id for h in idx.search("zebra visitors", EMP, mode="hybrid")} == {
        "DOC-A",
        "DOC-B",
    }


def test_large_corpus_still_filters_and_is_bounded() -> None:
    idx = InMemoryIndex()
    for i in range(3000):
        roles = HR_ONLY if i % 2 else frozenset({"employee"})
        idx.ingest(make_doc(f"DOC-{i:05d}", roles=roles, body=f"Item {i} widget handling rule."))
    hits = idx.search("widget handling", Principal("u", frozenset({"employee"})), k=10)
    assert len(hits) == 10
    assert all("employee" in h.chunk.allowed_roles for h in hits)


def test_title_only_edit_at_same_version_is_rejected() -> None:
    idx = InMemoryIndex()
    idx.ingest(make_doc())
    with pytest.raises(VersionConflict):
        idx.ingest(make_doc(title="Renamed Title"))


def test_section_only_edit_at_same_version_is_rejected() -> None:
    idx = InMemoryIndex()
    idx.ingest(make_doc(body="## A\n\nSame text here for the test."))
    with pytest.raises(VersionConflict):
        idx.ingest(make_doc(body="## B\n\nSame text here for the test."))


def test_delete_and_update_leave_no_orphan_tokens_or_vectors() -> None:
    idx = InMemoryIndex()
    idx.ingest(make_doc(version=1))
    old_ids = {"DOC-ONE:v1:c000"}
    idx.ingest(make_doc(version=2, body="Replacement text about parking."))
    assert not (old_ids & set(idx._tokens)) and not (old_ids & set(idx._vectors))
    idx.delete("DOC-ONE")
    assert idx._tokens == {} and idx._vectors == {}
