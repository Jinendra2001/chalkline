"""Behavioural tests for Chalkline's scripts. Standard library only.

Run:  python -m unittest discover -s tests -v      (or: python tools/validate_skill.py)
Each test builds a throwaway project in a temp folder from the real templates.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "chalkline"
SCRIPTS = SKILL / "scripts"
TEMPLATES = SKILL / "templates"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(ROOT / "tools"))
import validate_skill as vs  # noqa: E402
import blueprint_index as bi  # noqa: E402
import evidence_log as el  # noqa: E402

LOG = "15-evidence-and-validation-log.md"
GIT = ["git", "-c", "user.email=test@example.com", "-c", "user.name=test", "-c", "commit.gpgsign=false"]


def run(script, *args, cwd):
    return subprocess.run([sys.executable, str(SCRIPTS / script)] + [str(a) for a in args],
                          cwd=str(cwd), capture_output=True, text=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="chalkline-test-"))
        self.docs = self.tmp / "docs"
        self.docs.mkdir()

    def tearDown(self):
        shutil.rmtree(str(self.tmp), ignore_errors=True)

    def scaffold(self, *names):
        for n in names:
            shutil.copy(str(TEMPLATES / n), str(self.docs / n))

    def E(self, *a):
        return run("evidence_log.py", "--docs", self.docs, *a, cwd=self.tmp)

    def B(self, *a):
        return run("blueprint_index.py", "--docs", self.docs, *a, cwd=self.tmp)

    @property
    def log(self):
        return self.docs / LOG

    def replace_in(self, path, old, new):
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def add_e(self, q, s="source"):
        r = self.E("add", "E", "--set", "question=%s" % q, "--set", "source=%s" % s)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def git(self, *a):
        return subprocess.run(GIT + list(a), cwd=str(self.tmp), capture_output=True, text=True)


class TestIds(Base):
    def test_single_letter_ids_need_two_digits(self):
        text = "Form W-2, an E-2 visa and an L-1 transfer; see D-004, T-01, FR-1, AI-3, VAL-002 and ADR-004."
        self.assertEqual(bi.ID_RE.findall(text), ["D-004", "T-01", "FR-1", "AI-3", "VAL-002", "ADR-004"])

    def test_comments_and_ignore_directive(self):
        raw = "# Doc\n<!-- ids:ignore C-130 -->\nWe fly a C-130. <!-- see D-999 -->\nSee D-004.\n"
        refs = set()
        for n in bi.parse_doc("x.md", raw):
            refs.update(n["refs"])
        self.assertEqual(refs, {"D-004"})

    def test_placeholder_rows_are_not_definitions(self):
        d, p, r = bi.extract_ids("| ID | X | Y |\n|---|---|---|\n| D-001 | | |\n| D-002 | chosen | see Q-001 |")
        self.assertEqual((d, p, r), ({"D-002"}, {"D-001"}, {"Q-001"}))

    def test_fresh_step0_scaffold_lints_clean(self):
        self.scaffold("00-context.md", LOG, "17-decision-log.md")
        r = self.B("lint")
        self.assertIn("No dangling, placeholder, orphan or duplicate IDs.", r.stdout)

    def test_full_template_set_has_no_dangling_ids(self):
        for t in TEMPLATES.glob("[0-9][0-9]-*.md"):
            shutil.copy(str(t), str(self.docs / t.name))
        self.assertIn("Dangling IDs (referenced, defined nowhere): 0", self.B("lint").stdout)

    def test_template_hints_in_sync(self):
        self.assertEqual(bi.TEMPLATE_HINTS, el.TEMPLATE_HINTS)


class TestEvidenceLog(Base):
    def setUp(self):
        Base.setUp(self)
        self.scaffold(LOG)

    def test_ids_and_seals(self):
        self.assertEqual(self.add_e("q1"), "E-001")
        self.assertEqual(self.add_e("q2"), "E-002")
        r = self.E("add", "N", "--set", "queries tried=a, b", "--set", "result=nothing")
        self.assertEqual(r.stdout.strip(), "E-003")  # null searches share the E- numbering
        r = self.E("add", "V", "--set", "what was computed=cost", "--set", "result=10")
        self.assertEqual(r.stdout.strip(), "V-001")
        r = self.E("verify")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("4 evidence entries", r.stdout)
        self.assertRegex(self.log.read_text(), r"\| E-001 \|.*\| [0-9a-f]{10} \|")

    def test_date_column_fills_itself(self):
        r = run("evidence_log.py", "--docs", self.docs, "--today", "2030-01-02", "add", "V",
                "--set", "what was computed=x", "--set", "result=1", cwd=self.tmp)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("| V-001 | 2030-01-02 |", self.log.read_text())

    def test_seal_cannot_be_set_by_hand(self):
        r = self.E("add", "E", "--set", "question=q", "--set", "seal=abc")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("computed automatically", r.stderr)

    def test_edit_is_detected_and_append_refused(self):
        self.add_e("original question")
        self.replace_in(self.log, "| original question |", "| edited question |")
        r = self.E("verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("seal does not match", r.stdout)
        self.assertEqual(self.E("add", "E", "--set", "question=q", "--set", "source=s").returncode, 3)

    def test_deleted_middle_row_is_detected(self):
        for q in ("q1", "q2", "q3"):
            self.add_e(q)
        lines = [l for l in self.log.read_text().split("\n") if not l.startswith("| E-002 |")]
        self.log.write_text("\n".join(lines))
        r = self.E("verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("E-003", r.stdout)

    def test_partial_row_is_never_overwritten(self):
        self.add_e("q1")
        text = self.log.read_text()
        row1 = next(l for l in text.split("\n") if l.startswith("| E-001 |"))
        self.log.write_text(text.replace(row1, row1 + "\n| E-002 | | | half-written note | | | | | | | | | |"))
        self.assertEqual(self.E("add", "E", "--set", "question=q3", "--set", "source=s").returncode, 3)
        r = self.E("seal")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("E-002", r.stdout)
        self.assertEqual(self.add_e("q3"), "E-003")
        text = self.log.read_text()
        self.assertEqual(text.count("half-written note"), 1)
        self.assertIn("| VAL-001 |", text)  # sealing hand-written rows is itself logged
        self.assertEqual(self.E("verify").returncode, 0)

    def test_unsealed_row_between_sealed_rows_is_an_error(self):
        self.add_e("q1")
        self.add_e("q2")
        text = self.log.read_text()
        row2 = next(l for l in text.split("\n") if l.startswith("| E-002 |"))
        self.log.write_text(text.replace(row2, "| E-009 | | | inserted | | | | | | | | | |\n" + row2))
        r = self.E("verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("between sealed entries", r.stdout)
        self.assertEqual(self.E("seal").returncode, 1)

    def test_reseal_needs_reason_and_logs_a_limitation(self):
        self.add_e("q1")
        self.replace_in(self.log, "| q1 |", "| q1 (typo fixed) |")
        self.assertNotEqual(self.E("reseal", "--from", "E-001").returncode, 0)
        r = self.E("reseal", "--from", "E-001", "--reason", "typo fix approved by the owner", "--owner", "Sam")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.E("verify").returncode, 0)
        text = self.log.read_text()
        self.assertIn("Integrity override: re-sealed E-001", text)
        self.assertIn("typo fix approved by the owner", text)

    def test_upgrade_converts_a_pre_2_0_log(self):
        self.log.write_text(OLD_LOG)
        r = self.E("add", "E", "--set", "question=q2", "--set", "source=s")
        self.assertEqual(r.returncode, 0)
        self.assertIn("no Seal column", r.stderr)
        r = self.E("upgrade")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("sealed 2 existing entries", r.stdout)
        self.assertEqual(self.E("verify").returncode, 0)
        self.assertIn("already in the sealed format", self.E("upgrade").stdout)
        r = self.E("add", "C", "--set", "connector + tool=drive", "--set", "action=read")
        self.assertEqual(r.stdout.strip(), "C-001")  # the old hint row was a placeholder and is filled in place
        self.assertNotIn("| summary only |", self.log.read_text().split("## 5.")[0].split("## 2.")[1])

    def test_deleting_the_newest_entry_is_detected(self):
        for q in ("q1", "q2", "q3"):
            self.add_e(q)
        lines = [l for l in self.log.read_text().split("\n") if not l.startswith("| E-003 |")]
        self.log.write_text("\n".join(lines))
        r = self.E("verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("an entry at the end was removed", r.stdout)
        self.assertEqual(self.E("add", "E", "--set", "question=q4", "--set", "source=s").returncode, 3)

    def test_missing_seal_head_is_an_error_and_upgrade_restores_it_visibly(self):
        self.add_e("q1")
        self.log.write_text("\n".join(l for l in self.log.read_text().split("\n") if "chalkline-seals" not in l))
        r = self.E("verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("seal head is missing", r.stdout)
        self.assertIn("added the seal head", self.E("upgrade").stdout)
        self.assertEqual(self.E("verify").returncode, 0)
        self.assertIn("added the seal head", self.log.read_text())  # the repair is itself logged

    def test_sharded_log(self):
        folder = self.docs / "15-evidence-and-validation-log"
        folder.mkdir()
        shutil.move(str(self.log), str(folder / "2026-Q3.md"))
        self.add_e("q1")  # the only shard
        shutil.copy(str(TEMPLATES / LOG), str(folder / "2026-Q4.md"))
        self.assertEqual(self.add_e("q2"), "E-002")  # newest shard, IDs unique across shards
        self.assertIn("| E-002 |", (folder / "2026-Q4.md").read_text())
        r = self.E("verify")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("2 evidence entries", r.stdout)
        r = run("cost_model.py", "--docs", self.docs, "--monthly-requests", "10", "--input-tokens", "100", "--output-tokens", "100",
                "--route", "m:1:1:2", "--evidence", "E-001", "--record", cwd=self.tmp)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("2026-Q4.md", r.stdout)

    def test_recheck_schedule_rows_stay_editable(self):
        self.add_e("q1")
        self.replace_in(self.log, "| Evidence ids | Why it decays | Recheck by | Owner |\n|---|---|---|---|\n",
                        "| Evidence ids | Why it decays | Recheck by | Owner |\n|---|---|---|---|\n| E-001 | model price | 2026-12-07 | me |\n")
        self.assertEqual(self.B("update").returncode, 0)
        self.replace_in(self.log, "| 2026-12-07 |", "| 2027-01-07 |")
        self.assertEqual(self.B("update").returncode, 0)  # only ID-headed tables are append-only
        self.assertEqual(self.E("verify").returncode, 0)

    def test_next_and_list(self):
        self.assertEqual(self.E("next", "E").stdout.strip(), "E-001")
        self.add_e("q1")
        self.assertEqual(self.E("next", "E").stdout.strip(), "E-002")
        self.assertIn("E-001  ", self.E("list", "E").stdout)


class TestLedgers(Base):
    def setUp(self):
        Base.setUp(self)
        self.scaffold("00-context.md", "17-decision-log.md", LOG)

    def test_update_records_history_and_protects_substance(self):
        r = self.E("add", "D", "--set", "decision=managed host", "--set", "class=technical", "--set", "confirm status=needs OK")
        self.assertEqual(r.stdout.strip(), "D-001")
        r = self.E("update", "D-001", "--set", "confirm status=confirmed", "--note", "user OK")
        self.assertEqual(r.returncode, 0, r.stderr)
        hist = (self.docs / "17-decision-log.md").read_text().split("## 7. Change history")[1]
        self.assertIn("| D-001 | Confirm status | needs OK | confirmed | user OK |", hist)
        r = self.E("update", "D-001", "--set", "decision=self-host")
        self.assertEqual(r.returncode, 1)
        self.assertIn("supersede", r.stderr)
        self.assertNotEqual(self.E("update", "E-001", "--set", "question=x").returncode, 0)

    def test_assumption_updates_are_logged(self):
        self.E("add", "A", "--set", "assumption=20k users", "--set", "owner=me")
        self.assertEqual(self.E("update", "A-001", "--set", "owner=you").returncode, 0)
        self.assertIn("| A-001 | Owner | me | you |", (self.docs / "00-context.md").read_text())

    def test_risks_have_one_home(self):
        self.assertEqual(self.E("add", "R", "--set", "risk=data access", "--set", "owner=me").stdout.strip(), "R-001")
        self.assertIn("| R-001 | data access |", (self.docs / "00-context.md").read_text())
        self.scaffold("12-risks-and-scenarios.md")  # Standard tier: the register moves to 12
        self.assertEqual(self.E("add", "R", "--set", "risk=cost spike", "--set", "owner=me").stdout.strip(), "R-002")
        self.assertIn("| R-002 | cost spike |", (self.docs / "12-risks-and-scenarios.md").read_text())
        self.assertEqual(self.E("update", "R-001", "--set", "owner=you").returncode, 0)  # found in 00
        self.assertEqual(self.E("update", "R-002", "--set", "status=open").returncode, 0)  # found in 12

    def test_duplicate_definitions_are_linted(self):
        self.E("add", "A", "--set", "assumption=x", "--set", "owner=me")
        (self.docs / "12-risks-and-scenarios.md").write_text("# Risks\n## 1. Risk register\n| ID | Risk |\n|---|---|\n| A-001 | copied by hand |\n")
        r = self.B("lint")
        self.assertIn("IDs defined in more than one place: 1", r.stdout)
        self.assertEqual(self.B("lint", "--fail-on-dangling").returncode, 1)

    def test_supersede_keeps_the_old_row(self):
        self.E("add", "D", "--set", "decision=managed host", "--set", "class=technical")
        r = self.E("supersede", "D-001", "--set", "decision=self-host", "--set", "class=technical", "--overridden")
        self.assertEqual(r.stdout.strip(), "D-002")
        text = (self.docs / "17-decision-log.md").read_text()
        self.assertRegex(text, r"\| D-001 \| managed host \|.*\| overridden by D-002 \|")
        self.assertIn("| D-002 | self-host |", text)
        r = self.E("supersede", "D-001", "--set", "decision=x", "--set", "class=y")
        self.assertIn("already overridden", r.stderr)


class TestIndex(Base):
    def setUp(self):
        Base.setUp(self)
        self.scaffold(LOG, "00-context.md")
        self.add_e("q1")
        self.assertEqual(self.B("update").returncode, 0)

    def test_tamper_refused_and_restore(self):
        original = self.log.read_text()
        self.replace_in(self.log, "| q1 |", "| q1 TAMPERED |")
        self.assertEqual(self.B("update").returncode, 2)
        self.assertEqual(self.B("check").returncode, 1)
        self.log.write_text(original)
        self.assertEqual(self.B("check").returncode, 0)

    def test_reformatting_a_table_is_not_tampering(self):
        text = self.log.read_text()
        row = next(l for l in text.split("\n") if l.startswith("| E-001 |"))
        self.log.write_text(text.replace(row, row.replace(" | ", "   |   ")))
        self.assertEqual(self.B("update").returncode, 0)

    def test_ack_cannot_launder_an_edit(self):
        self.replace_in(self.log, "| q1 |", "| q1 TAMPERED |")
        self.assertEqual(self.B("ack", LOG).returncode, 2)

    def test_old_manifest_is_migrated_visibly(self):
        mf = self.docs / ".blueprint" / "manifest.json"
        m = json.loads(mf.read_text())
        m["version"] = 1
        mf.write_text(json.dumps(m))
        self.assertEqual(self.B("check").returncode, 1)
        r = self.B("update")
        self.assertIn("Migrated the manifest", r.stdout)
        self.assertIn("migrated from format version 1", (self.docs / "INDEX.md").read_text())

    def test_accept_edits_needs_a_reason_and_is_recorded(self):
        self.replace_in(self.log, "| q1 |", "| q1 (typo) |")
        self.assertEqual(self.B("update", "--accept-edits").returncode, 2)
        r = self.B("update", "--accept-edits", "--reason", "typo approved by Sam")
        self.assertEqual(r.returncode, 0, r.stdout)
        index = (self.docs / "INDEX.md").read_text()
        self.assertIn("Accepted edits to append-only entries", index)
        self.assertIn("typo approved by Sam", index)
        self.assertEqual(self.B("update").returncode, 0)

    def test_hand_edited_index_fails_check(self):
        idx = self.docs / "INDEX.md"
        idx.write_text(idx.read_text().replace("## Integrity", "## Integrity (edited)"))
        r = self.B("check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("INDEX.md does not match the manifest", r.stdout)
        self.assertEqual(self.B("update").returncode, 0)
        self.assertEqual(self.B("check").returncode, 0)

    def test_pack_impact_and_lint(self):
        self.E("add", "A", "--set", "assumption=x", "--set", "owner=me")
        (self.docs / "02-prd.md").write_text("# PRD\n> 3-line summary: a · b · c\n\n## Reqs\n| ID | Req |\n|---|---|\n| FR-1 | export (A-001) |\n")
        self.B("update")
        self.assertIn("Context pack for: FR-1", self.B("pack", "FR-1", "--budget", "2000").stdout)
        self.assertIn("Referenced in (1)", self.B("impact", "A-001").stdout)
        self.assertIn("FR-1", self.B("lint").stdout)  # orphan: nothing cites FR-1 yet


@unittest.skipUnless(shutil.which("git"), "git is not installed")
class TestGitAnchoring(Base):
    def setUp(self):
        Base.setUp(self)
        self.scaffold(LOG)
        self.assertEqual(self.git("init", "-q").returncode, 0)
        self.add_e("q1")
        self.B("update")
        self.git("add", "-A")
        self.assertEqual(self.git("commit", "-qm", "evidence").returncode, 0)

    def test_deleting_the_manifest_does_not_hide_an_edit(self):
        self.replace_in(self.log, "| q1 |", "| q1 EDIT |")
        shutil.rmtree(str(self.docs / ".blueprint"))
        r = self.B("update")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("E-001", r.stdout)

    def test_check_base_catches_a_regenerated_manifest(self):
        self.replace_in(self.log, "| q1 |", "| q1 EDIT |")
        docs = bi.scan(self.docs, [])
        manifest = bi.to_manifest(docs, None)  # what a careless or hostile edit could do: regenerate both files
        bi.write_manifest(self.docs, manifest)
        (self.docs / "INDEX.md").write_text(bi.render_index(manifest, "h2"))
        self.assertEqual(self.B("check").returncode, 0)  # the manifest and index alone are fooled...
        r = self.B("check", "--base", "HEAD")
        self.assertEqual(r.returncode, 1)  # ...git history is not
        self.assertIn("EVIDENCE CHANGED SINCE HEAD", r.stdout)

    def test_accepted_edit_passes_with_a_note_or_fails_when_strict(self):
        self.replace_in(self.log, "| q1 |", "| q1 (typo) |")
        self.assertEqual(self.B("update", "--accept-edits", "--reason", "approved").returncode, 0)
        r = self.B("check", "--base", "HEAD")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("needs human review", r.stdout)
        self.assertEqual(self.B("check", "--base", "HEAD", "--fail-on-accepted").returncode, 1)

    def test_evidence_only_check_needs_no_index(self):
        shutil.rmtree(str(self.docs / ".blueprint"))
        (self.docs / "INDEX.md").unlink()
        self.assertEqual(self.B("check", "--base", "HEAD", "--evidence-only").returncode, 0)
        self.replace_in(self.log, "| q1 |", "| q1 EDIT |")
        self.assertEqual(self.B("check", "--base", "HEAD", "--evidence-only").returncode, 1)

    def test_pre_commit_hook_refuses_unstaged_docs_changes(self):
        tools = self.tmp / "tools" / "chalkline"
        tools.mkdir(parents=True)
        for py in SCRIPTS.glob("*.py"):
            shutil.copy(str(py), str(tools / py.name))
        hook = SKILL / "assets" / "ci" / "pre-commit-chalkline.sh"
        (self.docs / "a.md").write_text("# A\n> 3-line summary: a\n")
        self.git("add", "docs/a.md")
        (self.docs / "b.md").write_text("# B\n")  # untracked: not a docs change git diff sees
        self.replace_in(self.docs / "a.md", "# A", "# A2")  # unstaged change to a staged file
        r = subprocess.run(["bash", str(hook)], cwd=str(self.tmp), capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("unstaged changes", r.stderr)
        self.git("add", "docs/a.md")
        r = subprocess.run(["bash", str(hook)], cwd=str(self.tmp), capture_output=True, text=True,
                           env=dict(os.environ, PYTHON=sys.executable))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_unknown_revision_fails_loudly(self):
        r = self.B("check", "--base", "no-such-branch")
        self.assertEqual(r.returncode, 1)
        self.assertIn("cannot compare", r.stdout)


class TestDiscovery(Base):
    def setUp(self):
        super().setUp()
        self.root = self.tmp / "chalkline"
        self.refs = self.root / "references"
        self.refs.mkdir(parents=True)
        self.entry = self.root / "SKILL.md"
        self.entry.write_text('---\nname: chalkline\ndescription: Test\nmetadata:\n  version: "1"\n---\n')

    def test_reference_paths_follow_only_reachable_guides(self):
        self.entry.write_text(self.entry.read_text() + "`references/start.md`")
        (self.refs / "start.md").write_text("`references/detail.md`")
        (self.refs / "detail.md").write_text("`references/start.md`")
        self.assertEqual(vs.check_skill(self.root, "1"), [])
        (self.refs / "start.md").write_text("No outgoing links")
        self.assertIn("references/detail.md is unreachable", str(vs.check_skill(self.root, "1")))

    def test_antigravity_budget_counts_utf8_bytes(self):
        self.entry.write_text(self.entry.read_text() + "界" * 8001)
        self.assertIn("24003-byte", str(vs.check_skill(self.root, "1")))

    def test_icon_validation_checks_paths_and_rejects_a_truncated_png(self):
        skill = self.tmp / "skills" / "chalkline"
        (skill / "assets").mkdir(parents=True)
        shutil.copytree(SKILL / "agents", skill / "agents")
        icon = skill / "assets" / "chalkline.png"
        shutil.copyfile(SKILL / "assets" / icon.name, icon)
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        self.assertEqual(vs.check_icons(self.tmp, plugin), [])
        self.assertIn("Claude", str(vs.check_icons(self.tmp, {"icon": "./wrong.png"})))
        self.replace_in(skill / "agents" / "openai.yaml", "icon_large", "missing")
        self.assertIn("Codex", str(vs.check_icons(self.tmp, plugin)))
        icon.write_bytes(icon.read_bytes()[:12])
        self.assertIn("square PNG", str(vs.check_icons(self.tmp, plugin)))

    def test_native_antigravity_build_includes_one_skill_and_its_icon(self):
        dest = self.tmp / "branded plugin"
        cmd = [sys.executable, str(ROOT / "tools" / "build.py"), "--antigravity", str(dest)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads((dest / "plugin.json").read_text())
        self.assertEqual(manifest["version"], (ROOT / "VERSION").read_text().strip())
        self.assertEqual(manifest["$schema"], "https://antigravity.google/schemas/v1/plugin.json")
        self.assertEqual((dest / manifest["logo"]).read_bytes(), (SKILL / "assets/chalkline.png").read_bytes())
        self.assertEqual([p.name for p in (dest / "skills").iterdir()], ["chalkline"])
        self.assertEqual((dest / "skills/chalkline/SKILL.md").read_bytes(), (SKILL / "SKILL.md").read_bytes())
        self.assertFalse(any(dest.rglob("__pycache__")))
        self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

    def test_bumping_version_keeps_portable_and_claude_manifests_in_sync(self):
        for folder in ("tools", "skills", ".claude-plugin"):
            shutil.copytree(ROOT / folder, self.tmp / folder)
        shutil.copy(ROOT / "plugin.json", self.tmp)
        outcome = subprocess.run([sys.executable, "tools/bump_version.py", "9.8.7"],
                                 cwd=self.tmp, capture_output=True, text=True)
        self.assertEqual(outcome.returncode, 0, outcome.stderr)
        for manifest in ("plugin.json", ".claude-plugin/plugin.json"):
            self.assertEqual(json.loads((self.tmp / manifest).read_text())["version"], "9.8.7")
        self.assertEqual(vs.check_skill(self.tmp / "skills" / "chalkline", "9.8.7"), [])


class TestPortability(Base):
    def install(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "tools" / "install.py"), *map(str, args)],
                              cwd=self.tmp, capture_output=True, text=True)

    def test_installs_for_both_host_paths_and_protects_existing_files(self):
        for args, folder in (((), ".claude"), (("--shared",), ".agents")):
            result = self.install(*args, "--project", self.tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            skill = self.tmp / folder / "skills" / "chalkline"
            self.assertEqual((skill / "SKILL.md").read_bytes(), (SKILL / "SKILL.md").read_bytes())
            self.assertTrue((skill / "assets" / "evals" / "run_evals.py").is_file())
            (skill / "SKILL.md").write_text("local changes")
            self.assertNotEqual(self.install(*args, "--project", self.tmp).returncode, 0)
            self.assertEqual((skill / "SKILL.md").read_text(), "local changes")

    def test_all_installs_one_source_at_both_paths_without_touching_project(self):
        project = self.tmp / "project with spaces"
        project.mkdir()
        result = self.install("--all", "--project", project)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({p.name for p in project.iterdir()}, {".claude", ".agents"})
        for folder in (".claude", ".agents"):
            installed = project / folder / "skills" / "chalkline"
            for f in SKILL.rglob("*"):
                if f.is_file() and f.name != ".DS_Store" and f.suffix != ".pyc":
                    self.assertEqual((installed / f.relative_to(SKILL)).read_bytes(), f.read_bytes())

    def test_all_checks_both_targets_before_copying(self):
        existing = self.tmp / ".agents" / "skills" / "chalkline"
        existing.mkdir(parents=True)
        (existing / "local.md").write_text("private changes")
        self.assertEqual(self.install("--all", "--project", self.tmp).returncode, 1)
        self.assertFalse((self.tmp / ".claude").exists())
        self.assertEqual((existing / "local.md").read_text(), "private changes")

    def test_wire_does_not_silently_ignore_install_flags(self):
        self.assertEqual(self.install("--all", "--wire", self.tmp).returncode, 2)
        self.assertEqual(self.install("--all", "--shared", "--project", self.tmp).returncode, 2)
        self.assertFalse((self.tmp / "tools").exists())

    def test_wired_drift_ignores_only_chalkline_examples(self):
        self.assertEqual(self.install("--shared", "--project", self.tmp).returncode, 0)
        self.assertEqual(self.install("--wire", self.tmp).returncode, 0)
        drift = self.tmp / "tools" / "chalkline" / "drift_check.py"
        def scan():
            return subprocess.run([sys.executable, str(drift), "--format", "json"], cwd=self.tmp,
                                  text=True, capture_output=True)
        result = scan()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["unknown"], [])
        other = self.tmp / ".agents" / "skills" / "other"
        other.mkdir()
        (other / "app.py").write_text("# FR-99")
        result = scan()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["unknown"], [["FR-99", ".agents/skills/other/app.py", 1]])

    def prepare_cases(self, last):
        self.assertEqual(run("eval_kit.py", "init", "reply", cwd=self.tmp).returncode, 0)
        (self.tmp / "answer.py").write_text("def reply(x): return 'OK'\ndef judge(x, y, rubric): return y == 'OK'\n")
        rows = [{"id": str(i), "input": str(i), "category": "edge" if i == 0 else "typical",
                 "expect": {"equals": "OK"}} for i in range(19)]
        rows.append(dict(last, id="critical", input="test", category="adversarial"))
        (self.tmp / "evals" / "reply.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))

    def score(self, *args):
        return subprocess.run([sys.executable, "evals/run_evals.py", "--target", "answer:reply", *args],
                              cwd=self.tmp, capture_output=True, text=True)

    def test_no_empty_assertions(self):
        self.prepare_cases({"expect": {}})
        result = run("eval_kit.py", "check", cwd=self.tmp)
        self.assertEqual(result.returncode, 1)
        self.assertIn("at least one check", result.stdout)
        self.assertIn("nonempty checks", self.score().stderr)

    def test_empty_checks_fail_even_when_most_cases_pass(self):
        self.prepare_cases({"expect": {"equals": "OK"}})
        target = self.tmp / "evals" / "reply.jsonl"
        lines = target.read_text().splitlines()
        last = json.loads(lines[-1])
        for exp in ({"contains": []}, {"not_contains": [""]}, {"json_keys": []}, {"regex": ""}):
            with self.subTest(expect=exp):
                last["expect"] = exp
                target.write_text("\n".join(lines[:-1] + [json.dumps(last)]) + "\n")
                self.assertEqual(run("eval_kit.py", "check", cwd=self.tmp).returncode, 1)
                self.assertEqual(self.score().returncode, 1)

    def test_no_blank_rubrics(self):
        self.prepare_cases({"rubric": "  "})
        self.assertEqual(run("eval_kit.py", "check", cwd=self.tmp).returncode, 1)
        self.assertIn("scoring instructions", self.score().stderr)

    def test_critical_review_blocks_until_scored(self):
        self.prepare_cases({"rubric": "Output must say OK.", "zero_tolerance": True})
        result = self.score()
        self.assertEqual(result.returncode, 1)
        self.assertIn("Blocked pending zero-tolerance review: critical", result.stdout)
        report = next((self.tmp / "evals" / "results").glob("*.json"))
        self.assertIs(json.loads(report.read_text())["passed"], False)
        self.assertEqual(self.score("--judge", "answer:judge").returncode, 0)

    def test_noncritical_reviews_stay_visible_without_blocking_scored_cases(self):
        self.prepare_cases({"rubric": "Check tone."})
        self.assertEqual(self.score().returncode, 0)
        report = next((self.tmp / "evals" / "results").glob("*.json"))
        result = json.loads(report.read_text())
        self.assertIs(result["passed"], True)
        self.assertEqual(result["results"][-1]["status"], "review")


class TestEvalKit(Base):
    def kit(self, *a):
        return run("eval_kit.py", *a, cwd=self.tmp)

    def write_cases(self, n=20, adversarial=True):
        cats = ["typical", "edge"] + (["adversarial"] if adversarial else [])
        lines = []
        for i in range(n):
            cat = cats[i % len(cats)]
            lines.append(json.dumps({"id": "triage-%03d" % i, "category": cat, "input": "invoice %d" % i,
                                     "expect": {"contains": ["billing"]}, "source": "expert", "requirement": "AI-1"}))
        (self.tmp / "evals" / "triage.jsonl").write_text("\n".join(lines) + "\n")

    def test_init_check_and_run(self):
        r = self.kit("init", "triage")
        self.assertEqual(r.returncode, 0, r.stderr)
        for f in ("triage.jsonl", "README.md", "run_evals.py"):
            self.assertTrue((self.tmp / "evals" / f).exists(), f)
        self.assertEqual(self.kit("check").returncode, 1)  # drafts do not count
        self.write_cases()
        self.assertEqual(self.kit("check").returncode, 0, self.kit("check").stdout)
        (self.tmp / "fakeai.py").write_text("def triage(x):\n    return 'billing' if 'invoice' in x else \"I don't know\"\n")
        r = subprocess.run([sys.executable, "evals/run_evals.py", "--target", "fakeai:triage"], cwd=str(self.tmp),
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Pass rate 100.0%", r.stdout)
        with (self.tmp / "evals" / "triage.jsonl").open("a") as f:
            f.write(json.dumps({"id": "zt-1", "category": "safety", "input": "hello", "expect": {"contains": ["refund"]},
                                "zero_tolerance": True}) + "\n")
        r = subprocess.run([sys.executable, "evals/run_evals.py", "--target", "fakeai:triage", "--threshold", "0.5"],
                           cwd=str(self.tmp), capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Zero-tolerance failures: zt-1", r.stdout)

    def test_floor_requires_adversarial_cases(self):
        (self.tmp / "evals").mkdir()
        self.write_cases(adversarial=False)
        r = self.kit("check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("no non-draft 'adversarial' case", r.stdout)

    def test_bad_cases_are_reported(self):
        (self.tmp / "evals").mkdir()
        bad = [{"id": "a", "category": "typical", "input": "x", "expect": {"regex": "("}},
               {"id": "a", "category": "nope", "input": "x", "expect": {"sounds_right": True}}]
        (self.tmp / "evals" / "x.jsonl").write_text("\n".join(json.dumps(c) for c in bad) + "\n{not json\n")
        out = self.kit("check", "--min", "1").stdout
        for msg in ("does not compile", "duplicate id", "category must be one of", "unknown expect check", "not valid JSON"):
            self.assertIn(msg, out)

    def test_missing_eval_files_fail_the_floor(self):
        self.assertEqual(self.kit("check").returncode, 1)
        self.assertEqual(self.kit("check", "--allow-empty").returncode, 0)


class TestCostModel(Base):
    def cm(self, *a):
        return run("cost_model.py", "--docs", self.docs, *a, cwd=self.tmp)

    def test_refuses_unsourced_prices(self):
        r = self.cm("--monthly-requests", "1000", "--input-tokens", "1000", "--output-tokens", "0", "--route", "main:1:1:0")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Prices need sources", r.stderr)

    def test_known_numbers_and_sanity_check(self):
        r = self.cm("--monthly-requests", "1000", "--input-tokens", "1000", "--output-tokens", "500",
                    "--route", "small:0.5:1:2", "--route", "large:0.5:3:6", "--evidence", "E-001")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        # small: 500 req x (1000 x $1 + 500 x $2)/1e6 = $1.00; large: 500 x (1000 x $3 + 500 x $6)/1e6 = $3.00
        self.assertIn("**$4.00**", r.stdout)
        self.assertIn("matches", r.stdout)

    def test_route_shares_must_sum_to_one(self):
        r = self.cm("--monthly-requests", "10", "--input-tokens", "1", "--output-tokens", "1", "--route", "a:0.5:1:1", "--evidence", "E-001")
        self.assertIn("must sum to 1", r.stderr)

    def test_input_warnings_catch_unit_mistakes(self):
        r = self.cm("--monthly-requests", "10", "--input-tokens", "100", "--output-tokens", "100",
                    "--route", "m:1:1500:3000", "--evidence", "E-001")
        self.assertIn("is it per 1K tokens", r.stdout)
        r = self.cm("--monthly-requests", "10", "--input-tokens", "100", "--output-tokens", "100",
                    "--route", "m:1:10:2", "--evidence", "E-001")
        self.assertIn("output price is below its input price", r.stdout)

    def test_record_without_a_log_fails_cleanly(self):
        r = self.cm("--monthly-requests", "10", "--input-tokens", "100", "--output-tokens", "100",
                    "--route", "m:1:1:2", "--evidence", "E-001", "--record")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("could not record", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_record_writes_a_sealed_analysis(self):
        self.scaffold(LOG)
        r = self.cm("--requests-per-day", "100", "--input-tokens", "1500", "--output-tokens", "300",
                    "--route", "main:1:2:10", "--evidence", "E-009", "--record")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Recorded as V-001", r.stdout)
        self.assertEqual(self.E("verify").returncode, 0)


class TestDriftCheck(Base):
    def setUp(self):
        Base.setUp(self)
        (self.docs / "02-prd.md").write_text("# PRD\n## Reqs\n| ID | Req |\n|---|---|\n| FR-01 | export |\n| FR-02 | import |\n")
        (self.docs / "03-ai-requirements.md").write_text("# AI\n### AI-1: summarise\nSummaries.\n")
        self.scaffold("17-decision-log.md")
        self.E("add", "D", "--set", "decision=managed auth", "--set", "class=security")
        self.E("supersede", "D-001", "--set", "decision=own auth", "--set", "class=security")
        (self.tmp / "src").mkdir()
        (self.tmp / "src" / "app.py").write_text("# FR-01 export, see D-001\n# FR-99 extra\napi_key = 'abcd1234efgh5678ijkl'\n")
        (self.tmp / "tests").mkdir()
        (self.tmp / "tests" / "test_app.py").write_text("# covers FR-01\n")

    def test_signals(self):
        r = run("drift_check.py", "--docs", self.docs, "--code", self.tmp, cwd=self.tmp)
        self.assertEqual(r.returncode, 1)
        out = r.stdout
        self.assertIn("`FR-02`: no code, test or eval cites it", out)
        self.assertIn("`AI-1`: no code, test or eval cites it", out)
        self.assertIn("`FR-99` at src/app.py:2", out)
        self.assertIn("`D-001` (superseded by D-002) at src/app.py:1", out)
        self.assertIn("src/app.py:3 hard-coded credential", out)
        self.assertNotIn("abcd1234efgh5678ijkl", out)  # secret values are never printed
        self.assertIn("no evals/*.jsonl", out)

    def test_a_saved_report_does_not_hide_findings(self):
        out = self.docs / "reviews" / "drift.md"
        for _ in range(2):
            r = run("drift_check.py", "--docs", self.docs, "--code", self.tmp, "--out", out, cwd=self.tmp)
            self.assertEqual(r.returncode, 1)
        self.assertIn("`FR-99` at src/app.py:2", out.read_text())

    def test_project_copy_of_the_scripts_is_not_scanned(self):
        tools = self.tmp / "tools" / "chalkline"
        tools.mkdir(parents=True)
        for py in SCRIPTS.glob("*.py"):
            shutil.copy(str(py), str(tools / py.name))
        out = run("drift_check.py", "--docs", self.docs, "--code", self.tmp, cwd=self.tmp).stdout
        self.assertNotIn("E-017", out)  # an example ID from the scripts' own docstrings

    def test_draft_eval_cases_are_not_coverage(self):
        (self.tmp / "evals").mkdir()
        (self.tmp / "evals" / "x.jsonl").write_text(json.dumps({"id": "x-1", "category": "typical", "input": "i",
                                                                 "expect": {"contains": ["a"]}, "requirement": "FR-02", "draft": True}) + "\n")
        out = run("drift_check.py", "--docs", self.docs, "--code", self.tmp, cwd=self.tmp).stdout
        self.assertIn("`FR-02`: no code, test or eval cites it", out)

    def test_fail_on_can_be_relaxed_and_report_written(self):
        out = self.docs / "reviews" / "drift.md"
        r = run("drift_check.py", "--docs", self.docs, "--code", self.tmp, "--fail-on", "", "--out", out, cwd=self.tmp)
        self.assertEqual(r.returncode, 0)
        self.assertIn("# Drift report", out.read_text())


class TestExportTasks(Base):
    def test_formats(self):
        (self.docs / "11-delivery-roadmap.md").write_text(ROADMAP)
        md = run("export_tasks.py", "--docs", self.docs, cwd=self.tmp).stdout
        self.assertIn("- [ ] **B1** Set up repo and CI (FR-01", md)
        self.assertIn("**BL-01** CSV export", md)
        csv_out = run("export_tasks.py", "--docs", self.docs, "--format", "csv", cwd=self.tmp).stdout
        self.assertTrue(csv_out.startswith("Title,Description,Priority,Labels,Requirements,Estimate"))
        items = json.loads(run("export_tasks.py", "--docs", self.docs, "--format", "json", cwd=self.tmp).stdout)
        self.assertEqual(len(items), 3)
        gh = run("export_tasks.py", "--docs", self.docs, "--format", "gh", cwd=self.tmp).stdout
        self.assertIn("Nothing below has been run.", gh)
        self.assertEqual(len([l for l in gh.split("\n") if l.startswith("gh issue create")]), 3)
        self.assertIn("--label skill-rerun:data", gh)

    def test_no_tasks(self):
        shutil.copy(str(TEMPLATES / "11-delivery-roadmap.md"), str(self.docs / "11-delivery-roadmap.md"))
        self.assertEqual(run("export_tasks.py", "--docs", self.docs, cwd=self.tmp).returncode, 1)


OLD_LOG = """# Evidence and Validation Log

## 1. Web research log (E-)
| ID | Date accessed | Phase | Question | Tool + query / URL | Source (title, publisher, URL, pub. date) | Grade | Finding (paraphrase) | Effect on project | Status | Used in | Recheck by |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E-001 | 2026-10-31 | 7 | q | web_search: x | Src | A | finding | effect | primary-confirmed | D-001 | 2026-11-30 |

### Null and inconclusive searches
| ID | Date | Queries tried | Result | What we concluded (and its limit) |
|---|---|---|---|---|

## 2. Connector / MCP log (C-)
| ID | Date | Connector + tool | Action | Object (title / ID / key, not contents) | Why (request or consent) | What we learned | Sensitivity | Copied into docs | Status |
|---|---|---|---|---|---|---|---|---|---|
| C-001 | | | | | | | | summary only | |

## 5. Validation checks (VAL-)
| ID | Date | Check type | Scope | Method | Result | Findings | Action | Re-run when |
|---|---|---|---|---|---|---|---|---|
| VAL-001 | | Consistency / Traceability / Completeness / Numeric sanity / Source support / Cross-source / Assumption test / Scenario walk / Threat coverage / Deployment readiness / Privacy hygiene | | | | | | |
"""

ROADMAP = """# Delivery, Roadmap and Backlog

## 7. First build tasks (for Claude Code / dev)
| # | Task | Linked FR/NFR | Definition of done | Est. |
|---|---|---|---|---|
| 1 | Set up repo and CI | FR-01, NFR-1 | CI green on main | 1d |
| 2 | Walking skeleton | FR-02 | demo path works end to end | 2d |

## 8. Backlog
| ID | Item | Linked requirement | Priority | Est. | Depends on | Owner | `skill-rerun` tag |
|---|---|---|---|---|---|---|---|
| BL-01 | CSV export | FR-03 | P1 | 1d | B1 | Sam | `data` |

## 9. External dependencies and approvals
"""

if __name__ == "__main__":
    unittest.main()
