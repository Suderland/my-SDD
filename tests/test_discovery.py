from test_release import Project


class DiscoveryTests(Project):
    def choose(self, *args):
        return self.call("context", *args)["manifest"]

    def test_automatic(self):
        for level, mode in [("none", "direct"), ("focused", "clarify"), ("broad", "grill-me")]:
            for kind in ("bugfix", "new_feature"):
                m = self.choose("--kind", kind, "--uncertainty", level)
                self.assertEqual(m["discovery_mode"], mode)
                self.assertEqual("requirements-discovery" in m["skills"], mode != "direct")
        self.assertEqual(self.choose("--task", "corrigir bug")["discovery_mode"], "direct")
        self.assertEqual(self.choose("--kind", "new_feature")["discovery_mode"], "clarify")

    def test_override_and_budget(self):
        opts = ("--kind", "new_feature", "--uncertainty", "broad")
        direct = self.choose(*opts, "--mode", "direct")
        deep = self.choose(*opts)
        self.assertNotIn("requirements-discovery", direct["skills"])
        self.assertLess(direct["estimated_tokens"], deep["estimated_tokens"])
        self.call("context", *opts, "--budget", "1", rc=2)
        self.call("context", "--mode", "bad", rc=2)

    def test_prompt_and_privacy(self):
        task = "/grill-me corrigir bug de login SAMPLE_PRIVATE_TASK"
        deep = self.choose("--task", task, "--phase", "implementation")
        self.assertEqual(deep["kind"], "bugfix")
        self.assertEqual(deep["discovery_mode"], "grill-me")
        self.assertIn("requirements-discovery", deep["skills"])
        direct = self.choose("--task", task, "--mode", "direct")
        self.assertEqual(deep["controls"], direct["controls"])
        self.assertIn("authentication", direct["controls"])
        self.assertIn("security", direct["skills"])
        self.assertNotIn("SAMPLE_PRIVATE_TASK", str(deep))
        self.call("transition", "F", "R1", "in_progress", "--task", task, "--mode", "direct", rc=2)

    def test_transition(self):
        opts = ("--kind", "bugfix", "--mode", "grill-me")
        m = self.choose("--feature", "F", "--requirement", "R1", *opts)
        self.call("transition", "F", "R1", "in_progress", *opts)
        import json
        workflow = json.loads((self.f / "STATE.json").read_text())["requirements"]["R1"]["workflow"]
        self.assertEqual(workflow["context_id"], m["id"])
        self.assertEqual(workflow["discovery_mode"], "grill-me")
