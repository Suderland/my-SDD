import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "scripts/my_sdd.py"


class UpgradeTests(unittest.TestCase):
    def test_migrate_legacy_then_add_pack_and_protect_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            specs = root / ".agents/specs"
            specs.mkdir(parents=True)
            (root / "AGENTS.md").write_text("legacy local contract")
            (specs / "HARNESS.json").write_text('{"context": {"budget_tokens": 12000}}')
            (root / ".my-sdd.json").write_text(json.dumps({"version": "0.1.0", "packs": {"backend": True, "frontend": False}}))
            def run(*args):
                return subprocess.run([sys.executable, str(CLI), *args], capture_output=True, text=True)
            self.assertEqual(run("update", str(root), "--llm-native").returncode, 0)
            lock = json.loads((root / ".my-sdd.json").read_text())
            self.assertTrue(lock["packs"]["backend"])
            self.assertTrue(lock["packs"]["llm_native"])
            self.assertIn(".agents/harness/harness.py", lock["file_hashes"])
            self.assertTrue((root / ".agents/skills/agent-orchestration/assets/runtime_harness.py").is_file())
            route = subprocess.run([sys.executable, str(root / ".agents/harness/harness.py"), "--root", str(root), "context", "--kind", "rag"], capture_output=True, text=True)
            self.assertEqual(route.returncode, 0, route.stderr)
            self.assertIn("rag-engineering", json.loads(route.stdout)["manifest"]["skills"])
            self.assertNotIn("multimodal-engineering", json.loads(route.stdout)["manifest"]["skills"])
            files = list((root / ".agents/.my-sdd-backups").glob("*/AGENTS.md"))
            self.assertEqual(files[0].read_text(), "legacy local contract")
            self.assertEqual((specs / "HARNESS.json").read_text(), '{"context": {"budget_tokens": 12000}}')
            (root / "AGENTS.md").write_text("local edit")
            self.assertNotEqual(run("update", str(root)).returncode, 0)
            self.assertEqual((root / "AGENTS.md").read_text(), "local edit")
            self.assertEqual(run("update", str(root), "--force").returncode, 0)
            self.assertTrue(any(p.read_text() == "local edit" for p in (root / ".agents/.my-sdd-backups").glob("*/AGENTS.md")))
            self.assertTrue(json.loads((root / ".my-sdd.json").read_text())["packs"]["llm_native"])
