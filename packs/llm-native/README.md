# LLM-native pack

Install with `--llm-native`. Skills are loaded on demand, not injected automatically. The article-inspired taxonomy guides actual product architecture, not only coding-agent behavior.

| Article dimension | Skills |
|---|---|
| Orchestration | agent-orchestration |
| Tool-use | tool-integration |
| Knowledge integration | rag-engineering |
| Context and memory | context-engineering, memory-engineering |
| Governance | ai-governance |
| Observability and provenance | llm-observability |
| Adaptivity | adaptive-execution |
| Multimodality | multimodal-engineering |

`llm-evaluation` spans all dimensions. The article identifies Agentic, RAG-centric, Tool-heavy, Governance-critical, Memory-intensive and Workflow-centric families; use combinations to decide which subsystems to implement.

## Runtime vs. development

The installed Development Harness governs engineering work. The separately opt-in starter at `skills/agent-orchestration/assets/runtime_harness.py` demonstrates a product Runtime Harness with allowlisted typed tool inputs/outputs, bounded plans, declared side-effect approval and metadata-only traces. It does not call an LLM by itself and is not a security sandbox. Copy/adapt into application code only if useful; implement project-specific retrieval/memory adapters, authenticated policies, persistent checkpoints, idempotency, deadlines, observability, evaluation and deployment constraints in code and Specs.

Reference: Maia et al., *LLM-native applications as a paradigm for AI-driven software architecture*, Journal of Systems and Software, DOI 10.1016/j.jss.2026.113183. The paper offers a conceptual taxonomy and illustrative instantiation, not proof that every proposed layer is needed for every product.

## Contexto de desenvolvimento

```mermaid
flowchart LR
    T["Tarefa"] --> H["Development Harness"]
    H --> S["Skills de IA e controles aplicáveis"]
    S --> A["Agente de desenvolvimento"]
    A --> P["Código do produto"]
    P --> R["Runtime Harness opcional"]
```

Com o pack instalado, use `python .agents/harness/harness.py context --kind rag --phase planning` antes de solicitar o conteúdo com `--emit`. O manifesto mostra o custo estimado de cada documento. Selecione os controles do produto com `--control`. A [medição do núcleo](../../README.md#economia-de-contexto) não inclui os documentos extras deste pack.
