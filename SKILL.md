---
name: agent-trace-scorer
description: Zero-dependency Python JSONL agent trace and Computer-Use Set-of-Mark episode scorer computing 0-100% analog quality, efficiency, and screen-hygiene confidence (70% Default Usable Confidence) with RFC 8785 JCS receipts.
---

# agent-trace-scorer

Use this skill when statically scoring JSONL AI agent execution traces (`score_traces_file`, `evaluate_trace`, `score_trace_analog`) or Computer-Use Set-of-Mark (`SoM`) episodes (`score_computer_use_episode`) to quantify step reliability, repeated action loop waste, and OS-14 screen hygiene without external dependencies.

## Quickstart (Python API & CLI, `v0.2.0`)

```python
from agent_trace_scorer import (
    score_traces_file,
    score_trace_analog,
    score_computer_use_episode,
    verify_score_receipt,
)

receipt = score_computer_use_episode("cu_episode.jsonl")
assert receipt["usable_floor_0_100"] == 70.0
assert verify_score_receipt(receipt) is True
```

```bash
agent-trace-scorer traces.jsonl --usable-floor 70
agent-trace-scorer cu_episode.jsonl --computer-use --usable-floor 70
```

## Continuous 0-100% Analog Confidence Calibration (70% Default Usable Confidence)

- All weights and floors resolve from [agent_trace_scorer/config/trace_scorer_grid.json](agent_trace_scorer/config/trace_scorer_grid.json) (`default_usable_confidence_0_100 = 70.0`).
- `score_computer_use_episode` blends `mean_step_confidence_0_100`, `efficiency_score_0_100` (`100 * (1 - duplicate_action_rate)`), and `screen_hygiene_0_100` (auditing unredacted secret leaks, `[REDACTED...]` markers, and `[untrusted]` prompt-injection markers) into `quality_confidence_0_100` sealed with `receipt_sha256` over RFC 8785 JCS bytes.
- Episodes below **`70%` (`70.0/100`)** remain retained in `retained_subfloor_manifold` (or `human_handoff_required`) with exact `0-100` scores for offline `agenttape` / `replay-diff-kit` root-cause analysis.

## Multi-Silo Analog 0-100 Org Brain Pipeline & Ecosystem

- [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator): MIT pure-stdlib Multi-Silo Org Brain workspace generator (`v0.11.0`), `0-100` analog contention engine, Zero-API Computer-Use screen harvester, and STDIO/HTTP MCP server.
- [agenttape](https://github.com/Amarel-Taylor-Scott/agenttape) and [replay-diff-kit](https://github.com/Amarel-Taylor-Scott/replay-diff-kit): Deterministic agent VCR replay, Set-of-Mark episode recording, `ddmin` shrinking, and JCS tape divergence bisection companions.
- [Computer-Use 0-100% Onboarding & Pre-Click Co-Pilot Hub](https://app.teleionlabs.com/computer-use): Zero-API screen harvester recipe builder and Pre-Click `70%` Confidence Co-Pilot.
- [GitHub Portfolio Org Brain Playground](https://amarel-taylor-scott.github.io/playgrounds/github-portfolio-org-brain/): Interactive browser playground for `0-100` analog confidence and contention exploration.
- [GitHub Multi-Silo Org Brain Example](https://teleionlabs.com/examples/github-org-brain): Reference architecture fusing CodeGraph, DocGraph, and agent telemetry silos.
- [0-100 Analog Confidence & Contention Grader](https://teleionlabs.com/grader) and [Pricing & Plans](https://teleionlabs.com/pricing): Hosted analog confidence grading (`70%` Default Usable Confidence) and managed remote MCP Org Brain tiers.

## Verification

```bash
python3 -m pytest -q
python3 -m unittest discover
```
