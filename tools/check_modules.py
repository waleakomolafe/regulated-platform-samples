#!/usr/bin/env python3
"""Structural gate for Terraform modules (terraform/modules/*).

The repository's thesis is governance carried inside the artifact, and
the artifact that started it was a module. This gate fails the build
when a module stops carrying it.

Checked facts:

  1. A module is whole: main.tf, variables.tf, outputs.tf, versions.tf
     and a README. A module missing a file is a module somebody is
     still typing.
  2. Every variable has a description of at least 20 characters.
     Governance starts with being able to say what a thing is.
  3. Every module carries at least one validation block. A module with
     no validation is a module without opinions.
  4. Every output has a description. Outputs are the module's promises;
     an undescribed promise is an unnamed one.
  5. versions.tf pins required_version and at least one provider with a
     version floor.
  6. The README names its reasoning: at least one DR-NNNN reference
     that resolves to docs/decisions. A module that cannot point at
     why it exists is a copy-paste.

Exit 0 clean, 1 findings, 2 unreadable root.
"""

import re
import sys
from pathlib import Path

FILES = ("main.tf", "variables.tf", "outputs.tf", "versions.tf", "README.md")
BLOCK = r'%s\s+"[^"]+"\s*\{\n(.*?)\n\}'
DR_REF = re.compile(r"(?:DR-|docs/decisions/)(\d{4})")
DR_FILE = re.compile(r"^(\d{4})-.+\.md$")


def hcl_blocks(text: str, kind: str) -> list:
    """Yield (name, body) for top-level blocks of the given kind."""
    out = []
    for m in re.finditer(r'%s\s+"([^"]+)"\s*\{\n(.*?)\n\}' % kind,
                         text, re.S):
        out.append((m.group(1), m.group(2)))
    return out


def check_module(module: Path, dr_ids: set, findings: list) -> None:
    name = module.parent.name if module.name == "README.md" else module.name
    for f in FILES:
        if not (module / f).exists():
            findings.append("%s: missing %s - a module missing a file is "
                            "a module somebody is still typing" % (name, f))
    var_text = (module / "variables.tf").read_text(
        encoding="utf-8", errors="replace") if (module / "variables.tf").exists() else ""
    for vname, body in hcl_blocks(var_text, "variable"):
        m = re.search(r'description\s*=\s*"([^"]*)"', body)
        if not m or len(m.group(1)) < 20:
            findings.append("%s: variable %r has no real description - "
                            "governance starts with being able to say "
                            "what a thing is" % (name, vname[:30]))
    total_validations = len(re.findall(r"^\s*validation\s*\{",
                                       var_text, re.M))
    if total_validations == 0:
        findings.append("%s: no validation blocks - a module with no "
                        "validation is a module without opinions" % name)
    out_text = (module / "outputs.tf").read_text(
        encoding="utf-8", errors="replace") if (module / "outputs.tf").exists() else ""
    for oname, body in hcl_blocks(out_text, "output"):
        m = re.search(r'description\s*=\s*"([^"]*)"', body)
        if not m or len(m.group(1)) < 20:
            findings.append("%s: output %r has no real description - "
                            "outputs are promises, an undescribed "
                            "promise is an unnamed one" % (name, oname[:30]))
    ver_text = (module / "versions.tf").read_text(
        encoding="utf-8", errors="replace") if (module / "versions.tf").exists() else ""
    if "required_version" not in ver_text:
        findings.append("%s: versions.tf pins no required_version" % name)
    if not re.search(r'^\s*version\s*=\s*">=', ver_text, re.M):
        findings.append("%s: no provider version floor in versions.tf" % name)
    readme = (module / "README.md").read_text(
        encoding="utf-8", errors="replace") if (module / "README.md").exists() else ""
    refs = {"DR-" + d for d in DR_REF.findall(readme)} if readme else set()
    if readme and not refs:
        findings.append("%s: README names no DR - a module that cannot "
                        "point at why it exists is a copy-paste" % name)
    for dr in sorted(refs):
        if dr not in dr_ids:
            findings.append("%s: README points at %s which does not "
                            "exist" % (name, dr))


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "terraform/modules")
    if not root.is_dir():
        print("FAIL cannot read %s" % root)
        return 2
    decisions = Path("docs/decisions")
    dr_ids = ({"DR-" + DR_FILE.match(p.name).group(1)
               for p in decisions.glob("*.md") if DR_FILE.match(p.name)}
              if decisions.is_dir() else set())
    modules = sorted({p.parent for p in root.glob("*/main.tf")})
    if not modules:
        print("FAIL no modules found under %s" % root)
        return 1
    findings = []
    for mod in modules:
        check_module(mod, dr_ids, findings)
    for f in findings:
        print("FAIL " + f)
    if findings:
        return 1
    n_valid = sum(len(re.findall(r"^\s*validation\s*\{",
                                 (m / "variables.tf").read_text(
                                     encoding="utf-8", errors="replace"), re.M))
                  for m in modules)
    print("module gate: %d module(s) whole, described, opinionated "
          "(%d validation blocks), versioned, and pointing at their "
          "reasoning" % (len(modules), n_valid))
    return 0


if __name__ == "__main__":
    sys.exit(main())
