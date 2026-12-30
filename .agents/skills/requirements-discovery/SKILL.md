---
name: requirements-discovery
description: Resolves consequential ambiguity in software requirements before implementation. Use for new features, material behavior changes, architecture-sensitive requests, unclear acceptance criteria, or when multiple interpretations would materially change scope, data, security, compatibility, or cost of reversal.
---


# Requirements Discovery

Clarify only what materially improves the implementation decision.

## Modes before coding

Use the mode selected in AGENTS.md. A user choice takes priority over automatic
triage. Inspect evidence first, including approved BUSINESS_RULES.md sections.
Apply this to bugs, changes and migrations as well as new capabilities.

- direct: proceed without an interview on established behavior or safe, reversible
  assumptions. Disclose assumptions. If a consequential decision blocks safe work,
  identify the blocker and continue independent work only.
- clarify: resolve a focused decision with one question, a recommended answer and
  its main trade-off. Stop when the acceptance criteria are testable.
- grill-me: conduct a branching interview one decision at a time. Resolve upstream
  choices first, challenge contradictions with concrete counterexamples, then
  derive acceptance tests. Skip branches already settled by evidence or earlier
  answers. Summarize scope, exclusions, decisions and unresolved blockers before
  handing off to spec-lifecycle. Wait for answers before dependent coding.

Never turn an interview into approval for a risky operation. In automatic mode
reassess after each answer and stop when remaining choices are safely reversible.

## Workflow

1. Read relevant `.agents/specs/` entries if they exist.
2. Inspect the relevant code, interfaces, tests and conventions.
3. Restate the intended outcome internally as observable behavior.
4. List unresolved decisions and rank them by impact × uncertainty × cost of reversal.
5. Ask only questions whose answers materially affect implementation.
6. Prefer one focused decision at a time. When useful, include a recommended default and its trade-off.
7. Stop questioning when remaining uncertainty is low-impact, reversible, or safely inferable.
8. Feed resolved decisions into `spec-lifecycle` for substantial work.

## Ask when uncertainty affects

- externally observable behavior;
- architecture or module boundaries;
- data model, retention, migration or compatibility;
- authorization, privacy, security or abuse controls;
- integrations or contracts;
- acceptance criteria;
- irreversible or expensive decisions;
- non-goals and scope boundaries.

## Do not ask when

- the answer is already explicit in Specs;
- repository inspection establishes the convention safely;
- the choice is a small reversible implementation detail;
- asking would merely transfer ordinary engineering judgment to the user.

## Deep discovery mode

In grill-me mode, explore as applicable:

1. intent and target users;
2. success/failure outcomes;
3. domain rules and invariants;
4. boundaries and integrations;
5. data lifecycle;
6. security/privacy;
7. compatibility/migration;
8. operational expectations;
9. edge cases/failure modes;
10. non-goals;
11. acceptance criteria.

Do not turn deep discovery into an unbounded questionnaire. Prioritize consequential decisions.

A leading stage prefix may accompany the interview mode in either order. Use
product-discovery for value and viability, business-rules for domain decisions
and design-engineering for interaction decisions when installed. Reuse established
answers across stages. Request approval only for unresolved consequential decisions
or where the project requires it.
