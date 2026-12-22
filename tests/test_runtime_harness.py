import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packs/llm-native/skills/agent-orchestration/assets"))
from runtime_harness import RuntimeHarness, RuntimeRejected, Step, Tool


class RuntimeTests(unittest.TestCase):
    def test_typed_and_allowed_plan(self):
        calls = []
        tool = Tool("sum", {"a": int, "b": int}, lambda a, b: calls.append(a+b) or a+b, result_type=int)
        harness = RuntimeHarness([tool], allowed={"sum"}, max_steps=2)
        self.assertEqual(harness.execute([Step("sum", {"a": 2, "b": 3})]), [5])
        with self.assertRaises(RuntimeRejected):
            harness.execute([Step("sum", {"a": 1, "b": 1}), Step("sum", {"a": True, "b": 2})])
        self.assertEqual(calls, [5])
        with self.assertRaises(RuntimeRejected):
            harness.execute([Step("unknown", {})])
        with self.assertRaises(RuntimeRejected):
            harness.execute([Step("sum", {"a": 1, "b": 1})] * 3)

    def test_side_effect_requires_approval_and_not_retried(self):
        calls = []
        def fail():
            calls.append(1)
            raise RuntimeError("private")
        tool = Tool("write", {}, fail, effect="write")
        with self.assertRaises(RuntimeRejected):
            RuntimeHarness([tool], allowed={"write"}).execute([Step("write", {})])
        self.assertFalse(calls)
        with self.assertRaises(RuntimeRejected):
            RuntimeHarness([tool], allowed={"write"}, approve=lambda _: True, max_read_attempts=3).execute([Step("write", {})])
        self.assertEqual(len(calls), 1)

    def test_read_retry_and_metadata_traces(self):
        events, attempts = [], []
        def read():
            attempts.append(1)
            if len(attempts) == 1:
                raise ValueError("sensitive")
            return "private result"
        tool = Tool("read", {}, read, result_type=str)
        self.assertEqual(RuntimeHarness([tool], allowed={"read"}, trace=events.append, max_read_attempts=2).execute([Step("read", {})]), ["private result"])
        self.assertEqual([e["status"] for e in events], ["failed", "passed"])
        self.assertNotIn("private", str(events))

    def test_rejects_bad_output(self):
        tool = Tool("read", {}, lambda: "wrong", result_type=int)
        with self.assertRaises(RuntimeRejected):
            RuntimeHarness([tool], allowed={"read"}).execute([Step("read", {})])
