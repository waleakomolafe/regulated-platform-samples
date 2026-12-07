# The evidence pack

Every query here is the runtime side of a control. The annotation header
on each file is the contract:

- `evidences` — the decision record (`docs/decisions/DR-NNNN`) or runbook
  this query proves at runtime. A pointer that resolves to nothing fails
  the build.
- `cadence` — from the fixed set: continuous | daily | weekly |
  on-incident. How often a row should be looked at is part of what the
  row means.
- `hit` — what a result MEANS, written for the person who has to act on
  it. Short hit lines fail the build: a query whose hit says "bad thing"
  is a decoration.
- `param` — every `let` binding carries one, and every `param` names a
  real `let`. A parameter without a note is a query nobody dares edit.

The gate is `tools/check_queries.py`. It runs on every push, and its CI
step then feeds it `tests/fixtures/queries-broken` — eight deliberately
broken files, one finding each — because a gate that cannot fail
protects nothing.

Coverage is checked, not claimed: every decision record is evidenced by
at least one query here or declares `- Evidence: self` in writing
(DR-0002 does — a git repository's runtime is its own pipeline). Run
`python tools/check_queries.py` for the live map.

The KQL is written against publicly documented Resource Graph properties
and AzureActivity columns; the PromQL against stock kube-state-metrics
and kubelet metric names. None of it has been run against a live tenant —
these are samples, and the first thing to do with a sample is run it.
