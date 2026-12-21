"""Agent Trace Scorer: JSONL agent trace and Computer-Use Set-of-Mark episode 0-100 analog scorer."""

from .computer_use_scorer import score_computer_use_episode
from .core import (
    canonical_jcs_bytes,
    evaluate_trace,
    evaluate_traces,
    jcs_sha256_hex,
    load_trace_scorer_grid,
    load_traces,
    parse_trace_line,
    score_trace_analog,
    score_traces_file,
    verify_score_receipt,
)

__version__ = "0.2.0"

__all__ = [
    "parse_trace_line",
    "load_traces",
    "evaluate_trace",
    "evaluate_traces",
    "score_traces_file",
    "score_trace_analog",
    "score_computer_use_episode",
    "load_trace_scorer_grid",
    "canonical_jcs_bytes",
    "jcs_sha256_hex",
    "verify_score_receipt",
    "__version__",
]
