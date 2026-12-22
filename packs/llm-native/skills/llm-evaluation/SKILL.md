---
name: llm-evaluation
description: Evaluate LLM-native systems with behavioral datasets, deterministic contracts, retrieval metrics and risk-based regression gates. Use when verifying AI features.
---

# LLM evaluation

- Define task-level success, acceptance criteria, baseline and failure categories before implementation.
- Evaluate deterministic business invariants with unit, contract, E2E and mutation tests; isolate model/network via test doubles.
- Evaluate stochastic behavior with representative fixtures, adversarial cases, repeated trials and uncertainty-aware thresholds.
- Measure grounding, citation correctness, tool success, privacy, safety, latency and cost as relevant.
- Calibrate automated judges against human review; avoid assuming a single score proves quality.
- Version datasets, model/config and thresholds; run regressions in CI and monitor production drift.
