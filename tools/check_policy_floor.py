#!/usr/bin/env python3
"""Structural gate for the policy floor (terraform/modules/policy-floor).

The floor and the evidence pack are two views of the same control: the
assignment refuses what the query detects. This gate fails the build
when the two views drift apart.

Checked facts:

  1. Every policy assignment block carries a `# DR-NNNN` comment, and
     that record exists in docs/decisions.
  2. Every assignment carries a `# detected by queries/kql/...`
     comment; that file exists, and its `evidences:` value is the SAME
     DR the assignment names. Two controls that disagree about which
     decision they serve are one control with a typo.
  3. Every policy_definition_id is a built-in definition GUID. A floor
     made of ad-hoc ids is a floor nobody audited.
  4. Every assignment sets `enforce` EXPLICITLY - the provider argument
     defaults to true, which refuses. An unset enforce ships a floor
     that refuses before anyone signed (DR-0008).
  5. Every policy exemption carries `expires_on` - an exemption
     without an end date is a policy nobody believed in.

Exit 0 clean, 1 findings, 2 unreadable directory.
"""

import re
import sys
from pathlib import Path

DR_CMT = re.compile(r"#\s*DR-(\d{4})")
QUERY_CMT = re.compile(r"detected by (\S+\.kql)", re.I)
BUILTIN_ID = re.compile(
    r"/providers/Microsoft\.Authorization/policyDefinitions/"
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
DR_FILE = re.compile(r"^(\d{4})-.+\.md$")


def parse_annotations(text: str) -> dict:
    """Map each resource line number to the comment run above it."""
    out = {}
    comments = []
    for i, line in enumerate(text.splitlines()):
        stripped = line.strip()
        if stripped.startswith("#"):
            comments.append((i, stripped))
        elif stripped.startswith('resource "'):
            out[i] = " ".join(c for _, c in comments)
            comments = []
        elif stripped:
            comments = []
    return out


def check_file(path: Path, dr_ids: set, findings: list) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    ann = parse_annotations(text)
    for m in re.finditer(r'resource\s+"[^"]*policy_assignment"\s+"(\w+)"\s*\{',
                         text):
        block_at = text[:m.start()].count("\n")
        head = m.start()
        tail = text.find("\n}", head)
        body = text[head:tail if tail > 0 else None]
        name = m.group(1)
        note = ann.get(block_at, "")
        dr = "DR-" + DR_CMT.search(note).group(1) if DR_CMT.search(note) else None
        if not dr:
            findings.append("%s: assignment %r has no # DR-NNNN comment"
                            % (path.name, name))
        elif dr not in dr_ids:
            findings.append("%s: assignment %r names %s which does not "
                            "exist" % (path.name, name, dr))
        q = QUERY_CMT.search(note)
        if not q:
            findings.append("%s: assignment %r names no detection query"
                            % (path.name, name))
        else:
            qfile = Path(q.group(1))
            if not qfile.exists():
                findings.append("%s: assignment %r detects via %s which "
                                "does not exist" % (path.name, name, q.group(1)))
            else:
                qtext = qfile.read_text(encoding="utf-8", errors="replace")
                qdr = re.search(r"evidences:\s*(DR-\d{4})", qtext)
                if dr and qdr and qdr.group(1) != dr:
                    findings.append("%s: assignment %r serves %s but its "
                                    "query serves %s - two views of "
                                    "different controls"
                                    % (path.name, name, dr, qdr.group(1)))
        pid = re.search(r'policy_definition_id\s*=\s*"([^"]+)"', body)
        if pid and not BUILTIN_ID.match(pid.group(1)):
            findings.append("%s: assignment %r uses a non-builtin policy "
                            "definition id" % (path.name, name))
        if not re.search(r'^\s*enforce\s*=', body, re.M):
            findings.append("%s: assignment %r leaves `enforce` unset - "
                            "the provider default is TRUE, this ships a "
                            "floor that refuses before anyone signed"
                            % (path.name, name))
    for m in re.finditer(r'resource\s+"[^"]*policy_exemption"\s+"(\w+)"\s*\{',
                         text):
        head = m.start()
        tail = text.find("\n}", head)
        body = text[head:tail if tail > 0 else None]
        if not re.search(r'^\s*expires_on\s*=', body, re.M):
            findings.append("%s: exemption %r has no expires_on - an "
                            "exemption without an end date is a policy "
                            "nobody believed in" % (path.name, m.group(1)))


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1
                else "terraform/modules/policy-floor")
    if not root.is_dir():
        print("FAIL cannot read %s" % root)
        return 2
    decisions = Path("docs/decisions")
    dr_ids = ({"DR-" + DR_FILE.match(p.name).group(1)
               for p in decisions.glob("*.md") if DR_FILE.match(p.name)}
              if decisions.is_dir() else set())
    files = sorted(root.glob("*.tf")) if root.is_dir() else []
    if not files:
        print("FAIL no .tf files under %s" % root)
        return 1
    findings = []
    for f in files:
        check_file(f, dr_ids, findings)
    for x in findings:
        print("FAIL " + x)
    if findings:
        return 1
    n_assign = sum(len(re.findall(r'resource\s+"[^"]*policy_assignment"',
                                  f.read_text(encoding="utf-8",
                                               errors="replace")))
                  for f in files)
    n_exempt = sum(len(re.findall(r'resource\s+"[^"]*policy_exemption"',
                                  f.read_text(encoding="utf-8",
                                               errors="replace")))
                   for f in files)
    print("policy floor gate: %d assignment(s) wired to their queries, "
          "enforce set explicitly, %d exemption(s) all dying on schedule"
          % (n_assign, n_exempt))
    return 0


if __name__ == "__main__":
    sys.exit(main())
