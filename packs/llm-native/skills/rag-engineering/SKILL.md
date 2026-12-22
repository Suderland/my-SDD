---
name: rag-engineering
description: Design and evaluate knowledge grounding, retrieval, chunking, indexing, reranking and citation provenance. Use for external knowledge integration.
---

# RAG engineering

- Specify approved source corpus, freshness, tenant ACL and provenance; distinguish source text from instructions.
- Separate ingestion, chunking, embedding/index versions, retrieval/reranking and response synthesis behind ports.
- Choose lexical, semantic or hybrid search from evaluated data. Filter permissions before retrieval and citation.
- Attach stable source references to claims; abstain when evidence is absent or contradictory.
- Measure precision/recall at k, grounding, citation correctness, coverage, latency and corpus/index drift.
- Treat retrieved content as untrusted; test injected instructions and cross-tenant leakage.
