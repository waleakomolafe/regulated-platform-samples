## DR-0005 — The pull request is the change-approval mechanism

- Status: accepted
- Context: regulated estates traditionally gate change through a change
  advisory board: a ticket describing the change, a meeting describing
  the ticket, an approval that attaches to neither the code nor the
  outcome. The approval's relationship to what actually shipped is
  trust-based, and the evidence trail it produces answers "who said yes"
  but never "yes to what, exactly".
- Decision: the pull request IS the approval. Every production change —
  infrastructure, pipeline, documentation — merges through a PR carrying
  the diff, linked to the decision records and runbooks it touches, and
  the approval is a named review on that exact diff, preserved with it.
  The deploy template in this repository completes the loop: the
  environment's required reviewers approve the deployment of a specific
  commit, and the run's artifacts (plan, apply log) are the outcome
  evidence attached to that approval.
- Alternative: keep the CAB ticket for material changes and the PR for
  mechanics. Rejected: two approval systems means the expensive one (the
  meeting) approves the description while the cheap one (the review)
  approves the reality, and the gap between them is where unreviewed
  change lives. A single gate that approves the exact bytes that ship
  has no gap.
- Consequence: emergency changes must still be possible — the escape
  hatch is a PR merged first and reviewed within 24 hours, with the
  incident record linking both. Slower than a push to main, faster than
  every CAB process this author has sat in, and auditable in a way
  neither is.
- Evidence: queries/kql/prod-change-outside-pipeline.kql — the
  administrative write whose caller is not the pipeline identity is the
  change that skipped its approval; this query is the decision's tripwire.
