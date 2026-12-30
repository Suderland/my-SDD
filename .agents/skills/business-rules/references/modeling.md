# Domain modeling

List invariants, authorization boundaries, calculations, units, rounding, effective
dates, missing data, concurrent writes, limits and repeat submissions. For each
state/event pair record allowed transitions and forbidden effects. Partition inputs
below, at and above each boundary. Compare overlapping conditions and identify
uncovered combinations. If two applicable rows disagree, document a blocker and
request a domain decision. Retest both affected and neighboring cases.
