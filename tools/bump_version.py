#!/usr/bin/env python3
"""Set the release version everywhere it is recorded. Standard library only.

  python tools/bump_version.py 2.1.0

Updates VERSION, metadata.version in skills/*/SKILL.md, version in both plugin manifests, and
__version__ in every bundled script. tools/validate_skill.py checks that they all agree. Add the
CHANGELOG entry yourself: it is the part a person has to write.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(argv):
    if len(argv) != 1 or not re.match(r"^\d+\.\d+\.\d+$", argv[0]):
        print(__doc__)
        return 2
    v = argv[0]
    (ROOT / "VERSION").write_text(v + "\n")
    changed = ["VERSION"]
    for sk in sorted((ROOT / "skills").glob("*/SKILL.md")):
        t = sk.read_text(encoding="utf-8")
        new = re.sub(r'^(  version: )"[^"]*"', r'\g<1>"%s"' % v, t, count=1, flags=re.M)
        if new != t:
            sk.write_text(new, encoding="utf-8")
            changed.append(str(sk.relative_to(ROOT)))
    for pj in (ROOT / "plugin.json", ROOT / ".claude-plugin" / "plugin.json"):
        data = json.loads(pj.read_text())
        if data.get("version") != v:
            data["version"] = v
            pj.write_text(json.dumps(data, indent=2) + "\n")
            changed.append(str(pj.relative_to(ROOT)))
    for py in sorted((ROOT / "skills").glob("*/scripts/*.py")):
        t = py.read_text(encoding="utf-8")
        new = re.sub(r'^__version__ = "[^"]*"', '__version__ = "%s"' % v, t, count=1, flags=re.M)
        if new != t:
            py.write_text(new, encoding="utf-8")
            changed.append(str(py.relative_to(ROOT)))
    print("Set version %s in:\n  %s" % (v, "\n  ".join(changed)))
    print("Now add a '## %s' entry to CHANGELOG.md and run: python tools/validate_skill.py" % v)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
