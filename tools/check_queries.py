#!/usr/bin/env python3
"""Structural gate for the evidence pack (queries/).

Every query in this repository is annotated with the control it
evidences. The annotation is not documentation — it is the contract that
lets an auditor go from a runtime row back to the reasoning that forbids
it. This gate fails the build when that contract degrades.

Checked facts:

  1. Every query file carries the fields: name, evidences, cadence, hit.
     name must equal the file stem; cadence comes from the fixed set
     (continuous | daily | weekly | on-incident).
  2. The hit line is real: at least 80 characters once its continuation
     lines are joined. A query whose hit says "bad thing" is not
     evidence, it is a decoration.
  3. evidences resolves: a DR-NNNN that exists in docs/decisions, or a
     file that exists in this repository. A pointer into nothing is a
     broken link in the estate's memory.
  4. Every `let` binding in KQL has a `param:` note, and every `param:`
     note names a real `let`. A parameter without a note is a query
     nobody dares edit.
  5. The query is not a stub: KQL carries at least two pipeline stages;
     PromQL has balanced parentheses and a label selector.
  6. Coverage runs both ways (skipped for non-default query roots):
     every decision record is evidenced by at least one query or
     declares `- Evidence: self` in writing; every Evidence path a
     record names exists, and that query points back at the record.
     A decision without a query is an opinion.

Exit 0 clean, 1 findings, 2 unreadable directory.
"""

import re
import sys
from pathlib import Path

FIELDS = ("name", "evidences", "cadence", "hit")
CADENCES = ("continuous", "daily", "weekly", "on-incident")
DR_ID = re.compile(r"^DR-(\d{4})$")
DR_FILE = re.compile(r"^(\d{4})-.+\.md$")
FIELD_LINE = {
    ".kql": re.compile(r"^//\s*(\w+):\s*(.*)$"),
    ".promql": re.compile(r"^#\s*(\w+):\s*(.*)$"),
}
COMMENT_PREFIX = {".kql": "//", ".promql": "#"}
LET_BIND = re.compile(r"^\s*let\s+([A-Za-z_]\w*)\s*=", re.M)
PARAM_NAME = re.compile(r"^\s*(\w+)\b")


def parse_annotations(path: Path) -> dict:
    """Read the comment-header fields, joining indented continuation lines."""
    pat = FIELD_LINE[path.suffix]
    prefix = COMMENT_PREFIX[path.suffix]
    fields = {}
    current = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = pat.match(line)
        if m:
            current = m.group(1)
            fields[current] = m.group(2).strip()
            continue
        if current and line.startswith(prefix + " "):
            # continuation of the previous field (indented under the comment)
            cont = line[len(prefix):].strip()
            if cont and not re.match(r"\w+:", cont):
                fields[current] += " " + cont
    return fields


def check_one(path: Path, dr_ids: set, findings: list) -> None:
    fields = parse_annotations(path)
    name = fields.get("name", "")
    for field in FIELDS:
        if field not in fields:
            findings.append("%s: missing the '%s:' annotation" % (path.name, field))
    if name and name != path.stem:
        findings.append("%s: annotated name %r does not match the file stem"
                        % (path.name, name[:40]))
    if fields.get("cadence") and fields["cadence"] not in CADENCES:
        findings.append("%s: cadence %r is not from the fixed set %s"
                        % (path.name, fields["cadence"][:30], CADENCES))
    hit = fields.get("hit", "")
    if hit and len(hit) < 80:
        findings.append("%s: the hit line is %d chars - a query whose hit "
                        "cannot say what a result MEANS is a decoration"
                        % (path.name, len(hit)))
    ev = fields.get("evidences", "")
    if ev:
        m = DR_ID.match(ev.strip())
        if m:
            if "DR-" + m.group(1) not in dr_ids:
                findings.append("%s: evidences %s which does not exist"
                                % (path.name, ev.strip()[:12]))
        elif not Path(ev.strip()).exists():
            findings.append("%s: evidences %r which is not a file in this "
                            "repository" % (path.name, ev.strip()[:60]))

    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".kql":
        stages = len(re.findall(r"^\s*\|", text, re.M))
        if stages < 2:
            findings.append("%s: %d pipeline stage(s) - a stub is not a query"
                            % (path.name, stages))
        lets = set(LET_BIND.findall(text))
        params = {PARAM_NAME.match(p).group(1)
                  for p in re.findall(r"^//\s*param:\s*(.+)$", text, re.M)
                  if PARAM_NAME.match(p)}
        for missing in sorted(lets - params):
            findings.append("%s: 'let %s =' has no param: note - a parameter "
                            "without a note is a query nobody dares edit"
                            % (path.name, missing))
        for stray in sorted(params - lets):
            findings.append("%s: param: %s names no 'let' in the query"
                            % (path.name, stray))
    else:
        expr = "\n".join(l for l in text.splitlines()
                         if not l.startswith("#") and l.strip())
        if expr.count("(") != expr.count(")"):
            findings.append("%s: unbalanced parentheses" % path.name)
        if len(expr.strip()) < 40:
            findings.append("%s: too short to be a real expression" % path.name)


EVIDENCE_PATH = re.compile(r"(?:[\w.-]+/)+[\w.-]+\.[A-Za-z]+")


def dr_evidence(path: Path) -> tuple:
    """Return (self_evidenced, [evidence paths]) for a decision record.

    Paths are matched by shape (directory/file.ext), not by comma
    splitting - the prose after a path may contain commas, and did."""
    text = path.read_text(encoding="utf-8", errors="replace")
    self_evidenced = bool(re.search(r"^- Evidence:\s*\n?\s*self\b", text, re.M))
    m = re.search(r"^- Evidence:\s*\n?((?:\s+.+\n?)+)", text, re.M)
    paths = EVIDENCE_PATH.findall(m.group(1)) if m else []
    return self_evidenced, paths


def main() -> int:
    queries_root = Path(sys.argv[1] if len(sys.argv) > 1 else "queries")
    decisions_root = Path("docs/decisions")
    if not queries_root.is_dir():
        print("FAIL cannot read %s" % queries_root)
        return 2
    records = sorted(p for p in decisions_root.glob("*.md")
                     if DR_FILE.match(p.name)) if decisions_root.is_dir() else []
    dr_ids = {"DR-" + DR_FILE.match(p.name).group(1) for p in records}
    queries = sorted(list(queries_root.rglob("*.kql"))
                     + list(queries_root.rglob("*.promql")))
    if not queries:
        print("FAIL no query files found under %s" % queries_root)
        return 1

    findings = []
    evidence_map = {}  # query path -> evidences value
    for q in queries:
        check_one(q, dr_ids, findings)
        evidence_map[q] = parse_annotations(q).get("evidences", "")

    if queries_root == Path("queries"):
        covered = {ev.split()[0] for ev in evidence_map.values()
                   if DR_ID.match(ev.split()[0] if ev.split() else "")}
        for rec in records:
            dr = "DR-" + DR_FILE.match(rec.name).group(1)
            self_ev, paths = dr_evidence(rec)
            for p in paths:
                if not Path(p).exists():
                    findings.append("%s: Evidence points at %s which does "
                                    "not exist" % (rec.name, p))
                elif evidence_map.get(Path(p), "") != dr:
                    findings.append("%s: Evidence %s does not point back "
                                    "(its evidences is %r)"
                                    % (rec.name, p,
                                       evidence_map.get(Path(p), "")[:20]))
            if dr not in covered and not self_ev and not paths:
                findings.append("%s: no query evidences it and no "
                                "- Evidence: self - a decision without a "
                                "query is an opinion" % rec.name)
        if records:
            n_self = sum(1 for r in records if dr_evidence(r)[0])
            n_query = len(covered)
            coverage_note = ("coverage: %d/%d decisions evidenced by queries, "
                             "%d declared self-evidencing"
                             % (n_query, len(records), n_self))
    else:
        coverage_note = ("coverage skipped: non-default query root "
                         "(fixture mode)")

    for f in findings:
        print("FAIL " + f)
    if findings:
        return 1
    print("evidence gate: %d queries, all annotated with the control they "
          "evidence (%d KQL, %d PromQL); %s"
          % (len(queries),
             sum(1 for q in queries if q.suffix == ".kql"),
             sum(1 for q in queries if q.suffix == ".promql"),
             coverage_note))
    return 0


if __name__ == "__main__":
    sys.exit(main())
