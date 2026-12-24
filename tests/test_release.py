"""Exercise real installed CLIs and fail-closed gates with synthetic projects."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "scripts/my_sdd.py"


class Project(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.run_cli(INSTALL, "init", ".")
        self.cli = self.root / ".agents/harness/harness.py"
        self.f = self.root / ".agents/specs/features/F"
        self.f.mkdir(parents=True)
        for doc in ("SPEC.md", "TASKS.md", "PLAN.md"):
            (self.f / doc).write_text("Shared\n## R1\nT1 first\n## R2\nT2 second\n## Common rules\nAlways")
        self.write(self.f / "STATE.json", {"feature": "F", "requirements": {
            "R1": {"status": "not_started", "tasks": ["T1"]},
            "R2": {"status": "not_started", "tasks": ["T2"]}}})
        self.cfg = self.root / ".agents/specs/HARNESS.json"
        (self.root / "check.py").write_text("assert 2 + 2 == 4")
        self.config = {"acceptance": {"R1": ["acceptance"]}, "tools": {
            k: {"category": k, "argv": [sys.executable, "check.py"]}
            for k in ("security", "unit", "e2e", "mutation", "acceptance")}}
        self.write(self.cfg, self.config)

    def write(self, path, data):
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf8")

    def run_cli(self, *args, rc=0):
        run = subprocess.run([sys.executable, *args], cwd=self.root, text=True, capture_output=True)
        self.assertEqual(run.returncode, rc, run.stderr + run.stdout[:350])
        return run.stdout

    def call(self, *args, rc=0):
        return json.loads(self.run_cli(self.cli, *args, rc=rc) or "{}")


class ContextTests(Project):
    def test_mixed(self):
        result = self.call("context", "--task", "corrigir erro de autorização")["manifest"]
        self.assertEqual(result["kind"], "bugfix")
        self.assertIn("security", result["skills"])
        self.assertIn("debugging", result["skills"])
        self.call("transition", "F", "R1", "in_progress", "--kind", "bugfix", "--task", "login", rc=2)

    def test_scope_without_hint(self):
        (self.f / "SPEC.md").write_text("## R1\nNovo login\n## R2\nCores")
        self.call("transition", "F", "R1", "in_progress", "--kind", "new_feature", rc=2)
        self.call("transition", "F", "R2", "in_progress", "--kind", "new_feature")
        self.call("transition", "F", "R2", "implemented")
        (self.f / "SPEC.md").write_text("## R1\nNovo login\n## R2\nAPI")
        self.call("verify", "F", "R2", "--trust-project-tools", rc=2)

    def test_evals(self):
        cases = json.loads((ROOT / ".agents/skills/security/evals/evals.json").read_text())
        for case in cases:
            result = self.call("context", "--task", case["task"], "--phase", "implementation")["manifest"]
            self.assertEqual(result["controls"], case["expected"])
            paths = [d["path"] for d in result["documents"]]
            self.assertEqual(len(case["expected"]), sum("/security/references/" in path for path in paths))

    def test_phase_budget_and_known(self):
        args = ["context", "--feature", "F", "--requirement", "R1", "--kind", "new_feature"]
        full = self.call(*args)["manifest"]
        partial = self.call(*args, "--phase", "implementation", "--emit")
        m = partial["manifest"]
        self.assertLess(m["estimated_tokens"], full["estimated_tokens"])
        self.assertNotIn("verification", m["skills"])
        docs = {d["path"].split("/")[-1]: d["content"] for d in partial["documents"]}
        self.assertNotIn("PLAN.md", docs)
        self.assertIn("Always", docs["SPEC.md"])
        self.assertNotIn("T2", docs["SPEC.md"])
        self.assertNotIn("R2", docs["STATE.json"])
        self.assertNotIn("AGENTS.md", [d["path"] for d in self.call(
            *args, "--known", m["documents"][0]["sha256"], "--emit")["documents"]])
        self.call("context", "--requirement", "R1", rc=2)

    def test_indexes(self):
        self.call("index")
        self.call("index", "--check")
        (self.root / ".agents/specs/EXTRA.md").write_text("policy")
        self.call("index", "--check", rc=2)
        self.call("index")
        idx = self.root / ".agents/specs/registry.json"
        self.assertIn("EXTRA.md", idx.read_text())
        idx.write_text("{}")
        self.call("index", rc=2)
        self.assertEqual(idx.read_text(), "{}")


class ReviewTests(Project):
    def begin(self):
        self.call("transition", "F", "R1", "in_progress", "--task", "corrigir autorização", "--approved")
        self.call("transition", "F", "R1", "implemented")
        self.report = self.f / "security/R1.json"

    def submit(self, row, rc=2):
        self.write(self.report, {"requirement": "R1", "controls": {"authorization": row}})
        return self.call("verify", "F", "R1", "--trust-project-tools", rc=rc)

    def test_incomplete(self):
        self.begin()
        self.call("verify", "F", "R1", "--trust-project-tools", rc=2)
        self.write(self.report, {"requirement": "R1", "controls": {}})
        self.call("verify", "F", "R1", "--trust-project-tools", rc=2)
        for status in ("FAIL", "NOT_VERIFIED", "NOT_APPLICABLE"):
            self.submit({"status": status, "tool": "security"})
        self.submit({"status": "PASS", "tool": "unit"})

    def test_expiry(self):
        self.config["security"] = {"exceptions": {"R1": ["authorization"]}}
        self.write(self.cfg, self.config)
        self.begin()
        row = dict(status="RISK_ACCEPTED", reason="synthetic", approved_by="owner", tool="security")
        self.submit(dict(row, expires="2001-01-01"))
        self.submit(dict(row, expires="2099-01-01"), 0)

    def test_binding(self):
        self.begin()
        result = self.submit({"status": "PASS", "tool": "security"}, 0)
        self.assertIn("security", [c["category"] for c in result["checks"]])
        self.call("audit", "--strict", "--fresh")
        self.report.write_text("{}")
        self.call("audit", "--strict", rc=1)

    def test_mandatory(self):
        self.config["security"] = {"requirements": {"R1": ["authorization"]}}
        self.write(self.cfg, self.config)
        self.call("transition", "F", "R1", "in_progress", "--kind", "general", rc=2)
        self.begin()
        self.submit(dict(status="NOT_APPLICABLE", tool="security", reason="why", approved_by="owner"))
        self.submit(dict(status="RISK_ACCEPTED", tool="security", reason="why", approved_by="owner", expires="2099-01-01"))

    def test_failed_check(self):
        self.config["tools"]["security"]["argv"] = [sys.executable, "-c", "raise SystemExit(1)"]
        self.write(self.cfg, self.config)
        self.begin()
        self.assertFalse(self.submit({"status": "PASS", "tool": "security"}, 1)["passed"])
        self.assertEqual(json.loads((self.f / "STATE.json").read_text())["requirements"]["R1"]["status"], "implemented")


class PackTests(Project):
    def test_packs(self):
        stacks = ["node-express", "postgresql", "redis", "wasp", "supabase", "python-fastapi"]
        for name in stacks:
            self.run_cli(INSTALL, "update", ".", "--stack", name)
        self.run_cli(INSTALL, "update", ".")
        self.assertEqual(json.loads(self.cfg.read_text()), self.config)
        for name in stacks:
            result = self.call("context", "--skill", name + "-security")["manifest"]
            self.assertIn("security", result["skills"])
            self.assertTrue(result["controls"])
        self.call("index", "--check")

    def test_missing_external_tool(self):
        self.config["tools"]["security"]["argv"] = ["nonexistent-check-fixture"]
        self.write(self.cfg, self.config)
        self.assertEqual(self.call("tool", "security", "--trust-project-tools", rc=1)["status"], "unavailable")
