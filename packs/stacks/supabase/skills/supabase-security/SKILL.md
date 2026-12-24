---
name: supabase-security
description: Review Supabase databases, storage and exposed schemas. Use for security-sensitive changes on this stack.
requires: security
---

# supabase

Check grants and enable RLS on every exposed table. Review USING and WITH CHECK for every operation. Keep privileged keys server-only. Test anonymous, authenticated and cross-tenant access with real policies, including storage.

Link the relevant controls to checks in the consuming project. Confirm the deployed version and configuration before relying on defaults.
