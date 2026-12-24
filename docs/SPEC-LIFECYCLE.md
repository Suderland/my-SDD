# Spec Lifecycle

Substantial features use a four-artifact model:

```text
SPEC.md  -> normative WHAT and acceptance criteria
PLAN.md  -> implementation HOW and trade-offs
TASKS.md -> executable work mapped to requirements/tests
STATE.json -> machine-readable current progress and evidence
```

## Requirement IDs

Use stable identifiers such as `REQ-AUTH-001`. Never renumber or reuse an ID after it has been referenced.

## States

Normal path:

`not_started -> in_progress -> implemented -> verified`

Side states:

- `blocked`
- `deferred`
- `cancelled`

`implemented` means the implementation appears to exist. `verified` means acceptance criteria and required verification evidence have been established.

## Feature layout

```text
.agents/specs/
├── INDEX.md                # generated summary once first feature exists
└── features/
    └── AUTH-001/
        ├── SPEC.md
        ├── PLAN.md
        ├── TASKS.md
        └── STATE.json
```

The project begins with `.agents/specs/` empty. `INDEX.md` is generated only after feature state exists.

## Reconciliation

A reconciliation pass checks for:

- requirements without tasks;
- tasks without requirement linkage;
- `verified` requirements without evidence;
- implementation completed while state is stale;
- tests that do not prove acceptance criteria;
- plan/spec contradictions;
- stale blockers or waivers.

## Executable quality gate

The Development Harness keeps this state shape. Start an explicit workflow, mark implementation, then run the required tests and requirement-specific acceptance checks; a successful gate writes a versioned receipt under feature evidence/ and transitions to verified. The index is regenerated after successful state changes. `audit --strict` rejects legacy evidence; `--fresh` additionally compares historical receipts to current source (use only when appropriate). See the installed Harness README.

## Scoped work

Use exact level-two requirement IDs in SPEC, PLAN and TASKS. Place shared constraints before scoped headings. Pass the requirement, task and controls to context selection. Carry task and controls into the in_progress transition. After changing scope, check the [review policy](../.agents/harness/README.md) and regenerate catalogs with `python .agents/harness/harness.py index`.
