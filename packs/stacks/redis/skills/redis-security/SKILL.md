---
name: redis-security
description: Review Redis and Upstash quotas, locks or caches. Use for security-sensitive changes on this stack.
requires: security
---

# redis

Scope ACLs and key prefixes by environment and tenant. Use TLS, expiry and atomic counters. Specify outage policy and safe retries. Verify cross-instance contention, TTL and stale cache after permission changes. Never put credentials in key names.

Link the relevant controls to checks in the consuming project. Confirm the deployed version and configuration before relying on defaults.
