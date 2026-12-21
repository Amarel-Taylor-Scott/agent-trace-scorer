"""CLI for agent-trace-scorer: score JSONL agent traces and Computer-Use Set-of-Mark episodes."""

from __future__ import annotations

import argparse
import json
import sys

from .computer_use_scorer import score_computer_use_episode
from .core import load_trace_scorer_grid, load_traces, score_trace_analog


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agent-trace-scorer",
        description="Score JSONL agent traces and Computer-Use Set-of-Mark "
                    "episodes with 0..100 analog confidence JCS receipts.",
    )
    parser.add_argument("path", help="path to traces .jsonl or Computer-Use episode .jsonl")
    parser.add_argument(
        "--computer-use",
        action="store_true",
        help="score input as a Computer-Use Set-of-Mark JSONL episode",
    )
    parser.add_argument(
        "--usable-floor",
        type=float,
        default=None,
        help="usable confidence floor on 0..100 scale (default: 70.0 from grid)",
    )
    parser.add_argument(
        "--source-ref",
        default=None,
        help="optional provenance source identifier in the JCS receipt",
    )
    args = parser.parse_args(argv)

    try:
        if args.computer_use:
            receipt = score_computer_use_episode(
                args.path,
                usable_floor_0_100=args.usable_floor,
                source_ref=args.source_ref or str(args.path),
            )
        else:
            traces = load_traces(args.path)
            receipt = score_trace_analog(
                traces,
                usable_floor_0_100=args.usable_floor,
                source_ref=args.source_ref or str(args.path),
            )
    except (OSError, ValueError) as exc:
        sys.stderr.write(f"agent-trace-scorer: {exc}\n")
        return 1

    indent_width = int(load_trace_scorer_grid()["cli_json_indent"])
    print(json.dumps(receipt, ensure_ascii=False, indent=indent_width))
    return 0 if receipt["usable_at_floor"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
