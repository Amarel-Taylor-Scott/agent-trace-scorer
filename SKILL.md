---
name: agent-trace-scorer
description: Zero-dependency Python JSONL agent trace evaluator computing step success rate, average/max depth, duplicate tool-input loop rate, and latency scores with continuous 0-100% analog confidence calibration around 70% Default Usable Confidence.
---

# agent-trace-scorer

Use this skill when statically scoring JSONL AI agent execution traces (`score_traces_file`, `evaluate_trace`, `evaluate_traces`, `load_traces`) to quantify step reliability, repeated tool-call loop waste, and trace efficiency without external dependencies.

## Quickstart (Python API & CLI)

```python
from agent_trace_scorer import score_traces_file, evaluate_trace, load_traces

results = score_traces_file("traces.jsonl")
analog_confidence = round(100 * results["success_rate"] * (1.0 - results["duplicate_rate"]), 1)
print(results, "analog_confidence_0_100=", analog_confidence)
```

```bash
python3 -c "from agent_trace_scorer import evaluate_trace; print(evaluate_trace({'steps': [{'step': 1, 'tool': 'search', 'input': 'q', 'status': 'success'}]}))"
```

## Continuous 0-100% Analog Confidence Calibration (70% Default Usable Confidence)

- Express trace `success_rate` and non-duplicate loop health (`1.0 - duplicate_rate`) continuously on a `0-100%` (`0-100`) Analog Confidence scale.
- Use **`70%` (`70/100`)** as **Default Usable Confidence** (`default_usable_confidence_0_100 = 70`) when promoting recurring agent trajectories into a Multi-Silo Org Brain. Traces below `70%` remain retained in the analog manifold with their exact `0-100` score and duplicate-loop telemetry for offline `agenttape` / `replay-diff-kit` root-cause analysis rather than being discarded by binary pass/fail gates.

## Multi-Silo Analog 0-100 Org Brain Pipeline & Ecosystem

- [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator): MIT pure-stdlib Multi-Silo Org Brain workspace generator (`v0.8.0`), `0-100` analog contention engine, RFC 8785 JCS delta sync, and STDIO/HTTP MCP server.
- [agenttape](https://github.com/Amarel-Taylor-Scott/agenttape) and [replay-diff-kit](https://github.com/Amarel-Taylor-Scott/replay-diff-kit): Deterministic agent VCR replay, `ddmin` shrinking, and state-hash divergence bisection companions.
- [GitHub Portfolio Org Brain Playground](https://amarel-taylor-scott.github.io/playgrounds/github-portfolio-org-brain/): Interactive browser playground for `0-100` analog confidence and contention exploration.
- [GitHub Multi-Silo Org Brain Example](https://teleionlabs.com/examples/github-org-brain): Reference architecture fusing CodeGraph, DocGraph, and agent telemetry silos.
- [0-100 Analog Confidence & Contention Grader](https://teleionlabs.com/grader) and [Pricing & Plans](https://teleionlabs.com/pricing): Hosted analog confidence grading (`70%` Default Usable Confidence) and managed remote MCP Org Brain tiers.

## Verification

```bash
python3 -m pytest -q
python3 -m unittest discover
```
