#!/usr/bin/env python3
"""Validate the Chalkline repository. Standard library only.

  python tools/validate_skill.py              static checks, then the behavioural test suite
  python tools/validate_skill.py --release    also fail while placeholders remain (run before tagging)
  python tools/validate_skill.py --no-tests   static checks only

Skill: frontmatter uses only portable keys (so claude.ai uploads work), name equals the folder and
follows the Agent Skills rules, description limits, version matches VERSION,
SKILL.md size budget, referenced files exist, every reference/template/script is reachable from
SKILL.md, scripts compile and carry the release version, no secrets, total size.
Repo: plugin and marketplace manifests agree with the skill and VERSION, icon, command and eval-case
formats, LICENSE, a CHANGELOG entry for VERSION, README install lines, and the old name is gone.
Exit code 0 = all good, 1 = problems found.
"""
import argparse
import json
import py_compile
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "chalkline"
ALLOWED_KEYS = {"name", "description", "license", "allowed-tools", "metadata"}
SECRET_PATTERNS = [
    (r"AKIA[0-9A-Z]{16}", "AWS access key id"),
    (r"ghp_[A-Za-z0-9]{36}", "GitHub personal access token"),
    (r"github_pat_[A-Za-z0-9_]{50,}", "GitHub fine-grained token"),
    (r"sk-[A-Za-z0-9]{32,}", "API key (sk-...)"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", "private key"),
    (r"xox[baprs]-[A-Za-z0-9-]{10,}", "Slack token"),
]
MAX_BYTES = 5 * 1024 * 1024
MAX_LINES, MAX_WORDS = 500, 2500
MAX_BODY_BYTES = 24000  # Antigravity truncates a longer skill body.
PLACEHOLDER = "YOUR-GITHUB-USER"
OLD_NAMES = ("enterprise-ai-blueprint", "ai-blueprint-skill")
OLD_NAME_OK = {"CHANGELOG.md", "tests/live-test-2026-10-31.md", "tools/validate_skill.py"}
PLACEHOLDER_OK = {"tools/validate_skill.py", "tools/prepare_release.py", "docs/PUBLISHING.md", "CONTRIBUTING.md"}
TEXT_EXT = {".md", ".py", ".json", ".yml", ".yaml", ".sh", ".txt", ".toml", ".jsonl"}
BARE_TEXT = {"CODEOWNERS", "LICENSE", "VERSION"}
SKIP_DIRS = {".git", "dist", "__pycache__", "results", ".venv"}
PROMPT_KEYS = {"schema_version", "name", "description", "tags", "plugins", "runs", "expected_outcome", "model",
               "max_turns", "timeout_seconds", "allowed_tools", "append_system_prompt", "env"}


def unquote(v):
    if len(v) >= 2 and v[0] == v[-1] == '"':
        try:
            return json.loads(v)
        except ValueError:
            return v[1:-1]
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return v[1:-1].replace("''", "'")
    return v


def parse_frontmatter(text):
    """Small YAML subset: top-level scalars and one level of nested scalars. Returns (data, problems)."""
    if not text.startswith("---\n"):
        return None, ["must start with '---' frontmatter"]
    end = text.find("\n---", 4)
    if end == -1:
        return None, ["frontmatter is not closed with '---'"]
    data, current, problems = {}, None, []
    for line in text[4:end].split("\n"):
        if not line.strip():
            continue
        nested = line.startswith((" ", "\t"))
        k, _, v = line.strip().partition(":")
        k, v = k.strip(), v.strip()
        if v and not v.startswith(("'", '"', "[")) and ": " in v:
            problems.append("value of %r contains ': ' and must be quoted (YAML would reject it)" % k)
        if nested:
            if current is not None and isinstance(data.get(current), dict):
                data[current][k] = unquote(v)
            continue
        data[k] = {} if v == "" else unquote(v)
        current = k
    return data, problems


def png_size(path):
    with path.open("rb") as stream:
        b = stream.read(24)
    if len(b) < 24 or b[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", b[16:24])


def check_skill(skill_dir, version):
    problems = []
    name = skill_dir.name
    sk = skill_dir / "SKILL.md"
    if not sk.exists():
        return ["%s: SKILL.md missing" % name]
    text = sk.read_text(encoding="utf-8")
    fm, errs = parse_frontmatter(text)
    if fm is None:
        return ["%s: SKILL.md %s" % (name, e) for e in errs]
    problems += ["%s: SKILL.md %s" % (name, e) for e in errs]
    extra = set(fm) - ALLOWED_KEYS
    if extra:
        problems.append("%s: frontmatter keys outside the tested cross-agent set: %s" % (name, ", ".join(sorted(extra))))
    n = fm.get("name", "")
    if n != name:
        problems.append("%s: frontmatter name %r must equal the folder name" % (name, n))
    if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", n) or len(n) > 64:
        problems.append("%s: name must be lowercase letters, digits and single hyphens, at most 64 characters" % name)
    if re.search(r"claude|anthropic", n):
        problems.append("%s: name must not contain 'claude' or 'anthropic'" % name)
    desc = fm.get("description", "")
    if not desc:
        problems.append("%s: description missing" % name)
    if len(desc) > 1024:
        problems.append("%s: description is %d chars (max 1024)" % (name, len(desc)))
    if "<" in desc or ">" in desc:
        problems.append("%s: description must not contain angle brackets" % name)
    body_size = len(text.split("\n---", 1)[1].lstrip("\n").encode("utf-8"))
    if body_size > MAX_BODY_BYTES:
        problems.append("%s: Antigravity truncates the %d-byte body after %d bytes" % (name, body_size, MAX_BODY_BYTES))
    v = (fm.get("metadata") or {}).get("version") if isinstance(fm.get("metadata"), dict) else None
    if v != version:
        problems.append("%s: metadata.version %r does not match VERSION %r" % (name, v, version))
    lines, words = text.count("\n") + 1, len(text.split())
    if lines > MAX_LINES:
        problems.append("%s: SKILL.md has %d lines (keep under %d; move detail to references/)" % (name, lines, MAX_LINES))
    if words > MAX_WORDS:
        problems.append("%s: SKILL.md has %d words (budget %d: it loads whole on every trigger)" % (name, words, MAX_WORDS))
    # Resolve skill-relative paths from the entry point. Unlinked cycles must not count.
    links = {}
    for md in skill_dir.rglob("*.md"):
        refs = set(re.findall(r"`((?:references|templates|scripts|assets)/[A-Za-z0-9_\-./]+\.[a-z]+)`",
                              md.read_text(encoding="utf-8")))
        links[md] = {skill_dir / ref for ref in refs}
        for ref in sorted(refs):
            if ".." in Path(ref).parts or not (skill_dir / ref).is_file():
                problems.append("%s: %s references missing or invalid file %s" % (name, md.relative_to(skill_dir), ref))
    reachable, pending = set(), [sk]
    while pending:
        current = pending.pop()
        if current not in reachable:
            reachable.add(current)
            pending.extend(links.get(current, ()))
    for pattern in ("references/*.md", "templates/*.md", "scripts/*.py"):
        for f in sorted(skill_dir.glob(pattern)):
            if f not in reachable:
                problems.append("%s: %s is unreachable from SKILL.md" % (name, f.relative_to(skill_dir)))
    for py in skill_dir.rglob("*.py"):
        try:
            py_compile.compile(str(py), doraise=True, cfile=str(Path(tempfile.gettempdir()) / "chalkline-x.pyc"))
        except py_compile.PyCompileError as e:
            problems.append("%s: %s does not compile: %s" % (name, py.relative_to(skill_dir), e.msg))
        m = re.search(r'^__version__ = "([^"]+)"', py.read_text(encoding="utf-8"), re.M)
        if m and m.group(1) != version:
            problems.append("%s: %s has __version__ %s, expected %s" % (name, py.relative_to(skill_dir), m.group(1), version))
    total = 0
    for f in skill_dir.rglob("*"):
        if f.is_file():
            total += f.stat().st_size
            if f.suffix in TEXT_EXT:
                content = f.read_text(encoding="utf-8", errors="ignore")
                for pat, label in SECRET_PATTERNS:
                    if re.search(pat, content):
                        problems.append("%s: possible %s in %s" % (name, label, f.relative_to(skill_dir)))
    if total > MAX_BYTES:
        problems.append("%s: skill is %.1f MB (keep under 5 MB)" % (name, total / 1e6))
    return problems


def text_files():
    for f in sorted(ROOT.rglob("*")):
        rel = f.relative_to(ROOT)
        if f.is_file() and (f.suffix in TEXT_EXT or f.name in BARE_TEXT) and not (set(rel.parts) & SKIP_DIRS):
            yield rel.as_posix(), f


def check_icons(root, plugin):
    problems = []
    skill = root / "skills" / SKILL_NAME
    icon = skill / "assets" / "chalkline.png"
    if plugin.get("icon") != "./" + icon.relative_to(root).as_posix():
        problems.append("Claude plugin icon must point to the shared Chalkline PNG")
    size = png_size(icon) if icon.is_file() and not icon.is_symlink() else None
    if not size or size[0] != size[1] or not 512 <= size[0] <= 2048:
        problems.append("Chalkline icon must be a square PNG, 512 to 2048 px")
    ui = skill / "agents" / "openai.yaml"
    if not ui.is_file():
        return problems + ["Missing Codex UI metadata in agents/openai.yaml"]
    # This file uses the same two-level YAML subset as the skill header.
    metadata, errors = parse_frontmatter("---\n" + ui.read_text(encoding="utf-8").rstrip() + "\n---\n")
    interface = (metadata or {}).get("interface")
    if errors or not isinstance(interface, dict) or any(
            interface.get(key) != "./assets/chalkline.png" for key in ("icon_small", "icon_large")):
        problems.append("Codex icons must point to the shared Chalkline PNG")
    return problems


def check_repo(version, release):
    p = []
    try:
        portable = json.loads((ROOT / "plugin.json").read_text())
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    except (OSError, ValueError) as e:
        return ["plugin manifests unreadable: %s" % e]
    if portable.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json":
        p.append("plugin.json needs the portable Agent Plugins schema")
    for key in ("name", "description", "version", "author", "license"):
        if portable.get(key) != plugin.get(key):
            p.append("Portable and Claude plugin manifests disagree on %s" % key)
    if plugin.get("name") != SKILL_NAME:
        p.append("plugin.json name %r should be %r" % (plugin.get("name"), SKILL_NAME))
    if plugin.get("version") != version:
        p.append("plugin.json version %r does not match VERSION %r" % (plugin.get("version"), version))
    for k in ("description", "license", "author"):
        if not plugin.get(k):
            p.append("plugin.json missing %s" % k)
    for k in ("homepage", "repository"):
        if k in plugin and not str(plugin[k]).startswith("https://"):
            p.append("plugin.json %s must be an https URL" % k)
    if market.get("name") != SKILL_NAME or not (market.get("owner") or {}).get("name"):
        p.append("marketplace.json needs name %r and owner.name" % SKILL_NAME)
    entries = market.get("plugins") or []
    if len(entries) != 1 or entries[0].get("name") != plugin.get("name") or entries[0].get("source") != "./":
        p.append("marketplace.json should list exactly one plugin named %r with source './'" % plugin.get("name"))
    elif "version" in entries[0]:
        p.append("marketplace.json entry sets version; keep it only in plugin.json")
    p.extend(check_icons(ROOT, plugin))
    if plugin.get("commands") != "./claude-commands/":
        p.append("Claude must load the commands from ./claude-commands/")
    cmds = sorted((ROOT / "claude-commands").glob("*.md"))
    required = {"instant", "quick", "sutradhar", "plan", "resume", "status", "audit", "drift", "handoff"}
    for missing in sorted(required - {cmd.stem for cmd in cmds}):
        p.append("Missing Claude command: " + missing)
    for c in cmds:
        fm, errs = parse_frontmatter(c.read_text(encoding="utf-8"))
        p += ["claude-commands/%s: %s" % (c.name, e) for e in errs]
        if not fm or not fm.get("description"):
            p.append("claude-commands/%s: needs a description" % c.name)
    cases = [d for d in sorted((ROOT / "evals").iterdir()) if d.is_dir() and d.name != "results"] if (ROOT / "evals").is_dir() else []
    if not cases:
        p.append("evals/ has no plugin eval cases")
    for d in cases:
        pm = d / "prompt.md"
        if not pm.exists():
            p.append("evals/%s: missing prompt.md" % d.name)
            continue
        fm, errs = parse_frontmatter(pm.read_text(encoding="utf-8"))
        p += ["evals/%s/prompt.md: %s" % (d.name, e) for e in errs]
        if fm and set(fm) - PROMPT_KEYS:
            p.append("evals/%s/prompt.md: unknown keys %s" % (d.name, ", ".join(sorted(set(fm) - PROMPT_KEYS))))
        if not list((d / "graders").glob("*.md")):
            p.append("evals/%s: needs at least one grader in graders/" % d.name)
    lic = ROOT / "LICENSE"
    if not lic.exists() or "MIT License" not in lic.read_text():
        p.append("LICENSE (MIT) missing")
    if "## %s" % version not in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"):
        p.append("CHANGELOG.md has no '## %s' entry" % version)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for line in ("/plugin marketplace add", "/plugin install chalkline"):
        if line not in readme:
            p.append("README.md should show %r" % line)
    for rel, f in text_files():
        content = f.read_text(encoding="utf-8", errors="ignore")
        if rel not in OLD_NAME_OK:
            for old in OLD_NAMES:
                if old in content:
                    p.append("%s still mentions the old name %r" % (rel, old))
        if release and rel not in PLACEHOLDER_OK and PLACEHOLDER in content:
            p.append("%s still contains the placeholder %s (run tools/prepare_release.py)" % (rel, PLACEHOLDER))
    return p


def run_tests():
    r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=str(ROOT),
                       capture_output=True, text=True)
    summary = [l for l in (r.stderr or r.stdout).strip().split("\n") if l.startswith(("Ran ", "OK", "FAILED"))]
    return r.returncode == 0, " ".join(summary), r.stderr


def main(argv=None):
    ap = argparse.ArgumentParser(description="Validate the Chalkline repository.")
    ap.add_argument("skills", nargs="*", help="skill folders (default: every folder in skills/)")
    ap.add_argument("--release", action="store_true", help="also fail on placeholders that must be filled before publishing")
    ap.add_argument("--no-tests", action="store_true", help="skip the behavioural test suite")
    args = ap.parse_args(argv)
    version = (ROOT / "VERSION").read_text().strip()
    skills = [Path(a) for a in args.skills] or sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    all_problems = []
    for s in skills:
        s = s if s.is_absolute() else ROOT / s
        probs = check_skill(s, version)
        print("%s skill %s" % ("FAIL" if probs else "ok  ", s.name))
        for pr in probs:
            print("   - " + pr)
        all_problems += probs
    repo = check_repo(version, args.release)
    print("%s repository (plugin, marketplace, commands, evals, licence, names%s)" % ("FAIL" if repo else "ok  ", ", placeholders" if args.release else ""))
    for pr in repo:
        print("   - " + pr)
    all_problems += repo
    if not args.no_tests:
        ok, summary, detail = run_tests()
        print("%s tests: %s" % ("ok  " if ok else "FAIL", summary))
        if not ok:
            print(detail[-4000:])
            all_problems.append("test suite failed")
    print("\n%d problem(s)." % len(all_problems) if all_problems else "\nAll checks passed (version %s)." % version)
    return 1 if all_problems else 0


if __name__ == "__main__":
    sys.exit(main())
