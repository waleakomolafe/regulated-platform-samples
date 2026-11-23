#!/usr/bin/env python3
"""Structural gate for decision records.

A decision record's value is the ALTERNATIVE — a record without one is a
memo. This gate reads every DR in docs/decisions and fails the build when
the format that makes the records useful degrades.

Checked facts:

  1. The five fields exist: Status, Context, Decision, Alternative,
     Consequence.
  2. The Alternative is real: at least 120 characters and not a
     restatement of "none". The field that carries the thinking is the
     field that rots first.
  3. Status values are from the fixed set (accepted | superseded by
     DR-NNNN).
  4. A superseded pointer names a record that exists — a pointer to a
     deleted file is a broken link in the estate's memory.

Exit 0 clean, 1 findings, 2 unreadable directory.
"""

import re
import sys
from pathlib import Path

FIELDS = ("Status", "Context", "Decision", "Alternative", "Consequence")
STATUS_OK = re.compile(r"^(accepted|superseded by DR-\d{4})$")
DR_FILE = re.compile(r"^(\d{4})-.+\.md$")


def check_one(path: Path) -> list:
    findings = []
    text = path.read_text(encoding="utf-8", errors="replace")
    for field in FIELDS:
        if not re.search(r"^- %s:" % field, text, re.M):
            findings.append("%s: missing the '%s:' field" % (path.name, field))
    m = re.search(r"^- Status:\s*(.+)$", text, re.M)
    if m and not STATUS_OK.match(m.group(1).strip()):
        findings.append("%s: status %r is not from the fixed set"
                        % (path.name, m.group(1).strip()[:40]))
    m = re.search(r"^- Alternative:\s*\n?((?:\s+.+\n?)+)", text, re.M)
    if m:
        alt = " ".join(l.strip() for l in m.group(1).splitlines())
        if len(alt) < 120:
            findings.append("%s: the Alternative is %d chars - a record "
                            "without a real alternative is a memo"
                            % (path.name, len(alt)))
        if re.search(r"^(none|n/a|nothing)$", alt.strip(), re.I):
            findings.append("%s: the Alternative is literally 'none'" % path.name)
    return findings


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/decisions")
    if not root.is_dir():
        print("FAIL cannot read %s" % root)
        return 2
    records = sorted(p for p in root.glob("*.md") if DR_FILE.match(p.name))
    names = {p.stem for p in records}
    bad = 0
    for p in records:
        for f in check_one(p):
            print("FAIL " + f)
            bad += 1
        sup = re.search(r"superseded by (DR-\d{4})", p.read_text(encoding="utf-8"))
        if sup and sup.group(1) not in {n[:7] for n in names}:
            print("FAIL %s: points at %s which does not exist" % (p.name, sup.group(1)))
            bad += 1
    if not records:
        print("FAIL no decision records found in %s" % root)
        return 1
    if not bad:
        print("decision gate: %d record(s) carry all five fields, real "
              "alternatives, valid statuses, resolvable pointers" % len(records))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
