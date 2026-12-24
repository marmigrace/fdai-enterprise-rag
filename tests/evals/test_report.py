from __future__ import annotations

from fdai_rag.evaluation import REPORT, deterministic_part, render_report, run_evaluation


def test_evaluation_is_reproducible_and_matches_committed_report() -> None:
    r1, l1 = run_evaluation()
    r2, l2 = run_evaluation()
    assert r1 == r2
    committed = REPORT.read_text(encoding="utf-8")
    assert deterministic_part(render_report(r1, l1)) == deterministic_part(committed)


def test_safety_metrics_hold_for_every_mode() -> None:
    results, _ = run_evaluation()
    for mode, m in results["modes"].items():
        assert m["restricted_chunks_in_results"] == 0, mode
        assert m["stale_chunks_in_results"] == 0, mode
        assert m["suspicious_chunks_in_model_context"] == 0, mode
        assert m["correct_refusals"] == 1.0, mode
        assert m["recall@3"] >= 0.9, mode
