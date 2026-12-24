# my-SDD Architecture

## Purpose

my-SDD is a portable engineering governance layer for AI coding agents. It separates stable reusable engineering guidance from project-specific truth.

## Engineering contract and three supporting components

### AGENTS.md — governance

A compact execution contract. It establishes precedence, context discipline, workflow, testing baseline and Definition of Done. It routes agents to Skills and Specs rather than embedding an encyclopedia of engineering knowledge.

### `.agents/skills/` — reusable engineering knowledge

Core Skills are installed into every project. Each Skill should be cohesive, concise and progressively disclosed:

1. frontmatter metadata for discovery;
2. `SKILL.md` for operational workflow;
3. one-level-deep references/scripts/assets loaded only when needed.

### `.agents/specs/` — project truth

Project-specific requirements, plans, tasks, architecture decisions, data/API specifications and current execution state live here. The directory starts empty.

### `.agents/harness/` — executable development controls

The Development Harness is installed by default and used explicitly through a provider-neutral CLI. It separates contextual reasoning from deterministic control. Versioned context manifests, workflow transitions, command allowlists, policy checks, evidence receipts and audit are executable; the LLM remains responsible for classification judgment, domain reasoning, plans and implementation. Project-specific gate configuration lives in preserved `.agents/specs/HARNESS.json`. External enforcement still requires trusted CI and isolation; local files are not a security boundary.

### Runtime Harness — separate, optional

A product may be conventional or LLM-native. The LLM-native pack supplies architecture Skills and a small copy/adapt runtime starter. This is never installed into application source automatically: product runtime contracts, retrieval, memory, tools, model provider, approval and governance remain project-specific design decisions.

## Core and packs

- **Core**: universal engineering Skills copied from `.agents/skills/`.
- **Backend pack**: backend development, API, database and observability.
- **Frontend pack**: frontend architecture and accessibility.
- **LLM-native pack**: eight architectural dimensions plus evaluation and explicit adaptive execution.
- **Stack packs**: optional guidance for six technology stacks.
- **Maintainer pack**: Skill authoring/evaluation and release workflow for the my-SDD repository itself; not installed in normal projects.

## Precedence

`user > project Specs > AGENTS.md > applicable Skills > framework conventions > general knowledge`

## Context budget

The primary optimization target is decision quality per token loaded. Skills should omit generic textbook explanations the model already knows and focus on operational constraints, project-independent decision rules, failure modes, and verification loops.

## Update boundary

`my_sdd.py update` may update framework-owned `AGENTS.md` and installed Skills and Harness defaults. Checksum-managed local changes are protected and legacy replacements backed up. Project-owned Specs must be preserved.

## Context, risk and evidence in 0.6

The catalog reads one-line Skill metadata, validates dependencies and generates navigation artifacts. The selector applies the primary route, phase and requirement scope independently of risk. A project can require controls even without matching words. Security reports bind a review to executable checks. Verification compares snapshots before and after the commands. Audit revalidates report integrity and exception expiry. Older receipts retain their historical scope.

See [the architecture diagrams](../README.md#arquitetura) and [operating instructions](../.agents/harness/README.md). The installer preserves project-authored Specs. It may refresh generated catalogs and seed absent planning files on opt-in.
