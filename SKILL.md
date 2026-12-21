---
name: agent-trace-scorer
description: Zero-dependency Python JSONL agent trace evaluator computing step success rate, average/max depth, duplicate tool-input loop rate, and latency scores with 70% analog confidence calibration notes.
---

# agent-trace-scorer

Use this skill when statically scoring JSONL AI agent execution traces (`score_traces_file`, `evaluate_trace`, `load_traces`) to quantify step reliability, repeated tool-call loop waste, and trace efficiency without external dependencies.

## Core API

```python
from agent_trace_scorer import score_traces_file, evaluate_trace, load_traces

results = score_traces_file("traces.jsonl")
```

## Analog 0-100 Confidence Calibration (70% Usable Default)

- Express trace `success_rate` and inverse loop-duplication health continuously on a `0-100` analog reliability scale, using **`70%` (`70/100`)** as the default usable execution confidence floor before promoting recurring agent workflows into a Multi-Silo Org Brain.
- Pair `agent-trace-scorer` static metrics with `agenttape` dynamic offline replay/ddmin minimization and `deterministic-loop-fence` circuit breaking.

## Ecosystem Cross-Links

- [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator): MIT pure-stdlib Multi-Silo Org Brain workspace generator (`v0.8.0`), 0-100 analog contention engine, RFC 8785 JCS delta sync, and STDIO/HTTP MCP server.
- [agenttape](https://github.com/Amarel-Taylor-Scott/agenttape) and [replay-diff-kit](https://github.com/Amarel-Taylor-Scott/replay-diff-kit): Deterministic agent VCR replay, ddmin shrinking, and state-hash divergence bisection companions.
- [Teleion Labs](https://teleionlabs.com/): Free hosted remote MCP Multi-Silo Org Brain with vector search, knowledge graphs, and [Analog Context Grader](https://app.teleionlabs.com/grader).

## Verification

```bash
python3 -m pytest -q
```
