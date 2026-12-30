# Verification record

Save a JSON object at features/<feature>/verification/<requirement>.json under .agents/specs.
Use one entry per linked ID. Copy sha256 from context manifest.business_rules.
Replace all examples with actual observations. Exclude secrets and personal data.

```json
{
  "BR-AREA-001": {
    "sha256": "<rule digest>",
    "verdict": "PASS",
    "interface": "<public interface>",
    "command": "<reproduction>",
    "expected": "<independent expectation>",
    "observed": "<actual result>",
    "boundary": "<negative scenario and observation>"
  }
}
```

High and critical risk require implementer, reviewer and independent_check strings.
Critical also requires human_approval. Use review references, never credentials.
Record failures, blockers, skipped checks, cleanup and residual risk in the delivery report.
