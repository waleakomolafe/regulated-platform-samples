## DR-0008 — The floor is audit until someone signs

- Status: accepted
- Context: the estate has three enforcement postures. The modules
  prevent at creation. The queries detect after the fact. And nothing
  refuses a change that was made some other way - a hand-raised
  account, a portal edit, a script from before the modules existed.
  The missing layer is a policy floor: the same controls the queries
  name, assigned platform-wide, subscription by subscription. The industry failure mode with floors
  is flipping them to Deny on day one, for the drama of hard
  enforcement - every legacy account breaks in the same hour, and the
  exemption flood that follows is worse than no floor, because an
  exemption issued under pressure never carries an end date.
- Decision: the floor ships auditing. The two storage built-ins
  (shared-key refusal, private-only) are assigned at subscription scope
  with DoNotEnforce - subscription and not management-group because the
  provider's management-group assignment cannot represent audit mode at
  all (no enforcement argument; the API default is to enforce), and a
  floor you cannot flip in code is not your floor; the queries and the policy's own audit
  reports tell the same story weekly while the baseline is measured.
  Enforcement is one variable, and flipping it is a change through the
  pull request like any other - dated in the changelog, reviewed on
  the diff. Every exemption carries a reason and an end date, and the
  module refuses an open-ended one at plan time.
- Alternative: start in Deny and let the breakage find the exceptions.
  Rejected: the exceptions it finds are production ones, found by
  failing, and each becomes a permanent exemption granted mid-incident.
  Audit-first converts the same population into a dated list reviewed
  at leisure - the boring list is the point.
- Consequence: for the baseline period the floor is a second detector,
  not a refuser, and the estate says so honestly: the output names the
  mode. Enforcement day is a decision with a date, not a variable
  somebody edits on a Friday. And the exemption law holds either way:
  an exemption without an expiry is a policy nobody believed in.
- Evidence: queries/kql/policy-exemption-without-expiry.kql — the
  exemption that never dies, if it ever exists in this estate, exists
  as a row in that query.
