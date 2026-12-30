import json
from test_release import Project, INSTALL


class ProductTests(Project):
    def setUp(self):
        super().setUp()
        self.docs = self.f.parents[1]

    def test_commands(self):
        for stage in ("start-project", "product-discovery", "business-rules", "spec", "plan", "verify", "resume"):
            for order in (f"/{stage} /grill-me", f"/grill-me /{stage}"):
                m = self.call("context", "--task", order + " exemplo")["manifest"]
                self.assertEqual((m["stage"], m["discovery_mode"]), (stage, "grill-me"))
                self.assertIn("requirements-discovery", m["skills"])
        self.call("context", "--task", "/spec /plan escolher", rc=2)
        self.call("context", "--task", "/prototype", rc=2)
        self.call("context", "--task", "/spec /clarify /direct", rc=2)
        self.assertIn("authentication", self.call("context", "--task", "/spec /direct login")["manifest"]["controls"])

    def test_migration(self):
        doc = self.docs / "PRODUCT.md"
        doc.write_text("legacy")
        self.call("start", "--ui", rc=2)
        self.assertFalse((self.docs / "READINESS.json").exists())
        self.run_cli(INSTALL, "update", ".", "--frontend")
        self.call("start", "--ui")
        self.assertEqual(doc.read_text(), "legacy")
        self.assertFalse(self.call("start", "--ui")["created"])
        self.assertIn("design-engineering", self.call("context", "--task", "/prototype")["manifest"]["skills"])
        self.assertTrue((self.docs / "ux/prototypes/index.html").exists())
        self.assertIn("product", self.call("resume")["next_stage"])
        self.call("readiness", rc=1)
        self.call("transition", "F", "R1", "in_progress")

    def test_empty(self):
        self.call("readiness", rc=1)
        self.call("start", "--enforce")
        self.call("transition", "F", "R1", "in_progress", rc=2)
        self.assertFalse((self.docs / "ux").exists())
        self.call("readiness", "spec", "--feature", "F", "--requirement", "R1", rc=1)

    def ready(self):
        import re
        self.run_cli(INSTALL, "update", ".", "--frontend")
        self.call("start", "--ui", "--enforce")
        for file in ("PRODUCT.md", "ux/UX.md", "ux/journeys/J-001.md", "BUSINESS_RULES.md"):
            p = self.docs / file
            s = re.sub("<[^>]+>", "sample", p.read_text())
            p.write_text(s.replace("pending", "approved by Test").replace("Blockers: sample", "Blockers: none")
                         .replace("Status: draft", "Status: approved"))
        source = self.root / ".agents/skills/spec-lifecycle/assets/READY.template.md"
        block = re.sub("<[^>]+>", "sample", source.read_text()).replace("REQ-001", "R1")
        block = block.replace("Blockers: sample", "Blockers: none").replace("Requires: sample", "Requires: none")
        (self.f / "SPEC.md").write_text(block + "\n## R2\nAnother feature\n")
        return ("--feature", "F", "--requirement", "R1")

    def test_end_to_end(self):
        scope = self.ready()
        self.call("readiness", *scope)
        self.call("readiness", rc=1)
        for key in ("OBJ-001", "J-001", "BR-AREA-001"):
            self.assertEqual(self.call("impact", key)["requirements"], ["F/R1"])
        context = self.call("context", *scope, "--emit")
        self.assertIn("ux/journeys/J-001.md", str(context))
        self.call("transition", "F", "R1", "in_progress", "--approved")
        self.call("transition", "F", "R1", "implemented")
        self.assertEqual(self.call("resume", *scope)["next_stage"], "verify")
        row = dict(sha256=context["manifest"]["business_rules"]["BR-AREA-001"]["sha256"],
                   verdict="PASS", interface="cli", expected="4", observed="4", command="check.py", boundary="zero")
        self.write(self.f / "verification/R1.json", {"BR-AREA-001": row})
        self.call("verify", "F", "R1", "--trust-project-tools")
        self.assertEqual(self.call("resume", *scope)["next_stage"], "metrics")
        self.call("audit", "--strict", "--fresh")

    def test_broken_links(self):
        scope = self.ready()
        p = self.docs / "ux/journeys/J-001.md"
        p.write_text(p.read_text().replace("OBJ-001", "OBJ-404"))
        result = self.call("readiness", *scope, rc=1)
        self.assertEqual(result["next_stage"], "ux")
        self.call("transition", "F", "R1", "in_progress", "--approved", rc=2)
        p.write_text(p.read_text().replace("ux/prototypes/index.html", "ux/prototypes/../../../test.html"))
        self.call("readiness", "ux", rc=2)

    def test_slice(self):
        scope = self.ready()
        with (self.docs / "PRODUCT.md").open("a") as f:
            f.write("\n## OBJ-002\nOutcome: private-other-objective\n")
        self.assertNotIn("private-other-objective", str(self.call("context", *scope, "--emit")))

    def test_dependencies_and_gates(self):
        scope = self.ready()
        spec = self.f / "SPEC.md"
        spec.write_text(spec.read_text().replace("Requires: none", "Requires: F/R2"))
        self.call("readiness", "spec", *scope, rc=1)
        spec.write_text(spec.read_text().replace("Requires: F/R2", "Requires: none"))
        self.call("transition", "F", "R1", "in_progress", "--approved")
        product = self.docs / "PRODUCT.md"
        product.write_text(product.read_text().replace("approved by Test", "pending"))
        self.call("transition", "F", "R1", "implemented", rc=2)
        self.call("readiness", "product", rc=1)

    def test_nonvisual_and_optional_rules(self):
        self.ready()
        self.write(self.docs / "READINESS.json", {"ui": False, "enforce": True})
        self.assertEqual(self.call("readiness", "ux")["checks"]["ux"]["status"], "SKIPPED")
        spec = self.f / "SPEC.md"
        spec.write_text(spec.read_text().replace("Journey: J-001", "").replace("Business-Rules: BR-AREA-001", "No-Rules: copy change"))
        self.call("readiness", "--feature", "F", "--requirement", "R1")

    def test_unrelated_draft_and_conflicting_exemption(self):
        scope = self.ready()
        extra = self.docs / "ux/journeys/J-002.md"
        extra.write_text("# J-002\nReview: pending\n")
        self.call("readiness", *scope)
        self.call("readiness", "ux", rc=1)
        spec = self.f / "SPEC.md"
        spec.write_text(spec.read_text().replace("Journey: J-001", "Journey: J-001\nNo-UI: backend"))
        self.call("readiness", "spec", *scope, rc=1)

    def test_design_handoff(self):
        self.run_cli(INSTALL, "update", ".", "--frontend")
        self.call("start", "--ui")
        script = self.root / ".agents/skills/design-engineering/scripts/visual_assets.py"
        data = self.docs / "ux/visual.json"
        self.assertIn("--color-primary: #075c55", self.run_cli(script, "tokens", data))
        self.run_cli(script, "queue", data, rc=2)
        self.write(data, {"tokens": {"a.b": "1px", "a-b": "2px"}, "assets": [
            dict(id="AST-001", brief="teal icon", rights="original", size="512x512", alt="icon", approved=True)]})
        self.run_cli(script, "tokens", data, rc=2)
        self.assertIn("AST-001.png", self.run_cli(script, "queue", data))
