# MYSDD-002 — Executable engineering harness and LLM-native pack

## Intent
Keep the reusable Skills/project Specs separation while enforcing observable engineering checks through a portable development harness.

## Requirements
### REQ-HARNESS-001 — Context routing
Route explicit or inferred task types to installed Skills; include root contract, relevant Specs and explicitly requested references. Enforce an estimated context budget without silently dropping required input. Record a versioned manifest and cache metadata without storing prompts.

### REQ-HARNESS-002 — Controlled execution
Expose a provider-independent CLI with a declared workflow, trusted tool registry, input validation, timeouts, approval declarations on risky actions, and structured metadata-only telemetry. No shell interpolation, arbitrary model-supplied commands, or automatic external actions.

### REQ-HARNESS-003 — Evidence gate
Validate feature artifacts, requirement linkage and lifecycle transitions. Gate verified status on explicit requirement-specific acceptance checks, required test categories/justified waivers, successful commands, unchanged source snapshot and durable receipts. Audit legacy and harness receipts without pretending local files are tamper-proof.

### REQ-HARNESS-004 — Compatibility
Keep init/update/status and prior pack flags working. Add optional LLM-native pack; retain installed packs and all project Specs, protect locally edited managed files and back up legacy managed files on migration.

### REQ-HARNESS-005 — LLM-native engineering
Add dedicated guidance for all eight taxonomy dimensions, evaluation, and a minimal opt-in implementation starter for runtime orchestration distinct from the engineering harness.

## Non-goals
No vendor API credentials, automatic cloud deployment, model inference, universal sandbox, production-grade runtime or automatic integration of the starter into an arbitrary product.
