import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Project(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        script = Path(__file__).resolve().parents[1] / "scripts/my_sdd.py"
        subprocess.run([sys.executable, script, "init", self.root, "--profile", "backend"],
                       check=True, capture_output=True)

    def cli(self, *args, error=False):
        p = subprocess.run([sys.executable, ".agents/harness/harness.py", *args],
                           cwd=self.root, capture_output=True, text=True)
        self.assertEqual(p.returncode, 2 if error else 0, p.stderr)
        if not error:
            return json.loads(p.stdout)


class ReuseTests(Project):
    def test_modes(self):
        for mode in ("off", "lite", "full", "ultra"):
            m = self.cli("context", "--task", f"/ponytail {mode} /plan /direct Implementar API")["manifest"]
            self.assertEqual(m["ponytail"], mode)
            self.assertEqual(m["stage"], "plan")
            self.assertEqual(m["discovery_mode"], "direct")
            self.assertTrue({"architecture", "security", "testing", "verification"} <= set(m["skills"]))
            self.assertEqual("ponytail" in m["skills"], mode in ("full", "ultra"))
        m = self.cli("context", "--task", "/ponytail Refatorar API")["manifest"]
        self.assertTrue({"architecture", "software-design", "testing", "security"} <= set(m["skills"]))
        self.assertIn("ponytail", m["skills"])

    def test_focus(self):
        args = ("context", "--phase", "implementation", "--emit")
        for kind, keep, omit in [("bugfix", "Bug fix", "New behavior"), ("new_feature", "New behavior", "Bug fix")]:
            r = self.cli(*args, "--kind", kind)
            body = " ".join(d["content"] for d in r["documents"] if "testing/" in d["path"])
            for key in ("Mutation", "Mandatory baseline", "Completion evidence", "Red", keep):
                self.assertIn(key, body)
            self.assertNotIn("## " + omit, body)
            full = self.cli(*args, "--kind", kind, "--whole-skills")
            self.assertGreater(full["manifest"]["estimated_tokens"], r["manifest"]["estimated_tokens"])

    def test_search(self):
        (self.root / "orders.py").write_text("def get_total(items):\n    return sum(items)\nget_total([])\n")
        (self.root / "order.ts").write_text("export function getTotal() { return 0 }")
        hits = self.cli("reuse", "getTotal")["matches"]
        self.assertEqual(len(hits), 3)
        self.assertIn("definition", [h["kind"] for h in hits])
        m = self.cli("context", "--source", "orders.py:1-2", "--emit")
        self.assertEqual(m["documents"][-1]["content"], "def get_total(items):\n    return sum(items)\n")

    def test_identical_body(self):
        (self.root / "a.py").write_text("def total(x): return sum(x)\n")
        (self.root / "b.py").write_text("def amount(x):\n    # equivalent\n    return sum(x)\n")
        (self.root / "c.py").write_text("def other(x): return max(x)\n")
        hits = self.cli("reuse", "total", "--same-body")["matches"]
        self.assertEqual([h["path"] for h in hits if h["kind"] == "same-body"], ["b.py"])

    def test_metrics(self):
        args = ("context", "--task", "Implementar API", "--emit", "--session", "s1")
        self.cli(*args)
        self.cli(*args)
        r = self.cli("tokens", "report", "--session", "s1")
        self.assertEqual(r["calls"], 2)
        self.assertEqual(r["saved_pct"], 50)
        self.assertTrue(self.cli("tokens", "hotspots")["documents"])
        bench = self.cli("tokens", "benchmark", "--task", "Implementar API")
        self.assertGreater(bench["saved_pct"], 0)
        self.assertEqual(self.cli("tokens", "report")["calls"], 2)
