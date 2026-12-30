from test_reuse import Project


class GuardTests(Project):
    def test_state(self):
        args = ("context", "--session", "a", "--task", "Implementar API testeConfidencial")
        self.cli(*args)
        first = self.cli(*args, "--emit")
        self.assertTrue(first["documents"])
        self.assertFalse(self.cli(*args, "--emit")["documents"])
        self.assertTrue(self.cli(*args, "--emit", "--session", "b")["documents"])
        contract = self.root / "AGENTS.md"
        contract.write_text(contract.read_text() + "conteudoPrivado")
        diff = self.cli(*args, "--emit")
        self.assertEqual([d["path"] for d in diff["documents"]], ["AGENTS.md"])
        self.assertEqual(diff["manifest"]["controls"], first["manifest"]["controls"])
        for p in (self.root / ".agents/.harness-state").rglob("*"):
            if p.is_file():
                self.assertNotRegex(p.read_text(), "testeConfidencial|conteudoPrivado")
        self.cli("tokens", "reset", "--session", "a")
        self.assertTrue(self.cli(*args, "--emit")["documents"])

    def test_paths(self):
        (self.root / "ok.py").write_text("print(1)\n")
        (self.root / "link.py").symlink_to(self.root / "ok.py")
        for bad in ("../ok.py:1-1", "link.py:1-1", ".env:1-2", "ok.py:0-1", "ok.py:1-202",
                    "ok.py:1-2", ".agents/harness/common.py:1-2"):
            self.cli("context", "--source", bad, "--emit", error=True)
        self.cli("context", "--session", "../a", error=True)
        self.cli("context", "--budget", "10", "--session", "s", "--emit", error=True)
        self.assertTrue(self.cli("context", "--session", "s", "--emit")["documents"])

    def test_advisory(self):
        m = self.cli("context", "--task", "Implementar API", "--complexity", "small")["manifest"]
        self.assertTrue(m["over_target"])
        self.assertIn("security", m["skills"])
        self.assertIn("authorization", m["controls"])
