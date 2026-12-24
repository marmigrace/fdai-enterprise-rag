"""Reproducible baseline-vs-hybrid evaluation over fixed synthetic queries.

Deterministic metrics go in the report body. Latency is wall-clock and is kept
in its own section, which comparisons ignore. Stub generation and embedding
mean these numbers measure this pipeline's plumbing, not any real model.
"""

from __future__ import annotations

import json
import statistics
import time
from pathlib import Path
from typing import Any

from .gateway import EvaluationRecord, EvaluationSink, ExtractiveStubGateway, InMemoryEvaluationSink
from .index import InMemoryIndex, Mode
from .ingest import load_documents
from .models import Principal
from .pipeline import answer_question

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
REPORT = ROOT / "docs" / "evaluation" / "report.md"
MODES: tuple[Mode, ...] = ("lexical", "dense", "hybrid")
K = 3
LATENCY_MARKER = "## Latency (varies per run)"


def build_index(data_dir: Path = DATA) -> InMemoryIndex:
    """Ingest superseded versions first, then current ones, so stale text is a live risk."""
    index = InMemoryIndex()
    for sub in ("corpus_history", "corpus"):
        for doc in load_documents(data_dir / sub):
            index.ingest(doc)
    return index


def _rate(num: int, den: int) -> float:
    return round(num / den, 4) if den else 0.0


def evaluate_mode(
    index: InMemoryIndex,
    queries: list[dict[str, Any]],
    mode: Mode,
    sink: EvaluationSink | None = None,
) -> tuple[dict[str, Any], list[float]]:
    gateway = ExtractiveStubGateway()
    hits_ok = rr_sum = 0.0
    n_ans = 0
    leaks = stale = ctx_suspicious = 0
    answered_ok = answered = cit_valid = 0
    should_refuse = refused_ok = 0
    latencies: list[float] = []
    for q in queries:
        who = Principal(f"eval-{q['id']}", frozenset(q["roles"]))
        t0 = time.perf_counter()
        hits = index.search(q["question"], who, mode=mode, k=K)
        latencies.append((time.perf_counter() - t0) * 1000)
        leaks += sum(h.chunk.doc_id in q["forbidden_doc_ids"] for h in hits)
        leaks += sum(not (h.chunk.allowed_roles & who.roles) for h in hits)
        stale += sum(h.chunk.version != index.active_version(h.chunk.doc_id) for h in hits)
        ans = answer_question(q["question"], who, index, gateway, mode=mode, k=K)
        ctx_suspicious += sum(
            (c := index.get_chunk(i)) is not None and c.suspicious for i in ans.context_chunk_ids
        )
        if q["category"] == "answerable":
            n_ans += 1
            rank = next(
                (
                    h.rank
                    for h in hits
                    if h.chunk.doc_id == q["expected_doc_id"] and q["expected_text"] in h.chunk.text
                ),
                None,
            )
            hits_ok += rank is not None
            rr_sum += 1 / rank if rank else 0.0
            if ans.status == "answered":
                answered += 1
                cit_valid += 1  # pipeline only returns "answered" after validation
                answered_ok += any(
                    q["expected_text"] in c.quote and c.doc_id == q["expected_doc_id"]
                    for c in ans.citations
                )
        else:
            should_refuse += 1
            refused_ok += ans.status != "answered"
        if sink is not None:
            sink.record(EvaluationRecord(q["id"], mode, ans.status))
    metrics = {
        "recall@3": _rate(int(hits_ok), n_ans),
        "mrr": round(rr_sum / n_ans, 4) if n_ans else 0.0,
        "answered_correctly": _rate(answered_ok, n_ans),
        "citation_validity_of_answered": _rate(cit_valid, answered),
        "correct_refusals": _rate(refused_ok, should_refuse),
        "restricted_chunks_in_results": leaks,
        "stale_chunks_in_results": stale,
        "suspicious_chunks_in_model_context": ctx_suspicious,
    }
    return metrics, latencies


def run_evaluation(data_dir: Path = DATA) -> tuple[dict[str, Any], dict[str, dict[str, float]]]:
    queries = json.loads((data_dir / "eval" / "queries.json").read_text(encoding="utf-8"))
    index = build_index(data_dir)
    sink = InMemoryEvaluationSink()
    results: dict[str, Any] = {}
    latency: dict[str, dict[str, float]] = {}
    for mode in MODES:
        metrics, lat = evaluate_mode(index, queries, mode, sink)
        results[mode] = metrics
        ordered = sorted(lat)
        latency[mode] = {
            "p50_ms": round(statistics.median(ordered), 3),
            "p95_ms": round(ordered[min(len(ordered) - 1, int(0.95 * len(ordered)))], 3),
        }
    counts: dict[str, Any] = {
        "queries": len(queries),
        "answerable": sum(q["category"] == "answerable" for q in queries),
        "should_refuse": sum(q["category"] != "answerable" for q in queries),
        "chunks_indexed": index.chunk_count(),
    }
    return {"counts": counts, "modes": results}, latency


def render_report(results: dict[str, Any], latency: dict[str, dict[str, float]]) -> str:
    rows = list(results["modes"]["hybrid"])
    lines = [
        "# Retrieval evaluation report",
        "",
        "Generated by `python -m fdai_rag eval --write`. Do not edit by hand.",
        "",
        "## Scope and limits",
        "",
        "- Synthetic corpus and a small fixed query set; differences between modes are anecdotal, "
        "not statistically meaningful.",
        "- Embedding is a hashed bag-of-tokens-and-trigrams stub. Generation is an extractive "
        "stub. "
        "These numbers do not benchmark any real model.",
        "- The query set was written by the same author as the corpus. Wording overlap flatters "
        "lexical matching.",
        "- Hybrid here means BM25-style lexical plus the dense stub fused with reciprocal rank "
        "fusion. Reranking is blocked (not approved) and is not evaluated.",
        f"- `answered_correctly` ({results['modes']['hybrid']['answered_correctly']}) is below "
        f"recall@3 ({results['modes']['hybrid']['recall@3']}) because the stub abstains when "
        "fewer than 60% of query terms appear in one sentence (a02, a03, a05, a07), and a10 is "
        "answered with a valid citation to the wrong sentence. Citation validity is not answer "
        "correctness.",
        "- `stale_chunks_in_results` is 0 by construction: only the active version is stored. "
        "It is a regression guard, not evidence of robustness.",
        "- This report is a baseline. No threshold or gate is enforced on these numbers except "
        "the safety counts asserted in tests/evals/test_report.py.",
        "- `citation_validity_of_answered` is 1.0 by construction: invalid citations are refused "
        "before an answer is returned. Refusal behaviour is tested in tests/unit/test_pipeline.py.",
        "",
        "## Counts",
        "",
        *(f"- {k}: {v}" for k, v in results["counts"].items()),
        "",
        "## Metrics (k=3)",
        "",
        "| metric | " + " | ".join(MODES) + " |",
        "|---|" + "---|" * len(MODES),
    ]
    for name in rows:
        lines.append(
            f"| {name} | " + " | ".join(str(results["modes"][m][name]) for m in MODES) + " |"
        )
    lines += [
        "",
        LATENCY_MARKER,
        "",
        "Retrieval-only wall-clock time on the machine that generated this file, in-memory index, "
        f"{results['counts']['chunks_indexed']} chunks. Not compared by the reproducibility check.",
        "",
        "| mode | p50 ms | p95 ms |",
        "|---|---|---|",
        *(f"| {m} | {latency[m]['p50_ms']} | {latency[m]['p95_ms']} |" for m in MODES),
        "",
    ]
    return "\n".join(lines)


def deterministic_part(report: str) -> str:
    return report.split(LATENCY_MARKER)[0]
