---
name: data-engineering
description: Plan and verify ETL, ELT, analytics and data pipelines. Use when ingesting, transforming or reconciling datasets.
---

# Data engineering

1. Establish the source contract, ownership, grain, keys, time zone, freshness target and permitted retention. Separate event time from ingestion time.
2. Specify incremental checkpoints and a deterministic merge policy for duplicates, late facts, corrections and deleted records. Advance checkpoints only after durable writes.
3. Validate schema, nullability, uniqueness and important totals. Quarantine invalid rows with redacted diagnostics. Define when drift blocks publication.
4. Run a small fixture twice, simulate a partial write and a late correction, then reconcile against expected rows and totals. Check backfills separately and bound their cost.
5. Record lineage, lag, rejected counts and replay instructions. Keep raw sensitive records out of logs and test fixtures.
