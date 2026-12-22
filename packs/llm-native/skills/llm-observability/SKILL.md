---
name: llm-observability
description: Instrument model, tool, retrieval, memory and policy interactions with versioned traces, cost and reliability metrics. Use for runtime diagnostics and auditing.
---

# LLM observability

- Use correlation IDs across model requests, plans, tool calls, retrieval, memories and validation results.
- Record model/prompt configuration versions, source and tool identifiers, outcomes, latency, retries, usage and cost where supplied by the provider.
- Do not log hidden reasoning, sensitive prompts or raw tool responses by default. Apply purpose-limited retention and redaction.
- Capture checkpoint and evidence references sufficient for authorized replay; acknowledge stochastic non-reproducibility.
- Alert on error, budget, policy violation and retrieval drift; keep observability resilient when trace sinks fail.
- Track successful task outcome and operational cost, not just model uptime.
