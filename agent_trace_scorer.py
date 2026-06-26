"""
Agent Trace Evaluator

A self-contained tool to evaluate agent traces in JSONL format.
Computes success rate, average/max steps, duplicate-tool-input rate, and latency score.
"""

import json
from typing import Any


def parse_trace_line(line: str) -> dict[str, Any]:
    """Parse a single JSONL line into a dict."""
    return json.loads(line)


def load_traces(filepath: str) -> list[dict[str, Any]]:
    """Load all traces from a JSONL file."""
    traces = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                traces.append(parse_trace_line(line))
    return traces


def evaluate_trace(trace: dict[str, Any]) -> dict[str, Any]:
    """
    Evaluate a single trace and compute metrics.
    
    Expected trace structure:
    {
        "steps": [
            {"step": 1, "tool": "tool_name", "input": "...", "output": "...", "status": "success|failure", "answer": "..."},
            ...
        ]
    }
    
    If the "steps" key is missing, it defaults to an empty list.
    
    Returns dict with:
        success_rate: float (0.0 - 1.0)
        avg_steps: float
        max_steps: int
        duplicate_rate: float (0.0 - 1.0)
        latency_score: float (simulated)
    """
    steps = trace.get("steps", [])
    if not steps:
        return {
            "success_rate": 0.0,
            "avg_steps": 0.0,
            "max_steps": 0,
            "duplicate_rate": 0.0,
            "latency_score": 0.0,
        }
    
    # Success rate: fraction of steps with status "success"
    success_count = sum(1 for s in steps if s.get("status") == "success")
    success_rate = success_count / len(steps) if steps else 0.0
    
    # Steps count
    num_steps = len(steps)
    avg_steps = float(num_steps)
    max_steps = num_steps
    
    # Duplicate tool-input rate
    # Count unique (tool, input) pairs
    tool_input_pairs = []
    for s in steps:
        tool = s.get("tool", "")
        inp = s.get("input", "")
        tool_input_pairs.append((tool, inp))
    
    total_pairs = len(tool_input_pairs)
    unique_pairs = len(set(tool_input_pairs))
    duplicate_rate = 1.0 - (unique_pairs / total_pairs) if total_pairs > 0 else 0.0
    
    # Latency score: simulated as avg_steps * 100ms + duplicate_penalty * 50ms
    # The higher the score, the worse the performance
    duplicate_penalty = duplicate_rate
    latency_score = avg_steps * 100.0 + duplicate_penalty * 50.0
    
    return {
        "success_rate": success_rate,
        "avg_steps": avg_steps,
        "max_steps": max_steps,
        "duplicate_rate": duplicate_rate,
        "latency_score": latency_score,
    }


def evaluate_traces(traces: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Evaluate a list of traces and aggregate metrics.
    
    Returns aggregated metrics across all traces.
    """
    if not traces:
        return {
            "success_rate": 0.0,
            "avg_steps": 0.0,
            "max_steps": 0,
            "duplicate_rate": 0.0,
            "latency_score": 0.0,
            "num_traces": 0,
        }
    
    results = [evaluate_trace(t) for t in traces]
    
    # Aggregate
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
    """
    Load and evaluate traces from a JSONL file.
    
    Convenience wrapper around load_traces and evaluate_traces.
    """
    traces = load_traces(filepath)
    return evaluate_traces(traces)
