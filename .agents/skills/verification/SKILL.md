---
name: verification
description: Performs evidence-based final verification of software changes using plan-validate-execute-verify loops, test/build/static/security checks, diff inspection and requirement reconciliation. Use before declaring material work complete, merging, releasing, migrating or performing risky operations.
---


# Verification

Completion requires observed evidence.

## Workflow

1. Re-read the relevant requirements and acceptance criteria.
2. Identify required verification from the change risk and project policy.
3. Run the narrowest checks that give fast feedback.
4. Fix failures and repeat until clean.
5. Run the broader project-required suite.
6. Review diff and artifacts. Check new methods against existing definitions and callers.
   Cite reuse or justify separation by contract or domain. Test old callers. Reject
   duplicated policy, broken boundaries or weakened controls.
7. Reconcile implementation/tests with Spec state.
8. Report commands/checks actually executed and their outcomes.

## Typical evidence

- formatter/linter/static analysis;
- type checks;
- unit/integration/contract/E2E tests;
- mutation testing;
- build/package;
- migrations/schema verification;
- security/dependency checks;
- manual/visual checks only where automation is unsuitable;
- requirement-to-test traceability.

## Rules

- Never state a check passed if it was not executed.
- Distinguish pre-existing failures from regressions introduced by the change.
- Do not weaken gates to obtain green output.
- When a required check cannot run, report the limitation and residual risk explicitly.

If the project uses the Development Harness, use its evidence gate for persisted requirements and audit receipts in CI. Configure meaningful acceptance commands, not always-passing placeholders. Inspect source scope, existing waivers and checks before declaring trust; a successful receipt is not a substitute for review of the actual acceptance criteria.

## Behavioral verification

1. Default to verification only for audits. Before reading implementation details,
   derive expected outcomes from approved linked rules and acceptance examples.
   Stop on contradictions. Do not change expectations to match the code.
2. Confirm the environment and dependency identities. Use only authorized local or
   test resources. Reuse matching services. Isolate migrations, seeds and writes.
   Track resources and clean up only what you created, even on failure.
3. Exercise the built product at its public boundary. Observe output, persisted state
   and side effects. Use references/VERIFICATION_MATRIX.md as needed. For docs-only
   changes check links and examples instead. Report inapplicable checks with reasons.
4. For high or critical risk obtain an independent check from a distinct reviewer
   deriving expectations before inspecting the implementation. Critical changes also
   require recorded human approval. If unavailable, report BLOCKED.
5. Correct root causes only when authorized. Add a regression test, repeat affected
   checks, then the required suite. Default to two correction cycles. Stop earlier
   if scope, access or business decisions are unresolved.
6. Report PASS, FAIL, BLOCKED or NOT_APPLICABLE per check. Include omissions, residual
   risks, reproduction and cleanup. For linked rules use assets/VERIFICATION_REPORT.md.
   A report is a declaration. Only the Harness can issue a verified receipt.

In projects using readiness, check impacted objectives and journeys before verification.
For UI review the actual flow at narrow and wide widths, keyboard and recovery states.
Compare production behavior to the approved journey. Prototype screenshots alone
cannot establish production acceptance.
