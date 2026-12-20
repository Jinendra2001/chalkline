# Publishing Chalkline

How to take this repository public: what to check first, the exact commands, and where to share it. A public repo is a commitment; an abandoned or overclaimed one can hurt more than no repo.

## 1. Before anything else
| Risk | What to do |
|---|---|
| **Ownership.** If you built this for, with, or using the resources of an employer, they may own it or have a say. | Read your employment and IP agreement and get written approval **before** publishing. If the employer owns it, use its legal name with `prepare_release.py --copyright-holder`. Never publish internal content. |
| **Private team content** (org standards, contacts, internal regime cards, evidence logs, names in git history) | Use the public core + private overlay below. Publish from a fresh repository with a clean first commit if the history ever held private content. |
| **Legal content going stale** | Ship the public package with an empty team library (templates only). "Not legal advice" stays prominent; everything is dated; nothing claims compliance. |
| **Supply-chain target** (a popular skill that runs scripts) | 2FA on maintainer accounts, branch protection with required reviews, CODEOWNERS, standard-library-only offline scripts, private vulnerability reporting. |
| **Maintenance burden** | Say "best-effort" in the README; enable only the issue forms you will answer. |
| **Trademarks and endorsement** | "A skill for Claude" is fine; do not imply Anthropic endorsement and do not use Anthropic or Claude marks as the product name or logo. The validator also rejects skill names containing "claude" or "anthropic". |

## 2. The name

**2026-12-16 update.** [Block also uses Chalkline](https://github.com/block/chalkline) for an agent writing project. Retain this identifier during private testing and revisit the name before announcing a public release. The earlier search below is historical.

The working name `preflight` was checked on 2026-11-07 and dropped: several Claude skills and AI-agent tools already use it, some in exactly this niche (for example `chitinhq/preflight`, "design-before-you-build protocol for AI coding agents"; `thilak15/preflight`, a pre-implementation architecture validator; a "preflight" agent skill on skills.sh). The same check found `flightplan`, `groundwork`, `keel`, `slipway`, `plumbline`, `measure-twice`, `specwright`, `airworthy` and `checkride` already used by AI coding tools. `chalkline` returned no AI or developer tool of that name. Re-check right before you publish (names get taken), and note that this was a web and skills-directory search, not a trademark search.

## 3. Public core + private overlay
One repository, two packages:
- **Public:** everything in this repository, with the team library containing only templates. `python3 tools/build.py` builds it.
- **Private overlay:** a separate private repository or folder mirroring `references/team-library/` (`org-standards.md`, `regimes/*.md`). `python3 tools/build.py --overlay ../your-private-overlay --label internal` validates the result (including secret patterns) and writes `dist/chalkline-<version>-internal.zip`, without writing overlay files into this repository.

## 4. Pre-publish checklist
- [ ] Review author and committer addresses in Git history, including merge commits. A [GitHub no-reply address](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address) applies to future commits. Check earlier commits separately before changing visibility.
- [ ] Written approval from your employer or legal team if there is any doubt about ownership
- [ ] `python3 tools/prepare_release.py --owner YOUR-GITHUB-USER` (your real GitHub user or organisation), optionally `--author "Your Name"` and `--copyright-holder "..."`
- [ ] `python3 tools/validate_skill.py --release` passes (no placeholders left, tests green)
- [ ] `claude plugin validate .` passes
- [ ] No private content: org standards are the template; no internal names, URLs, emails or contacts; `examples/` is fictional and dated
- [ ] Fresh repository or a scanned history (`git log -p`, a secret scanner)
- [ ] 2FA on; after the first push: branch protection on `main` (required review, required **validate** check), private vulnerability reporting enabled (Settings → Code security)
- [ ] README states status ("best-effort maintenance") and "not legal advice"

## 5. Publish
Create an empty public repository named `chalkline` on GitHub (web UI: New repository; no README, licence or .gitignore, because this repository already has them). Then, from this folder:

```bash
git init -b main
git add .
git commit -m "Chalkline 2.0.0"
git remote add origin https://github.com/YOUR-GITHUB-USER/chalkline.git
git push -u origin main
git tag v2.1.0 && git push origin v2.1.0      # the release workflow validates, builds and attaches the zip
```
With the GitHub CLI installed (`brew install gh`, then `gh auth login`), `gh repo create chalkline --public --source=. --push` replaces the remote and push steps.

Then on GitHub: add a description ("Plan AI products before you build them. A Claude Code plugin and Agent Skill."), topics (`claude-code`, `claude-skills`, `agent-skills`, `claude-plugin`, `ai-agents`, `prd`, `llm`), and the social preview image (Settings → General; see [the current logo](../docs/assets/chalkline-snap.png)).

**Test the marketplace before announcing it.** In a fresh Claude Code session: `/plugin marketplace add YOUR-GITHUB-USER/chalkline`, then `/plugin install chalkline@chalkline`, then `/chalkline:quick` on a toy idea. Also upload the release zip to Claude.ai once.

## 6. Where to share it
1. **Anthropic's plugin directory.** Claude Code's documentation describes how to submit a plugin to Anthropic's directory (code.claude.com, "Publish a plugin"). The directory runs its own safety scan and policy review. The directory takes the listing icon from the `icon` field in `plugin.json` (512 to 2048 px square PNG), and it is fixed at the first submission, so replace the icon file first if you want a different one.
2. **Curated lists on GitHub.** Open a pull request to the well-maintained "awesome" lists for Claude skills, Claude Code and agent skills (search GitHub for "awesome claude skills" and "awesome agent skills"; follow each list's contribution rules).
3. **Skill and plugin directories.** Sites such as skills.sh, Claude plugin hubs and skill directories index public repositories; some need a submission, some find you through topics.
4. **Communities.** r/ClaudeAI and r/ClaudeCode (show a real before and after: a vague idea in, the clarity table and decision log out), Hacker News "Show HN" (lead with the problem: "a skill that interviews you before you build an AI app"), the Claude Developers Discord, and LinkedIn or X for product managers and forward-deployed engineers.
5. **A demo.** A 60-second screen recording of `/chalkline:quick` (terminal recorders such as asciinema or VHS, or a plain screen capture converted to a GIF) at the top of the README does more than any feature list.

Post once the demo exists. Announce modestly, respond to the first issues quickly, and publish what failed and how you fixed it.

## 7. Claims: say what is true
You can credibly say, if it stays true when you publish:
- A Claude skill and Claude Code plugin with an 11-phase discovery workflow, a one-page Instant mode, a 15-minute Quick mode, four collaboration modes, 20+ document templates and question banks for planning AI products.
- Standard-library Python tooling with a Merkle-tree context index, a git-anchored append-only evidence log with hash-chained seals, an eval kit, a cost model, a drift checker and a task exporter, covered by an automated test suite run in CI on Python 3.9 and the latest Python.
- Plugin trigger evals that check the skill fires on planning requests and stays out of ordinary coding requests.

Avoid unless you can prove it: "used by N teams", "production-ready", "compliant", "state of the art", or accuracy claims without an eval behind them. Say what was and was not tested: the dry run used a simulated founder, and sessions with real users are still to do. A results table from real sessions beats more features.
