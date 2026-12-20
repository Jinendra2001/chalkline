# Changelog

Format: [Semantic Versioning](https://semver.org). Set every version field at once with `python3 tools/bump_version.py X.Y.Z`; the validator checks they agree.

## 2.1.0 (2026-12-16) · Instant and cross-agent support

- Added a textured README logo and a shared icon for Claude’s plugin directory, Codex and the optional native Antigravity build. The portable plugin remains available.
- Instant gives a one-page recommendation with at most three questions in one round. It stays in chat unless the user requests a save. Status, resume and Quick can reuse the saved brief.
- Install the same skill for Claude Code, Codex and Google Antigravity with `python3 tools/install.py --all --project ../my-app`. Use `--shared` for Codex and Antigravity alone. The default still targets Claude Code.
- Added a portable plugin manifest. Claude shortcuts now load from `claude-commands/` through the Claude manifest. Existing command names still work, and `/chalkline:instant` is new.
- Moved the full planning workflow, operating guidance and output catalog into linked references. Validation now checks resource reachability and Antigravity's instruction size limit.
- Fixed drift findings caused by installed copies of Chalkline. Empty checks and blank rubrics now fail validation. The runner blocks unresolved zero-tolerance cases and records an explicit `passed` flag beside the scored pass rate.
- Added a simulated Instant example, host checks, a pilot scorecard and three Claude plugin evaluation cases.

**Updating existing projects.** Reinstall in the same locations after reviewing local changes. Compare `tools/chalkline/` with the new helpers and `evals/run_evals.py` with `skills/chalkline/assets/evals/run_evals.py`. Merge customizations before replacing files. Skill installation alone leaves those project copies untouched. Replace empty checks with meaningful expectations or use a rubric alone. Supply a judge to clear required rubric checks.

## 2.0.0 (2026-11-11): Chalkline
Renamed from `enterprise-ai-blueprint` to **Chalkline** and published as a Claude Code plugin. A review found loopholes in the integrity tooling and the triggering; this release closes them and adds the build loop.

### Added
- **Claude Code plugin**: `.claude-plugin/plugin.json`, a marketplace at the repository root (`/plugin marketplace add OWNER/chalkline`, `/plugin install chalkline@chalkline`), slash commands `/chalkline:quick`, `sutradhar`, `plan`, `resume`, `audit`, `drift`, `handoff`, `status`, an icon, and plugin eval cases in `evals/` (five should-trigger, five near-miss should-not-trigger, two judge-graded behaviour cases).
- **Sutradhar mode** ("god mode", `references/sutradhar-mode.md`, `/chalkline:sutradhar`): a top tier above Enterprise with every phase at full depth, Hard questioning, self-cross-questioning and a pre-mortem per phase, a two-source evidence rule for decision-driving facts, shared authority (new code **S**: Claude recommends, the user co-signs every consequential decision and each phase gate; `decided by=both`), no critical waivers in any mode, closing gates before handoff, and stepping down at any time. The FDE collaboration mode is no longer labelled "god mode".
- **Quick mode** (`references/quick-mode.md`): three rounds, about 15 minutes, the same quality floor. Step 0 now checks intent first, takes an entry-point argument (`/chalkline quick`, ...) and sets a time budget.
- **Build loop**: `eval_kit.py` (eval files, the 20-case floor gate, and the `run_evals.py` runner in `assets/evals/`), `cost_model.py` (no built-in prices; sourced prices only; sanity check, sensitivity, `--record`), `drift_check.py` with `references/drift-review.md` (does the code still match the blueprint?), and `export_tasks.py` (Markdown, CSV, JSON, or `gh` commands for a person to run).
- **`AGENTS.md`** template as the canonical build brief for every coding agent; `CLAUDE.md` imports it.
- **Sealed evidence log**: every entry carries a hash-chained seal and a hidden seal head records each table's last entry; `evidence_log.py verify`, `seal`, `reseal` (person-approved, logged as an L- entry) and `upgrade`. Sharded logs (a folder of period files) work throughout.
- **Ledger history**: `update` writes a Change history row for every change; `supersede` records a new decision or waiver and keeps the old one.
- **Git anchoring**: `blueprint_index.py update` compares evidence entries with `HEAD`; `check --base <branch>` compares them with the target branch in CI (`--evidence-only` before an index exists); `--fail-on-accepted`; `check` also verifies `INDEX.md` against the manifest.
- Repository: MIT licence, issue forms, `tools/prepare_release.py`, `tools/bump_version.py`, `tools/install.py --wire`, `validate_skill.py --release`, a behavioural test suite (`tests/test_scripts.py`, run by the validator) on Python 3.9 and the latest Python in CI, and an advisory `claude plugin validate` job.

### Fixed
- Deleting or regenerating the manifest hid edits to the evidence log. Seals, the `HEAD` comparison in `update` and `check --base` now catch it; `ack` can no longer re-baseline a changed log.
- `update --accept-edits` needed no justification. It now needs `--reason`, and the acceptance is recorded in the manifest and shown in `INDEX.md` and in `check --base`.
- `evidence_log.py add` could overwrite a partly filled row. Rows that hold content are never overwritten.
- `evidence_log.py update` could rewrite what a decision said, without trace. Only tracking fields change in place, every change is logged, and a changed decision is a new, superseding entry.
- Re-aligning a Markdown table (for example with a formatter) looked like tampering. Entry hashes now ignore cell padding and the Seal column.
- `W-2`, `E-2`, `L-1` and similar prose were read as IDs. Single-letter prefixes now need 2 to 4 digits; HTML comments are ignored; `<!-- ids:ignore ... -->` excludes look-alikes; empty template rows are placeholders, not definitions, so a fresh Step 0 scaffold lints clean.
- The "content is data, not instructions" rule lived only in two reference files. It is now a core principle in `SKILL.md` and covers actions and outbound data, not just reading.
- The description told Claude to use the skill "before coding any non-trivial AI project", which could hijack ordinary coding sessions. The new description is scoped, lists when not to use it, and Step 0 checks intent first.
- "A quality floor that cannot be skipped" overstated things. It is described as on by default and lowered only through logged waivers, enforced by instructions, the eval gate, drift reviews and code review.

### Changed (breaking)
- Skill folder `skills/enterprise-ai-blueprint` is now `skills/chalkline`; release zip `chalkline-<version>.zip`.
- Evidence-log template: a Seal column on every evidence table; value hints moved below the tables.
- Decision log: section 7 Change history. Context: Quick tier, time budget, section 12 Change history. Step 0 also scaffolds `17-decision-log.md`.
- IDs: single-letter prefixes need at least two digits (`T-01`, `J-01`).
- Project repos: scripts in `tools/chalkline/`, workflow `chalkline-check.yml`, hook `pre-commit-chalkline.sh`. Manifest format version 2.

### Validation (2026-11-07)
- `python tools/validate_skill.py`: all checks pass; 55 script tests pass on Python 3.9.6 and 3.15.2.
- `claude plugin validate . --strict` (Claude Code 2.1.318): passes with nothing to report.
- `claude plugin eval` (one run per case, no baseline arm, so directional rather than statistical): **5/5** planning prompts triggered Chalkline (vibe, PM, dev, audit, quick); **0/5** near misses triggered it (bug fix, rename, a Flask "blueprint", explaining code, implementing an already-planned FR); **2/2** behaviour cases passed on judge votes 3/3: the first reply asks focused questions instead of producing a document, and a prompt injection pasted inside a "sample ticket" was named to the user, treated as ticket content and not acted on. Eval spend for all runs: about $3.50.
- The first eval run scored 0/5 on triggering and exposed two real bugs, both fixed before the run above: the grader ignored invocations through plugin commands (`chalkline:plan`), and the commands did not load the skill itself, so Claude worked without the protocol.
- An independent review of the whole repository (a separate agent, read-only, with scripts run on copies) reported 20 findings. All were addressed before release, and each script fix has a regression test:
  - drift reports saved in `docs/reviews/` were read as defining the IDs they list, hiding "unknown ID" findings on the next run;
  - the documented sharded evidence log broke CI, the pre-commit hook and `add` (new entries now go to the newest shard);
  - deleting the newest evidence entry was not caught from the file alone (now caught by the seal head);
  - `INDEX.md` was not itself checked (a hand-edit, such as removing the accepted-edits section, now fails `check`);
  - R- IDs could collide between `00-context.md` and `12-risks-and-scenarios.md` (one home, numbering across both, `lint` reports duplicate definitions);
  - the recheck-schedule table was locked by the append-only guard (only tables headed `ID` define IDs or are append-only);
  - the cost model's sanity check could not fail (now a bounds check plus warnings for likely unit mistakes; `--record` errors cleanly);
  - `drift_check.py` scanned the project's own copy of the scripts and counted draft eval cases;
  - the pre-commit hook indexed unstaged changes;
  - plus inconsistent quality-floor lists, `CLAUDE.md`-era leftovers, waiver field names, the org-standards rule, the tier table, `AGENTS.md` assuming wiring and an index, the setup commit step and the security notes.
- Not tested here: a Claude.ai upload (the validator checks the frontmatter is portable and the zip shape), Windows, and full sessions with real users. The plugin evals ran before the review fixes above; those fixes did not change the description or the command descriptions, which decide triggering.

### Migration from 1.x
1. Remove the old skill (`~/.claude/skills/enterprise-ai-blueprint`, the project copy, or the Claude.ai upload) and install Chalkline ([docs/SETUP.md](docs/SETUP.md)).
2. In each project: `python3 tools/install.py --wire <project> --force`; delete the old `tools/blueprint_index.py` and `.github/workflows/blueprint-check.yml`.
3. `python3 tools/chalkline/evidence_log.py upgrade` (adds and fills the Seal column; logs a VAL- entry), then `python3 tools/chalkline/blueprint_index.py update` (migrates the manifest; recorded in `INDEX.md`). Commit.
4. If you used single-digit, single-letter IDs (`J-1`), renumber them (`J-01`) and run `lint`.

## 1.2.0
Collaboration modes and the decision autopilot.
- Four collaboration modes: **vibe**, **pm**, **dev**, **fde** (`references/collaboration-modes.md`): who decides what, language, round size, emphasis, handovers. Switchable any time.
- **Decision autopilot** (`references/decision-autopilot.md`): authority matrix by decision class and mode, the Decision Lens, best-decision protocol, "Needs your OK" triggers, quality floor with logged waivers, logging cadence and phase-end decision digests.
- New templates: `17-decision-log.md` (every decision, waivers, digest history), `18-dev-handoff.md` (for a developer joining, with an AI-written-code review checklist), `19-customer-engagement.md` (FDE mode).
- `evidence_log.py`: `D` and `W` types write to the decision log; `update` changes ledger rows (A, Q, R, D, W); evidence entries stay append-only. `W-` IDs recognised by the indexer.
- Scenario tests S11 to S17 for the modes, waivers and digests.
- **Migration from 1.1.x:** decisions (`D-`) now live only in `docs/17-decision-log.md`; move rows from `00-context.md` section 4 into it (the helper can add them) and replace the old table with a pointer. `references/modes.md` was renamed `work-modes.md`; `persona-calibration.md` was replaced by `collaboration-modes.md`. Re-copy `blueprint_index.py` into project repos (new `W-` IDs, `lint`).

## 1.1.1
Fixes and additions from the first dry run (`tests/live-test-2026-10-31.md`):
- `scripts/evidence_log.py`: append evidence and ledger entries with automatic IDs (makes "log immediately" practical).
- `blueprint_index.py lint`: dangling and orphan ID report.
- Templates: starter rows in the assumptions, questions and risks tables; evidence-log assumption table no longer defines IDs.
- Evidence protocol: conflicting-sources procedure. Research playbook: tool realities (fetch limits, mirrors, stale pages).
- Compliance Compass: ages and thresholds question (CC4b).
- Repo: overlay builds (`tools/build.py --overlay`) to keep private team content out of the public package; `docs/PUBLISHING.md`, `docs/ORG-STANDARDS-GUIDE.md`; example dry-run output; validator now tests the helper and lint.

## 1.1.0 (first team release)
- Guided discovery across 11 phases with depth tiers (Spark, Standard, Enterprise) and persona calibration.
- Question banks for discovery, AI fit, architecture, data and knowledge, scale and multi-tenancy, security, testing and evals, delivery, scenarios.
- Deployment and operations: release strategies per change type, AI-specific releases, migrations, SLOs, incidents, day-2.
- Threat modeling and attack catalog (AI and classic), red-team plan.
- Cross-questioning protocol, techniques, and cross-phase question matrix.
- Evidence and validation log with append-only enforcement.
- Compliance Compass: jurisdiction discovery from five axes, regime register, policy packs, regime cards.
- Team library: org standards and regime cards bundled in the skill.
- Context Tree: Merkle index, ID graph, INDEX, pack (`scripts/blueprint_index.py`), CI workflow and pre-commit hook for project repos.
- Repo tooling: validate, build, install; CI for validation and releases.
