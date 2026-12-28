# Changelog

All notable changes to this repository. The repository grows in tagged
increments; this file is the map.

## v0.8.0 — 2026-12-28

- `terraform/modules/policy-floor`: the third layer. The modules
  prevent at creation, the queries detect after the fact, and the floor
  is the platform-wide refusal of what the estate already decided
  against: the two storage built-ins (shared-key refusal, private-only)
  at subscription scope, auditing first. Subscription and not
  management-group because the provider's management-group assignment
  cannot represent audit mode at all - no `enforcement_mode` argument
  (the resource that has it was the lesson: the argument is `enforce`,
  and its DEFAULT is true, refuse). A floor you cannot flip in code is
  not your floor.
- `docs/decisions/0008`: the floor is audit until someone signs.
  Enforcement is one variable and one pull request; an exemption
  without an end date is a policy nobody believed in.
- `queries/kql/policy-exemption-without-expiry.kql`: evidence query
  #9; the pack now covers 6 of 8 decisions (2 declare Evidence: self).
- `tools/check_policy_floor.py`: assignments must name their DR and
  the query that detects the same violation (cross-checked both
  ways), definition ids must be built-in GUIDs, `enforce` must be
  SET because the provider default is true, and every exemption
  dies on schedule. Negative-tested: 5 broken floors, one finding
  each; the gate's own comment anchor was the first thing it caught.

## v0.7.0 — 2026-12-14

- `terraform/modules/private-link`: module #2, the road to the
  private-only storage account — a private endpoint for the blob
  subresource plus its private DNS zone group in ONE resource graph.
  The module refuses an empty or wrong-shaped zone list, fixes the
  subresource to blob, and checks that the account id and name agree
  (a precondition whose first draft passed exactly the mismatch it
  existed to catch — caught by reading it, before validate). The
  private IP output is the number the restore runbook's verification
  step holds the DNS answer against.
- `docs/decisions/0007`: the road ships with the wall. The half-built
  state — healthy endpoint, healthy zone, nobody home — is what the
  decision forbids and the module cannot represent.
- `queries/kql/private-endpoint-without-dns-registration.kql`: the
  runtime side of DR-0007; the evidence pack now carries 8 queries
  covering 5 of 7 decisions (2 declare Evidence: self).
- `tools/check_modules.py`: the terraform lane gets its gate — whole
  modules, real descriptions, at least one validation block, version
  floors, and a README that names its reasoning. Its first run found
  a real defect in v0.1's artifact (secure-storage's location
  description was 13 chars) and was blind to the estate's own
  reference style until taught both (`DR-0001` and
  `docs/decisions/0001`).
- CI: the terraform job now formats and validates EVERY module under
  terraform/modules/, and a new `modules` job runs the gate then
  proves it can fail on 5 broken fixture modules, one finding each.

## v0.6.1 — 2026-12-09

- The incident gate moved out into its own tool,
  [incident-doctor](https://github.com/waleakomolafe/incident-doctor) (v0.1.0),
  the way runbook-doctor checks the runbooks. CI installs the tool at that
  tag and runs `incident-doctor incidents/ --root .`; the local copy
  of the gate is gone, so the rules have one home. The
  eighteen broken copies stay here and the proof is unchanged: each must
  fail for exactly one reason.
- Why a patch and not a new artifact: nothing the repository teaches
  changed. A tool repo feeds the samples lane as a dependency, and that
  dependency is now real, as it already was for runbook-doctor.

## v0.6.0 — 2026-12-09

- `incidents/`: the postmortem as a record of evidence — a template, a
  worked example (a settlement extract 47 minutes late; labelled as
  illustrative, because the format is the deliverable and an invented
  incident must never read as a real one), and a README listing what the
  gate refuses and why.
- The gate, kept at tools/check_incidents.py in this version: eight header
  fields and four
  sections; severity as a consequence, not a label; the three times in
  order; every number in Impact under a source; a sourced, ordered, UTC
  timeline that starts before detection; at least two contributing
  factors and no "human error"; action items with an owner, a date, a
  status and a verifier. An open item past its due date fails the gate,
  and so does a closed record with an open item. An emergency change is
  named as a pull request, so the late review DR-0005 allows is findable.
- DR-0006: an incident record is a record of evidence (Evidence: self).
  The README gains the incidents row and counts six decision records.
- The negative proof is stricter here than in the evidence-pack job: the
  gate must fail on each broken copy AND fail for exactly one reason,
  because CI counts the findings per fixture. Eighteen broken copies in
  `tests/fixtures/incidents-broken/`, regenerated from the worked
  example by `tests/make_incident_fixtures.py`. The first run found one
  copy carrying two defects: a comma in the Emergency PRs field made two
  entries of one. The gate was right to report two; the fixture was
  wrong to contain two.
- CI: an `incidents` job, the seventh.

## v0.5.0 — 2026-12-07

- `queries/`: the evidence pack — 5 KQL (3 against Azure Resource Graph,
  two of those for egress, and 2 against the AzureActivity table) and 2
  PromQL (stock kube-state-metrics / kubelet signals), each annotated
  with name, evidences, cadence, hit, param. The annotation is the
  contract that lets an auditor go from a runtime row back to the
  decision that forbids it.
- Decision records now name their runtime evidence: DR-0001, DR-0003,
  DR-0004 (twice) and DR-0005 carry `- Evidence:` pointers into the
  pack, and the gate checks the query points back. DR-0002 declares
  `Evidence: self` — a git repository's runtime is its own pipeline.
- `tools/check_queries.py`: the gate — field format, real hit lines
  (a query whose hit cannot say what a result MEANS is a decoration),
  resolvable pointers, let/param symmetry, stub refusal, and reverse
  coverage (a decision without a query is an opinion). Its first local
  run caught two bugs in the gate itself: a PromQL rule that rejected
  bare-metric expressions, and comma-splitting that read the Evidence
  prose as phantom paths ("forever.", "grows"). Both fixed before push.
- Runbook template rule 5: the section that opens a runbook names the
  signal; the stock signals live in the evidence pack.
- CI: a `queries` job runs the gate and then feeds it
  `tests/fixtures/queries-broken` — 8 broken files, one finding each —
  because a gate that cannot fail protects nothing. The negative-proof
  step failed its own first run (GitHub shells with `bash -e`, so the
  gate's designed exit 1 killed the step before the assertion could read
  it); caught by the red X on the tag, fixed with `|| code=$?` in the
  same increment.

## v0.4.0 — 2026-11-23

- `docs/decisions` grows: DR-0004 (deny-by-default egress — the new call
  is the event that triggers review, at the moment it matters) and
  DR-0005 (the pull request IS the change-approval mechanism; a single
  gate that approves the exact bytes that ship has no gap).
- `tools/check_decisions.py`: the decision gate — five fields, a REAL
  Alternative (the field that carries the thinking is the field that
  rots first), statuses from the fixed set, resolvable superseded
  pointers. Negative-tested: a memo fails.

## v0.3.0 — 2026-11-16

- `runbooks/`: the template (verification-shaped, doctor-enforced
  structure rules) and the first worked example — restore an accidentally
  deleted blob on a secure-storage account, written against the exact
  failure modes the module makes recoverable.

## v0.2.0 — 2026-11-16

- `pipeline/`: the regulated-deploy reusable template — approval via the
  environment's protection rules, OIDC federation to Azure (zero stored
  cloud credentials), and change evidence produced as artifacts (the plan
  before, the apply log after).
- `docs/decisions/0003`: why OIDC beats a stored client secret.
- `tools/check_pipeline_template.py`: the structural gate that audits the
  template (OIDC permission, no stored secrets, environment gate, two
  evidence uploads, SHA pins, no pull_request_target expressions) —
  negative-tested: it fails on a soft pin. Its first version was blind
  (regex over stringified YAML); the shipped version walks the parsed
  structure.

## v0.1.0 — 2026-11-12

First increment.

- `terraform/modules/secure-storage`: an Azure storage module with the
  governance carried inside — no public network access, Entra-only auth
  (shared keys disabled), infrastructure encryption, blob versioning,
  TLS 1.2 minimum, mandatory tags with variable validation.
- `docs/decisions/0001`: why the module refuses shared-key auth.
- `docs/decisions/0002`: why this repository audits its own workflows.
- CI: terraform fmt/validate per module, markdown checks, workflow audit
  by pipeline-sentinel.

## Planned

Candidates, in no fixed order. The next increment is whichever the evidence
from GitHub and LinkedIn points at first; each one is a format, a worked
example and a gate, like the ones before it.

- `controls/` — a map from each decision and each query to the control
  pattern it demonstrates. No certification is claimed anywhere in it.
- `access/` — standing production access as a reviewable record: every
  role assignment listed by a query, reviewed on a date, or a finding.
- `drills/` — recovery drills as records with measured durations, so a
  restore time is a number that was observed and not one that was agreed.
