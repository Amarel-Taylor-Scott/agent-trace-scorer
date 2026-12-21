"""Core JSONL agent trace evaluator, continuous 0-100 analog quality scorer, and RFC 8785 JCS receipts."""

from __future__ import annotations

import hashlib
import hmac
import json
import math
from pathlib import Path
from typing import Any

_GRID_PATH = Path(__file__).resolve().parent / "config" / "trace_scorer_grid.json"


def load_trace_scorer_grid(grid_override: dict[str, Any] | None = None) -> dict[str, Any]:
    """Load declarative settings grid parameters with optional runtime overrides."""
    raw = json.loads(_GRID_PATH.read_text(encoding="utf-8"))
    params = dict(raw.get("parameters", {}))
    if grid_override:
        params.update(grid_override)
    return params


def _format_jcs_number(val: int | float) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, int):
        return str(val)
    if not math.isfinite(val):
        raise ValueError("RFC 8785 JCS forbids NaN and Infinity")
    if val == 0.0:
        return "0"
    if val.is_integer() and abs(val) < math.ldexp(1.0, 1 + 1 + 1 + 1):
        return str(int(val))
    text = repr(float(val))
    if "e" in text or "E" in text:
        mantissa, exp_str = text.lower().split("e")
        exp = int(exp_str)
        if exp >= 0:
            text = mantissa + "e+" + str(exp)
        else:
            text = mantissa + "e-" + str(-exp)
    elif text.endswith(".0"):
        text = text[:-1 - 1]
    return text


def _serialize_jcs(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return _format_jcs_number(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(_serialize_jcs(item) for item in value) + "]"
    if isinstance(value, dict):
        parts = []
        for key in sorted(str(k) for k in value.keys()):
            parts.append(
                json.dumps(key, ensure_ascii=False, separators=(",", ":"))
                + ":"
                + _serialize_jcs(value[key])
            )
        return "{" + ",".join(parts) + "}"
    raise TypeError(f"Unsupported type for RFC 8785 JCS: {type(value).__name__}")


def canonical_jcs_bytes(value: Any) -> bytes:
    """Serialize JSON-compatible ``value`` to deterministic RFC 8785 UTF-8 bytes."""
    return _serialize_jcs(value).encode("utf-8")


def jcs_sha256_hex(value: Any) -> str:
    """Compute hex SHA-256 over RFC 8785 JCS canonical bytes."""
    return hashlib.sha256(canonical_jcs_bytes(value)).hexdigest()


def verify_score_receipt(receipt: dict[str, Any]) -> bool:
    """Verify the tamper-evident RFC 8785 JCS SHA-256 digest of a score receipt."""
    if not isinstance(receipt, dict):
        return False
    claimed = receipt.get("receipt_sha256")
    if not isinstance(claimed, str) or not claimed.startswith("sha256:"):
        return False
    body = {k: v for k, v in receipt.items() if k != "receipt_sha256"}
    expected = "sha256:" + jcs_sha256_hex(body)
    return hmac.compare_digest(claimed, expected)


def parse_trace_line(line: str) -> dict[str, Any]:
    """Parse a single JSONL line into a dict."""
    return json.loads(line)


def load_traces(filepath: str) -> list[dict[str, Any]]:
    """Load all traces from a JSONL file."""
    traces = []
    with open(filepath, "r", encoding="utf-8") as fh:
        for line in fh:
            stripped = line.strip()
            if stripped:
                traces.append(parse_trace_line(stripped))
    return traces


def evaluate_trace(trace: dict[str, Any], *, grid: dict[str, Any] | None = None) -> dict[str, Any]:
    """Evaluate a single trace and compute success, depth, duplicate-loop, and latency metrics."""
    cfg = load_trace_scorer_grid(grid)
    steps = trace.get("steps", [])
    if not steps:
        return {
            "success_rate": 0.0,
            "avg_steps": 0.0,
            "max_steps": 0,
            "duplicate_rate": 0.0,
            "latency_score": 0.0,
        }

    success_count = sum(1 for s in steps if s.get("status") == "success")
    success_rate = success_count / len(steps)

    num_steps = len(steps)
    avg_steps = float(num_steps)
    max_steps = num_steps

    tool_input_pairs = []
    for s in steps:
        tool = s.get("tool", "")
        inp = s.get("input", "")
        if isinstance(inp, (dict, list)):
            inp = canonical_jcs_bytes(inp).decode("utf-8")
        tool_input_pairs.append((tool, inp))

    total_pairs = len(tool_input_pairs)
    unique_pairs = len(set(tool_input_pairs))
    duplicate_rate = 1.0 - (unique_pairs / total_pairs) if total_pairs > 0 else 0.0

    step_latency = float(cfg["step_latency_ms"])
    dup_latency = float(cfg["duplicate_penalty_latency_ms"])
    latency_score = avg_steps * step_latency + duplicate_rate * dup_latency

    return {
        "success_rate": success_rate,
        "avg_steps": avg_steps,
        "max_steps": max_steps,
        "duplicate_rate": duplicate_rate,
        "latency_score": latency_score,
    }


def evaluate_traces(traces: list[dict[str, Any]], *, grid: dict[str, Any] | None = None) -> dict[str, Any]:
    """Evaluate a list of traces and aggregate metrics."""
    if not traces:
        return {
            "success_rate": 0.0,
            "avg_steps": 0.0,
            "max_steps": 0,
            "duplicate_rate": 0.0,
            "latency_score": 0.0,
            "num_traces": 0,
        }

    results = [evaluate_trace(t, grid=grid) for t in traces]
    avg_success_rate = sum(r["success_rate"] for r in results) / len(results)
    avg_steps = sum(r["avg_steps"] for r in results) / len(results)
    max_steps = max(r["max_steps"] for r in results)
    avg_duplicate_rate = sum(r["duplicate_rate"] for r in results) / len(results)
    avg_latency_score = sum(r["latency_score"] for r in results) / len(results)

    return {
        "success_rate": avg_success_rate,
        "avg_steps": avg_steps,
        "max_steps": max_steps,
        "duplicate_rate": avg_duplicate_rate,
        "latency_score": avg_latency_score,
        "num_traces": len(results),
    }


def score_traces_file(filepath: str) -> dict[str, Any]:
    """Load and evaluate traces from a JSONL file."""
    traces = load_traces(filepath)
    return evaluate_traces(traces)


def score_trace_analog(
    trace_or_traces: dict[str, Any] | list[dict[str, Any]],
    *,
    usable_floor_0_100: float | None = None,
    source_ref: str = "trace://jsonl",
    grid: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Score trace(s) on a continuous 0..100 analog confidence scale and seal an RFC 8785 JCS receipt."""
    cfg = load_trace_scorer_grid(grid)
    full_scale = float(cfg["full_scale_0_100"])
    round_digits = int(cfg["round_digits"])
    default_floor = float(cfg["default_usable_confidence_0_100"])
    floor_val = default_floor if usable_floor_0_100 is None else float(usable_floor_0_100)
    clamped_floor = round(max(0.0, min(full_scale, floor_val)), round_digits)

    if isinstance(trace_or_traces, list):
        metrics = evaluate_traces(trace_or_traces, grid=cfg)
        trace_count = int(metrics["num_traces"])
    else:
        metrics = evaluate_trace(trace_or_traces, grid=cfg)
        trace_count = 1

    quality_raw = full_scale * float(metrics["success_rate"]) * (1.0 - float(metrics["duplicate_rate"]))
    quality_conf = round(max(0.0, min(full_scale, quality_raw)), round_digits)
    usable_at_floor = trace_count > 0 and float(metrics["avg_steps"]) > 0.0 and quality_conf >= clamped_floor
    manifold_band = "usable_primary" if usable_at_floor else "retained_subfloor_manifold"

    body: dict[str, Any] = {
        "schema": str(cfg["trace_receipt_schema_id"]),
        "source_ref": str(source_ref),
        "num_traces": trace_count,
        "usable_floor_0_100": clamped_floor,
        "quality_confidence_0_100": quality_conf,
        "usable_at_floor": usable_at_floor,
        "manifold_band": manifold_band,
        "success_rate_0_100": round(float(metrics["success_rate"]) * full_scale, round_digits),
        "duplicate_rate_0_100": round(float(metrics["duplicate_rate"]) * full_scale, round_digits),
        "avg_steps": round(float(metrics["avg_steps"]), round_digits),
        "max_steps": int(metrics["max_steps"]),
        "latency_score": round(float(metrics["latency_score"]), round_digits),
    }
    digest = "sha256:" + jcs_sha256_hex(body)
    return {**body, "receipt_sha256": digest}
