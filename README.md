# Agent Trace Evaluator

A self-contained, dependency-free Python tool to evaluate agent traces in JSONL format.

## What it does

Given a JSONL file where each line represents an agent trace with a `steps` array, this tool computes:

- **Success rate**: Fraction of steps with `status: "success"`
- **Average/max steps**: Number of steps per trace
- **Duplicate tool-input rate**: Fraction of steps that repeat the same (tool, input) combination
- **Latency score**: Simulated performance metric (lower is better)

## Requirements

- Python 3.7+
- No third-party dependencies (standard library only)

## Installation

No installation required. Just ensure you have Python 3.7+ installed.

## Usage

### From Python

```python
from agent_trace_scorer import score_traces_file, evaluate_trace, load_traces

# Score from a file
results = score_traces_file("traces.jsonl")
print(f"Success rate: {results['success_rate']:.2%}")
print(f"Average steps: {results['avg_steps']:.1f}")
print(f"Max steps: {results['max_steps']}")
print(f"Duplicate rate: {results['duplicate_rate']:.2%}")
print(f"Latency score: {results['latency_score']:.1f}")

# Evaluate a single trace (as dict)
trace = {
    "steps": [
        {"step": 1, "tool": "search", "input": "query", "output": "result", "status": "success", "answer": "found"},
        {"step": 2, "tool": "search", "input": "query", "output": "result", "status": "success", "answer": "found"},
        {"step": 3, "tool": "finalize", "input": "summary", "output": "done", "status": "failure", "answer": "none"},
    ]
}
metrics = evaluate_trace(trace)
print(metrics)
```

### From command line

```bash
# Compile check (ensures syntax is valid)
python3 -m py_compile agent_trace_scorer.py

# Run tests
python3 -m pytest -q
# or
python3 -m unittest discover
```

## Input format

Each line in the JSONL file should be a JSON object with a `steps` array:

```json
{
    "steps": [
        {
            "step": 1,
            "tool": "search",
            "input": "user query",
            "output": "search results",
            "status": "success",
            "answer": "answer 1"
        },
        {
            "step": 2,
            "tool": "finalize",
            "input": "summary",
            "output": "final output",
            "status": "success",
            "answer": "final answer"
        }
    ]
}
```

## Testing

The project includes handcrafted test traces with known metrics. Tests verify:

1. Basic evaluation of traces with known success rates
2. Duplicate detection for repeated (tool, input) pairs
3. Edge cases (empty traces, all failures)
4. Consistency across pytest and unittest runners

Run tests with:
```bash
python3 -m pytest -q
python3 -m unittest discover
```

## License

MIT
