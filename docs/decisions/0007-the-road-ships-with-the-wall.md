## DR-0007 — The road ships with the wall

- Status: accepted
- Context: the storage module (DR-0001) makes accounts private-only by
  construction, which makes them unreachable by construction too. The
  industry-standard follow-up is a private endpoint raised by the
  network team and a DNS registration filed as a ticket with the
  platform team. The endpoint shows green in the plan review; the
  application still resolves the account's public address and times
  out. Nobody's console shows the gap, because the endpoint is healthy
  and the zone is healthy — they just do not know about each other.
- Decision: the private-link module creates the endpoint AND its
  private DNS zone group as one resource graph, and refuses an empty or
  wrong-shaped zone list at plan time. The subresource is fixed to
  blob, the zone ids are validated to be the blob privatelink zone, and
  the account id and name must agree — the road gets built to the door
  that was named. "We'll do the DNS bit next sprint" is not a state
  this module can represent.
- Alternative: manage endpoints and DNS registration as separate
  changes with separate owners, because org charts say networks and
  zones belong to different teams. Rejected: the split is exactly where
  reachability goes to die — two healthy artifacts, one broken estate,
  and a consumer-side timeout as the first symptom. If the org chart
  splits the work, the module is still the seam where it meets, and the
  plan refuses the half-done state either way.
- Consequence: a new consumer in a new spoke is one module call plus
  the shared zone id, and its plan cannot succeed without the DNS half.
  The module assumes the subnet already enforces DR-0004 — it opens a
  road, it does not widen one. The private IP output exists so the
  runbook's verification step has a number to hold the DNS answer
  against: the restore is not done until a consumer reads the object
  over this road.
- Evidence: queries/kql/private-endpoint-without-dns-registration.kql —
  the half-built road this decision forbids, if it ever exists in the
  estate, exists as rows in that query.
