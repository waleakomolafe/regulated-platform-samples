#!/usr/bin/env python3
"""Structural gate for incident records (incidents/).

An incident record is written once, under pressure, and read for years:
by the auditor who asks whether the control works, and by the engineer
who is having the same night. It earns both readings only when every
claim in it traces back to something that was measured. This gate fails
the build when that stops being true.

Checked facts:

  1. The header carries eight fields: Status, Severity by consequence,
     Started (UTC), Detected (UTC), Restored (UTC), Detected by,
     Emergency PRs, Evidence — and the body carries, in order: Impact,
     Timeline (UTC), Contributing factors, Action items.
  2. Status is open or closed; Detected by is one of alert, engineer,
     customer, audit.
  3. Severity is a consequence, not a label: at least 30 characters.
     "SEV-2" says who was paged, not who was hurt.
  4. The three times parse and are in order.
  5. A customer or an audit found it: at least one action item must
     change detection (its action says alert, detect or monitor).
  6. Every number in Impact sits under a source: the next line is an
     indented `- Evidence:` line. A path-shaped source must be a file in
     this repository. A number without a source is a guess.
  7. The header's Evidence sources resolve by the same rule.
  8. The timeline is a table: every row's time parses and the times do
     not run backwards; it starts no later than detection (a timeline
     that starts at detection describes the response, not the incident)
     and ends no earlier than the restore; every row names a source.
  9. "Human error" is refused: it names a person where a condition
     belongs.
 10. Contributing factors are at least two: one factor is the trigger;
     the second is the condition that let it matter.
 11. Action items have the columns action, owner, due, status, verified
     by. Every due is a date; status is open or closed; the verifier is
     `self` or a file in this repository. An open item past its due date
     fails the gate, and so does a closed record with an open item.
 12. Emergency PRs is `none`, or every entry is a pull request reference
     (#NNN or a URL with /pull/NNN): the late review of a change that
     was merged first (DR-0005) must be findable from the record.

Paths are matched by shape (directory/file.ext), not by comma splitting:
the prose after a path may contain commas, and did.

Exit 0 clean, 1 findings, 2 unreadable path.
"""

import re
import sys
from datetime import date, datetime
from pathlib import Path

RECORD_FILE = re.compile(r"^(\d{4}-\d{2}-\d{2})-.+\.md$")
STATUSES = ("open", "closed")
DETECTORS = ("alert", "engineer", "customer", "audit")
FOUND_FROM_OUTSIDE = ("customer", "audit")
DETECTION_WORDS = re.compile(r"alert|detect|monitor", re.I)
HEADER_FIELDS = ("Status", "Severity by consequence", "Started (UTC)",
                 "Detected (UTC)", "Restored (UTC)", "Detected by",
                 "Emergency PRs", "Evidence")
SECTIONS = ("Impact", "Timeline (UTC)", "Contributing factors", "Action items")
ACTION_COLUMNS = ("action", "owner", "due", "status", "verified by")
STAMP = "%Y-%m-%d %H:%M"
DATE_ONLY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PATH_SHAPE = re.compile(r"(?:[\w.-]+/)+[\w.-]+\.[A-Za-z]+")
PR_REF = re.compile(r"^(#\d+|.*\/pull\/\d+.*)$")
IMPACT_EVIDENCE = re.compile(r"^\s+- Evidence:\s*(.*?)\s*$")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def header(text: str, name: str):
    """Value of a `- Name: value` line at the left margin, with its indented
    continuation lines joined. None when the field is absent."""
    m = re.search(r"^- %s:[ \t]*(.*)$" % re.escape(name), text, re.M)
    if not m:
        return None
    value = m.group(1).strip()
    for line in text[m.end():].splitlines()[1:]:
        if line.startswith("  ") and line.strip():
            value += " " + line.strip()
        else:
            break
    return value


def section(text: str, title: str):
    """Body of a `## Title` heading, or None when the heading is absent."""
    m = re.search(r"^## %s[ \t]*\n(.*?)(?=^## |\Z)" % re.escape(title),
                  text, re.M | re.S)
    return m.group(1) if m else None


def stamp(value: str):
    try:
        return datetime.strptime(value[:16], STAMP)
    except (ValueError, TypeError):
        return None


def dangling(source: str) -> str:
    """First path-shaped thing in `source` that is not a file here, else ''."""
    for p in PATH_SHAPE.findall(source):
        if not Path(p).exists():
            return p
    return ""


def table(body: str) -> list:
    """Cells of every row of the first table in `body`, header and rule row included."""
    return [[c.strip() for c in line.strip().strip("|").split("|")]
            for line in body.splitlines() if line.lstrip().startswith("|")]


def table_rows(body: str) -> list:
    """Cells of every table row after the header and the rule row."""
    rows = table(body)
    return rows[2:] if len(rows) >= 2 else []


def check_one(path: Path, today: date) -> list:
    findings = []
    text = read(path)

    for field in HEADER_FIELDS:
        value = header(text, field)
        if value is None:
            findings.append("missing the '%s:' header field" % field)
    for title in SECTIONS:
        if section(text, title) is None:
            findings.append("missing the '## %s' section" % title)
    positions = [text.find("\n## %s" % t) for t in SECTIONS]
    if -1 not in positions and positions != sorted(positions):
        findings.append("sections out of order: expected %s"
                        % ", then ".join(SECTIONS))

    status = header(text, "Status")
    if status is not None and status not in STATUSES:
        findings.append("status %r is not from the fixed set %s"
                        % (status[:30], STATUSES))
    detector = header(text, "Detected by")
    if detector is not None and detector not in DETECTORS:
        findings.append("Detected by %r is not from the fixed set %s"
                        % (detector[:30], DETECTORS))
    severity = header(text, "Severity by consequence")
    if severity is not None and len(severity) < 30:
        findings.append("the Severity by consequence is %d chars - a label "
                        "says who was paged, not who was hurt" % len(severity))

    started, detected, restored = (stamp(header(text, "Started (UTC)")),
                                   stamp(header(text, "Detected (UTC)")),
                                   stamp(header(text, "Restored (UTC)")))
    for name, when in (("Started", started), ("Detected", detected),
                       ("Restored", restored)):
        raw = header(text, name + " (UTC)")
        if raw is not None and when is None:
            findings.append("%s (UTC) %r is not a UTC time (YYYY-MM-DD HH:MM)"
                            % (name, raw[:20]))
    if started and detected and restored and not started <= detected <= restored:
        findings.append("times out of order (Started %s, Detected %s, Restored %s)"
                        " - a record whose clock runs backwards is a wrong record"
                        % (started.strftime(STAMP), detected.strftime(STAMP),
                           restored.strftime(STAMP)))

    evidence = header(text, "Evidence")
    if evidence is not None:
        missing = dangling(evidence)
        if not evidence:
            findings.append("the Evidence field is empty - the record names no "
                            "measurement")
        elif missing:
            findings.append("Evidence cites %s which is not a file in this "
                            "repository" % missing)

    prs = header(text, "Emergency PRs")
    if prs is not None:
        for ref in [p.strip() for p in prs.split(",") if p.strip()]:
            if prs.strip().lower() != "none" and not PR_REF.match(ref):
                findings.append("Emergency PRs names %r which is not a pull "
                                "request - the late review of a change merged "
                                "first must be findable from the record"
                                % ref[:40])

    if re.search(r"human error", text, re.I):
        findings.append("says 'human error' - name the condition that made the "
                        "action reasonable, not the person")

    impact = section(text, "Impact")
    if impact is not None:
        lines = impact.splitlines()
        for i, line in enumerate(lines):
            if not line.strip() or not re.search(r"\d", line):
                continue
            if line.lstrip().startswith("- Evidence:"):
                continue  # a date inside a source is the source's own
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            m = IMPACT_EVIDENCE.match(nxt)
            if not m:
                findings.append("Impact has a number without a source (%r) - "
                                "a number without a source is a guess"
                                % line.strip()[:50])
                continue
            missing = dangling(m.group(1))
            if missing:
                findings.append("Impact cites %s which is not a file in this "
                                "repository" % missing)

    timeline = section(text, "Timeline (UTC)")
    if timeline is not None:
        start_date = (header(text, "Started (UTC)") or "")[:10]
        times = []
        for n, cells in enumerate(table_rows(timeline), 1):
            if len(cells) < 3:
                findings.append("timeline row %d needs three cells: time, event, "
                                "source" % n)
                continue
            full = cells[0] if " " in cells[0] else "%s %s" % (start_date, cells[0])
            when = stamp(full)
            if when is None:
                findings.append("timeline row %d time %r does not parse (HH:MM, or "
                                "YYYY-MM-DD HH:MM)" % (n, cells[0][:20]))
            else:
                times.append(when)
            if not cells[2]:
                findings.append("timeline row %d names no source - an event with "
                                "no source is a memory" % n)
        if times and times != sorted(times):
            findings.append("the timeline runs backwards")
        if detected is not None and times and times[0] > detected:
            findings.append("the timeline starts at %s, after detection at %s - it "
                            "describes the response, not the incident"
                            % (times[0].strftime("%H:%M"), detected.strftime("%H:%M")))
        if restored is not None and times and times[-1] < restored:
            findings.append("the timeline ends at %s, before the restore at %s - "
                            "the record is missing its ending"
                            % (times[-1].strftime("%H:%M"), restored.strftime("%H:%M")))

    factors = section(text, "Contributing factors")
    if factors is not None:
        bullets = re.findall(r"^\s*-\s+\S", factors, re.M)
        if len(bullets) < 2:
            findings.append("Contributing factors has %d bullet(s) - one factor is "
                            "the trigger; the second is the condition that let it "
                            "matter" % len(bullets))

    actions = section(text, "Action items")
    if actions is not None:
        rows = table_rows(actions)
        head = table(actions)
        if not head or tuple(c.lower() for c in head[0]) != ACTION_COLUMNS:
            findings.append("Action items must be a table with the columns %s"
                            % ", ".join(ACTION_COLUMNS))
        else:
            open_items = 0
            for n, cells in enumerate(rows, 1):
                if len(cells) != len(ACTION_COLUMNS):
                    findings.append("action %d has %d cells, expected %d"
                                    % (n, len(cells), len(ACTION_COLUMNS)))
                    continue
                action, owner, due, state, verifier = cells
                if not owner:
                    findings.append("action %d has no owner - an action item without "
                                    "an owner is a wish" % n)
                if not DATE_ONLY.match(due) or stamp(due + " 00:00") is None:
                    findings.append("action %d due %r is not a date (YYYY-MM-DD)"
                                    % (n, due[:20]))
                elif state == "open" and date.fromisoformat(due) < today:
                    findings.append("action %d is open and was due %s - an action "
                                    "item past its due date with nothing changed is "
                                    "how the next incident gets written" % (n, due))
                if state not in STATUSES:
                    findings.append("action %d status %r is not open or closed"
                                    % (n, state[:20]))
                elif state == "open":
                    open_items += 1
                if not verifier:
                    findings.append("action %d has no verifier - say how you will "
                                    "know it worked (a file in the evidence pack, or "
                                    "self)" % n)
                elif verifier != "self" and not PATH_SHAPE.search(verifier):
                    findings.append("action %d is verified by %r which is neither "
                                    "self nor a file path" % (n, verifier[:40]))
                elif verifier != "self":
                    missing = dangling(verifier)
                    if missing:
                        findings.append("action %d is verified by %s which is not a "
                                        "file in this repository" % (n, missing))
            if status == "closed" and open_items:
                findings.append("the record is closed but %d action item(s) are "
                                "still open - a closure nobody can check" % open_items)

    if detector in FOUND_FROM_OUTSIDE and actions is not None:
        done = [r[0] for r in table_rows(actions) if r and r[0]]
        if not any(DETECTION_WORDS.search(a) for a in done):
            findings.append("found by %s and no action item changes detection - "
                            "the next customer to notice will be the alert"
                            % detector)

    return findings


def main() -> int:
    arg = sys.argv[1] if len(sys.argv) > 1 else "incidents"
    root = Path(arg)
    if root.is_file():
        records = [root]
    elif root.is_dir():
        records = sorted(p for p in root.glob("*.md") if RECORD_FILE.match(p.name))
        if not records:
            print("FAIL no incident records under %s (named YYYY-MM-DD-<slug>.md); "
                  "a format without a filled-in example proves nothing" % root)
            return 1
    else:
        print("FAIL cannot read %s" % root)
        return 2

    findings = []
    for rec in records:
        findings += ["%s: %s" % (rec.name, f) for f in check_one(rec, date.today())]
    for f in findings:
        print("FAIL " + f)
    if findings:
        return 1
    closed = sum(1 for r in records if header(read(r), "Status") == "closed")
    print("incident gate: %d record(s), every number sourced, every action owned, "
          "dated and verifiable (%d closed, %d open)"
          % (len(records), closed, len(records) - closed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
