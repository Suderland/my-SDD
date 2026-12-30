---
name: ponytail
description: Check existing methods and contracts before coding or reviewing. Use /ponytail for minimal complete changes without duplicated policy or broken boundaries.
---

# Ponytail

Apply the requested level for this task. Keep all project controls, architectural
decisions and applicable Skills. Never shorten verification to reduce tokens.

1. Define the observable outcome and failure cases. Inspect the affected Specs,
   approved rules, callers, fixtures and public contracts. Check whether behavior
   already exists, a configuration suffices or obsolete logic can be removed.
2. Before introducing any method, run the Harness reuse command with its likely
   name and domain synonyms. For Python add --same-body to find renamed copies. Search by rule ID, responsibility and behavior too.
   Inspect nearby modules, ports, repositories, adapters, dependencies and tests.
   Check omissions, generated interfaces and dynamic calls. Empty results do not
   prove absence. Use scoped searches when an index is incomplete.
3. Compare meaning, units, rounding, null handling, errors, permissions, tenant
   isolation, side effects, transaction ownership, idempotency and concurrency.
   Reuse an equivalent method through its public contract. If responsibility is
   shared, consolidate at its owner with characterization tests for every caller.
   Keep different bounded contexts independent even when implementations look alike.
4. Keep Clean Architecture dependencies pointing inward. Preserve DDD invariants,
   SOLID, substitutability and port contracts. Never import adapters into the domain,
   create a generic helper solely for similar syntax or bypass authorization checks.
   Use architecture and software-design for boundary changes. Prefer suitable native
   operations and installed dependencies before adding code or new dependencies.
5. Use testing for TDD and security for exposed boundaries. Verify affected callers,
   regressions and contracts. Inspect the diff for duplicated policy under new names.
   Report the reused symbol or the concrete reason for separation and residual risk.

Full applies all steps. Ultra also reviews every new dependency, abstraction and public
method against a smaller alternative. Lite uses the contract checklist. Off disables
the extra review only. No mode authorizes deleting code outside scope or waiving gates.
