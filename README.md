# Agent Trace Evaluator (`agent-trace-scorer`)

A self-contained, dependency-free Python library and CLI to evaluate **JSONL agent tool-call traces** and **Computer-Use Set-of-Mark (`SoM`) action episodes** on a continuous `0-100%` analog quality and screen-hygiene scale (`70%` Default Usable Confidence) with tamper-evident RFC 8785 JCS SHA-256 receipts.

## What It Computes

- **JSONL Tool-Call Traces (`evaluate_trace`, `evaluate_traces`, `score_trace_analog`)**:
  - **Success rate**: Fraction of steps with `status: "success"`
  - **Average/max steps**: Number of steps per trace
  - **Duplicate tool-input rate**: Fraction of steps repeating the same `(tool, input)` pair
  - **Continuous `0-100` Quality Receipt (`universal.trace_quality_receipt.v1`)**: `quality_confidence_0_100 = 100 * success_rate * (1 - duplicate_rate)` anchored at `70.0` default usable floor and sealed with `receipt_sha256`.
- **Computer-Use Set-of-Mark (`SoM`) Episodes (`score_computer_use_episode`, `v0.2.0`)**:
  - Blends `mean_step_confidence_0_100`, `efficiency_score_0_100` (non-duplicate `(verb, som_mark_id, url)` navigation efficiency), and `screen_hygiene_0_100` (auditing unredacted secret leaks, OS-14 `[REDACTED...]` events, and `[untrusted]` prompt-injection markers) via [agent_trace_scorer/config/trace_scorer_grid.json](agent_trace_scorer/config/trace_scorer_grid.json) (`universal.computer_use_episode_quality_receipt.v1`).

## Installation

```bash
python3 -m pip install --no-deps --no-build-isolation .
```

## Usage

### From Python

```python
from agent_trace_scorer import (
    score_traces_file,
    evaluate_trace,
    score_trace_analog,
    score_computer_use_episode,
    verify_score_receipt,
)

results = score_traces_file("traces.jsonl")
receipt = score_trace_analog({"steps": [{"step": 1, "tool": "search", "input": "q", "status": "success"}]})
assert receipt["quality_confidence_0_100"] == 100.0
assert verify_score_receipt(receipt) is True

cu_receipt = score_computer_use_episode("cu_episode.jsonl", usable_floor_0_100=70.0)
assert verify_score_receipt(cu_receipt) is True
```

### From Command Line

```bash
agent-trace-scorer traces.jsonl --usable-floor 70
agent-trace-scorer cu_episode.jsonl --computer-use --usable-floor 70

# Run tests
python3 -m pytest -q
python3 -m unittest discover
```

## Multi-Silo Analog 0-100 Org Brain Pipeline & Ecosystem

- **Continuous `0-100%` Analog Confidence Calibration (`70%` Default Usable Confidence)**: Map trace `success_rate`, Computer-Use screen hygiene, and non-duplicate execution efficiency onto a continuous `0-100%` (`0-100`) Analog Confidence scale centered on **`70%` (`70/100`) Default Usable Confidence** when promoting recurring agent trajectories into a Multi-Silo Org Brain. Traces below `70%` remain retained in `retained_subfloor_manifold` with their exact `0-100` score and diagnostics.
- **[org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator)** (MIT): Pure-stdlib Multi-Silo Org Brain workspace generator (`v0.11.0`) with continuous `0-100` Analog Confidence, Zero-API Computer-Use screen harvesting, and STDIO + Streamable HTTP `/mcp/v1` MCP server.
- **[agenttape](https://github.com/Amarel-Taylor-Scott/agenttape)** and **[replay-diff-kit](https://github.com/Amarel-Taylor-Scott/replay-diff-kit)** (MIT): Dynamic offline VCR replay, Set-of-Mark episode recording, `ddmin` minimization, and JCS tape divergence bisection companions.
- **[Computer-Use 0-100% Onboarding & Pre-Click Co-Pilot Hub](https://app.teleionlabs.com/computer-use)**: Zero-API screen harvester recipe builder and Pre-Click `70%` Confidence Co-Pilot.
- **[GitHub Portfolio Org Brain Playground](https://amarel-taylor-scott.github.io/playgrounds/github-portfolio-org-brain/)**: Interactive browser playground exploring multi-silo `0-100` analog confidence and contention across open-source repositories.
- **[GitHub Multi-Silo Org Brain Example](https://teleionlabs.com/examples/github-org-brain)**: Reference walkthrough of CodeGraph, DocGraph, and agent telemetry fused into an analog `0-100` Org Brain.
- **[0-100 Analog Confidence & Contention Grader](https://teleionlabs.com/grader)**: Live grader scoring context, trajectory evidence, and cross-silo epistemic contention on a continuous `0-100%` scale (`70%` Default Usable Confidence).
- **[Teleion Labs Hosted Multi-Silo Org Brain Pricing & Plans](https://teleionlabs.com/pricing)**: Managed remote MCP Org Brain tiers with vector search, hybrid knowledge graphs, and team workspaces.
- See [SKILL.md](SKILL.md), [llms.txt](llms.txt), and [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md) for agent integration and references.

## License

MIT
