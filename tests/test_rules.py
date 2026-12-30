from test_release import Project, INSTALL


class RuleTests(Project):
    def setUp(self):
        super().setUp()
        self.doc = self.f.parents[1] / "BUSINESS_RULES.md"
        self.doc.write_text("# Rules\n## BR-A-001\nRevision: 1\nStatus: approved\nRisk: high\nFirst\n"
                            "## BR-B-001\nRevision: 2\nStatus: approved\nRisk: low\nSecond\n")
        (self.f / "SPEC.md").write_text("## R1\nBusiness-Rules: BR-A-001\n## R2\nBusiness-Rules: BR-B-001\n")

    def test_selection_and_upgrade(self):
        original = self.doc.read_bytes()
        self.run_cli(INSTALL, "update", ".")
        self.assertEqual(original, self.doc.read_bytes())
        self.assertEqual(self.call("rules", "validate")["links"], 2)
        self.assertEqual(self.call("rules", "impact", "--rule", "BR-B-001")["affected"], ["F/R2"])
        out = self.call("context", "--feature", "F", "--requirement", "R1", "--phase", "verification", "--emit")
        self.assertNotIn("BR-B-001", str(out))
        self.assertIn("First", str(out))
        self.assertEqual(self.call("rules", "coverage")["without_current_receipt"], ["BR-A-001", "BR-B-001"])

    def test_invalid(self):
        raw = self.doc.read_text()
        for txt in (raw + raw, raw.replace("approved", "draft"), raw.replace("BR-A", "BR-C"),
                    raw.replace("Revision: 1", "Revision: 0")):
            self.doc.write_text(txt)
            self.call("rules", "validate", rc=2)
        self.doc.unlink()
        self.call("context", "--feature", "F", "--requirement", "R1", rc=2)

    def test_gate_and_stale(self):
        rule = self.call("context", "--feature", "F", "--requirement", "R1")["manifest"]["business_rules"]["BR-A-001"]
        gate = ("verify", "F", "R1", "--trust-project-tools")
        self.call("transition", "F", "R1", "in_progress")
        self.call("transition", "F", "R1", "implemented")
        self.call(*gate, rc=2)
        path = self.f / "verification/R1.json"
        row = dict(sha256=rule["sha256"], verdict="PASS", expected="4", observed="4", command="python check.py",
                   interface="CLI", boundary="zero", implementer="A", reviewer="a", independent_check="manual")
        self.write(path, {"BR-A-001": row})
        self.call(*gate, rc=2)
        row["reviewer"] = "B"
        self.write(path, {"BR-A-001": row})
        self.call(*gate)
        self.call(*gate, "--recheck")
        self.call("audit", "--strict", "--fresh")
        self.doc.write_text(self.doc.read_text().replace("Second", "other"))
        self.call("rules", "stale")
        self.doc.write_text(self.doc.read_text().replace("First", "changed"))
        self.assertEqual(self.call("rules", "stale", rc=1)["stale"], ["F/R1"])
        self.call(*gate, "--recheck", rc=2)
        self.call("audit", "--strict")
        self.call("audit", "--strict", "--fresh", rc=1)
