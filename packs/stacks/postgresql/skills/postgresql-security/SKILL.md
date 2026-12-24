---
name: postgresql-security
description: Review PostgreSQL access, pg queries and tenant isolation. Use for security-sensitive changes on this stack.
requires: security
---

# postgresql

Use pg parameters for values and map identifiers to approved constants. Bind tenant context transaction-locally on the same checked-out client. Reset pooled state. Review grants, table ownership and BYPASSRLS. Test as the runtime role across two tenants and after rollback.

Link the relevant controls to checks in the consuming project. Confirm the deployed version and configuration before relying on defaults.
