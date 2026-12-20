#!/usr/bin/env python3
"""export_tasks.py: turn the build order and backlog in 11-delivery-roadmap.md into tasks (Chalkline).

Standard library only. No network access, and it never creates issues itself: the `gh` format prints
commands for a person to review and run.

  python export_tasks.py [--docs docs] [--format md|csv|json|gh] [--out FILE] [--label chalkline]

  md    a checklist, ready to save as docs/tasks.md
  csv   Title, Description, Priority, Labels, Requirements, Estimate (imports into Jira, Linear, GitHub Projects)
  json  for scripts
  gh    `gh issue create ...` commands; review them, then run the ones you want
"""
import argparse
import csv
import io
import json
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blueprint_index as bi  # noqa: E402  (same folder)

__version__ = "2.1.0"


def col(header, *names):
    low = [h.strip().lower().strip("`") for h in header]
    for n in names:
        for k, h in enumerate(low):
            if n in h:
                return k
    return None


def table_under(lines, heading_word):
    """Rows of the first table after a '## ...' heading that contains heading_word."""
    start = next((i for i, l in enumerate(lines) if l.startswith("## ") and heading_word in l.lower()), None)
    if start is None:
        return None, []
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    for _, header, rows in bi.iter_tables(lines[start + 1:end]):
        return header, [cells for _, cells in rows if any(c.strip() for c in cells[1:])]
    return None, []


def collect(docs_dir):
    p = docs_dir / "11-delivery-roadmap.md"
    if not p.exists():
        raise SystemExit("Not found: %s (the roadmap is written in Phase 9)" % p)
    lines = p.read_text(encoding="utf-8").split("\n")
    tasks = []
    header, rows = table_under(lines, "first build tasks")
    if header:
        t, r, d, e = col(header, "task"), col(header, "linked"), col(header, "definition of done"), col(header, "est")
        for n, cells in enumerate(rows, start=1):
            get = lambda k: cells[k].strip() if k is not None and k < len(cells) else ""
            num = cells[0].strip() or str(n)
            tasks.append({"kind": "build-order", "key": "B%s" % num.strip("#. "), "title": get(t), "requirements": bi.ID_RE.findall(get(r)),
                          "done": get(d), "estimate": get(e), "priority": "P0", "depends": "", "owner": "", "rerun": ""})
    header, rows = table_under(lines, "backlog")
    if header:
        i, it, r, pr, e, dep, own, rr = (col(header, "id"), col(header, "item"), col(header, "linked"), col(header, "priority"),
                                         col(header, "est"), col(header, "depends"), col(header, "owner"), col(header, "skill-rerun", "rerun"))
        for cells in rows:
            get = lambda k: cells[k].strip() if k is not None and k < len(cells) else ""
            tasks.append({"kind": "backlog", "key": get(i), "title": get(it), "requirements": bi.ID_RE.findall(get(r)),
                          "done": "", "estimate": get(e), "priority": get(pr), "depends": get(dep), "owner": get(own),
                          "rerun": get(rr).strip("`").replace("skill-rerun:", "").strip()})
    return [t for t in tasks if t["title"]]


def body(t):
    out = []
    if t["requirements"]:
        out.append("Requirements: %s" % ", ".join(t["requirements"]))
    if t["done"]:
        out.append("Definition of done: %s" % t["done"])
    if t["depends"]:
        out.append("Depends on: %s" % t["depends"])
    if t["rerun"]:
        out.append("Before starting: run Chalkline in '%s' mode (skill-rerun tag)." % t["rerun"])
    if t["requirements"]:
        out.append("Context: python tools/chalkline/blueprint_index.py pack %s --budget 6000" % " ".join(t["requirements"][:3]))
    out.append("Source: docs/11-delivery-roadmap.md (%s)" % ("first build tasks" if t["kind"] == "build-order" else "backlog %s" % t["key"]))
    return "\n".join(out)


def labels(t, base):
    out = [base, t["kind"]]
    if re.match(r"^P\d$", t["priority"] or ""):
        out.append(t["priority"])
    if t["rerun"]:
        out.append("skill-rerun:%s" % t["rerun"])
    return out


def render(tasks, fmt, base):
    if fmt == "json":
        return json.dumps(tasks, indent=1)
    if fmt == "csv":
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["Title", "Description", "Priority", "Labels", "Requirements", "Estimate"])
        for t in tasks:
            w.writerow([t["title"], body(t), t["priority"], " ".join(labels(t, base)), " ".join(t["requirements"]), t["estimate"]])
        return buf.getvalue()
    if fmt == "gh":
        out = ["# Review before running. Labels must exist in the repo (gh label create NAME) or gh will refuse.",
               "# Nothing below has been run."]
        for t in tasks:
            title = ("[%s] %s" % (t["key"], t["title"])) if t["key"] else t["title"]
            label_args = " ".join("--label %s" % shlex.quote(x) for x in labels(t, base))
            out.append("gh issue create --title %s --body %s %s" % (shlex.quote(title), shlex.quote(body(t)), label_args))
        return "\n".join(out) + "\n"
    out = ["# Tasks", "", "> 3-line summary: %d build-order tasks · %d backlog items · exported from 11-delivery-roadmap.md" % (
        sum(1 for t in tasks if t["kind"] == "build-order"), sum(1 for t in tasks if t["kind"] == "backlog")),
        "> Regenerate with `export_tasks.py --format md --out docs/tasks.md`; edit the roadmap, not this file.", ""]
    for kind, title in (("build-order", "## Build order"), ("backlog", "## Backlog")):
        items = [t for t in tasks if t["kind"] == kind]
        if not items:
            continue
        out.append(title)
        for t in items:
            meta = [x for x in (", ".join(t["requirements"]), t["priority"] if kind == "backlog" else "", t["estimate"] and "est. " + t["estimate"],
                                t["rerun"] and "skill-rerun: " + t["rerun"]) if x]
            out.append("- [ ] **%s** %s%s" % (t["key"], t["title"], (" (%s)" % " · ".join(meta)) if meta else ""))
            if t["done"]:
                out.append("  - Done when: %s" % t["done"])
        out.append("")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version="%(prog)s " + __version__)
    ap.add_argument("--docs", default="docs")
    ap.add_argument("--format", choices=["md", "csv", "json", "gh"], default="md")
    ap.add_argument("--out")
    ap.add_argument("--label", default="chalkline", help="label added to every task (default chalkline)")
    args = ap.parse_args(argv)
    tasks = collect(Path(args.docs))
    if not tasks:
        print("No tasks found: fill the 'First build tasks' and 'Backlog' tables in 11-delivery-roadmap.md first.")
        return 1
    text = render(tasks, args.format, args.label)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print("Wrote %d tasks to %s" % (len(tasks), args.out))
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
