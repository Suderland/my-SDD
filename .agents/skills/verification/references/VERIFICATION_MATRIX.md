# Behavioral probes

Select applicable probes by risk. Check a known-good path, a boundary and a regression.
Use synthetic fixtures. Record expected and observed side effects.

| Interface | Cases |
|---|---|
| HTTP / library | Invalid input, duplicate request, concurrent writes, denied access, compatibility |
| UI / CLI | Keyboard and focus, interruption, resume, flags off, empty and large input, exit codes |
| Database / cache | Rollback, constraints, stale reads, invalidation, concurrent transactions |
| Worker / queue | Duplicate or late delivery, timeout, partial failure, retry and compensation |
| ETL / finance | Reimport, correction, units, decimal precision, time cutoff, missing denominator |
| AI / retrieval | Grounding, isolation, abstention, repeatability, latency and cost |
