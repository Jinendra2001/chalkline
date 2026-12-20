# Contributing to Chalkline

Thank you for improving Chalkline. Changes to the skill change how agents behave for everyone who uses it, so they go through review like code.

## Workflow
1. Fork or branch from `main`.
2. Make the change (see the guidelines below).
3. Run `python3 tools/validate_skill.py`. It runs the static checks and the script test suite; fix what it reports.
4. Behaviour changes: try the affected scenarios in `tests/scenarios.md` in a real Claude session and say in the pull request what happened. Trigger changes (the `description` in `SKILL.md`): run `claude plugin eval . --no-publish --tag trigger --ablation none --runs 1` and include the summary.
5. Open a pull request using the template. CODEOWNERS requests reviewers.
6. Maintainers merge, and bump the version when releasing (`python3 tools/bump_version.py X.Y.Z`).

## Writing guidelines for skill files
- **Explain why.** Claude follows reasons better than rules. Prefer "ask X because Y" to bare commands, and avoid shouting (ALL CAPS, "ALWAYS/NEVER") unless a mistake would be genuinely harmful.
- **Keep `SKILL.md` lean** (under 500 lines, 2,500 words and 24,000 UTF-8 body bytes; the validator checks all three). It loads in full every time the skill triggers. Put detail in `references/` and say in `SKILL.md` when to read each file.
- **Link each resource** from `SKILL.md` or a reachable guide. Use backticked paths relative to the skill root, such as `references/blueprint-workflow.md`.
- **The `description` is the trigger.** It says what the skill does, when to use it and when not to; under 1024 characters, no angle brackets. Quote it in the frontmatter if it contains a colon.
- **Portable frontmatter only** (`name`, `description`, `license`, `metadata`, `allowed-tools`), so Claude.ai uploads keep working.
- **No invented facts.** Anything about laws, vendor limits, prices or product features comes from a cited primary source or is marked "search starting point, verify".
- **Plain, inclusive language.** Chalkline serves product managers, engineers and first-time builders. Define jargon on first use in user-facing text.
- **Scripts:** standard library only, no network access, deterministic output, readable, with `__version__`. Add tests in `tests/test_scripts.py` for new behaviour.

## Adding a regime card or org standard
See `skills/chalkline/references/team-library/README.md`. Sources must be primary and linked; set `status` and `last_verified` honestly. For `counsel-reviewed`, name the reviewer and the date. Private organisation content belongs in a private overlay, not in this repository ([docs/PUBLISHING.md](docs/PUBLISHING.md)).

## Reporting a problem
Use the issue forms: **Bug report** for scripts, plugin and install problems; **Skill behaviour** when Chalkline asked a poor question, made a weak decision or missed a risk. Include the version and the surface, and redact anything confidential. Security issues: private vulnerability reporting, never a public issue ([docs/SECURITY.md](docs/SECURITY.md)).

Placeholders such as YOUR-GITHUB-USER in this repository are filled by `tools/prepare_release.py` when publishing.
