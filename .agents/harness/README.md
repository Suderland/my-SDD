# Development Harness quick reference

Run from your project root. Python 3.10+; no external libraries.

- Discover context: `python .agents/harness/harness.py context --kind new_feature --feature AUTH-001 --spec BUSINESS_RULES.md --emit`.
- Use `--skill` and `--reference skill:references/name.md` only when needed. Omit `--emit` for a metadata manifest. `--task` provides a local, best-effort classification hint; ambiguous tasks use general and agents should select the proper kind explicitly.
- Configure project-owned `.agents/specs/HARNESS.json` (optional; never overwritten). Defaults use JSON-compatible YAML, parsed with the Python standard library. Do not use YAML-only syntax in them.
- Start: `python .agents/harness/harness.py transition AUTH-001 REQ-AUTH-001 in_progress --kind new_feature`.
- Mark code implemented: `python .agents/harness/harness.py transition AUTH-001 REQ-AUTH-001 implemented`.
- Verify: `python .agents/harness/harness.py verify AUTH-001 REQ-AUTH-001 --trust-project-tools`.
- Audit: `python .agents/harness/harness.py audit` (add `--strict` to reject legacy receipts; `--fresh` only when historical receipts should match today's source snapshot).

Example HARNESS.json (replace every command with a genuine project-owned test, select exact relevant checks; placeholders do not pass automatically):

```json
{
  "context": {"budget_tokens": 16000},
  "source_paths": ["src", "tests", ".agents/specs"],
  "tools": {
    "unit": {"argv": ["python", "-m", "unittest", "discover", "-s", "tests"], "category": "unit"},
    "e2e": {"argv": ["python", "tests/e2e.py"], "category": "e2e"},
    "mutation": {"argv": ["python", "tests/mutation.py"], "category": "mutation"},
    "auth_acceptance": {"argv": ["python", "tests/auth_acceptance.py"], "category": "acceptance"}
  },
  "acceptance": {"REQ-AUTH-001": ["auth_acceptance"]},
  "additional_required_categories": []
}
```

Project tests must genuinely test the declared behavior. Tools run as argv (no shell), in project root, with a timeout. They are trusted code, not sandboxed; review dependencies and configuration before declaring trust. Declared write/external tools require `--approved` on `tool` invocations and are forbidden in quality gates. Approval flags record a declaration, not authenticated identity.

Required test categories are unit, e2e and mutation; genuinely inapplicable categories need an explicit state `test_waivers` entry with nonempty `reason` and `approved_by`. Requirement-specific acceptance commands are always required. Gate commands must return nonzero on failure; output is not captured in persistent logs. Re-run failing commands manually for diagnostics.

Commit durable `features/<ID>/evidence/*.json` and STATE.json as appropriate. Add `.agents/.harness-state/` and `.agents/.my-sdd-backups/` to project gitignore (volatile metadata and backups; installer does not edit your gitignore).

The token estimator is approximate (UTF-8 bytes/3 with framing overhead), not a model tokenizer. Source fingerprints cover explicit source_paths (default entire project except common generated/volatile paths, secrets named .env*, and symlinked directories). The root contract, Specs and installed Harness are always included. Include relevant source, tests and other configuration. Reduce scope for large repositories; review exclusions. A receipt proves recorded command results and source consistency, not semantic completeness or cryptographic attestation. A coding agent with unrestricted filesystem/shell access can bypass or forge local controls; enforce review, protected CI, isolated execution and trusted policies externally. The CLI never controls other agents' tool interfaces automatically.
