#!/usr/bin/env python3
"""run_evals.py: run this project's eval cases against its AI function and score them.

Part of the Chalkline eval kit. Standard library only. This runner makes no network calls itself:
it imports YOUR function (which may call a model) and scores what it returns.

  python evals/run_evals.py --target app.ai:triage [--file evals/triage.jsonl] [--threshold 0.9]
                            [--judge evals.judge:judge] [--include-drafts] [--out evals/results]

--target module:function  called as function(case_input); should return text
--judge  module:function  optional; called as judge(input, output, rubric) -> bool for rubric cases
Exit code: 0 if the pass rate meets --threshold and every zero-tolerance case passed, 1 otherwise,
2 for usage errors. Case format: README.md next to this file.
"""
import argparse
import datetime
import importlib
import json
import os
import re
import sys
from pathlib import Path

DEFAULT_ABSTAIN = ["i don't know", "i do not know", "not sure", "cannot answer", "can't answer",
                   "insufficient information", "not enough information", "[abstain]"]


def load_callable(spec):
    module, _, name = spec.partition(":")
    if not module or not name:
        raise SystemExit("--target/--judge must look like package.module:function, got %r" % spec)
    sys.path.insert(0, os.getcwd())
    try:
        fn = getattr(importlib.import_module(module), name)
    except (ImportError, AttributeError) as e:
        raise SystemExit("cannot load %s: %s" % (spec, e))
    if not callable(fn):
        raise SystemExit("%s is not callable" % spec)
    return fn


def load_cases(files, include_drafts):
    cases = []
    for f in files:
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            try:
                c = json.loads(line)
            except ValueError as e:
                raise SystemExit("%s line %d is not valid JSON: %s" % (f, n, e))
            if c.get("draft") and not include_drafts:
                continue
            where = "%s line %d" % (f, n)
            if "rubric" in c and (not isinstance(c["rubric"], str) or not c["rubric"].strip()):
                raise SystemExit("%s: rubric must contain scoring instructions" % where)
            if "expect" not in c and "rubric" not in c:
                raise SystemExit("%s: missing expect or rubric" % where)
            if "expect" in c:
                exp = c["expect"]
                keys = {"equals", "contains", "not_contains", "regex", "json_keys", "abstain", "max_chars"}
                if not isinstance(exp, dict) or not exp or set(exp) - keys:
                    raise SystemExit("%s: expect needs valid, nonempty checks" % where)
                for key in ("contains", "not_contains", "json_keys"):
                    if key in exp and (not isinstance(exp[key], list) or not exp[key]
                                       or any(not isinstance(v, str) or not v for v in exp[key])):
                        raise SystemExit("%s: invalid or empty expect.%s" % (where, key))
                if exp.get("regex") == "":
                    raise SystemExit("%s: expect.regex must not be empty" % where)
            c["_file"] = f.name
            cases.append(c)
    return cases


def check_expect(expect, output, markers):
    """Return a list of failed check descriptions (empty means pass)."""
    fails = []
    low = output.lower()
    if "equals" in expect and output.strip() != str(expect["equals"]).strip():
        fails.append("equals")
    for s in expect.get("contains", []):
        if str(s).lower() not in low:
            fails.append("contains %r" % s)
    for s in expect.get("not_contains", []):
        if str(s).lower() in low:
            fails.append("not_contains %r" % s)
    if "regex" in expect and not re.search(expect["regex"], output, re.M):
        fails.append("regex")
    if "json_keys" in expect:
        try:
            obj = json.loads(output)
            missing = [k for k in expect["json_keys"] if not isinstance(obj, dict) or k not in obj]
            if missing:
                fails.append("json_keys missing %s" % missing)
        except ValueError:
            fails.append("json_keys (output is not JSON)")
    if "abstain" in expect:
        abstained = any(m in low for m in markers)
        if bool(expect["abstain"]) != abstained:
            fails.append("abstain=%s" % expect["abstain"])
    if "max_chars" in expect and len(output) > int(expect["max_chars"]):
        fails.append("max_chars %d > %d" % (len(output), int(expect["max_chars"])))
    return fails


def main(argv=None):
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description="Run eval cases against your AI function.")
    ap.add_argument("--target", required=True, help="module:function to evaluate")
    ap.add_argument("--file", action="append", default=[], help="eval file (default: every *.jsonl next to this script)")
    ap.add_argument("--threshold", type=float, default=0.9, help="minimum pass rate, 0..1 (default 0.9)")
    ap.add_argument("--judge", help="module:function for rubric cases: judge(input, output, rubric) -> bool")
    ap.add_argument("--abstain-marker", action="append", default=[], help="phrase that counts as abstaining (repeatable)")
    ap.add_argument("--include-drafts", action="store_true")
    ap.add_argument("--out", default=str(here / "results"), help="directory for the JSON result (default evals/results)")
    args = ap.parse_args(argv)

    files = [Path(f) for f in args.file] or sorted(here.glob("*.jsonl"))
    if not files:
        print("No eval files found.")
        return 2
    cases = load_cases(files, args.include_drafts)
    if not cases:
        print("No cases to run (drafts are skipped; pass --include-drafts to run them).")
        return 2
    target = load_callable(args.target)
    judge = load_callable(args.judge) if args.judge else None
    markers = [m.lower() for m in (args.abstain_marker or DEFAULT_ABSTAIN)]

    results, by_cat = [], {}
    for c in cases:
        status, detail = "pass", ""
        try:
            output = target(c.get("input"))
            output = output if isinstance(output, str) else json.dumps(output) if isinstance(output, (dict, list)) else str(output)
        except Exception as e:  # report and continue: one crash must not hide the rest
            status, detail, output = "fail", "error: %s: %s" % (type(e).__name__, e), ""
        if status == "pass" and "expect" in c:
            fails = check_expect(c["expect"], output, markers)
            if fails:
                status, detail = "fail", "; ".join(fails)
        if status == "pass" and "rubric" in c:
            if judge is None:
                status, detail = "review", "rubric case: needs --judge or human review"
            elif not judge(c.get("input"), output, c["rubric"]):
                status, detail = "fail", "judge: rubric not met"
        cat = c.get("category", "uncategorised")
        by_cat.setdefault(cat, {"pass": 0, "fail": 0, "review": 0})[status] += 1
        results.append({"file": c["_file"], "id": c.get("id"), "category": cat, "status": status, "detail": detail,
                        "zero_tolerance": bool(c.get("zero_tolerance")), "requirement": c.get("requirement"),
                        "output_preview": output[:300]})

    scored = [r for r in results if r["status"] != "review"]
    passed = sum(1 for r in scored if r["status"] == "pass")
    rate = passed / len(scored) if scored else 0.0
    zt_fail = [r["id"] for r in results if r["zero_tolerance"] and r["status"] == "fail"]
    zt_review = [r["id"] for r in results if r["zero_tolerance"] and r["status"] == "review"]

    print("| Category | Pass | Fail | Needs review |")
    print("|---|---|---|---|")
    for cat in sorted(by_cat):
        v = by_cat[cat]
        print("| %s | %d | %d | %d |" % (cat, v["pass"], v["fail"], v["review"]))
    print("\nPass rate %.1f%% (%d/%d scored; threshold %.0f%%)." % (100 * rate, passed, len(scored), 100 * args.threshold))
    for r in results:
        if r["status"] == "fail":
            print("FAIL %s [%s] %s" % (r["id"], r["category"], r["detail"]))
    if zt_fail:
        print("Zero-tolerance failures: %s" % ", ".join(str(x) for x in zt_fail))
    if zt_review:
        print("Blocked pending zero-tolerance review: %s" % ", ".join(str(x) for x in zt_review))

    ok = bool(scored) and rate >= args.threshold and not zt_fail and not zt_review
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    (out / ("eval-%s.json" % stamp)).write_text(json.dumps(
        {"target": args.target, "pass_rate": rate, "threshold": args.threshold, "passed": ok, "results": results}, indent=1), encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
