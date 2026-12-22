---
name: context-engineering
description: Engineer context selection, progressive disclosure, structured prompt inputs and multimodal context budgets. Use when context quality, cost or relevance affects model behavior.
---

# Context engineering

- Treat system instructions, project policy, user intent, trusted context and retrieved untrusted data as distinct sources.
- Select only task-relevant evidence, tools and memory; record source identifiers and versions.
- Budget tokens against the actual model tokenizer in production, reserve output/tool space, and fail or clarify when required context will not fit.
- Prefer deterministic routing and explicit metadata before semantic retrieval; use semantic retrieval only where measured.
- Cache versioned context metadata or approved content with invalidation and retention. Do not cache secrets by default.
- Evaluate relevance, context sufficiency, cost, and instruction/data isolation across realistic tasks.
