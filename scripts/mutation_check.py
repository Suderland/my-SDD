#!/usr/bin/env python3
"""Targeted mutation testing of core controls (not exhaustive mutation coverage)."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
    ("language-boundary", ".agents/harness/code_index.py", 'else "js:"', 'else "py:"', "test_code_index.IndexTests.test_language_boundary"),
    ("import-origin", ".agents/harness/code_symbols.py", "if target.id in self.imports:", "if False:", "test_code_index.IndexTests.test_qualified_calls_unit"),
    ("method-owner", ".agents/harness/code_symbols.py", 'target.id in ("self", "cls")', "False", "test_code_index.IndexTests.test_qualified_calls_integration"),
    ("index-refresh", ".agents/harness/code_index.py", "previous.pop(path, None) == fingerprint", "previous.pop(path, None) is not None", "test_code_index.IndexTests.test_invalidated"),
    ("index-ambiguity", ".agents/harness/code_index.py", "if count == 1 else", "if count >= 1 else", "test_code_index.IndexTests.test_ambiguity_and_limits"),
    ("risk-signal", ".agents/harness/risk.py", "text = normalized(task)", 'text = ""', "test_release.ContextTests.test_mixed"),
    ("review-expiry", ".agents/harness/review.py", "> datetime.now(timezone.utc).date()", "< datetime.now(timezone.utc).date()", "test_release.ReviewTests.test_expiry"),
    ("required-report", ".agents/harness/review.py", "sorted(rows) == risks", "True", "test_release.ReviewTests.test_incomplete"),
    ("verified-only", ".agents/harness/planning.py", 'if r["status"] == "verified"]', 'if r["status"] in ("verified","implemented")]', "test_planning.PlanningTests.test_progress"),
    ("dependency", ".agents/harness/planning.py", 'and not r["waiting"]]', ']', "test_planning.PlanningTests.test_dependency"),
    ("budget-guard", ".agents/harness/context_loader.py", "if total > limit:", "if False:", "test_harness.HarnessTests.test_context_hash_cache_budget_and_selection"),
    ("failed-gate", ".agents/harness/orchestrator.py", 'all(c["status"] == "passed" for c in checks)', "True", "test_harness.HarnessTests.test_gate_failure_does_not_verify"),
    ("snapshot-drift", ".agents/harness/orchestrator.py", "and before == after and", "and True and", "test_harness.HarnessTests.test_source_mutation_blocks_gate"),
    ("tool-trust", ".agents/harness/orchestrator.py", "if not trusted:\n        raise HarnessError(\"Tool execution", "if False:\n        raise HarnessError(\"Tool execution", "test_harness.HarnessTests.test_untrusted_tool_denied"),
    ("runtime-approval", "packs/llm-native/skills/agent-orchestration/assets/runtime_harness.py", 'if tool.effect != "read" and (self.approve is None or self.approve(step) is not True):', "if False:", "test_runtime_harness.RuntimeTests.test_side_effect_requires_approval_and_not_retried"),
    ("runtime-contract", "packs/llm-native/skills/agent-orchestration/assets/runtime_harness.py", "type(step.arguments[k]) is not typ", "False", "test_runtime_harness.RuntimeTests.test_typed_and_allowed_plan"),
]


def main():
    failures = []
    for name, relative, old, replacement, test in MUTANTS:
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "repo"
            shutil.copytree(ROOT, repo, ignore=shutil.ignore_patterns(".git", "__pycache__", ".harness-state", ".my-sdd-backups"))
            path = repo / relative
            content = path.read_text()
            if content.count(old) != 1:
                failures.append(f"{name}: mutation target not unique")
                continue
            cmd = [sys.executable, "-m", "unittest", test]
            baseline = subprocess.run(cmd, cwd=repo / "tests", capture_output=True, text=True)
            if baseline.returncode != 0:
                failures.append(f"{name}: baseline test failed")
                continue
            path.write_text(content.replace(old, replacement))
            mutant = subprocess.run(cmd, cwd=repo / "tests", capture_output=True, text=True)
            if mutant.returncode == 0 or "FAIL:" not in mutant.stderr:
                failures.append(f"{name}: survived or non-assertion error")
            else:
                print(f"KILLED {name}")
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print(f"All {len(MUTANTS)} targeted mutants killed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
