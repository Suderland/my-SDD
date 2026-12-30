import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Profiles(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.target = Path(temp.name) / "app"

    def install(self, *args, cmd="init", success=True):
        result = subprocess.run([sys.executable, ROOT / "scripts/my_sdd.py", cmd, self.target, *args],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        if success:
            return json.loads((self.target / ".my-sdd.json").read_text())

    def call(self, *args):
        return json.loads(subprocess.check_output(
            [sys.executable, ".agents/harness/harness.py", *args], cwd=self.target, text=True))

    def context(self, task, *args, phase="implementation"):
        return self.call("context", "--task", task, "--phase", phase, "--emit", *args)

    def test_api_migration(self):
        self.install("--backend", "--stack", "node-express", "--stack", "postgresql")
        self.call("start")
        task = "Implementar API de pedidos"
        legacy = self.context(task, "--skill", "backend-development")["manifest"]
        spec = self.target / ".agents/specs/PRODUCT.md"
        spec.write_text("preservar")
        self.install("--profile", "backend", cmd="update")
        current = self.context(task)
        result = current["manifest"]
        for key in ("skills", "controls"):
            self.assertEqual(legacy[key], result[key])
        self.assertIn("security", result["skills"])
        self.assertIn("backend-development", result["skills"])
        self.assertLess(result["estimated_tokens"], legacy["estimated_tokens"])
        self.assertNotRegex(json.dumps(current).lower(), r"frontend|design-engineering|accessibility|browser|prototype|\bui\b|\bux\b")
        self.assertFalse((self.target / ".agents/skills/frontend-development").exists())
        filtered = self.context("Implementar filtragem na API")["manifest"]
        self.assertEqual(filtered["kind"], "new_feature")
        self.assertEqual(spec.read_text(), "preservar")
        self.assertEqual(self.install(cmd="update")["profiles"], ["backend"])
        self.assertNotIn("backend-development", self.context(task, phase="discovery")["manifest"]["skills"])

    def test_specialties(self):
        for profile, task, skill in [
            ("frontend", "Implementar tela", "frontend-development"),
            ("fullstack", "Implementar endpoint e tela", "backend-development"),
            ("data", "Implementar ETL", "data-engineering"),
            ("automation", "Implementar workflow n8n", "workflow-automation"),
            ("ai", "Implementar RAG", "rag-engineering"),
        ]:
            with self.subTest(profile=profile):
                self.target = self.target.parent / profile
                self.install("--profile", profile)
                skills = self.context(task)["manifest"]["skills"]
                self.assertIn(skill, skills)
                if profile == "fullstack":
                    self.assertIn("frontend-development", skills)
                    self.assertIn("/prototype", (self.target / "AGENTS.md").read_text())

    def test_combined(self):
        self.install("--profile", "backend", "--profile", "ai")
        result = self.context("Implementar API")["manifest"]
        self.assertEqual(result["profiles"], ["ai", "backend"])
        self.assertNotIn("rag-engineering", result["skills"])
        self.assertIn("backend-development", result["skills"])
        mixed = self.context("Implementar API com RAG")["manifest"]["skills"]
        self.assertIn("backend-development", mixed)
        self.assertIn("rag-engineering", mixed)

    def test_minimal_and_local_edits(self):
        self.install("--profile", "minimal", "--profile", "data", success=False)
        self.install("--profile", "minimal")
        self.assertEqual(len(list(self.target.glob(".agents/skills/*/SKILL.md"))), 14)
        self.install("--profile", "backend", cmd="update")
        contract = self.target / "AGENTS.md"
        contract.write_text("local")
        self.install("--profile", "frontend", cmd="update", success=False)
        self.assertEqual(contract.read_text(), "local")
        self.install("--profile", "frontend", "--force", cmd="update")
        self.assertIn("/prototype", contract.read_text())
        self.assertEqual(next(self.target.glob(".agents/.my-sdd-backups/*/AGENTS.md")).read_text(), "local")
