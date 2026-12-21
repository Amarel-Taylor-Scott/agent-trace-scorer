# Attribution and Prior Art

`agent-trace-scorer` is a clean-room, stdlib-only Python utility informed by trajectory evaluation and observability practices for tool-using AI agents:

1. **Tool-Use Agent Trajectory Evaluation**: Inspired by structured trajectory benchmarks (such as AgentBench, ToolBench, and TAU-bench) emphasizing per-step outcome tracking, path length efficiency, and loop/redundancy detection.
2. **Duplicate Call & Degenerate Loop Detection**: Deterministic `(tool, input)` signature frequency tracking detects stuck retry loops without requiring LLM-as-a-judge calls.
3. **JSONL Trace Interchange**: Uses newline-delimited JSON (JSON Lines) for streaming-compatible offline trace analysis alongside OpenTelemetry GenAI semantic conventions.

## Related Open-Source Tools

- [agenttape](https://github.com/Amarel-Taylor-Scott/agenttape) (MIT): Dynamic JSONL VCR recorder, offline replayer, and ddmin tape minimizer.
- [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator) (MIT): Multi-Silo Org Brain generator with 0-100 analog confidence calibration and MCP server.
- [Teleion Labs](https://teleionlabs.com/): Free hosted remote MCP Org Brain.

No external library code is vendored in this repository. All source code is MIT-licensed.
