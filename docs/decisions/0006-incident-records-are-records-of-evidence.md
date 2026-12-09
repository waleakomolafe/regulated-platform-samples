## DR-0006 — An incident record is a record of evidence

- Status: accepted
- Context: an incident record in a regulated estate is written for the
  auditor after the night is over, and it is read as narrative: what
  happened, who did what. Its numbers are typed from memory days later.
  Its action items carry no owner, no date and no way to verify, and the
  record closes because the incident is over rather than because the
  actions are done. An auditor who asks "how do you know the fix worked"
  is handed a paragraph. DR-0005 already leaned on this document: the
  escape hatch it allows, a change merged first and reviewed within 24
  hours, is supposed to be linked from "the incident record". Nothing
  checked that such a record existed or held the link.
- Decision: an incident record is a record of evidence, held to its
  format by a gate in CI ([incident-doctor](https://github.com/waleakomolafe/incident-doctor)). Every number in
  the impact carries the source it was read from. The timeline is in
  UTC, in order, sourced row by row, and starts before detection rather
  than at it. Severity is stated as a consequence — who could not do
  what, for how long — not as a label. Every action item carries an
  owner, a due date, a status and a verifier: a file in the evidence
  pack, or `self` when the change is this repository's own content. A
  record cannot close over an open action item, and an open item past
  its due date fails the gate on the day. An incident found by a
  customer or by audit must produce an action that changes detection.
  Every pull request merged before review is named in the record's
  header, so the late review is findable.
- Alternative: keep the record as prose and trust the review of the
  record — a template with headings, signed off by the incident manager.
  Rejected: it reproduces the failure this decision exists to stop.
  Headings can be filled with guesses, a sign-off attests that somebody
  read the paragraph, and nobody is told on the day an action item
  quietly passes its due date. Only a gate that fails the build turns
  "we should" into a dated, verifiable line that somebody has to act on.
- Consequence: a record costs more to write while the incident is fresh,
  because the sources have to be found rather than remembered. An open
  action item turns the build red on its due date and keeps it red until
  the item is done, re-dated with a reason, or the record is reopened —
  deliberately uncomfortable. The gate checks structure and pointers; it
  cannot know whether a source is truthful, so the review of the record
  stays a human duty. The gate proves it can fail: CI feeds it eighteen
  broken copies of the worked example, one defect each.
- Evidence: self — the incident gate in this repository's own CI. A
  record's own numbers are evidenced by the pointers it carries into
  `queries/`, which the evidence-pack gate holds to the decisions.
