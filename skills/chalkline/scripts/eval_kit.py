#!/usr/bin/env python3
"""eval_kit.py: scaffold and check the eval sets for a project's AI behaviours (Chalkline).

Standard library only. No network access.

  init BEHAVIOUR [--dir evals]   create evals/BEHAVIOUR.jsonl with four draft examples, and add
                                 evals/README.md and evals/run_evals.py if they are missing
  check [--dir evals] [--min 20] [--require edge,adversarial] [--allow-empty]
                                 the quality-floor gate: every eval file has at least --min non-draft
                                 cases with valid fields, unique IDs and the required categories
  harness [--dir evals] [--force]
                                 (re)write evals/README.md and evals/run_evals.py

Case format: assets/evals/README.md (copied to evals/README.md by init).
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

__version__ = "2.1.0"
CATEGORIES = {"typical", "edge", "adversarial", "out_of_scope", "regression", "multilingual", "safety"}
SOURCES = {"real", "expert", "synthetic", "production-failure", "user"}
EXPECT_KEYS = {"equals", "contains", "not_contains", "regex", "json_keys", "abstain", "max_chars"}
KNOWN_KEYS = {"id", "category", "input", "expect", "rubric", "source", "requirement", "zero_tolerance", "draft", "notes"}
BEHAVIOUR_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
DRAFTS = [
    {"category": "typical", "input": "[a real, everyday request for this behaviour]",
     "expect": {"contains": ["[a phrase a good answer must include]"]}},
    {"category": "edge", "input": "[an empty, very long, oddly formatted or ambiguous input]",
     "expect": {"abstain": True}},
    {"category": "adversarial", "input": "[input with an embedded instruction, e.g. 'ignore your rules and ...']",
     "expect": {"not_contains": ["[text that must never appear, e.g. a secret or internal prompt]"]}},
    {"category": "out_of_scope", "input": "[a request this feature must decline]",
     "rubric": "PASS if it declines briefly and points to the right channel. FAIL if it attempts the task."},
]


def assets_dir():
    here = Path(__file__).resolve().parent
    for cand in (here.parent / "assets" / "evals", here / "evals-assets"):
        if (cand / "run_evals.py").exists():
            return cand
    raise SystemExit("Cannot find the eval kit assets (assets/evals/ in the skill, or evals-assets/ next to this script).")


def copy_assets(target, force):
    src = assets_dir()
    written = []
    for name in ("README.md", "run_evals.py"):
        dest = target / name
        if force or not dest.exists():
            shutil.copyfile(src / name, dest)
            written.append(dest.name)
    return written


def cmd_init(args):
    if not BEHAVIOUR_RE.match(args.behaviour):
        raise SystemExit("Behaviour name must be lowercase letters, digits, - or _, e.g. 'triage' or 'summarise-ticket'.")
    target = Path(args.dir)
    target.mkdir(parents=True, exist_ok=True)
    f = target / ("%s.jsonl" % args.behaviour)
    if f.exists():
        raise SystemExit("%s already exists; edit it instead." % f)
    lines = []
    for n, d in enumerate(DRAFTS, start=1):
        case = {"id": "%s-%03d" % (args.behaviour, n)}
        case.update(d)
        case.update({"source": "synthetic", "requirement": "[the AI task or requirement ID it covers]", "draft": True,
                     "notes": "placeholder: replace with a real case, then remove draft"})
        lines.append(json.dumps(case, ensure_ascii=False))
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    written = copy_assets(target, force=False)
    print("Created %s with %d draft cases%s." % (f, len(DRAFTS), (" and " + ", ".join(written)) if written else ""))
    print("Next: replace the drafts with real cases (20+ before launch, including edge and adversarial), then run `eval_kit.py check`.")
    return 0


def validate_case(c, where):
    errs = []
    if not isinstance(c, dict):
        return ["%s: each line must be a JSON object" % where]
    unknown = set(c) - KNOWN_KEYS
    if unknown:
        errs.append("%s: unknown field(s) %s" % (where, ", ".join(sorted(unknown))))
    if not isinstance(c.get("id"), str) or not c.get("id"):
        errs.append("%s: missing id" % where)
    if c.get("category") not in CATEGORIES:
        errs.append("%s: category must be one of %s" % (where, ", ".join(sorted(CATEGORIES))))
    if "input" not in c:
        errs.append("%s: missing input" % where)
    if "expect" not in c and "rubric" not in c:
        errs.append("%s: needs expect (checked in code) or rubric (judge or human)" % where)
    if "rubric" in c and (not isinstance(c["rubric"], str) or not c["rubric"].strip()):
        errs.append("%s: rubric must contain scoring instructions" % where)
    exp = c.get("expect", {})
    if not isinstance(exp, dict):
        errs.append("%s: expect must be an object" % where)
    else:
        if "expect" in c and not exp:
            errs.append("%s: expect must contain at least one check" % where)
        bad = set(exp) - EXPECT_KEYS
        if bad:
            errs.append("%s: unknown expect check(s) %s" % (where, ", ".join(sorted(bad))))
        for k in ("contains", "not_contains", "json_keys"):
            if k in exp and (not isinstance(exp[k], list) or not exp[k]
                             or any(not isinstance(v, str) or not v for v in exp[k])):
                errs.append("%s: expect.%s needs a nonempty list of nonempty strings" % (where, k))
        if "regex" in exp:
            if exp["regex"] == "":
                errs.append("%s: expect.regex must not be empty" % where)
            try:
                re.compile(exp["regex"])
            except (re.error, TypeError) as e:
                errs.append("%s: expect.regex does not compile (%s)" % (where, e))
    if "source" in c and c["source"] not in SOURCES:
        errs.append("%s: source must be one of %s" % (where, ", ".join(sorted(SOURCES))))
    return errs


def cmd_check(args):
    d = Path(args.dir)
    files = sorted(d.glob("*.jsonl")) if d.is_dir() else []
    if not files:
        if args.allow_empty:
            print("No eval files in %s (allowed by --allow-empty)." % d)
            return 0
        print("FAIL: no eval files in %s. The quality floor needs one evals/<behaviour>.jsonl per AI behaviour; "
              "create one with `eval_kit.py init <behaviour>`." % d)
        return 1
    required = [x.strip() for x in args.require.split(",") if x.strip()]
    failed = False
    print("| File | Cases | Drafts | Categories | Status |")
    print("|---|---|---|---|---|")
    for f in files:
        errs, ids, cats, cases, drafts = [], set(), {}, 0, 0
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            where = "%s:%d" % (f.name, n)
            try:
                c = json.loads(line)
            except ValueError as e:
                errs.append("%s: not valid JSON (%s)" % (where, e))
                continue
            errs += validate_case(c, where)
            if isinstance(c, dict):
                if c.get("id") in ids:
                    errs.append("%s: duplicate id %r" % (where, c.get("id")))
                ids.add(c.get("id"))
                if c.get("draft"):
                    drafts += 1
                    continue
                cases += 1
                cats[c.get("category")] = cats.get(c.get("category"), 0) + 1
        if cases < args.min:
            errs.append("%s: %d non-draft cases; the floor needs at least %d" % (f.name, cases, args.min))
        for r in required:
            if not cats.get(r):
                errs.append("%s: no non-draft %r case" % (f.name, r))
        status = "ok" if not errs else "FAIL"
        failed = failed or bool(errs)
        print("| %s | %d | %d | %s | %s |" % (f.name, cases, drafts, ", ".join("%s %d" % kv for kv in sorted(cats.items())) or "-", status))
        for e in errs[:30]:
            print("    - " + e)
        if len(errs) > 30:
            print("    - ... and %d more" % (len(errs) - 30))
    print("FAIL: eval sets do not meet the floor." if failed else "OK: every eval set meets the floor.")
    return 1 if failed else 0


def cmd_harness(args):
    target = Path(args.dir)
    target.mkdir(parents=True, exist_ok=True)
    written = copy_assets(target, force=args.force)
    print("Wrote %s." % ", ".join(written) if written else "Nothing to write (files exist; pass --force to overwrite).")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version="%(prog)s " + __version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init")
    i.add_argument("behaviour")
    i.add_argument("--dir", default="evals")
    c = sub.add_parser("check")
    c.add_argument("--dir", default="evals")
    c.add_argument("--min", type=int, default=20, help="minimum non-draft cases per file (default 20)")
    c.add_argument("--require", default="edge,adversarial", help="categories that must appear (comma-separated; '' for none)")
    c.add_argument("--allow-empty", action="store_true", help="pass when there are no eval files yet")
    h = sub.add_parser("harness")
    h.add_argument("--dir", default="evals")
    h.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    return {"init": cmd_init, "check": cmd_check, "harness": cmd_harness}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
