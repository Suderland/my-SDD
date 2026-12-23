# Changelog

## 0.3.0 · 2026-12-23

Planejamento opcional com --planning, modelos de requisitos, painel automático, validação de vínculos, consultas de sprint e testes de regressão. A instalação sem planejamento conserva as specs vazias em projetos novos.

## 0.2.0

- Added provider-independent Development Harness: selective context, metadata cache, tool registry, workflow state transitions, evidence-backed quality gate and audit.
- Added opt-in LLM-native pack and Runtime Harness starter.
- Added checksum-protected installer updates and project-owned configuration preservation; legacy replacements are backed up.
- Added automated tests and targeted mutation checks; no external Python runtime dependency.

## 0.1.0

Initial architecture baseline.

- Added root `AGENTS.md` engineering contract.
- Added 11 Core Skills, including adaptive requirements discovery, Spec lifecycle and testing v0.2 policy.
- Made unit, E2E and mutation testing mandatory by default for executable project-owned behavior, with explicit applicability waivers.
- Added Backend and Frontend packs.
- Added Maintainer Skills for Skill authoring, evaluation and releases.
- Added zero-dependency installer/update/status CLI.
- Added deterministic Spec status generator with `STATE.json` -> `INDEX.md`.
- Added repository validation, unit tests and GitHub Actions validation workflow.
