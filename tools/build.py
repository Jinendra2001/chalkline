#!/usr/bin/env python3
"""Build upload-ready zip files for each skill. Standard library only.

Output: dist/<skill>-<version>.zip and dist/<skill>-<version>.skill (identical content).
The zip has the skill folder as its single top-level directory, which is what Claude.ai
expects when you upload a skill. Builds are deterministic (sorted entries, fixed timestamps).

Overlay builds (public core + private team content):
  python tools/build.py --overlay ../private-overlay --label internal
copies the overlay's files over skills/<name>/references/team-library/ in a temporary copy
(org-standards.md, regimes/*.md, regimes/INDEX.md), validates the result, and writes
dist/<skill>-<version>-internal.zip. Nothing in the overlay is written into this repo.
Overlay layout mirrors team-library/:  <overlay>/org-standards.md, <overlay>/regimes/<id>.md

Usage: python tools/build.py [--overlay DIR --label NAME | --antigravity NEW_DIR]
Use --antigravity to build a native plugin folder with the Chalkline icon.
"""
import argparse
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
EXCLUDE_DIRS = {"__pycache__", ".git", ".DS_Store"}
EXCLUDE_SUFFIX = {".pyc"}
FIXED_TIME = (2020, 1, 1, 0, 0, 0)


def build(skill_dir, version, out_dir, label=None):
    out_dir.mkdir(exist_ok=True)
    stem = "%s-%s%s" % (skill_dir.name, version, ("-" + label) if label else "")
    target = out_dir / (stem + ".zip")
    files = sorted(f for f in skill_dir.rglob("*") if f.is_file()
                   and not (set(f.relative_to(skill_dir).parts) & EXCLUDE_DIRS) and f.suffix not in EXCLUDE_SUFFIX)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            arc = "%s/%s" % (skill_dir.name, f.relative_to(skill_dir).as_posix())
            info = zipfile.ZipInfo(arc, FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if f.suffix in {".sh", ".py"} else 0o644) << 16
            z.writestr(info, f.read_bytes())
    alias = target.with_suffix(".skill")
    alias.write_bytes(target.read_bytes())
    return target, alias, len(files)


def stage_with_overlay(skill_dir, overlay, tmp):
    staged = Path(tmp) / skill_dir.name
    shutil.copytree(skill_dir, staged, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    lib = staged / "references" / "team-library"
    count = 0
    for f in sorted(overlay.rglob("*")):
        if f.is_file() and not (set(f.relative_to(overlay).parts) & EXCLUDE_DIRS):
            dest = lib / f.relative_to(overlay)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            count += 1
    return staged, count


def build_antigravity(target):
    """The portable schema has no logo field. Keep the native manifest in its own build."""
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    claude = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    manifest["$schema"] = "https://antigravity.google/schemas/v1/plugin.json"
    manifest["displayName"] = claude["displayName"]
    manifest["logo"] = claude["icon"].removeprefix("./")
    skill = ROOT / "skills" / "chalkline"
    if manifest["name"] != skill.name or skill.is_symlink() or any(p.is_symlink() for p in skill.rglob("*")):
        raise ValueError("Expected a self-contained Chalkline skill with no symlinks.")
    target = target.resolve()
    if target.exists() or skill.resolve() in target.parents:
        raise ValueError("Choose a new folder outside the skill for the Antigravity build.")
    target.mkdir(parents=True)
    shutil.copytree(skill, target / "skills" / skill.name,
                    ignore=shutil.ignore_patterns(*EXCLUDE_DIRS, "*.pyc"))
    shutil.copyfile(ROOT / "LICENSE", target / "LICENSE")
    (target / "plugin.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    builds = ap.add_mutually_exclusive_group()
    builds.add_argument("--antigravity", type=Path, metavar="NEW_DIR", help="build a native plugin with the icon")
    builds.add_argument("--overlay", help="directory mirroring references/team-library/ with private team content")
    ap.add_argument("--label", default="overlay", help="suffix for the overlay build (default: overlay)")
    a = ap.parse_args()
    if a.antigravity:
        try:
            build_antigravity(a.antigravity)
        except (OSError, ValueError) as err:
            ap.error(str(err))
        print("Built Antigravity plugin in %s" % a.antigravity)
        return 0
    version = (ROOT / "VERSION").read_text().strip()
    out = ROOT / "dist"
    for s in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        if a.overlay:
            overlay = Path(a.overlay).resolve()
            if not overlay.is_dir():
                print("Overlay directory not found: %s" % overlay)
                return 1
            import validate_skill
            with tempfile.TemporaryDirectory() as tmp:
                staged, n = stage_with_overlay(s, overlay, tmp)
                problems = validate_skill.check_skill(staged, version)
                if problems:
                    print("Overlay build failed validation:")
                    for pr in problems:
                        print("  - " + pr)
                    return 1
                z, al, count = build(staged, version, out, a.label)
            print("built %s (%d files, %d from overlay, %.0f KB)" % (z.relative_to(ROOT), count, n, z.stat().st_size / 1024))
        else:
            z, al, n = build(s, version, out)
            print("built %s (%d files, %.0f KB) and %s" % (z.relative_to(ROOT), n, z.stat().st_size / 1024, al.name))
    return 0


if __name__ == "__main__":
    sys.exit(main())
