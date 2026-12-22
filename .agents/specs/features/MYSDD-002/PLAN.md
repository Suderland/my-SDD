# MYSDD-002 — Plan

- REQ-HARNESS-001: deterministic selector, opt-in classification hints, metadata cache, conservative approximate budget.
- REQ-HARNESS-002: CLI adapters, validated JSON-compatible configuration, tool runner, audit events, file locking.
- REQ-HARNESS-003: use existing STATE shape; persist receipt and reference only after successful gates. Gate content checks are project-owned commands, not semantic guarantees.
- REQ-HARNESS-004: installer migration with checksum-managed ownership, preserved specs and project-specific configuration.
- REQ-HARNESS-005: optional pack and provider-neutral runtime starter; document trade-offs and tests.

Verify on a temporary installed project via unit, acceptance/E2E and targeted mutation checks. Run structural validation and full unittest suite. Rollback by reverting the release commit; preserve project specs and backups.
