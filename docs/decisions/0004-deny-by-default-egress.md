## DR-0004 — Deny-by-default egress

- Status: accepted
- Context: workloads ask for the network implicitly — a dependency
  resolves, an image pulls, a telemetry endpoint is reached — and the
  default answer of every flat network is yes. In a regulated estate
  that yes is unreviewed: data exfiltration looks exactly like a
  legitimate call from the network layer's point of view, and after the
  incident is exactly the wrong time to enumerate what could talk to
  what.
- Decision: every subnet gets a default-deny egress route and egress is
  granted per destination through declared routes/firewall rules owned
  by the platform, requested through the same review as any other
  change. The platform samples in this repository model the shape: the
  storage module is private-only by construction, and the deploy
  template reaches exactly the endpoints it names.
- Alternative: allow-by-default with an inventory of exceptions reviewed
  quarterly. Rejected: the inventory is always stale by the amount of
  change between reviews, the exception list only grows (nobody files a
  ticket to REMOVE an egress), and the review examines intentions
  rather than traffic. Deny-by-default inverts the burden — the new call
  is the event that triggers the review, at the moment it matters.
- Consequence: onboarding a service now includes naming its egress
  needs up front, which is work teams did not have to do on a flat
  network. That cost is the point: it converts an invisible property of
  the estate into a reviewed, versioned artifact.
- Evidence: queries/kql/storage-public-network-access.kql,
  queries/kql/nsg-outbound-internet-allow.kql — the flat network this
  decision forbids, if it ever grows back, grows back as rows in these
  two queries.
