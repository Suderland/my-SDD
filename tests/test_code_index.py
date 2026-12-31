import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / ".agents/harness/harness.py"


class IndexTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve() / "project"
        self.root.mkdir()
        self.api = self.root / "service.py"
        self.api.write_text("# REQ-PRICE-001\nclass Price:\n    def calc(self): return quote()\n")
        (self.root / "test_api.py").write_text("def test_calc(): return Price().calc()\n")

    def cli(self, *args, error=False, data=""):
        p = subprocess.run([sys.executable, str(CLI), "--root", str(self.root), "code-index", *args],
                           input=data, capture_output=True, text=True)
        self.assertEqual(p.returncode, 2 if error else 0, p.stderr)
        if not error:
            return json.loads(p.stdout)

    def test_incremental(self):
        self.assertEqual(self.cli()["parsed"], 2)
        row = self.cli("Price.calc")
        self.assertEqual(row["parsed"], 0)
        self.assertEqual(row["matches"][0]["calls"][0]["status"], "unresolved")
        lib = self.root / "lib.py"
        lib.write_text("def quote(): return 42\ndef mirror(): return 42\n")
        self.assertEqual(self.cli("quote")["parsed"], 1)
        hit = self.cli("quote")["matches"][0]
        self.assertEqual(hit["callers"][0]["name"], "Price.calc")
        self.assertEqual(hit["similar"][0]["name"], "mirror")
        self.assertEqual(self.cli("calc")["matches"][0]["tests"][0]["name"], "test_calc")
        self.assertIn("REQ-PRICE-001", self.cli("Price")["matches"][0]["requirements"])
        lib.write_text("def cost(): return 9\n")
        self.assertFalse(self.cli("quote")["matches"])
        lib.unlink()
        self.assertFalse(self.cli("cost")["matches"])

    def test_ambiguity_and_limits(self):
        self.api.write_text("def a(): return calc()\nclass A:\n def calc(self): pass\nclass B:\n def calc(self): pass\n")
        self.assertEqual(self.cli("a")["matches"][0]["calls"][0]["status"], "ambiguous")
        self.assertTrue(self.cli("calc", "--limit", "1")["truncated"])
        self.cli("../bad", error=True)
        self.cli("calc", "--limit", "0", error=True)

    def test_isolation(self):
        outside = self.root.parent / "outside.py"
        outside.write_text("def leak(): pass")
        (self.root / "alias.py").symlink_to(outside)
        (self.root / ".private.py").write_text("def leak(): pass")
        self.api.write_text("def a(): return 'private-value'")
        self.assertFalse(self.cli("leak")["matches"])
        db = self.root / ".agents/.harness-state/code-index.sqlite"
        self.assertNotIn(b"private-value", db.read_bytes())
        db.unlink()
        db.symlink_to(outside)
        self.cli(error=True)
        self.assertEqual(outside.read_text(), "def leak(): pass")

    def test_unavailable_parser(self):
        # A project-local module must never be imported by the indexer.
        (self.root / "tree_sitter.py").write_text("raise RuntimeError('must not run')")
        (self.root / "lib.ts").write_text("export function cost() {}")
        cmd = [sys.executable, "-I", "-S", "-c",
               "import sys,runpy;sys.path.insert(0,sys.argv.pop(1));runpy.run_path(sys.argv.pop(1),run_name='__main__')",
               str(CLI.parent), str(CLI), "code-index", "calc"]
        info = json.loads(subprocess.check_output(cmd, cwd=self.root))
        self.assertEqual(info["skipped"]["missing_or_incompatible_parser"], 1)
        self.assertEqual(info["matches"][0]["name"], "Price.calc")

    def test_invalidated(self):
        self.cli()
        self.api.write_text("def calc(")
        result = self.cli("calc")
        self.assertEqual(result["skipped"].get("parse_error", 0), 1)
        self.assertEqual(result["matches"], [])

    def test_profile(self):
        app = self.root.parent / "installed"
        subprocess.run([sys.executable, str(CLI.parents[2] / "scripts/my_sdd.py"), "init", str(app),
                        "--profile", "backend"], check=True, capture_output=True)
        self.root = app
        (app / "app.py").write_text("# REQ-PRICE-001\ndef price(): return 42\ndef other(): return 12345\n")
        folder = app / ".agents/specs/features/F1"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "STATE.json").write_text(json.dumps(dict(feature="F1", requirements={"REQ-PRICE-001": {}})))
        (folder / "SPEC.md").write_text("## REQ-PRICE-001")
        cmd = [sys.executable, ".agents/harness/harness.py"]
        subprocess.run(cmd + ["index"], cwd=app, check=True, capture_output=True)
        info = json.loads(subprocess.check_output(cmd + ["code-index", "price"], cwd=app))
        self.assertIn("REQ-PRICE-001", info["specs"])
        args = cmd + ["context", "--symbol", "price", "--emit"]
        out = subprocess.check_output(args, cwd=app, text=True)
        self.assertIn("def price()", out)
        self.assertNotIn("def other()", out)
        (app / "dup.py").write_text("def price(): return 99")
        self.assertEqual(subprocess.run(args, cwd=app, capture_output=True).returncode, 2)

    def test_lsp(self):
        loc = dict(uri=(self.root / "test_api.py").as_uri(),
                   range=dict(start=dict(line=0, character=32)))
        self.assertEqual(self.cli("calc", "--lsp-refs", data=json.dumps([loc]))["references"][0]["line"], 1)
        loc["uri"] = (self.root.parent / "external.py").as_uri()
        self.cli("calc", "--lsp-refs", data=json.dumps([loc]), error=True)

    @unittest.skipUnless(all(importlib.util.find_spec(p) for p in
                             ("tree_sitter", "tree_sitter_typescript", "tree_sitter_javascript")), "optional JS/TS")
    def test_typescript(self):
        (self.root / "api.ts").write_text("export class Service { async execute(){ return this.repo.save(); } }")
        (self.root / "db.js").write_text("export const save = () => 1;")
        (self.root / "db.test.ts").write_text("test('persists', () => save());")
        self.assertEqual(self.cli("save")["matches"][0]["tests"][0]["name"], "test_1")
        self.assertEqual(self.cli("Service.execute")["matches"][0]["calls"][0]["name"], "save")
        self.assertEqual(self.cli("save")["matches"][0]["callers"][0]["name"], "Service.execute")

    def test_qualified_calls_unit(self):
        sys.path.insert(0, str(CLI.parent))
        self.addCleanup(sys.path.pop, 0)
        from code_symbols import extract
        source = b"""import unicodedata as ud
from unicodedata import normalize as norm
def normalize(x): return ud.normalize('NFD', norm('NFD', x))
def plain(ud): return ud.normalize()
"""
        rows = extract(source, "python")
        self.assertEqual(rows[0].calls, {"unicodedata.normalize"})
        self.assertNotIn("unicodedata.normalize", rows[1].calls)

    def test_qualified_calls_integration(self):
        self.api.write_text("""import unicodedata as ud
from local.maths import normalize as clean
def normalize(x): return ud.normalize('NFD', x)
def use(x): return clean(x)
class A:
 def run(self): return self.calc()
 def calc(self): pass
class B:
 def calc(self): pass
""")
        (self.root / "local").mkdir()
        lib = self.root / "local/maths.py"
        lib.write_text("def normalize(x): return x")
        rows = self.cli("normalize")["matches"]
        self.assertEqual([c["name"] for c in rows[0]["callers"]], ["use"])
        self.assertEqual(rows[1]["callers"], [])
        self.assertEqual(rows[1]["calls"], [{"name":"unicodedata.normalize", "status":"unresolved"}])
        self.assertEqual(self.cli("A.calc")["matches"][0]["callers"][0]["name"], "A.run")
        self.assertFalse(self.cli("B.calc")["matches"][0]["callers"])
        self.assertEqual(self.cli("use")["matches"][0]["calls"][0]["status"], "candidate")
        lib.unlink()
        self.assertEqual(self.cli("use")["matches"][0]["calls"][0]["status"], "unresolved")

    def test_language_boundary(self):
        import sqlite3
        sys.path.insert(0, str(CLI.parent))
        self.addCleanup(sys.path.pop, 0)
        from code_index import SCHEMA, insert_file, lookup
        from code_symbols import Symbol
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.row_factory = sqlite3.Row
        db.executescript(SCHEMA)
        for path, name, targets in [("api.py", "normalize", set()), ("ui.js", "view", {"normalize", "render"}),
                                    ("ui.ts", "render", set())]:
            insert_file(db, path, "hash", b"source", [Symbol(name, "function", 1, 1, calls=targets)])
        result = {}
        lookup(db, "normalize", 5, result)
        self.assertEqual(result["matches"][0]["callers"], [])
        lookup(db, "view", 5, result)
        self.assertEqual(result["matches"][0]["calls"], [
            {"name":"normalize", "status":"unresolved"}, {"name":"render", "status":"candidate"}])
