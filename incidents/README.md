# Incident records

An incident record is written once, under pressure, and read for years. In a
regulated estate it is the document an auditor uses to answer one question —
does the control actually work, and what changed when it did not. It earns
that reading only when every claim in it traces back to something that was
measured.

This folder holds the format (`TEMPLATE.md`), one worked example that shows
the format filled in, and the gate that holds both to it.

**An incident record is a record of evidence.** A number without a source is
a guess. An action item without an owner, a date and a verifier is a wish. A
record that closes over an open action item is a closure nobody can check.

## What the gate refuses

`incident-doctor incidents/ --root .` — run in CI on every push, on every record,
and then on eighteen broken copies of the worked example to prove it can
fail, one finding each.

| the gate fails the build when | because |
|---|---|
| a header field or a section is missing | the record is the estate's memory of the night; a missing field is a gap in it |
| severity is a label ("SEV-2") | a label says who was paged; a consequence says who was hurt, doing what, for how long |
| the times are not in order, or the timeline runs backwards | a record whose clock does not work cannot be reconciled with anyone else's |
| a number in Impact has no source | a number without a source is a guess with a font |
| a customer or an audit found the incident, and no action changes detection | otherwise the next customer to notice is the alert |
| the timeline starts at detection | that is the timeline of the response; the incident began earlier |
| a timeline row names no source | an event with no source is a memory |
| it says "human error" | a person is named where a condition belongs |
| fewer than two contributing factors | one factor is the trigger; the second is the condition that let it matter |
| an action item has no owner, no date or no verifier | an action item without those is a wish |
| an open item passes its due date | the build goes red on the day, and stays red until it is done |
| the record is closed with an open item | a closure nobody can check |
| an emergency change is described but not named as a pull request | its late review (DR-0005) must be findable from the record |

## How to verify an action item

"Verified by" names the measurement that will show the action worked:

- a file in the evidence pack (`queries/`) — the alert, the threshold, the
  row count that changes when the fix is real;
- `self` — when the change is this repository's own content or history: a
  pull request and its review, a file in git.

The gate checks that the pointer resolves. Whether the source is truthful is
the reviewer's to judge; the review of the record is a human duty, and the
gate exists to make that review possible instead of necessary twice.
