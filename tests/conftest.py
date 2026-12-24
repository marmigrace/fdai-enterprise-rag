from __future__ import annotations

import pytest

from fdai_rag.models import Document, Principal

EMP = Principal("u-emp", frozenset({"employee"}))
HR = Principal("u-hr", frozenset({"hr"}))
NOBODY = Principal("u-none", frozenset())


def make_doc(
    doc_id: str = "DOC-ONE",
    version: int = 1,
    roles: frozenset[str] = frozenset({"employee"}),
    body: str = "## Rules\n\nStaff must badge in at the front desk every morning.",
    title: str = "Doc One",
) -> Document:
    return Document(doc_id, title, version, roles, body)


@pytest.fixture
def doc() -> Document:
    return make_doc()
