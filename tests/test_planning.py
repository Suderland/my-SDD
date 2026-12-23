import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "scripts/my_sdd.py"


class PlanningTests(unittest.TestCase):
    def cmd(self, *args, ok=True):
        p = subprocess.run([sys.executable, *args], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(p.returncode == 0, ok, p.stderr + p.stdout)
        return p.stdout + p.stderr

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.cmd(CLI, "init", ".", "--planning")
        self.doc = self.root / "REQUIREMENTS.md"
        self.board = self.root / "ROADMAP.md"
        self.cfg = self.root / ".agents/specs/roadmap.json"
        self.folder = self.cfg.parent / "features/DEMO"
        self.folder.mkdir(parents=True)
        self.doc.write_text("# Demo\n\n### RF-A\nA1\n### RF-B\nB1\n")
        for name in ("PLAN", "SPEC", "TASKS"):
            (self.folder / (name + ".md")).write_text("A1 TASK-A1\nB1 TASK-B1\n")
        self.state = {"feature":"DEMO","name":"demo","stage":"test","requirements":{
            k:{"status":"not_started","tasks":["TASK-"+k],"evidence":[]} for k in ("A1","B1")}}
        self.plan = {"title":"Demo","sprints":[{"id":"S01","title":"First","phase":"Test","release":"v1"}],
                     "items":[dict(id=k,ref="RF-"+k[0],title=k,priority="P1",points=2,sprint="S01",
                                   depends=[] if k=="A1" else ["A1"]) for k in ("A1","B1")]}
        self.save()

    def save(self):
        self.cfg.write_text(json.dumps(self.plan))
        (self.folder / "STATE.json").write_text(json.dumps(self.state))

    def test_progress(self):
        self.state["requirements"]["A1"]["status"]="implemented"
        self.save()
        self.cmd("scripts/update_roadmap.py")
        self.assertIn("0/2",self.board.read_text(encoding="utf8"))
        self.assertIn("A1",self.cmd("scripts/project.py","next"))
        self.cmd("scripts/project.py","audit")
        self.board.write_text("stale")
        self.cmd("scripts/project.py","audit",ok=False)

    def test_dependency(self):
        self.cmd("scripts/update_roadmap.py")
        self.cmd(".agents/harness/harness.py","transition","DEMO","A1","blocked","--reason","vendor")
        self.assertIn("vendor",self.board.read_text(encoding="utf8"))
        self.assertIn("B1",self.cmd("scripts/project.py","blockers"))
        self.assertNotIn("B1",self.cmd("scripts/project.py","next"))
        self.cmd("scripts/project.py","audit")
        self.cmd(CLI,"update",".")
        self.assertEqual(self.plan,json.loads(self.cfg.read_text()))
        self.assertIn("RF-A",self.doc.read_text())
        self.cmd("scripts/project.py","audit")

    def test_cycle(self):
        self.plan["items"][0]["depends"]=["B1"]
        self.save()
        self.cmd("scripts/update_roadmap.py",ok=False)

    def test_orphan(self):
        self.plan["items"].pop()
        self.save()
        self.cmd("scripts/update_roadmap.py",ok=False)

    def test_invalid_evidence(self):
        self.state["requirements"]["A1"]["status"]="verified"
        self.save()
        self.cmd("scripts/update_roadmap.py",ok=False)

    def test_initial_collision(self):
        other=self.root/"existing"
        other.mkdir()
        (other/"ROADMAP.md").write_text("local")
        self.cmd(CLI,"init",other,"--planning",ok=False)
        self.assertEqual((other/"ROADMAP.md").read_text(),"local")

    def test_score_and_scope(self):
        self.plan["weights"]={"value":75,"risk":25}
        self.plan["items"][0]["scores"]=[5,1]
        self.plan["items"][1]["scores"]=[2,2]
        self.save()
        self.cmd("scripts/update_roadmap.py")
        self.assertIn("4.00/5", self.board.read_text(encoding="utf8"))
        self.plan["items"][0]["scores"]=[6,2]
        self.save()
        self.cmd("scripts/update_roadmap.py",ok=False)

    def test_receipt_releases_next(self):
        self.cmd("scripts/update_roadmap.py")
        harness = ".agents/harness/harness.py"
        settings = {"tools": {k:{"argv":[sys.executable,"scripts/project.py","audit"],"category":k}
                              for k in ["unit","e2e","mutation","acceptance"]},
                    "acceptance":{"A1":["acceptance"]}}
        # Use an isolated check fixture. Nested project commands would take the same lock.
        (self.root/"check.py").write_text("from pathlib import Path\nassert 'A1' in Path('ROADMAP.md').read_text(encoding='utf8')\n")
        for check in settings["tools"].values():
            check["argv"]=[sys.executable,"check.py"]
        (self.cfg.parent/"HARNESS.json").write_text(json.dumps(settings))
        self.cmd(harness,"transition","DEMO","A1","in_progress","--kind","new_feature")
        self.cmd(harness,"transition","DEMO","A1","implemented")
        self.cmd(harness,"verify","DEMO","A1","--trust-project-tools")
        self.assertIn("1/2",self.board.read_text(encoding="utf8"))
        self.assertIn("B1", self.cmd("scripts/project.py","next"))
        self.cmd(harness,"audit","--strict","--fresh")
        self.cmd("scripts/project.py","audit")
