---
name: adaptive-execution
description: Design measured, bounded runtime adaptation, model routing, fallback and budget-aware replanning. Use when the workflow changes with outcomes or uncertainty.
---

# Adaptive execution

- Define permitted adaptation, termination criteria and maximum retries/model calls, time and cost.
- Route by measured suitability, availability and cost; do not silently downgrade security or acceptance requirements.
- Replan only after validated failure/context change, retaining checkpoints and explicit failure causes.
- Prefer deterministic fallback or safe abstention when confidence/evidence is insufficient.
- Measure recovery rate, performance, cost, policy adherence and oscillation/termination.
