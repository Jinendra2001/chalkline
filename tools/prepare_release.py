#!/usr/bin/env python3
"""Fill in the publishing placeholders before the first public release. Standard library only.

  python tools/prepare_release.py --owner GITHUB_USER_OR_ORG [--author "Your Name"]
                                  [--copyright-holder "Name or Company"] [--dry-run]

--owner             replaces YOUR-GITHUB-USER everywhere it is used as a value (README, docs, plugin
                    manifests, CODEOWNERS, issue templates)
--author            name shown as the plugin author and marketplace owner (default: the owner)
--copyright-holder  rewrites the LICENSE copyright line (leave it out to keep "Chalkline contributors";
                    if an employer owns the work, use the employer's legal name)

Afterwards run `python tools/validate_skill.py --release`; it fails while any placeholder remains.
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_skill import PLACEHOLDER, PLACEHOLDER_OK, ROOT, text_files  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--owner", required=True)
    ap.add_argument("--author")
    ap.add_argument("--copyright-holder")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    if not re.match(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$", a.owner) or "--" in a.owner:
        raise SystemExit("--owner must be a GitHub user or organisation name, e.g. octocat")
    author = a.author or a.owner
    changed = []
    for rel, f in text_files():
        if rel in PLACEHOLDER_OK:
            continue
        text = f.read_text(encoding="utf-8")
        if PLACEHOLDER in text:
            changed.append("%s (%d)" % (rel, text.count(PLACEHOLDER)))
            if not a.dry_run:
                f.write_text(text.replace(PLACEHOLDER, a.owner), encoding="utf-8")
    for name, key in (("plugin.json", "author"), (".claude-plugin/plugin.json", "author"),
                      (".claude-plugin/marketplace.json", "owner")):
        p = ROOT / name
        data = json.loads(p.read_text())
        if data.get(key, {}).get("name") != author:
            data.setdefault(key, {})["name"] = author
            changed.append("%s %s.name" % (name, key))
            if not a.dry_run:
                p.write_text(json.dumps(data, indent=2) + "\n")
    if a.copyright_holder:
        lic = ROOT / "LICENSE"
        text = lic.read_text()
        new = re.sub(r"^Copyright \(c\) .*$", "Copyright (c) %d %s" % (datetime.date.today().year, a.copyright_holder), text, count=1, flags=re.M)
        if new != text:
            changed.append("LICENSE copyright line")
            if not a.dry_run:
                lic.write_text(new)
    print(("Would change" if a.dry_run else "Changed") + (":\n  " + "\n  ".join(changed) if changed else ": nothing (already prepared)."))
    if not a.dry_run:
        print("Next: python tools/validate_skill.py --release")
    return 0


if __name__ == "__main__":
    sys.exit(main())
