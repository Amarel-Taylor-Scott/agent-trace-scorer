# Attribution and Prior Art

`agent-trace-scorer` is a clean-room, stdlib-only Python utility informed by trajectory evaluation and observability practices for tool-using AI agents:

1. **Tool-Use Agent Trajectory Evaluation**: Inspired by structured trajectory benchmarks (such as AgentBench, ToolBench, and TAU-bench) emphasizing per-step outcome tracking, path length efficiency, and loop/redundancy detection.
2. **Duplicate Call & Degenerate Loop Detection**: Deterministic `(tool, input)` signature frequency tracking detects stuck retry loops without requiring LLM-as-a-judge calls.
3. **JSONL Trace Interchange**: Uses newline-delimited JSON (JSON Lines) for streaming-compatible offline trace analysis alongside OpenTelemetry GenAI semantic conventions.

## Related Open-Core & Hosted Ecosystem

- [agenttape](https://github.com/Amarel-Taylor-Scott/agenttape) (MIT): Dynamic JSONL VCR recorder, offline replayer, and `ddmin` tape minimizer.
- [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator) (MIT): Multi-Silo Org Brain generator with continuous `0-100%` analog confidence calibration (`70%` Default Usable Confidence) and MCP server.
- [0-100 Analog Confidence & Contention Grader](https://teleionlabs.com/grader) and [Hosted Plans](https://teleionlabs.com/pricing): Continuous `0-100%` confidence/contention evaluation and hosted remote MCP Org Brain.

No external library code is vendored in this repository. All source code is MIT-licensed.
