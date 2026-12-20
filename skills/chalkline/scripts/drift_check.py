#!/usr/bin/env python3
"""drift_check.py: compare a Chalkline blueprint (docs/) with the code that implements it.

Standard library only. No network access. Reads the docs and the code tree; writes only --out.

  python drift_check.py [--docs docs] [--code .] [--out docs/reviews/drift-YYYY-MM-DD.md]
                        [--fail-on unknown,stale,secrets] [--format md|json]

Signals (traceability, not proof; a person or Chalkline's drift review judges each one):
  untraced   a requirement (FR-, NFR-, AI-) that no code, test or eval mentions
  untested   a requirement mentioned in code but in no test or eval
  unknown    an ID in code that the blueprint never defines (a typo, or an undocumented requirement)
  stale      code citing a decision marked superseded or overridden in 17-decision-log.md
  secrets    strings that look like credentials (values are never printed), and committed .env files
  evals      AI requirements exist but there is no evals/*.jsonl file
Exit code 1 when a category listed in --fail-on has findings (default: unknown, stale, secrets).
"""
import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blueprint_index as bi  # noqa: E402  (same folder)

__version__ = "2.1.0"
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build", ".next", ".nuxt",
             "target", "vendor", ".blueprint", ".claude", ".idea", ".vscode", "coverage", ".pytest_cache",
             ".mypy_cache", ".tox", "site-packages", ".terraform"}
CODE_EXT = {".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".go", ".rs", ".java", ".kt", ".kts", ".rb", ".php",
            ".cs", ".swift", ".scala", ".sql", ".sh", ".yaml", ".yml", ".toml", ".json", ".jsonl", ".tf", ".vue",
            ".svelte", ".html", ".prompt", ".txt"}
TEST_PARTS = {"test", "tests", "__tests__", "spec", "specs", "e2e", "evals", "eval"}
TEST_NAME = re.compile(r"(^test_.*|.*_test\.\w+$|.*\.(test|spec)\.\w+$)")
SECRET_PATTERNS = [
    (r"AKIA[0-9A-Z]{16}", "AWS access key id"),
    (r"ghp_[A-Za-z0-9]{36}", "GitHub token"),
    (r"github_pat_[A-Za-z0-9_]{50,}", "GitHub fine-grained token"),
    (r"sk-[A-Za-z0-9_-]{32,}", "API key (sk-...)"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", "private key"),
    (r"xox[baprs]-[A-Za-z0-9-]{10,}", "Slack token"),
    (r"(?i)\b(?:api[_-]?key|secret|token|password|passwd)\b\s*[:=]\s*['\"][^'\"\s]{12,}['\"]", "hard-coded credential"),
]
REQ_PREFIXES = ("FR", "NFR", "AI")
MAX_BYTES = 1024 * 1024


def is_test(rel):
    parts = rel.lower().split("/")
    return bool(set(parts[:-1]) & TEST_PARTS) or bool(TEST_NAME.match(parts[-1]))


def decision_status(docs_dir):
    p = docs_dir / "17-decision-log.md"
    if not p.exists():
        return {}
    out = {}
    for _, header, rows in bi.iter_tables(p.read_text(encoding="utf-8").split("\n")):
        low = [h.strip().lower() for h in header]
        if "confirm status" not in low:
            continue
        k = low.index("confirm status")
        for _, cells in rows:
            if cells and re.match(r"^D-\d+$", cells[0]) and k < len(cells):
                out[cells[0]] = cells[k]
    return out


def scan_code(code_root, skip_paths, extra_ext):
    found, secrets, envs = {}, [], []
    exts = CODE_EXT | set(extra_ext)
    for dirpath, dirnames, filenames in os.walk(str(code_root)):
        d = Path(dirpath)
        # Ignore our installed helpers, including in nested workspaces. Keep scanning sibling skills.
        if d.relative_to(code_root).parts[-3:] == (".agents", "skills", "chalkline") and "scripts" in dirnames:
            dirnames.remove("scripts")
        dirnames[:] = sorted(n for n in dirnames if n not in SKIP_DIRS and (d / n).resolve() not in skip_paths)
        for name in sorted(filenames):
            f = d / name
            rel = f.relative_to(code_root).as_posix()
            if name == ".env" or (name.startswith(".env.") and not name.endswith((".example", ".sample", ".template"))):
                envs.append(rel)
                continue
            if f.suffix.lower() not in exts:
                continue
            try:
                if f.stat().st_size > MAX_BYTES:
                    continue
                text = f.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            test = is_test(rel)
            for n, line in enumerate(text.split("\n"), start=1):
                if f.suffix.lower() == ".jsonl" and '"draft"' in line:
                    try:
                        if json.loads(line).get("draft"):
                            continue  # placeholder eval cases are not coverage
                    except (ValueError, AttributeError):
                        pass
                for i in bi.ID_RE.findall(line):
                    found.setdefault(i, []).append((rel, n, test))
                for pat, label in SECRET_PATTERNS:
                    if re.search(pat, line):
                        secrets.append((rel, n, label))
    return found, secrets, envs


def analyse(docs_dir, code_root, extra_ext=()):
    docs = bi.scan(docs_dir, ["reviews"])  # review reports describe IDs; they never define them
    defined, _, placeholders = bi.id_graph(docs)
    skip = {docs_dir.resolve(), Path(__file__).resolve().parent, (code_root / "evals" / "results").resolve(),
            (code_root / "tools" / "chalkline").resolve()}
    found, secrets, envs = scan_code(code_root, skip, extra_ext)
    reqs = sorted(i for i in defined if i.split("-")[0] in REQ_PREFIXES)
    status = decision_status(docs_dir)
    res = {
        "untraced": [i for i in reqs if i not in found],
        "untested": [i for i in reqs if i in found and not any(t for _, _, t in found[i])],
        "unknown": sorted((i, found[i][0][0], found[i][0][1]) for i in found if i not in defined and i not in placeholders),
        "stale": sorted((i, status[i], found[i][0][0], found[i][0][1]) for i in found
                        if status.get(i, "").lower().startswith(("superseded", "overridden"))),
        "secrets": [(rel, n, label) for rel, n, label in secrets] + [(rel, 0, "committed .env file") for rel in envs],
        "evals": [],
    }
    if any(i.startswith("AI-") for i in reqs) and not list(code_root.glob("evals/*.jsonl")):
        res["evals"] = ["AI requirements are defined but no evals/*.jsonl file exists (quality floor: 20+ cases per AI behaviour)"]
    res["_counts"] = {"requirements": len(reqs), "ids_in_code": len(found), "decisions": len(status)}
    return res


def render_md(res, docs_dir, code_root, today):
    c = res["_counts"]
    out = ["# Drift report (%s)" % today, "",
           "> 3-line summary: %d untraced · %d untested · %d unknown IDs, %d stale decision references, %d possible secrets" % (
               len(res["untraced"]), len(res["untested"]), len(res["unknown"]), len(res["stale"]), len(res["secrets"])),
           "> Generated by `drift_check.py` from `%s` and `%s`. These are traceability signals, not proof: judge each one (Chalkline's drift review) and record the outcome." % (docs_dir, code_root),
           "", "| Signal | Count | What it means |", "|---|---|---|",
           "| Untraced requirements | %d | defined in the docs, never mentioned in code, tests or evals |" % len(res["untraced"]),
           "| Untested requirements | %d | mentioned in code but in no test or eval |" % len(res["untested"]),
           "| Unknown IDs in code | %d | the docs never define them |" % len(res["unknown"]),
           "| Stale decision references | %d | code cites a superseded or overridden decision |" % len(res["stale"]),
           "| Possible secrets | %d | credential-like strings or committed .env files (values not shown) |" % len(res["secrets"]),
           "| Eval files | %s | %s |" % ("missing" if res["evals"] else "ok", res["evals"][0] if res["evals"] else "present, or no AI requirements"),
           "", "Scanned: %d requirements, %d distinct IDs in code, %d decisions." % (c["requirements"], c["ids_in_code"], c["decisions"])]

    def section(title, items, fmt):
        out.extend(["", "## %s" % title, ""])
        if not items:
            out.append("None.")
            return
        for it in items[:50]:
            out.append("- " + fmt(it))
        if len(items) > 50:
            out.append("- ... and %d more" % (len(items) - 50))
    section("Untraced requirements", res["untraced"], lambda i: "`%s`: no code, test or eval cites it" % i)
    section("Untested requirements", res["untested"], lambda i: "`%s`: cited in code, not in tests or evals" % i)
    section("Unknown IDs in code", res["unknown"], lambda t: "`%s` at %s:%d" % t)
    section("Stale decision references", res["stale"], lambda t: "`%s` (%s) at %s:%d" % t)
    section("Possible secrets", res["secrets"], lambda t: "%s:%d %s" % t if t[1] else "%s: %s" % (t[0], t[2]))
    out.extend(["", "## Judgement (filled by the drift review)", "",
                "| Finding | Classification (aligned / drift / gap / undocumented) | Fix the code or the docs? | Owner |", "|---|---|---|---|"])
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version="%(prog)s " + __version__)
    ap.add_argument("--docs", default="docs")
    ap.add_argument("--code", default=".")
    ap.add_argument("--out", help="write the report here (Markdown), e.g. docs/reviews/drift-2026-11-07.md")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--fail-on", default="unknown,stale,secrets", help="comma-separated signals that make the exit code 1 ('' for none)")
    ap.add_argument("--include-ext", default="", help="extra file extensions to scan, e.g. .ex,.dart")
    args = ap.parse_args(argv)
    docs_dir, code_root = Path(args.docs), Path(args.code)
    if not docs_dir.is_dir():
        print("docs directory not found: %s" % docs_dir)
        return 2
    extra = [e if e.startswith(".") else "." + e for e in args.include_ext.split(",") if e.strip()]
    res = analyse(docs_dir, code_root, extra)
    today = datetime.date.today().isoformat()
    if args.format == "json":
        text = json.dumps({k: v for k, v in res.items()}, indent=1)
    else:
        text = render_md(res, docs_dir, code_root, today)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
        print("Wrote %s" % args.out)
    else:
        print(text)
    fail = [s.strip() for s in args.fail_on.split(",") if s.strip()]
    bad = [s for s in fail if res.get(s)]
    if bad:
        print("drift_check: findings in %s" % ", ".join(bad), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
