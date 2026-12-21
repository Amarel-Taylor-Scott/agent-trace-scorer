"""
Test suite for agent_trace_scorer.

Tests use plain assert and unittest to cover core behavior.
Suites must pass under both pytest and unittest discover.
"""

import json
import os
import tempfile
import unittest

from agent_trace_scorer import (
    canonical_jcs_bytes,
    cli,
    evaluate_trace,
    evaluate_traces,
    load_traces,
    parse_trace_line,
    score_computer_use_episode,
    score_trace_analog,
    score_traces_file,
    verify_score_receipt,
)


class TestParseTraceLine(unittest.TestCase):
    """Tests for parse_trace_line."""

    def test_valid_json_line(self):
        """Parse a valid JSON line."""
        line = '{"step": 1, "tool": "test"}'
        result = parse_trace_line(line)
        self.assertEqual(result, {"step": 1, "tool": "test"})

    def test_empty_line_raises(self):
        """Empty line raises JSONDecodeError."""
        line = ""
        with self.assertRaises(json.JSONDecodeError):
            parse_trace_line(line)

    def test_malformed_json_raises(self):
        """Malformed JSON raises JSONDecodeError."""
        line = "invalid json"
        with self.assertRaises(json.JSONDecodeError):
            parse_trace_line(line)


class TestEvaluateTrace(unittest.TestCase):
    """Tests for evaluate_trace with known traces."""

    def test_empty_trace(self):
        """Empty trace returns zeroed metrics."""
        trace = {"steps": []}
        result = evaluate_trace(trace)
        self.assertEqual(result["success_rate"], 0.0)
        self.assertEqual(result["avg_steps"], 0.0)
        self.assertEqual(result["max_steps"], 0)
        self.assertEqual(result["duplicate_rate"], 0.0)
        self.assertEqual(result["latency_score"], 0.0)

    def test_missing_steps_key(self):
        """Trace missing 'steps' key returns zeroed metrics."""
        trace = {}
        result = evaluate_trace(trace)
        self.assertEqual(result["success_rate"], 0.0)
        self.assertEqual(result["avg_steps"], 0.0)
        self.assertEqual(result["max_steps"], 0)
        self.assertEqual(result["duplicate_rate"], 0.0)
        self.assertEqual(result["latency_score"], 0.0)

    def test_all_success(self):
        """All steps succeed: success_rate = 1.0."""
        trace = {
            "steps": [
                {"step": 1, "tool": "tool1", "input": "in1", "output": "out1", "status": "success", "answer": "ans1"},
                {"step": 2, "tool": "tool2", "input": "in2", "output": "out2", "status": "success", "answer": "ans2"},
            ]
        }
        result = evaluate_trace(trace)
        self.assertEqual(result["success_rate"], 1.0)
        self.assertEqual(result["avg_steps"], 2.0)
        self.assertEqual(result["max_steps"], 2)

    def test_all_failures(self):
        """All steps fail: success_rate = 0.0."""
        trace = {
            "steps": [
                {"step": 1, "tool": "tool1", "input": "in1", "output": "out1", "status": "failure", "answer": "ans1"},
                {"step": 2, "tool": "tool2", "input": "in2", "output": "out2", "status": "failure", "answer": "ans2"},
            ]
        }
        result = evaluate_trace(trace)
        self.assertEqual(result["success_rate"], 0.0)
        self.assertEqual(result["avg_steps"], 2.0)

    def test_partial_success(self):
        """Partial success: 1 success, 1 failure = 0.5 rate."""
        trace = {
            "steps": [
                {"step": 1, "tool": "tool1", "input": "in1", "output": "out1", "status": "success", "answer": "ans1"},
                {"step": 2, "tool": "tool2", "input": "in2", "output": "out2", "status": "failure", "answer": "ans2"},
            ]
        }
        result = evaluate_trace(trace)
        self.assertEqual(result["success_rate"], 0.5)
        self.assertEqual(result["avg_steps"], 2.0)

    def test_duplicate_input_detection(self):
        """Repeated (tool, input) pairs detected as duplicates."""
        # Two steps, same tool+input -> 100% duplicate
        trace = {
            "steps": [
                {"step": 1, "tool": "search", "input": "query", "output": "out1", "status": "success", "answer": "ans1"},
                {"step": 2, "tool": "search", "input": "query", "output": "out2", "status": "success", "answer": "ans2"},
            ]
        }
        result = evaluate_trace(trace)
        # Only 1 unique pair out of 2 -> duplicate_rate = 1.0 - 1/2 = 0.5
        self.assertEqual(result["duplicate_rate"], 0.5)
        self.assertEqual(result["avg_steps"], 2.0)
        self.assertEqual(result["max_steps"], 2)

    def test_no_duplicates(self):
        """All unique (tool, input) pairs: duplicate_rate = 0."""
        trace = {
            "steps": [
                {"step": 1, "tool": "tool1", "input": "in1", "output": "out1", "status": "success", "answer": "ans1"},
                {"step": 2, "tool": "tool1", "input": "in2", "output": "out2", "status": "success", "answer": "ans2"},
                {"step": 3, "tool": "tool2", "input": "in1", "output": "out3", "status": "success", "answer": "ans3"},
            ]
        }
        result = evaluate_trace(trace)
        # 3 unique pairs out of 3 -> duplicate_rate = 1.0 - 3/3 = 0.0
        self.assertEqual(result["duplicate_rate"], 0.0)
        self.assertEqual(result["avg_steps"], 3.0)
        self.assertEqual(result["max_steps"], 3)

    def test_latency_score_formula(self):
        """Latency score: avg_steps * 100 + duplicate_penalty * 50."""
        # 3 steps, 1 duplicate (3 unique, 4 total -> duplicate_rate = 1/4 = 0.25)
        trace = {
            "steps": [
                {"step": 1, "tool": "tool1", "input": "in1", "output": "out1", "status": "success", "answer": "ans1"},
                {"step": 2, "tool": "tool2", "input": "in2", "output": "out2", "status": "success", "answer": "ans2"},
                {"step": 3, "tool": "tool3", "input": "in3", "output": "out3", "status": "success", "answer": "ans3"},
                {"step": 4, "tool": "tool1", "input": "in1", "output": "out4", "status": "success", "answer": "ans4"},
            ]
        }
        result = evaluate_trace(trace)
        # avg_steps = 4, duplicate_rate = 1 - 3/4 = 0.25
        # latency_score = 4 * 100 + 0.25 * 50 = 400 + 12.5 = 412.5
        self.assertEqual(result["avg_steps"], 4.0)
        self.assertEqual(result["duplicate_rate"], 0.25)
        self.assertEqual(result["latency_score"], 412.5)


class TestEvaluateTraces(unittest.TestCase):
    """Tests for evaluate_traces (aggregate)."""

    def test_empty_list(self):
        """Empty list returns zeroed metrics."""
        result = evaluate_traces([])
        self.assertEqual(result["success_rate"], 0.0)
        self.assertEqual(result["avg_steps"], 0.0)
        self.assertEqual(result["max_steps"], 0)
        self.assertEqual(result["duplicate_rate"], 0.0)
        self.assertEqual(result["latency_score"], 0.0)
        self.assertEqual(result["num_traces"], 0)

    def test_single_trace(self):
        """Single trace returns same as evaluate_trace."""
        trace = {
            "steps": [
                {"step": 1, "tool": "tool1", "input": "in1", "output": "out1", "status": "success", "answer": "ans1"},
            ]
        }
        trace_result = evaluate_trace(trace)
        list_result = evaluate_traces([trace])
        self.assertEqual(list_result["success_rate"], trace_result["success_rate"])
        self.assertEqual(list_result["avg_steps"], trace_result["avg_steps"])
        self.assertEqual(list_result["max_steps"], trace_result["max_steps"])
        self.assertEqual(list_result["duplicate_rate"], trace_result["duplicate_rate"])
        self.assertEqual(list_result["latency_score"], trace_result["latency_score"])
        self.assertEqual(list_result["num_traces"], 1)

    def test_aggregation_two_traces(self):
        """Aggregate over two traces with known metrics."""
        trace1 = {
            "steps": [
                {"step": 1, "tool": "tool1", "input": "in1", "output": "out1", "status": "success", "answer": "ans1"},
            ]
        }
        trace2 = {
            "steps": [
                {"step": 1, "tool": "tool2", "input": "in2", "output": "out2", "status": "failure", "answer": "ans2"},
                {"step": 2, "tool": "tool2", "input": "in2", "output": "out3", "status": "failure", "answer": "ans3"},
            ]
        }
        # trace1: success_rate=1.0, steps=1, duplicate=0.0 (1 unique, 1 total)
        # trace2: success_rate=0.0, steps=2, duplicate=0.5 (1 unique, 2 total)
        result = evaluate_traces([trace1, trace2])
        # avg success = (1.0 + 0.0) / 2 = 0.5
        # avg steps = (1 + 2) / 2 = 1.5
        # max steps = 2
        # avg duplicate = (0.0 + 0.5) / 2 = 0.25
        # avg latency = (100 + (200 + 25)) / 2 = (100 + 225) / 2 = 162.5
        self.assertEqual(result["success_rate"], 0.5)
        self.assertEqual(result["avg_steps"], 1.5)
        self.assertEqual(result["max_steps"], 2)
        self.assertEqual(result["duplicate_rate"], 0.25)
        self.assertEqual(result["latency_score"], 162.5)
        self.assertEqual(result["num_traces"], 2)


class TestFileIO(unittest.TestCase):
    """Tests for file-based loading and scoring."""

    def setUp(self):
        """Create a temp JSONL file for testing."""
        self.temp_dir = tempfile.mkdtemp()
        self.temp_file = os.path.join(self.temp_dir, "test_traces.jsonl")

    def tearDown(self):
        """Clean up temp files."""
        os.remove(self.temp_file)
        os.rmdir(self.temp_dir)

    def test_load_traces(self):
        """load_traces reads JSONL correctly."""
        traces = [
            {"steps": [{"step": 1, "tool": "t1", "input": "i1", "output": "o1", "status": "success", "answer": "a1"}]},
            {"steps": [{"step": 1, "tool": "t2", "input": "i2", "output": "o2", "status": "failure", "answer": "a2"}]},
        ]
        with open(self.temp_file, "w", encoding="utf-8") as f:
            for t in traces:
                f.write(json.dumps(t) + "\n")

        loaded = load_traces(self.temp_file)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0]["steps"][0]["tool"], "t1")
        self.assertEqual(loaded[1]["steps"][0]["tool"], "t2")

    def test_score_traces_file(self):
        """score_traces_file computes metrics from file."""
        # Create a file with known traces
        traces = [
            # Trace 1: 1 step, success, no duplicate
            {"steps": [{"step": 1, "tool": "search", "input": "q1", "output": "r1", "status": "success", "answer": "a1"}]},
            # Trace 2: 2 steps, 1 success, 1 duplicate input
            {"steps": [
                {"step": 1, "tool": "search", "input": "q2", "output": "r2", "status": "success", "answer": "a2"},
                {"step": 2, "tool": "search", "input": "q2", "output": "r3", "status": "failure", "answer": "a3"},
            ]},
        ]
        with open(self.temp_file, "w", encoding="utf-8") as f:
            for t in traces:
                f.write(json.dumps(t) + "\n")

        result = score_traces_file(self.temp_file)
        # Traces: 2
        # Trace1: success_rate=1.0, steps=1, duplicate=0.0, latency=100
        # Trace2: success_rate=0.5, steps=2, duplicate=0.5, latency=200+25=225
        # Aggregated: success=0.75, steps=1.5, max=2, duplicate=0.25, latency=162.5
        self.assertEqual(result["num_traces"], 2)
        self.assertEqual(result["success_rate"], 0.75)
        self.assertEqual(result["avg_steps"], 1.5)
        self.assertEqual(result["max_steps"], 2)
        self.assertEqual(result["duplicate_rate"], 0.25)
        self.assertEqual(result["latency_score"], 162.5)


class TestHandcraftedScenario(unittest.TestCase):
    """
    Handcrafted scenario test with known expected metrics.
    
    This test verifies the full evaluation pipeline on a realistic trace.
    """

    def test_handcrafted_trace(self):
        """
        Handcrafted trace: 3 steps, 1 failure, 1 repeated input.
        
        Steps:
        1. search "query" -> success
        2. search "query" -> success (duplicate)
        3. finalize "summary" -> failure
        
        Expected:
        - success_rate = 2/3 = 0.666...
        - avg_steps = 3
        - max_steps = 3
        - duplicate_rate = 1 - 2/3 = 1/3 = 0.333...
        - latency_score = 3 * 100 + (1/3) * 50 = 300 + 16.666... = 316.666...
        """
        trace = {
            "steps": [
                {"step": 1, "tool": "search", "input": "query", "output": "result1", "status": "success", "answer": "ans1"},
                {"step": 2, "tool": "search", "input": "query", "output": "result2", "status": "success", "answer": "ans2"},
                {"step": 3, "tool": "finalize", "input": "summary", "output": "error", "status": "failure", "answer": ""},
            ]
        }
        result = evaluate_trace(trace)
        
        # Exact values - use assertAlmostEqual for floating point comparisons
        self.assertAlmostEqual(result["success_rate"], 2.0 / 3.0, places=10)
        self.assertEqual(result["avg_steps"], 3.0)
        self.assertEqual(result["max_steps"], 3)
        self.assertAlmostEqual(result["duplicate_rate"], 1.0 / 3.0, places=10)
        self.assertAlmostEqual(result["latency_score"], 300.0 + (1.0 / 3.0) * 50.0, places=10)


class TestDocsAndAnalogHygiene(unittest.TestCase):
    """Verify agent skill metadata, relative llms.txt links, and analog 0-100 terminology."""

    def test_required_docs_and_ecosystem_links(self):
        import pathlib

        root = pathlib.Path(__file__).resolve().parent
        for name in ("README.md", "SKILL.md", "llms.txt", "ATTRIBUTION_AND_PRIOR_ART.md", "LICENSE"):
            self.assertTrue((root / name).is_file(), f"Missing {name}")

        readme = (root / "README.md").read_text(encoding="utf-8")
        self.assertIn("## Multi-Silo Analog 0-100 Org Brain Pipeline & Ecosystem", readme)
        self.assertIn("0-100 Analog Confidence & Contention Grader", readme)
        self.assertIn("70%", readme)
        for url in (
            "https://github.com/Amarel-Taylor-Scott/org-brain-generator",
            "https://amarel-taylor-scott.github.io/playgrounds/github-portfolio-org-brain/",
            "https://teleionlabs.com/examples/github-org-brain",
            "https://teleionlabs.com/grader",
            "https://teleionlabs.com/pricing",
        ):
            self.assertIn(url, readme)

        skill = (root / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\nname: agent-trace-scorer\ndescription: "))
        self.assertIn("70%", skill)

        llms = (root / "llms.txt").read_text(encoding="utf-8")
        for rel_link in (
            "[README.md](README.md)",
            "[SKILL.md](SKILL.md)",
            "[ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)",
            "[LICENSE](LICENSE)",
        ):
            self.assertIn(rel_link, llms)
        self.assertNotIn("blob/main", llms)
        self.assertNotIn("raw.githubusercontent.com", llms)

    def test_zero_em_dashes_and_analog_terminology_in_docs(self):
        import pathlib
        import re

        root = pathlib.Path(__file__).resolve().parent
        pattern = re.compile(
            bytes.fromhex(
                "2872756c65626f6f6b7c72756c65626f6f747c72756c655c732b7061636b7c617070726f7665645c732b283f3a6974656d7c72756c657c7265636f72647c636f6e74726f6c7c706f6c6963797c706f6c69636965737c736f757263657c616e737765727c66656564297c6163746976655c732b76657269666965645c732b72756c65737c736869656c647c6c6f74736f66636f6d70616e6965737c6c7578655c732b70726f6d7074696e677c6f66776a6f62737c6265656869697629"
            ).decode("utf-8"),
            re.IGNORECASE,
        )
        for name in ("README.md", "SKILL.md", "llms.txt", "ATTRIBUTION_AND_PRIOR_ART.md"):
            text = (root / name).read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, f"Em-dash found in {name}")
            self.assertIsNone(pattern.search(text), f"Disallowed binary phrase in {name}")


class TestComputerUseAndAstGates(unittest.TestCase):
    """Verify Computer-Use Set-of-Mark episode scoring, JCS receipts, CLI, and Rule-01 AST gate."""

    def test_score_trace_analog_and_jcs_receipt(self):
        trace = {
            "steps": [
                {"step": 1, "tool": "search", "input": "q1", "output": "r1", "status": "success", "answer": "a1"},
                {"step": 2, "tool": "fetch", "input": "u1", "output": "r2", "status": "success", "answer": "a2"},
            ]
        }
        receipt = score_trace_analog(trace)
        self.assertEqual(receipt["usable_floor_0_100"], 70.0)
        self.assertEqual(receipt["quality_confidence_0_100"], 100.0)
        self.assertTrue(receipt["usable_at_floor"])
        self.assertEqual(receipt["manifold_band"], "usable_primary")
        self.assertTrue(verify_score_receipt(receipt))

        tampered = dict(receipt, quality_confidence_0_100=10.0)
        self.assertFalse(verify_score_receipt(tampered))

    def test_computer_use_episode_clean_vs_secret_leak_and_handoff(self):
        cu_url = "https://teleionlabs.com/computer-use"
        clean_ep = [
            {"seq": 0, "verb": "navigate", "som_mark_id": None, "url": cu_url, "step_confidence_0_100": 95.0},
            {"seq": 1, "verb": "click", "som_mark_id": 3, "url": cu_url, "target_label": "Pre-Click Check", "step_confidence_0_100": 89.0},
        ]
        clean_r = score_computer_use_episode(clean_ep)
        self.assertTrue(clean_r["usable_at_floor"])
        self.assertEqual(clean_r["screen_hygiene_0_100"], 100.0)
        self.assertEqual(clean_r["manifold_band"], "usable_primary")
        self.assertTrue(verify_score_receipt(clean_r))

        leaked_ep = [
            {"seq": 0, "verb": "type", "som_mark_id": 4, "url": "https://example.com", "args": {"text": "sk-liveSecretKey123456789"}, "step_confidence_0_100": 90.0},
        ]
        leak_r = score_computer_use_episode(leaked_ep)
        self.assertEqual(leak_r["unredacted_secret_leak_count"], 1)
        self.assertFalse(leak_r["usable_at_floor"])
        self.assertLess(leak_r["quality_confidence_0_100"], 70.0)
        self.assertEqual(leak_r["manifold_band"], "retained_subfloor_manifold")

        handoff_ep = [
            {"seq": 0, "verb": "halt_handoff", "som_mark_id": None, "handoff_state": "human_handoff_required", "step_confidence_0_100": 92.0},
        ]
        ho_r = score_computer_use_episode(handoff_ep)
        self.assertEqual(ho_r["handoff_step_count"], 1)
        self.assertFalse(ho_r["usable_at_floor"])
        self.assertEqual(ho_r["manifold_band"], "human_handoff_required")

    def test_cli_computer_use_and_jcs_negative_zero(self):
        import contextlib
        import io

        self.assertEqual(canonical_jcs_bytes({"z": -0.0, "a": 1}).decode("utf-8"), '{"a":1,"z":0}')
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as tmp:
            tmp.write(json.dumps({"seq": 0, "verb": "navigate", "som_mark_id": None, "url": "https://teleionlabs.com/", "step_confidence_0_100": 93.0}) + "\n")
            tmp_path = tmp.name
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = cli.main([tmp_path, "--computer-use", "--usable-floor", "70"])
            self.assertEqual(rc, 0)
            parsed = json.loads(buf.getvalue())
            self.assertTrue(verify_score_receipt(parsed))
        finally:
            os.remove(tmp_path)

    def test_zero_hardcoded_magic_literals_ast_gate(self):
        import ast
        import pathlib

        allowed = {0, 1, -1, 0.0, 1.0}
        pkg_dir = pathlib.Path(__file__).resolve().parent / "agent_trace_scorer"
        violations = []
        for py_file in sorted(pkg_dir.glob("*.py")):
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                    if node.value not in allowed:
                        violations.append((py_file.name, node.lineno, node.value))
                elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
                    if isinstance(node.operand, ast.Constant) and isinstance(node.operand.value, (int, float)):
                        if -node.operand.value not in allowed:
                            violations.append((py_file.name, node.lineno, -node.operand.value))
        self.assertEqual(violations, [])


def suite():
    """Return a test suite that works with both pytest and unittest."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestParseTraceLine))
    suite.addTests(loader.loadTestsFromTestCase(TestEvaluateTrace))
    suite.addTests(loader.loadTestsFromTestCase(TestEvaluateTraces))
    suite.addTests(loader.loadTestsFromTestCase(TestFileIO))
    suite.addTests(loader.loadTestsFromTestCase(TestHandcraftedScenario))
    suite.addTests(loader.loadTestsFromTestCase(TestDocsAndAnalogHygiene))
    suite.addTests(loader.loadTestsFromTestCase(TestComputerUseAndAstGates))
    return suite


if __name__ == "__main__":
    # Run with: python3 test_agent_trace_scorer.py
    unittest.main()
