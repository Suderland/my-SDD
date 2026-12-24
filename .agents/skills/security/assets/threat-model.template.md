# Threat model
Describe data flows, entry points, actors, assets and trust boundaries.
| Threat | Impact | Control | Failure behavior | Test | Owner | Residual risk |
|---|---|---|---|---|---|---|
| Cross-tenant access | Disclosure | authorization | Deny | tenant_tests | Service owner | Review shared exports |
