---
name: spec-lifecycle
description: Creates and maintains project feature specifications, implementation plans, executable tasks, requirement status, traceability and reconciliation. Use for substantial new features, multi-step changes, persisted requirements, progress tracking, or when determining what is implemented, verified, blocked, or next.
---


# Spec Lifecycle

Use persistent Specs to preserve project truth across sessions without loading the full project context.

## Feature artifacts

For a substantial feature create:

```text
.agents/specs/features/<FEATURE-ID>/
├── SPEC.md
├── PLAN.md
├── TASKS.md
└── STATE.json
```

Use the templates in `assets/`. The project Specs directory starts empty.

## Lifecycle

1. **Specify** — write intent, scope, non-goals, stable requirement IDs and measurable acceptance criteria.
2. **Clarify** — invoke `requirements-discovery` for consequential unresolved decisions.
3. **Plan** — map architecture, data/API changes, migrations, risks, test strategy and rollout.
4. **Task** — split the plan into executable tasks linked to requirement IDs and required test evidence.
5. **Implement** — update requirement/task state as evidence changes.
6. **Verify** — move requirements to `verified` only after acceptance and required checks pass.
7. **Reconcile** — compare Spec, Plan, Tasks, State, implementation and tests; repair drift.
8. **Index** — run `scripts/spec_status.py` to regenerate `.agents/specs/INDEX.md` when feature state exists.

## Requirement state

Normal path:

`not_started -> in_progress -> implemented -> verified`

Side states: `blocked`, `deferred`, `cancelled`.

Do not skip directly to `verified` without evidence.

## Traceability

Every implementation task should map to at least one requirement. Every requirement should have acceptance criteria and, when implemented, evidence. Avoid tasks that exist only because a plan section mentioned them without a requirement/risk rationale.

## Reconciliation checks

Look for:

- missing or duplicate requirement/task IDs;
- requirements without tasks where work is required;
- tasks not linked to requirements;
- `verified` requirements with absent evidence;
- state inconsistent with code/tests;
- acceptance criteria not covered by verification;
- outdated blockers, waivers or plan assumptions.

## Deterministic status

Run:

```bash
python .agents/skills/spec-lifecycle/scripts/spec_status.py .
```

The script reads `STATE.json` files and writes the generated `INDEX.md`. Do not hand-edit generated progress values.

## Executable Harness (when installed and adopted)

Use the harness context/transition/verify/audit commands described in `.agents/harness/README.md`. Preserve stable requirement IDs and task links. Configure actual acceptance checks per requirement; never bypass a failed gate by editing state or receipts. After transitions, regenerate the existing index. Existing legacy evidence stays readable and can be reverified via an explicit return to in_progress.

## Project rules
Use product-discovery/assets/PRODUCT.template.md and assets/BUSINESS_RULES.template.md only when adopting them.
Preserve existing project documents. Capture objective, authorized sources, scope,
constraints, measurable acceptance, required evidence and stop conditions.
Keep shared behavior in BUSINESS_RULES.md. Under each exact ## requirement ID add one
Business-Rules: line of space-separated approved IDs. Run rules validate and rules impact
before a rule change. Reconcile affected tasks and tests, reopen affected verified
requirements through the CLI and run rules stale after verification.

For READINESS.json projects, merge assets/READY.template.md under each requirement.
Use one Objective and space-separated Journey IDs. Use No-UI or No-Rules with a
specific reason for inapplicable links. Keep decision records and contracts in
their canonical documents. Check readiness with feature and requirement scope.
