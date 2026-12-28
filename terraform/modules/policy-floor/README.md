# policy-floor

The third layer. `secure-storage` prevents at creation, `private-link`
builds the road, the queries detect after the fact - and this module
refuses what the estate has already decided against, using the two
Azure built-ins at subscription scope. The reasoning is
`docs/decisions/0008`: the floor is audit until someone signs.

What is in the floor:

- Storage shared-key refusal (DR-0001's runtime), built-in
  `8c6a50c6-9ffd-4ae7-986f-5fa6111f9a54`.
- Storage private-only (DR-0004's storage half), built-in
  `b2982f36-99f2-4db5-8eff-283140c09693`.

Both start in audit (`DoNotEnforce`), because a Deny flipped on before
the baseline is measured breaks the legacy estate in one hour and buys
an exemption flood - and exemptions issued under pressure never expire.
Flipping to enforcement is one variable, and that flip is a change
through the pull request like any other.

The escape hatch carries an end date or it does not carry at all:
`legacy_exemption_expires` is validated RFC3339, and the exemption's
whole point is that the queries keep counting what it waives until the
day it dies.

Each assignment names the query that detects the same violation - the
floor and the evidence pack are two views of the same control, and
`tools/check_policy_floor.py` fails the build if they drift apart.
