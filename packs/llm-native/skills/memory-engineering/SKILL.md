---
name: memory-engineering
description: Design short and long-term memory, retention, retrieval, isolation and versioning. Use for persistent agent context or session continuity.
---

# Memory engineering

- Separate transient session state, durable user preferences, project/domain truth and execution artifacts.
- Make write/read admission and retrieval explicit; distinguish remembered facts from hypotheses and untrusted content.
- Apply tenant isolation, deletion/retention, encryption, relevance filtering, freshness and versioning.
- Record which memory identifiers/versions influenced a response; prevent cross-session contamination.
- Provide safe fallback when memory is unavailable or stale; do not silently treat cached memories as current.
- Evaluate continuity, retrieval relevance, staleness, privacy and reproducibility.
