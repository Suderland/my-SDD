---
name: workflow-automation
description: Design and test automations, n8n workflows, triggers, webhooks and cross-system actions.
---

# Workflow automation

1. Map trigger, identity, payload, allowed destinations, side effects and completion signal. Validate incoming events before dispatch. Keep credentials in the project secret store.
2. Define deduplication keys, timeout, retry limits with backoff and recovery for ambiguous outcomes. Reconcile external state before retrying irreversible actions.
3. Route permanent failures to a review queue with correlation IDs and redacted diagnostics. Require real approval for consequential actions where applicable.
4. Exercise the workflow against isolated test destinations. Replay duplicate and out-of-order events, simulate rate limiting and interrupt after a side effect. Verify recovery avoids duplicate effects.
5. Document monitoring, pause, rollback and safe replay. Never activate live triggers during verification.
