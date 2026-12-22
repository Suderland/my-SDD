---
name: tool-integration
description: Design typed, permission-controlled tool APIs, MCP adapters, retries, idempotency and execution contracts. Use for LLM tool calling and external actions.
---

# Tool integration

- Define allowlisted tools, typed input/output contracts, auth scope, data classification and read/write/external effect.
- Validate inputs before any invocation and validate outputs before model consumption. No free-form shell or arbitrary destinations.
- Require human approval for consequential side effects; enforce policy server-side, not just in prompts.
- Use timeouts, bounded retries only for safe/idempotent actions, idempotency keys and compensations for writes.
- Prefer stable ports; use MCP or another protocol only where interoperability helps.
- Measure success, recovery, unauthorized attempts, latency and side-effect duplication.
