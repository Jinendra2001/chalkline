#!/usr/bin/env python3
"""Install Chalkline for Claude Code, Codex or Antigravity, or wire its helper scripts into a project repo.

  python tools/install.py                       copy the skill to ~/.claude/skills/chalkline (you, all projects)
  python tools/install.py --project ../my-app   copy it to ../my-app/.claude/skills/chalkline (commit it to share)
  python tools/install.py --all --project ../my-app      install for Claude Code, Codex and Antigravity
  python tools/install.py --shared --project ../my-app   install once for both Codex and Antigravity
  python tools/install.py --shared               install in ~/.agents/skills/chalkline
  python tools/install.py --link                symlink instead of copying (contributors; not recommended on Windows)
  python tools/install.py --wire ../my-app      copy the helper scripts to ../my-app/tools/chalkline/ and the CI
                                                workflow to ../my-app/.github/workflows/chalkline-check.yml
  add --force to replace an existing install or wiring

Plugin users do not need this: in Claude Code run
  /plugin marketplace add Jinendra2001/chalkline   then   /plugin install chalkline@chalkline
Claude.ai users upload the skill ZIP built by tools/build.py (docs/SETUP.md).
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = "chalkline"
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")


def install(args):
    src = ROOT / "skills" / SKILL
    root = Path(args.project).resolve() if args.project else Path.home()
    folders = [".agents"] if args.shared else [".claude"]
    if args.all:
        folders.append(".agents")
    destinations = [root / folder / "skills" / SKILL for folder in folders]
    # Check both locations before touching either install.
    for dest in destinations:
        if src.resolve() in dest.parent.resolve().parents or dest.parent.resolve() == src.resolve() or (
                dest.resolve() == src.resolve() and not dest.is_symlink()):
            print("Choose a project outside the skill source folder.")
            return 1
        if not args.force and (dest.exists() or dest.is_symlink()):
            print("Already installed at %s. Re-run with --force to replace." % dest)
            return 1
    for dest in destinations:
        dest.parent.mkdir(parents=True, exist_ok=True)
        if args.force:
            if dest.is_symlink() or dest.is_file():
                dest.unlink()
            elif dest.exists():
                shutil.rmtree(str(dest))
        if args.link:
            os.symlink(str(src), str(dest), target_is_directory=True)
            print("Linked %s -> %s" % (dest, src))
        else:
            shutil.copytree(str(src), str(dest), ignore=IGNORE)
            print("Copied to %s" % dest)
    print("Open the project and ask: Use Chalkline Instant to assess my AI product idea.")
    return 0


def wire(args):
    project = Path(args.wire).resolve()
    if not project.is_dir():
        print("Project folder not found: %s" % project)
        return 1
    skill = ROOT / "skills" / SKILL
    tools = project / "tools" / "chalkline"
    workflow = project / ".github" / "workflows" / "chalkline-check.yml"
    if tools.exists() and not args.force:
        print("%s already exists. Re-run with --force to update the scripts." % tools)
        return 1
    tools.mkdir(parents=True, exist_ok=True)
    for py in sorted((skill / "scripts").glob("*.py")):
        shutil.copy2(str(py), str(tools / py.name))
    assets = tools / "evals-assets"
    assets.mkdir(exist_ok=True)
    for f in sorted((skill / "assets" / "evals").iterdir()):
        if f.is_file():
            shutil.copy2(str(f), str(assets / f.name))
    (tools / "VERSION").write_text((ROOT / "VERSION").read_text())
    print("Copied helper scripts to %s" % tools)
    if workflow.exists() and not args.force:
        print("Kept the existing %s (use --force to replace it)." % workflow)
    else:
        workflow.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(skill / "assets" / "ci" / "chalkline-check.yml"), str(workflow))
        print("Added %s" % workflow)
    print("Optional pre-commit hook:\n  cp %s %s && chmod +x %s" % (
        skill / "assets" / "ci" / "pre-commit-chalkline.sh", project / ".git" / "hooks" / "pre-commit", project / ".git" / "hooks" / "pre-commit"))
    print("Then, once docs/ exists:  python tools/chalkline/blueprint_index.py update  and commit docs/ and tools/chalkline/.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", help="install in a project instead of your home directory")
    targets = ap.add_mutually_exclusive_group()
    targets.add_argument("--all", action="store_true", help="install in both .claude/skills and .agents/skills")
    targets.add_argument("--shared", action="store_true", help="install in .agents/skills for Codex and Antigravity instead of .claude/skills")
    ap.add_argument("--link", action="store_true", help="symlink instead of copying")
    ap.add_argument("--wire", metavar="DIR", help="copy the helper scripts and CI workflow into a project repo")
    ap.add_argument("--force", action="store_true", help="replace an existing install or wiring")
    args = ap.parse_args()
    if args.wire and (args.shared or args.all or args.link or args.project):
        ap.error("Run --wire separately from skill installation.")
    return wire(args) if args.wire else install(args)


if __name__ == "__main__":
    sys.exit(main())
