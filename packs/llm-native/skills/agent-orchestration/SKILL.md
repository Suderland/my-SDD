---
name: agent-orchestration
description: Design bounded LLM-driven multi-step plans, state machines, tool coordination and agent delegation. Use when model decisions influence execution flow.
---

# Agent orchestration

- Separate model reasoning (proposes a structured plan) from deterministic execution (validates and applies it).
- Choose fixed DAG/state machine for predictable processes; bounded planner-executor loops only where exploratory work pays off.
- Define typed plan and step contracts, termination, budgets, checkpoints, retry/fallback and idempotency.
- Validate every tool action and side effect; stop for approval where required. Do not assume model instructions enforce policy.
- Start with one agent. Add specialized agents only after measuring benefit against coordination cost and failure modes.
- Evaluate task success, termination, latency, token cost, coordination failure, recovery and trace completeness.
- See assets/runtime_harness.py for a small provider-neutral runtime starter (not production middleware).
