#!/usr/bin/env python3
"""Regenerate tests/fixtures/incidents-broken from the worked example.

Each fixture is the worked example with exactly one defect, so that each
file must produce exactly one finding from incident-doctor (its own
repository, pinned at a tag in CI). CI runs the tool on every fixture and
checks both: it fails, and it fails for one reason. When the worked example
changes, run this script and commit the result:

    python tests/make_incident_fixtures.py
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "incidents" / "2026-11-18-settlement-extract-late.md"
OUT = ROOT / "tests" / "fixtures" / "incidents-broken"

# name -> [(text to replace, what replaces it), ...]; each text must occur once.
DEFECTS = {
    "f01-missing-header-field": [
        ("- Detected by: customer\n", ""),
    ],
    "f02-status-not-in-set": [
        ("- Status: closed", "- Status: resolved"),
    ],
    "f03-severity-is-a-label": [
        ("- Severity by consequence: one clearing partner received its settlement\n"
         "  extract 47 minutes past the contractual deadline. No payment was lost; the\n"
         "  partner's own end-of-day run was delayed by the same 47 minutes.\n",
         "- Severity by consequence: SEV-2\n"),
    ],
    "f04-times-out-of-order": [
        ("- Detected (UTC): 2026-11-18 09:31", "- Detected (UTC): 2026-11-18 09:05"),
    ],
    "f05-number-without-source": [
        ("  - Evidence: queries/promql/volume-saturation-ratio.promql\n", ""),
    ],
    "f06-evidence-dangling": [
        ("- Evidence: queries/promql/volume-saturation-ratio.promql — read after the",
         "- Evidence: queries/promql/volume-growth-ratio.promql — read after the"),
    ],
    "f07-timeline-runs-backwards": [
        ("| 09:31 | The clearing partner reports", "| 09:45 | The clearing partner reports"),
    ],
    "f08-timeline-row-without-source": [
        ("batch node. | scheduler log |", "batch node. |  |"),
    ],
    "f09-timeline-starts-after-detection": [
        ("| 08:30 | The nightly extract starts on the settlement batch node. | scheduler log |\n"
         "| 09:14 | The node's volume reaches 0.90 used. The extract's temporary writes begin to stall. | queries/promql/volume-saturation-ratio.promql |\n"
         "| 09:15 | The contractual deadline passes. Nothing alerts: no rule watches the deadline and no rule watches the volume. | this row is the finding |\n"
         "| 09:31 | The clearing partner reports that the file has not arrived. | partner email |\n",
         ""),
    ],
    "f10-human-error": [
        ("## Contributing factors\n\n",
         "## Contributing factors\n\n- Human error: the engineer let the disk fill.\n"),
    ],
    "f11-single-factor": [
        ("- The 09:15 deadline lived in the partner's contract and in nobody's\n"
         "  telemetry. The job had a start time and no finish-by time, so a stalled job\n"
         "  looked the same as a slow one.\n"
         "- The batch image wrote verbose logs with no rotation and no cap, and nothing\n"
         "  measured the volume's growth. The disk had been filling for nineteen days.\n",
         ""),
    ],
    "f12-action-without-verifier": [
        ("| platform on-call lead | 2026-12-02 | closed | queries/promql/volume-saturation-ratio.promql |",
         "| platform on-call lead | 2026-12-02 | closed |  |"),
    ],
    # Two edits, one defect: the item is open and overdue in a record that is
    # itself open, so the only finding is the overdue one.
    "f13-open-item-past-due": [
        ("- Status: closed", "- Status: open"),
        ("| settlement batch owner | 2026-11-25 | closed | self |",
         "| settlement batch owner | 2020-01-01 | open | self |"),
    ],
    "f14-closed-over-open-item": [
        ("| settlement batch owner | 2026-11-25 | closed | self |",
         "| settlement batch owner | 2999-01-01 | open | self |"),
    ],
    "f15-emergency-pr-unlinked": [
        ("- Emergency PRs: #214", "- Emergency PRs: the cleanup merged first"),
    ],
    "f16-customer-found-no-detection-action": [
        ("| Alert when volume-saturation-ratio is above 0.85",
         "| Page the on-call when volume-saturation-ratio is above 0.85"),
    ],
    "f17-verifier-dangling": [
        ("| 2026-11-25 | closed | queries/promql/volume-saturation-ratio.promql |",
         "| 2026-11-25 | closed | queries/promql/saturation-ratio.promql |"),
    ],
    "f18-due-not-a-date": [
        ("| platform on-call lead | 2026-12-02 | closed |",
         "| platform on-call lead | next sprint | closed |"),
    ],
}


def main() -> int:
    example = EXAMPLE.read_text(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    for stale in OUT.glob("*.md"):
        if stale.stem not in DEFECTS:
            stale.unlink()
    for name, edits in DEFECTS.items():
        text = example
        for old, new in edits:
            if text.count(old) != 1:
                raise SystemExit("%s: the worked example no longer contains %r "
                                 "exactly once - update DEFECTS" % (name, old[:60]))
            text = text.replace(old, new)
        (OUT / (name + ".md")).write_text(text, encoding="utf-8")
    print("wrote %d broken copies of %s into %s"
          % (len(DEFECTS), EXAMPLE.name, OUT.relative_to(ROOT)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
