# Setup guide

## Install for all three agents

From your private checkout, run `python3 tools/install.py --all --project ../my-app` with your project path. It copies the complete skill to `.claude/skills/chalkline/` for [Claude Code](https://code.claude.com/docs/en/skills) and `.agents/skills/chalkline/` for both [Codex](https://learn.chatgpt.com/docs/build-skills) and [Antigravity](https://antigravity.google/docs/skills/). You can also extract the skill ZIP into those two parent `skills/` folders. Each should contain `chalkline/SKILL.md` exactly one level below.

Use `--all` without a project path for a personal install across projects. Avoid committing a private skill to a public project. If you use the Claude Code plugin already, choose `--shared` instead. Choose one install method per host.

In this guide `OWNER` stands for the GitHub user or organisation that hosts the repository.

## Contents
1. [Claude Code: install as a plugin (recommended)](#1-claude-code-install-as-a-plugin-recommended)
2. [Claude Code as a plain skill](#2-claude-code-install-as-a-plain-skill) or [Codex and Google Antigravity](#shared-skill-for-codex-and-google-antigravity)
3. [Claude.ai: upload the skill](#3-claudeai-upload-the-skill)
4. [Wire a project repo](#4-wire-a-project-repo)
5. [First run](#5-first-run)
6. [Updating](#6-updating)
7. [Troubleshooting](#7-troubleshooting)
8. [Trust and safety notes](#8-trust-and-safety-notes)

---

## 1. Claude Code: install as a plugin (recommended)

The plugin gives you the skill plus slash commands (`/chalkline:instant`, `/chalkline:quick`, `/chalkline:sutradhar`, `/chalkline:plan`, `/chalkline:resume`, `/chalkline:audit`, `/chalkline:drift`, `/chalkline:handoff`, `/chalkline:status`), and updates when a new version is released.

Inside a Claude Code session:
```text
/plugin marketplace add OWNER/chalkline
/plugin install chalkline@chalkline
```
On Claude Code 2.1.275 or later one line does both: `/plugin install chalkline --marketplace OWNER/chalkline`.

From your shell instead: `claude plugin marketplace add OWNER/chalkline` and `claude plugin install chalkline@chalkline`.

Check it loaded: `claude plugin list` shows `chalkline@chalkline` as enabled, and `claude plugin details chalkline` lists the skill and the nine commands. Anthropic does not review third-party marketplaces; read the code before installing any plugin, this one included.

**Teams:** an administrator can make the marketplace available to everyone through managed settings (`extraKnownMarketplaces`), so nobody has to add it by hand. See Claude Code's documentation on managing plugins for an organisation.

## 2. Claude Code: install as a plain skill

Use this if you do not want the plugin system, or to share the skill through a project repo. You get the skill and `/chalkline` (with an optional argument: `/chalkline quick`, `/chalkline drift`, ...), without the namespaced commands.

```bash
git clone https://github.com/OWNER/chalkline.git
cd chalkline
python3 tools/install.py                         # ~/.claude/skills/chalkline (you, every project)
python3 tools/install.py --project ../my-app     # ../my-app/.claude/skills/chalkline (commit it to share)
python3 tools/install.py --link --force          # contributors: symlink, so edits apply immediately
```
Claude Code watches skill folders, so edits take effect in the current session. If the top-level `.claude/skills` directory did not exist when the session started, restart Claude Code. Install either the plugin or the plain skill, not both, or Claude sees two copies.

| Scope | Location | Who gets it |
|---|---|---|
| Personal | `~/.claude/skills/chalkline/SKILL.md` | You, in all projects |
| Project | `.claude/skills/chalkline/SKILL.md` | Everyone who clones the project (commit it) |
| Plugin | installed by `/plugin install` | Wherever the plugin is enabled |

### Shared skill for Codex and Google Antigravity

Run `python3 tools/install.py --shared --project ../my-app` from the Chalkline repository. Substitute your project path. This places the portable skill in `.agents/skills/chalkline/` for both [Codex](https://learn.chatgpt.com/docs/build-skills) and [Google Antigravity](https://antigravity.google/docs/skills/). Omit `--project` for a personal install under `~/.agents/skills/`. This shared location can be read by other supporting agents. For Claude Code, use the plugin or the plain skill in section 2.

For Antigravity as a plugin, use a local checkout and run `agy plugin validate . --strict`, then `agy plugin install .` and `agy plugin list --json`. The [portable plugin](https://antigravity.google/docs/build-plugins/) exposes one skill named `chalkline`. Claude-specific shortcuts live separately under `claude-commands/`.

The portable plugin uses Antigravity’s default icon. For the Chalkline icon, choose this native build instead. The output folder must be new. Both versions load the same skill.

```bash
python3 tools/build.py --antigravity dist/chalkline-agy
agy plugin validate ./dist/chalkline-agy --strict
agy plugin install ./dist/chalkline-agy
```

In Codex, type `$chalkline instant` followed by your idea. In Antigravity or any host, ask “Use Chalkline Instant to assess a draft-only customer support assistant.” A skill install does not grant permission to send messages or use customer data.

Skill discovery and project wiring are separate. Run `--wire` only when you want project helper scripts and the GitHub Actions workflow. For an existing project, compare the new helper scripts and runner with your copies in `tools/chalkline/` and `evals/run_evals.py`. Preserve any customizations. Installing the skill alone leaves existing copies untouched.

## 3. Claude.ai: upload the skill

**Requirements:** skills need **Code execution and file creation**. On Free, Pro and Max plans it is under your settings (Capabilities); on Team and Enterprise plans an organisation owner enables it, and Skills, in Organization settings.

1. Run `python3 tools/build.py` and use `dist/chalkline-<version>.zip`.
2. In Claude, open **Customize → Skills** (on some versions **Settings → Capabilities → Skills**).
3. **+** → **Create skill** → **Upload a skill**, and choose the zip.
4. Toggle Chalkline **on**.

Uploaded skills are private to your account. On Team and Enterprise plans an owner can provision the skill for everyone, and members can share it (recipients get a view-only copy that updates when you upload a new version). Have one maintainer upload each release so everyone is on the same version.

Upload errors usually mean: the zip is too large, the folder name does not match the skill `name`, `SKILL.md` is missing or nested too deep, or the frontmatter has a key Claude.ai does not accept. The zip from `tools/build.py` has the right shape (one top-level `chalkline/` folder containing `SKILL.md`) and the validator checks the frontmatter.

## 4. Wire a project repo

Chalkline writes its blueprint into *your project*: `docs/`, plus `AGENTS.md` and `CLAUDE.md` at the root. Add the helper scripts and CI so the blueprint stays consistent and its evidence log stays append-only:

```bash
# from your Chalkline checkout
python3 tools/install.py --wire /path/to/your-project
```
This copies the scripts to `tools/chalkline/` and the workflow to `.github/workflows/chalkline-check.yml`, and prints the optional pre-commit hook command. Then, in the project, once `docs/` exists:

```bash
python3 tools/chalkline/blueprint_index.py update     # creates docs/INDEX.md and docs/.blueprint/manifest.json
printf '* text=auto eol=lf\n' >> .gitattributes        # recommended: consistent line endings
git status                                            # review: docs/, tools/chalkline/, .github/, and AGENTS.md and CLAUDE.md once written
git add -A && git commit -m "Add Chalkline blueprint, index and CI check"
```
When Chalkline starts a file-based blueprint in a repository it also copies the scripts to `tools/chalkline/` itself; `--wire` additionally adds the CI workflow. The **chalkline-check** workflow fails a pull request when a seal in the evidence log is broken, an evidence entry differs from the target branch, or the index is stale or hand-edited. Before an index exists (Quick and Spark tiers) it still compares evidence entries with the target branch. Optional gates (eval floor, drift check, reviewed summaries) are in the workflow file, commented out. Add `docs/` to the project's CODEOWNERS. Day-to-day habits: [USING-IN-PROJECTS.md](USING-IN-PROJECTS.md).

## 5. First run

1. Open the project in your agent. Try “Use Chalkline Instant” followed by your idea for an in-chat recommendation. To continue in a different tool, request a save and open the same project there. Instant needs no wiring.
2. For a blueprint, ask for Chalkline Quick or use `/chalkline:quick` (plugin) or `/chalkline quick` (skill) for a 15-minute plan, `/chalkline:plan` for the full flow, or `/chalkline:sutradhar` for maximum depth with shared control. Plain words work too: *"Help me plan an AI feature that summarises support tickets for our agents."*
3. Expect a short orientation (work mode, collaboration mode, tier, time budget), rounds of three to five questions, research with logged sources, a playback after each phase, and files appearing under `docs/`.
4. Say **"grill me"** for harder cross-questioning, **"go easy"** for lighter, **"show decisions"** for the decision log, **"what needs my OK"** for pending confirmations.
5. Before relying on any regulatory statement, read `docs/16-compliance-profile.md` and have qualified counsel review it. Chalkline is designed never to say "compliant".

## 6. Updating

- **Plugin users:** `/plugin marketplace update chalkline`, then update the plugin from `/plugin` (or `claude plugin update chalkline@chalkline`). New versions install when the plugin's `version` changes.
- **Plain skill** — Pull the new version and repeat the original install with the same target flags and `--force` only after checking for customizations. For example, `python3 tools/install.py --all --project ../my-app --force` replaces both installed copies. Symlink installs already point at the source.
- **Claude.ai:** upload the new zip; if two copies appear, turn off or delete the old one.
- **Project repos:** `python3 tools/install.py --wire <project> --force` to refresh `tools/chalkline/`, then follow any migration note in the CHANGELOG.

## 7. Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| The skill does not trigger | Name it once ("use Chalkline") or use the slash command; check it is enabled. It is deliberately scoped to planning AI products and stays out of ordinary coding requests. |
| Two copies of Chalkline | Both the plugin and a plain skill are installed; remove one. |
| Skill missing in Claude.ai | Code execution and file creation are off, or Skills are not enabled by your organisation owner. |
| Upload rejected | Rebuild with `python3 tools/build.py`; do not edit the frontmatter by hand. |
| `evidence_log.py` refuses to add an entry | A row was edited, deleted or added by hand. Run `evidence_log.py verify`, restore the row from git, and append a correcting entry. Only a person may approve `reseal`. |
| `chalkline-check` fails in CI | Run `python3 tools/chalkline/blueprint_index.py diff` and `evidence_log.py verify` locally. "Evidence changed since origin/main" means an existing entry was edited: restore it and append a correction instead. Otherwise run `update`, review *Impacted* sections, `ack` reviewed summaries, and commit `docs/INDEX.md` and `docs/.blueprint/manifest.json`. |
| Merge conflict in `INDEX.md` or `manifest.json` | Resolve the Markdown docs first, then run `update` to regenerate both. Never hand-merge them. |
| `validate` fails in this repo | Read the message: usually a version mismatch (run `python3 tools/bump_version.py X.Y.Z`), a new reference file unreachable from `SKILL.md`, or a failing test. |

## 8. Trust and safety notes

Skills and plugins can direct an agent to run code with your permissions, so treat this repository as part of your software supply chain:
- Review changes to `SKILL.md`, `references/`, `claude-commands/` and especially `scripts/` like code (CODEOWNERS enforces review).
- The scripts use only the Python standard library and make no network calls. `blueprint_index.py` may run the local `git` binary read-only to compare the evidence log with history.
- Do not put customer data, credentials or personal data into the team library or evidence logs. See [SECURITY.md](SECURITY.md).
