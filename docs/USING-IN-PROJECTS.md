# Using Chalkline day to day

## Who does what
- **Maintainers** own this repository, releases and the team library.
- **Project teams** run Chalkline in their own project, commit the generated `docs/`, `AGENTS.md` and `CLAUDE.md`, and contribute researched regime cards back.

## Pick your mode and depth
Say it at the start or let Chalkline infer it; switch any time ("switch to dev mode", "vibe mode for security").

| Mode | Choose it if | What changes |
|---|---|---|
| `vibe` | You have an idea but aren't technical | Chalkline decides the technical, security and operations side, tells you what it chose in one line, asks your OK only for money, irreversible or sensitive items, and writes a developer handoff |
| `pm` | You know the problem and needs, less the technology | It sharpens requirements and metrics, translates your direction into feasibility, and sends short decision briefs (cost, time, risk) |
| `dev` | You build well; less sure about users, business, compliance, operations | It stays terse on tech and leads on product, users, metrics, compliance, threats, evals and cost |
| `fde` | You deploy AI into customer environments | Full depth, a control panel (who decides what), a customer engagement pack, logged waivers, reusable playbooks |

| Tier | For | Rough time (a design target, not a measurement) |
|---|---|---|
| **Instant** | Decide whether a pilot is worth trying. One page in chat, optionally saved to `docs/instant-plan.md` | at most one round |
| **Quick** | A plan before you start building today | about 15 minutes, three rounds |
| **Spark** | Prototype or personal tool | about an hour |
| **Standard** | Real product, small team | several sessions |
| **Enterprise** | Multi-team, multi-customer or regulated | many sessions |
| **Sutradhar** (god mode) | High-stakes, hard-to-undo work; you co-sign every major decision and each phase | many sessions |

**Autopilot and the quality floor.** An Instant recommendation gives no approval to launch. Blueprints include secrets handling, authentication, input validation, spend caps, backups, an eval set, a kill switch for AI that acts, rollback, a compliance reading and documentation. In vibe and PM mode the critical items cannot be waived; in dev and FDE mode a waiver is logged with an owner and an expiry. Say "show decisions" or open `docs/17-decision-log.md` to see every decision; unconfirmed ones sit under "Pending your OK" until you answer, and silence is never treated as consent.

## Starting a project
1. [Install Chalkline](SETUP.md). For an initial decision, ask for Instant and stop there. For a blueprint, continue below. Use `python3 tools/install.py --wire <project>` separately if you want project helpers and CI.
2. In the project, run `/chalkline:quick` or `/chalkline:plan`, or describe the idea in plain words.
3. Answer in small rounds. "I don't know" is fine; Chalkline records an assumption and moves on.
4. Commit `docs/`, `AGENTS.md` and `CLAUDE.md` as they appear. Review them like code.
5. Handing a vibe-mode project to a developer: give them `docs/18-dev-handoff.md` first (the decisions to review first, shortcuts, and a checklist for reviewing AI-written code).

## What to commit, and what not to
| Commit | Do not commit |
|---|---|
| `docs/**`, including `INDEX.md` and `.blueprint/manifest.json` | Secrets, tokens, customer data, personal data |
| `AGENTS.md`, `CLAUDE.md`, `evals/*.jsonl` | Raw confidential documents pulled from connectors (the log stores identifiers and summaries only) |
| `tools/chalkline/`, the CI workflow | `evals/results/` if outputs can contain personal data |

The **evidence log** (`docs/15-...`) can mention internal systems, document titles and decisions. Keep project repos private unless you have checked what is in it.

## Habits that keep the blueprint healthy
- **One owner per doc** (CODEOWNERS) and one owner per open question (Q- items).
- **After each working session:** update `docs/00-context.md`, run `python3 tools/chalkline/blueprint_index.py update` and `python3 tools/chalkline/evidence_log.py verify`, review the *Impacted* list, `ack` reviewed summaries.
- **Pull requests that touch `docs/`:** read the `INDEX.md` diff first; it shows what changed and what it affects. Any "Accepted edits" entry needs a human's approval.
- **Never edit an existing evidence row.** Add a new entry that supersedes it; seals, the manifest and CI all check this. Decisions change through `evidence_log.py supersede`, never by editing the old row.
- **Re-verify** evidence past its recheck date before relying on it (model names and prices go stale in weeks, regulations in months).
- **Backlog items tagged `skill-rerun:`** need Chalkline run in that mode (feature, tenant, model, data, audit, drift) before work starts.
- **After each milestone:** a drift review (`/chalkline:drift`) to check the code still matches the decisions and the quality floor made it into the code.

## The build loop
```bash
python3 tools/chalkline/export_tasks.py --format md --out docs/tasks.md    # build order + backlog as a checklist
python3 tools/chalkline/export_tasks.py --format gh                         # gh issue commands to review, then run yourself
python3 tools/chalkline/eval_kit.py init triage                             # start evals/triage.jsonl and the runner
python3 tools/chalkline/eval_kit.py check                                   # the floor: 20+ cases per AI behaviour
python3 evals/run_evals.py --target app.ai:triage                           # score your own function
python3 tools/chalkline/cost_model.py --requests-per-day 2000 --input-tokens 1500 --output-tokens 350 \
    --route "main:1:<input $/MTok>:<output $/MTok>" --evidence E-009 --record    # prices from logged sources only
python3 tools/chalkline/drift_check.py --out docs/reviews/drift-$(date +%F).md  # code vs blueprint signals
```

## Loading context efficiently (for coding agents)
```bash
python3 tools/chalkline/blueprint_index.py stats                       # sizes and splitting hints
python3 tools/chalkline/blueprint_index.py pack FR-12 --budget 6000    # task bundle for one requirement
python3 tools/chalkline/blueprint_index.py impact D-004                # what depends on this decision
python3 tools/chalkline/blueprint_index.py show 05-system-design.md#c2-module-specifications
```
`AGENTS.md` already tells coding agents to start from `docs/INDEX.md` and load by need.

## Multi-person sessions
Decide who is the "voice" in each phase (product, engineering, security, legal) and record owners next to open questions. For compliance, have the legal or compliance owner review `16-compliance-profile.md` and sign the legal-review log.

## Contributing knowledge back
- **Regime cards:** Chalkline writes working cards to `docs/compliance/regimes/`. Copy good ones to `skills/chalkline/references/team-library/regimes/`, add them to its `INDEX.md`, and open a pull request. Counsel review upgrades a card's status.
- **Org standards:** propose changes to `org-standards.md` by pull request; the platform or security owner approves. Private content belongs in a private overlay ([ORG-STANDARDS-GUIDE.md](ORG-STANDARDS-GUIDE.md)).
- **Skill behaviour:** if Chalkline asked a poor question or missed a risk, open a "Skill behaviour" issue with a redacted excerpt and what you expected.

## Example prompts
- “Use Chalkline Instant. Should I automate customer returns? Save the decision so I can pick it up in another agent.”
- "Plan an AI assistant that answers HR policy questions for employees. Standard tier."
- `/chalkline:quick an AI study buddy for my hackathon`
- `/chalkline:sutradhar an AI assistant that drafts loan decisions for review by our credit team`
- "We have docs/ from last month. Resume and tell me what changed since the last index."
- "Audit this plan for our RAG system: [paste or link]. Grill me."
- "We shipped milestone 2. Check the code still matches the blueprint."
- "I don't know which laws apply. Run the compliance compass for a product used by consumers in several countries."
