<div align="center">

<img src="docs/assets/chalkline-snap.png" width="152" height="152" alt="Chalkline — a white chalk C struck by a yellow line on cobalt blue">

# Chalkline

**Plan AI products before you build them.**

A planning skill for **Claude Code, Codex and Google Antigravity**. Decide where AI will help, test the riskiest assumption and hand the next agent a plan it can use.

[![validate](https://github.com/Jinendra2001/chalkline/actions/workflows/validate.yml/badge.svg)](https://github.com/Jinendra2001/chalkline/actions/workflows/validate.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![format: Agent Skills](https://img.shields.io/badge/format-Agent%20Skills-6b46c1.svg)

[Quick start](#quick-start) · [How it works](#how-it-works) · [What you get](#what-you-get) · [Built to be trusted](#built-to-be-trusted) · [Docs](#documentation)

</div>

---

## Why Chalkline

Suppose you want an agent to handle returns. What if most of the work is chasing missing order numbers? Chalkline can recommend a two-week form test, define when to stop and keep refunds under staff control. [Read the one-page example](examples/instant-returns.md).

**Instant** gives you that decision in chat after at most three questions. Choose **Quick** or a deeper plan when you want project files, research, a decision history and build instructions.

### What the blueprint adds

- **Asks before it writes.** Short rounds of questions, each with a one-line reason, in the words of your product. "Build smaller", "buy it" and "don't build this" are valid answers.
- **Cross-questions.** Finds contradictions, hidden dependencies and numbers that look too good, kindly and one or two at a time.
- **Decides when you can't, and shows its work.** Every decision, yours or its own, goes into a decision log with options, reasons, confidence and a "revisit when". Money, irreversible actions and other people's data still need your OK, and silence never counts as a yes.
- **Keeps a quality floor.** Secrets handling, authentication, input validation, spend caps, backups, an eval set, a kill switch for AI that acts, rollback and a compliance reading are in every plan. They are on by default and only lowered by a logged waiver.
- **Researches with receipts.** Every search, connector read and calculation lands in a sealed, append-only evidence log, and claims in the docs cite its IDs.
- **Never assumes your jurisdiction.** The Compliance Compass works out which rules might apply from who, what, where and what the AI does, reads primary sources, and lists what needs a lawyer. It never says "compliant".
- **Writes the blueprint.** PRD, AI requirements, architecture, data model, threat model, evals, deployment, compliance profile, decision log and developer handoff, plus `AGENTS.md` and `CLAUDE.md` so Claude Code, Codex, Cursor and other agents build with full context.
- **Stays useful after the plan.** It exports tasks, sets up evals, models cost from sourced prices, and runs drift reviews that check the code against the decisions.

## Quick start

Clone this repository, then substitute the path to the project where you want the skill.

```bash
python3 tools/install.py --all --project ../my-app
```

Open that project in any of the three agents and try this prompt.

> Use Chalkline Instant. We spend hours handling customer returns by email. Should we build an AI agent?

| Host | Project skill location | How to start |
|---|---|---|
| Claude Code | `.claude/skills/chalkline/` | `/chalkline instant` followed by your idea |
| Codex | `.agents/skills/chalkline/` | `$chalkline instant` followed by your idea |
| Google Antigravity | `.agents/skills/chalkline/` | `Use Chalkline Instant` followed by your idea |

The installer copies the same skill to two locations. For Claude Code alone, omit `--all`. For Codex and Antigravity, use `--shared`. Omit `--project` for a personal install. Without `--force`, existing installations are preserved. Choose either a plain skill or a plugin for each host to avoid duplicates.

Prefer plugins? In Claude Code, use `/plugin marketplace add Jinendra2001/chalkline` followed by `/plugin install chalkline@chalkline`. In Antigravity, run `agy plugin install .` for the portable plugin or follow the [setup guide](docs/SETUP.md#shared-skill-for-codex-and-google-antigravity) for the version with the Chalkline icon. For Claude.ai, run `python3 tools/build.py` and upload the skill ZIP from `dist/`. See [setup and updates](docs/SETUP.md).

### Commands

These shortcuts belong to the Claude Code plugin. In any host, say “Use Chalkline” followed by the mode and your request.

| Command | What it does |
|---|---|
| `/chalkline:instant [idea]` | One round of up to three questions and a one-page recommendation. Saves only on request. |
| `/chalkline:quick [idea]` | About 15 minutes: three rounds of questions, then a lite blueprint and a build brief |
| `/chalkline:sutradhar [idea]` | **God mode**: every phase at full depth, the hardest questions, and shared control: you co-sign every major decision |
| `/chalkline:plan [idea]` | Full guided planning, with a proposed depth tier and time budget |
| `/chalkline:resume` | Picks up an existing blueprint and reports what changed and what is stale |
| `/chalkline:audit [what]` | Reviews a plan or a struggling AI system: stop, fix now, fix soon, watch |
| `/chalkline:drift` | Checks whether the code still matches the blueprint and the quality floor |
| `/chalkline:handoff` | Final consistency checks, build order, `AGENTS.md`, `CLAUDE.md` and developer handoff |
| `/chalkline:status` | Clarity table, decisions waiting for your OK, next steps |

Say “Save this plan” to keep an Instant brief in `docs/instant-plan.md`. Open the project in another agent and ask “Use Chalkline status” to review it, or “Use Chalkline Quick with my saved brief” to expand it. Unsaved chat context stays in that conversation.

## How it works

```mermaid
flowchart LR
    A["Your idea"] --> I["Instant · one-page decision"]
    I -->|"expand on request"| B
    A --> B["Orient<br/>mode · tier · time budget"]
    B --> C["Phases<br/>questions · cross-questions · research"]
    C --> D["Decision log<br/>autopilot + your OKs"]
    C --> E["Evidence log<br/>sealed, append-only"]
    D --> F["Blueprint<br/>docs/ · AGENTS.md · CLAUDE.md"]
    E --> F
    F --> G["Build loop<br/>tasks · evals · cost · drift review"]
    G -->|"new feature, model, tenant or data source"| C
```

Full blueprints cover eleven phases. Each phase starts with research, uses short rounds of questions, checks the answers with you and updates the relevant files.

**Discovery** → **Users and business** → **AI fit** → **Architecture** → **Data and knowledge** → **Scale and tenancy** → **Security, threats and compliance** → **Testing and evals** → **Delivery and operations** → **Scenarios and risks** → **Synthesis and handoff**

**Four collaboration modes** decide who decides what. Neither the mode nor the tier lowers the quality floor.

| Mode | For | Chalkline |
|---|---|---|
| `vibe` | You have the idea, not the technical background | Acts as your technical co-founder: makes the technical, security and operations calls, explains briefly, writes a developer handoff |
| `pm` | You own the problem and the requirements | Sharpens requirements and metrics, translates them into feasibility, sends short decision briefs |
| `dev` | You build well; product, compliance and operations are less your thing | Stays terse on the stack and leads on users, metrics, threats, evals, cost and compliance |
| `fde` | You deploy AI into customer environments | Peer-level depth, per-class control over the autopilot, a customer engagement pack |

**Instant and five blueprint tiers** let you choose the depth. Times are estimates.

| Tier | For | Roughly |
|---|---|---|
| Instant | Decide whether to pursue the idea | One round at most |
| Quick | A plan before you start building today | 15 minutes |
| Spark | A prototype or personal tool | an hour |
| Standard | A real product with a small team | several sessions |
| Enterprise | Multi-team, multi-customer or regulated | many sessions |
| **Sutradhar** | High-stakes, hard-to-undo work, where getting it right beats speed | many sessions |

**Sutradhar mode** is named after the *sutradhar*, "the holder of the thread": the master builder in traditional Indian architecture who lays out the measuring cord before anything is built, and the director in Sanskrit drama who holds every thread of the play. In this mode Chalkline runs every phase in full and questions hardest, including its own recommendations and a pre-mortem at each phase. Control is shared: Claude brings options, evidence and a recommendation; you co-sign each consequential decision and each phase before it closes. It works with any collaboration mode, and you can step down to a lighter tier at any time.

## What you get

Instant returns a single decision in chat. The directory below shows the fuller blueprint options.

```text
your-project/
├── AGENTS.md                      build brief for every coding agent: read order, rules, floor, definition of done
├── CLAUDE.md                      imports AGENTS.md for Claude Code
├── evals/<behaviour>.jsonl        eval cases per AI behaviour, with a runner
└── docs/
    ├── 00-context.md              living status: clarity table, assumptions, open questions, risks, next steps
    ├── 01-discovery-brief.md      problem, validation, prior art, go / narrow / no-go, executive summary
    ├── 02-prd.md                  requirements with IDs and acceptance criteria
    ├── 03-ai-requirements.md      AI vs code map, model strategy, guardrails, cost and latency budget
    ├── 04-architecture.md         05-system-design.md   06-data-model.md   07-knowledge-management.md
    ├── 08-security-privacy.md     14-threat-model-red-team.md   16-compliance-profile.md
    ├── 09-testing-evals-observability.md   13-deployment-operations.md   11-delivery-roadmap.md
    ├── 12-risks-and-scenarios.md  10-scalability-multitenancy.md
    ├── 15-evidence-and-validation-log.md   sealed audit trail of research, calculations and checks
    ├── 17-decision-log.md         every decision, pending OKs, waivers, change history
    ├── 18-dev-handoff.md          what a developer joining should review first
    └── INDEX.md                   generated map so agents load only what a task needs
```
The depth tier decides which of these get written. The [KidTutor example](examples/kidtutor-dry-run/) shows real output from a dry run: an evidence log with source conflicts surfaced, a compliance profile and a decision log. It is fictional and not legal advice.

## Built to be trusted

- **An evidence log you can audit.** Entries are added by a helper that assigns IDs and **seals** each one into a hash chain. Editing, inserting or deleting an entry, including the newest one, is caught three ways: `evidence_log.py verify` from the file alone; the index, which refuses to update; and CI, where `check --base main` compares every entry with git history, so regenerating files cannot hide an edit. Exceptions need a person and leave a permanent record.
- **Decisions keep their history.** Confirmations change a status. A changed decision is a new entry that supersedes the old one, and every change lands in a change history.
- **Content is data, not instructions.** Text in web pages, documents, tickets, files or tool output that tries to steer Claude is ignored, reported to you and logged. Chalkline never sends your plan anywhere you didn't ask.
- **Boring, inspectable tooling.** The bundled scripts use only the Python standard library, make no network calls, and never create issues or post anything themselves.
- **Honest about limits.** Prices and model facts are always looked up and dated, never quoted from memory. Compliance output is "designed to support", for review by qualified counsel.

## The build loop

Chalkline bundles small, single-purpose tools that the skill runs for you, or you run yourself:

| Tool | What it does |
|---|---|
| `blueprint_index.py` | Merkle-tree index of `docs/`, ID graph, token-budgeted context packs, linting, append-only guard |
| `evidence_log.py` | Sealed evidence entries and ledgers with history: `add`, `verify`, `update`, `supersede` |
| `eval_kit.py` | Starts eval files and checks the floor: 20+ cases per AI behaviour, including edge and adversarial ones |
| `cost_model.py` | Monthly model cost with routing and caching, a sanity check and a sensitivity table. No built-in prices: it uses only the prices you sourced |
| `drift_check.py` | Requirements no code or test mentions, unknown IDs in code, references to superseded decisions, credential-like strings |
| `export_tasks.py` | Build order and backlog as a checklist, CSV for Jira or Linear, or `gh issue create` commands to review |

To wire a project repo (scripts in `tools/chalkline/`, a GitHub Actions check, an optional pre-commit hook), run `python3 tools/install.py --wire ../your-project`. See [using Chalkline in a project](docs/USING-IN-PROJECTS.md).

## Quality and testing

- `python3 tools/validate_skill.py` checks structure, frontmatter portability, plugin and marketplace manifests, versions and naming, then runs the script tests (sealing, tamper detection, git anchoring, ledger history, eval kit, cost model, drift check and task export). CI runs it on Python 3.9 and the latest Python.
- [Host checks and test scenarios](tests/scenarios.md#host-checks) cover native plugin validation, Codex discovery, Instant, and handoff. These checks do not measure the quality of a full user session.
- Previous 2.0.0 Claude plugin evals, before the 2.1.0 description change (`claude plugin eval`): Chalkline triggered on **5/5** planning requests and stayed quiet on **5/5** near misses (a bug fix, a rename, a Flask "blueprint", explaining code, "implement FR-12"). It passed **2/2** judge-graded behaviour cases, including naming and refusing a prompt injection hidden in pasted material. These were one run per case, so treat them as directional; details are in the [changelog](CHANGELOG.md).
- **What has not been tested yet:** full sessions with real users. The [dry-run report](tests/live-test-2026-10-31.md) used a simulated founder. Results from real sessions are the most valuable contribution you can make; [scenarios](tests/scenarios.md) lists what to try.

## Documentation

| Guide | For |
|---|---|
| [Setup](docs/SETUP.md) | Claude Code, Claude.ai, Codex, Antigravity, shared installs and troubleshooting |
| [Using it in projects](docs/USING-IN-PROJECTS.md) | Day-to-day habits, the build loop, what to commit |
| [Org standards](docs/ORG-STANDARDS-GUIDE.md) | Teaching Chalkline your organisation's defaults, with a private overlay |
| [Publishing](docs/PUBLISHING.md) | Taking a fork public, the name check, where to share |
| [Maintaining](docs/MAINTAINING.md) | Releases, testing, keeping facts fresh |
| [Security](docs/SECURITY.md) | What the code does, the integrity model, reporting vulnerabilities |
| [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) | Making changes; what changed and how to migrate |

## Repository layout

```text
.claude-plugin/        Claude plugin and marketplace manifests
plugin.json            portable Agent Plugins manifest
claude-commands/       Claude plugin shortcuts, including /chalkline:instant
skills/chalkline/      SKILL.md, agents/, references/, templates/, scripts/, assets/
evals/                 plugin eval cases (triggering and behaviour)
tools/                 validate, build, install, prepare_release, bump_version (standard library only)
tests/                 script test suite, scenarios, dry-run report
examples/              fictional dry-run output
docs/                  guides
```

## Contributing

Bug reports, behaviour reports ("it asked a poor question here") and results from real sessions are all welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Please report security issues privately, as described in [SECURITY.md](docs/SECURITY.md). Maintenance is best-effort.

## License and disclaimer

[MIT](LICENSE). Chalkline produces planning documents. **It is not legal advice**, and compliance outputs need review by qualified counsel. Chalkline is an independent project.
