"""CLI: `PYTHONPATH=src python -m fdai_rag {ask,eval}`."""

from __future__ import annotations

import argparse
import sys

from .evaluation import (
    REPORT,
    build_index,
    deterministic_part,
    render_report,
    run_evaluation,
)
from .gateway import ExtractiveStubGateway
from .models import Principal
from .pipeline import answer_question


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fdai_rag")
    sub = parser.add_subparsers(dest="cmd", required=True)
    ask = sub.add_parser("ask", help="ask one question as a synthetic caller")
    ask.add_argument("question")
    ask.add_argument("--roles", default="employee", help="comma-separated roles")
    ask.add_argument("--mode", choices=["lexical", "dense", "hybrid"], default="hybrid")
    ev = sub.add_parser("eval", help="run the baseline-vs-hybrid evaluation")
    group = ev.add_mutually_exclusive_group()
    group.add_argument("--write", action="store_true", help="rewrite docs/evaluation/report.md")
    group.add_argument("--check", action="store_true", help="fail if the committed report differs")
    args = parser.parse_args(argv)

    if args.cmd == "ask":
        who = Principal(
            "cli-user", frozenset(r.strip() for r in args.roles.split(",") if r.strip())
        )
        ans = answer_question(args.question, who, build_index(), ExtractiveStubGateway(), args.mode)
        print(f"status: {ans.status}")
        if ans.text:
            print(f"answer: {ans.text}")
        for c in ans.citations:
            print(f"citation: {c.doc_id} v{c.version} {c.chunk_id} | {c.quote}")
        if ans.reason:
            print(f"reason: {ans.reason}")
        return 0

    results, latency = run_evaluation()
    report = render_report(results, latency)
    if args.write:
        REPORT.write_text(report, encoding="utf-8")
        print(f"wrote {REPORT}")
    elif args.check:
        committed = REPORT.read_text(encoding="utf-8") if REPORT.exists() else ""
        if deterministic_part(committed) != deterministic_part(report):
            print("report out of date; run: python -m fdai_rag eval --write", file=sys.stderr)
            return 1
        print("report matches")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
