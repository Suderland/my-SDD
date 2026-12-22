"""Executable acceptance and regression tests through an installed CLI."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "scripts/my_sdd.py"
FEATURE = "AUTH-001"
REQ = "REQ-AUTH-001"


class HarnessTests(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.root = Path(self.workspace.name) / "project"
        subprocess.run([sys.executable, str(INSTALL), "init", str(self.root)], check=True, capture_output=True)
        self.cli = self.root / ".agents/harness/harness.py"
        self.folder = self.root / ".agents/specs/features" / FEATURE
        self.folder.mkdir(parents=True)
        for name, content in {"SPEC.md": f"{REQ} acceptance criteria",
                              "PLAN.md": f"{REQ} implementation",
                              "TASKS.md": f"TASK-AUTH-001 {REQ}"}.items():
            (self.folder / name).write_text(content, encoding="utf-8")
        self.state = self.folder / "STATE.json"
        self.write(self.state, {"feature": FEATURE, "requirements": {REQ: {
            "status": "not_started", "tasks": ["TASK-AUTH-001"], "evidence": []}}, "test_waivers": {}})
        (self.root / "src").mkdir()
        (self.root / "src/domain.py").write_text("assert 2 + 2 == 4\n")
        # Actual subprocess fixture exercises invocation; these are not production project checks.
        self.config_path = self.root / ".agents/specs/HARNESS.json"
        self.config = {"tools": {n: {"argv": [sys.executable, "src/domain.py"], "category": n}
                                 for n in ("unit", "e2e", "mutation", "acceptance")},
                       "acceptance": {REQ: ["acceptance"]},
                       "source_paths": ["src"]}
        self.write(self.config_path, self.config)

    def write(self, path, data):
        path.write_text(json.dumps(data), encoding="utf-8")

    def call(self, *args, expected=0):
        proc = subprocess.run([sys.executable, str(self.cli), "--root", str(self.root), *args],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, expected, (proc.stdout, proc.stderr))
        return json.loads(proc.stdout) if proc.stdout else None

    def status(self):
        return json.loads(self.state.read_text())["requirements"][REQ]["status"]

    def start(self):
        self.call("transition", FEATURE, REQ, "in_progress", "--kind", "new_feature")
        self.call("transition", FEATURE, REQ, "implemented")

    def verify(self, expected=0):
        return self.call("verify", FEATURE, REQ, "--trust-project-tools", expected=expected)

    def test_context_hash_cache_budget_and_selection(self):
        first = self.call("context", "--kind", "bugfix", "--feature", FEATURE, "--emit")
        self.assertFalse(first["cache_hit"])
        self.assertIn("debugging", first["manifest"]["skills"])
        self.assertNotIn("architecture", first["manifest"]["skills"])
        self.assertTrue(any(d["path"].endswith("SPEC.md") for d in first["documents"]))
        self.assertTrue(self.call("context", "--kind", "bugfix", "--feature", FEATURE)["cache_hit"])
        (self.folder / "SPEC.md").write_text(f"{REQ} modified")
        second = self.call("context", "--kind", "bugfix", "--feature", FEATURE)
        self.assertNotEqual(first["manifest"]["id"], second["manifest"]["id"])
        self.call("context", "--kind", "bugfix", "--budget", "1", expected=2)
        # Each document fits on its own, but their cumulative cost does not.
        max_document = max(d["estimated_tokens"] for d in second["manifest"]["documents"])
        self.call("context", "--kind", "bugfix", "--feature", FEATURE, "--budget", str(max_document), expected=2)
        self.call("context", "--spec", "../AGENTS.md", expected=2)

    def test_context_references_explicit_and_classification(self):
        result = self.call("context", "--task", "corrigir bug", "--reference", "testing:references/unit-testing.md")
        self.assertEqual(result["manifest"]["kind"], "bugfix")
        self.assertTrue(any(d["path"].endswith("references/unit-testing.md") for d in result["manifest"]["documents"]))
        self.call("context", "--kind", "documentation", "--reference", "testing:references/unit-testing.md", expected=2)
        self.call("context", "--kind", "llm_native", expected=2)
        # No raw user classification hint is persisted.
        telemetry = (self.root / ".agents/.harness-state/events.jsonl").read_text()
        self.assertNotIn("corrigir bug", telemetry)

    def test_e2e_gate_and_durable_audit(self):
        self.start()
        receipt = self.verify()
        self.assertTrue(receipt["passed"])
        self.assertEqual(self.status(), "verified")
        self.assertTrue((self.folder / receipt["receipt"]).exists())
        self.assertTrue(self.call("audit", "--strict", "--fresh")["passed"])
        (self.root / "src/domain.py").write_text("assert 3 == 3\n")
        self.assertTrue(self.call("audit", "--strict")["passed"])  # historical evidence
        self.call("audit", "--fresh", expected=1)

    def test_gate_failure_does_not_verify(self):
        self.config["tools"]["unit"]["argv"] = [sys.executable, "-c", "raise SystemExit(3)"]
        self.write(self.config_path, self.config)
        self.start()
        self.assertFalse(self.verify(expected=1)["passed"])
        self.assertEqual(self.status(), "implemented")

    def test_source_mutation_blocks_gate(self):
        self.config["tools"]["unit"]["argv"] = [sys.executable, "-c",
                                                  "from pathlib import Path; Path('src/domain.py').write_text('changed')"]
        self.write(self.config_path, self.config)
        self.start()
        result = self.verify(expected=1)
        self.assertFalse(result["snapshot_unchanged"])
        self.assertEqual(self.status(), "implemented")

    def test_missing_category_and_acceptance_fail_closed(self):
        self.start()
        del self.config["tools"]["mutation"]
        self.write(self.config_path, self.config)
        self.verify(expected=2)
        self.config["acceptance"] = {}
        self.write(self.config_path, self.config)
        self.verify(expected=2)
        self.assertEqual(self.status(), "implemented")

    def test_explicit_waiver(self):
        self.start()
        del self.config["tools"]["mutation"]
        self.write(self.config_path, self.config)
        data = json.loads(self.state.read_text())
        data["test_waivers"] = {"mutation": {"reason": "fixture example only", "approved_by": "maintainer"}}
        self.write(self.state, data)
        self.verify()
        self.assertTrue(self.call("audit", "--strict")["passed"])

    def test_approval_trust_and_direct_state_guards(self):
        self.call("transition", FEATURE, REQ, "implemented", expected=2)
        self.call("transition", FEATURE, REQ, "in_progress", "--kind", "security_change", expected=2)
        self.call("transition", FEATURE, REQ, "in_progress", "--kind", "security_change", "--approved")
        self.call("transition", FEATURE, REQ, "implemented")
        self.call("verify", FEATURE, REQ, expected=2)
        self.config["tools"]["write"] = {"argv": [sys.executable, "-c", "pass"], "category": "integration", "effect": "write"}
        self.write(self.config_path, self.config)
        self.call("tool", "write", "--trust-project-tools", expected=2)
        self.call("tool", "write", "--trust-project-tools", "--approved")

    def test_tampered_receipt_and_legacy_evidence(self):
        self.start()
        result = self.verify()
        receipt = self.folder / result["receipt"]
        data = json.loads(receipt.read_text())
        data["passed"] = False
        self.write(receipt, data)
        self.call("audit", "--strict", expected=1)
        data = json.loads(self.state.read_text())
        info = data["requirements"][REQ]
        info.pop("workflow")
        info["evidence"] = ["unit:some-legacy-test"]
        self.write(self.state, data)
        self.assertTrue(self.call("audit")["warnings"])
        self.call("audit", "--strict", expected=1)

    def test_untrusted_tool_denied(self):
        self.call("tool", "unit", expected=2)

    def test_requirement_link_and_tool_timeout(self):
        (self.folder / "TASKS.md").write_text(REQ)
        self.call("transition", FEATURE, REQ, "in_progress", expected=2)
        self.config["tools"]["slow"] = {"argv": [sys.executable, "-c", "import time; time.sleep(2)"], "category": "integration", "timeout_seconds": 1}
        self.write(self.config_path, self.config)
        self.assertEqual(self.call("tool", "slow", "--trust-project-tools", expected=1)["status"], "timeout")


if __name__ == "__main__":
    unittest.main()
