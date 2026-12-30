---
name: testing
description: Use TDD, risk-based tests and verification evidence for production changes, defects, contracts and test reviews.
---

# Testing

## Mandatory baseline

Require unit tests for deterministic project logic, E2E for critical public flows
and mutation testing for meaningful owned logic. Waive only structurally inapplicable
categories with a reason in Specs or configuration. Missing tooling, time or tests
never justify a waiver.

Use Red -> Green -> Refactor. Apply references/new-behavior.md for features and
references/bug-fix.md for defects, both for mixed work. Verify reused methods,
existing callers, domain boundaries and negative cases.

## Additional layers

Choose the lowest reliable layer. Add integration at infrastructure boundaries,
contract tests for independently consumed interfaces, properties for invariants
and parsers, and regression tests for defects. Add load/resilience/security/accessibility/migration/compatibility
checks according to risk and Specs. Avoid duplicate assertions across layers.
Exercise assembled E2E via browser, HTTP API, CLI or events. Prefer real dependencies,
then maintained fakes and stubs. Mock interactions only when contractual.

## Mutation

Target policy, authorization, validation, calculations, state transitions and parsers.
Test affected modules in large PRs and schedule broader runs. Investigate survivors,
justify exclusions and avoid meaningless assertions. Coverage is diagnostic.
Thresholds belong in Specs or CI. Prefer branch coverage for complex decisions.

## Completion evidence

Consult references/ for unit, integration, contract, E2E, mutation, property tests
and quality gates as needed. Report changed tests, executed commands, results,
mutation outcomes, waivers and residual risk. Never claim unexecuted tests passed.
