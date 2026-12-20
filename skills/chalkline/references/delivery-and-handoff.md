# Phases 9 and 11: Delivery, Roadmap and Handoff

**Goal (Phase 9):** a realistic way to build, ship and run it: code organisation, environments, CI/CD, deployment, milestones, backlog.
**Goal (Phase 11):** a consistent, build-ready blueprint and a handoff so a developer or Claude Code can start immediately.

**Produces:** `docs/11-delivery-roadmap.md`, final pass across all docs, root `AGENTS.md` and `CLAUDE.md`, optional `docs/tasks.md`. Deployment, release strategy and operations have their own question bank and doc: see `deployment-and-operations.md` and `docs/13-deployment-operations.md`. Run that file alongside this one in Phase 9.

## Contents
- Phase 9 question bank
- Roadmap guidance
- Phase 11: synthesis checklist
- AGENTS.md and CLAUDE.md guidance
- Exit criteria

## Phase 9 question bank

- **P1 · Team and workflow** — "Who builds and who reviews? How do you work: branches, pull requests, trunk-based? Who decides when something ships?" 
- **P2 · Stack** — "What languages and frameworks does the team already know? Any mandated by the company?" *Default:* Choose the team's strongest stack; boring and well-documented beats novel. Check current framework/library status via search before recommending.
- **P3 · Code organisation** — "How should the code be laid out so that new features and a new dev find things fast?" Propose a structure matching the architecture: modules by domain (not by file type), a thin interface layer, a domain layer, an AI gateway module, a retrieval/knowledge module, adapters/connectors, config, prompts/ and evals/ directories, tests mirroring source, `docs/` at root. Record in `05-system-design.md` and `AGENTS.md`.
- **P4 to P6 · Environments, CI/CD, deployment target** — covered in depth by DP1 to DP9 in `deployment-and-operations.md`. Ask them there; record the result in `13`, and only the summary in `11`.
- **P7 · Cost of running** — "Infrastructure + model + monitoring + support cost per month at pilot and at target scale." Compare against value (D13).
- **P8 · Rollout strategy** — pilot → limited release → general availability; release method per change type and rollback are DP10 to DP13 in `deployment-and-operations.md`.
- **P9 · Support and operations** — "Who handles incidents and user questions? What documentation and training do users need?" 
- **P10 · Maintenance and ownership** — "Who owns the knowledge base, prompts, evals, dependencies and model upgrades after launch? How much time per month?" 
- **P11 · Dependencies and external risks** — "What do we need from others (data access, approvals, vendor contracts, security review) and when?" Add to the critical path with owners.

## Roadmap guidance

Structure as milestones with exit criteria, not dates alone:

- **M0: Foundations** (repo, CI, environments, auth, config, logging skeleton).
- **M1: Walking skeleton** (the B8 story end to end, thin, with evals started).
- **M2: Core capabilities** (priority user stories with grounding, verification, audit trail).
- **M3: Hardening** (security items, load tests, eval thresholds, observability, runbooks).
- **M4: Pilot** (real users, feedback loop, success metrics tracked).
- **M5+: Scale and expansion** (tenancy, new data sources, languages, industries, new capabilities).

Prioritise with **value × confidence ÷ effort** and risk-first ordering: tackle the riskiest assumption (data access, accuracy on real data, user trust) in M1, not last.

Backlog items carry: ID, title, description, linked requirement, priority, estimate, dependency, owner, and optionally a **`skill-rerun` tag** meaning "run this skill's feature, tenant, model, data, audit or drift mode before starting":
- `skill-rerun: feature` new significant feature
- `skill-rerun: tenant` new customer type or industry
- `skill-rerun: model` major model or provider change
- `skill-rerun: data` new data source or knowledge domain
- `skill-rerun: audit` periodic review of the blueprint against reality
- `skill-rerun: drift` check the code against the blueprint after a milestone

## Phase 11: synthesis checklist

Run silently first, then report findings to the user.

0. **Evidence and validation:** run the checks in `evidence-and-validation.md` (final audit) and log them.
1. **Traceability:** every FR in `02` maps to a component in `05`, data in `06`, and a test/eval in `09`. List orphans.
2. **Contradictions:** do docs disagree (e.g. a feature in the PRD but out of scope in the brief; a store in `05` missing from `06`)? Fix or log.
3. **Assumptions:** each A- has a validation plan and an owner; highlight those that would change the architecture if false.
4. **Open questions:** each Q- has an owner and due point (before M1, before pilot…).
5. **Risks:** each R- has mitigation and trigger; add the pre-mortem results.
6. **Glossary:** terms consistent across docs.
7. **Placeholders:** none left unmarked; unfinished sections state why and who owns them.
8. **Executive summary:** a one-page plain-language version at the top of `01`.
9. **Clarity table:** final scores shown to the user, with "what to firm up next".
10. **Build order:** first 3 to 5 tasks, sized and ordered, ready for Claude Code. Offer to export them and the backlog with `scripts/export_tasks.py` (Markdown checklist for `docs/tasks.md`, CSV for Jira or Linear, or `gh issue create` commands for the user to review and run; never create issues yourself).

## AGENTS.md and CLAUDE.md guidance

The root `AGENTS.md` (template `templates/AGENTS.md`) is what a coding agent reads first: Claude Code through `CLAUDE.md`, which imports it with `@AGENTS.md` (template `templates/CLAUDE.md`), and Codex, Cursor, Copilot, Gemini CLI and others directly. One canonical file means the rules cannot drift between tools. If the repo already has either file, merge into it instead of overwriting, and tell the user what you changed. Keep `AGENTS.md` under ~150 lines, link out instead of copying. Include: one-paragraph product summary; the read order of docs (with "read X before touching Y"); tech stack and how to run, test and eval; code layout and conventions; the AI rules (all model calls through the AI gateway; prompts versioned in `prompts/`; no hard-coded secrets; verify model output before use; never log restricted data); definition of done (tests, evals, docs updated, `00-context.md` updated); things not to do; how to record decisions (ADR) and update the ledger; when to re-run Chalkline (including a drift review after each milestone); the current milestone and next 3 tasks.

## Cross-questions for this phase

- "Which milestone tackles the riskiest assumption? If it's not first, why not?"
- "Who owns the knowledge base, prompts and evals after launch, and how many hours a month do they have for it?"
- "Pick one requirement. Show me the component, the data, the test, and the task that cover it."
- "What is on the critical path that depends on someone outside the team (data access, security review, procurement)?"
- "If the pilot result is mediocre, what exactly do you do next?"
- "Is the first build task something a new developer or Claude Code could start tomorrow with only these docs?"

## Exit criteria

- [ ] Code layout, environments, CI/CD, deployment target, rollback decided.
- [ ] Running-cost estimate at pilot and target scale.
- [ ] Milestones with exit criteria; riskiest assumption tackled early.
- [ ] Backlog seeded with IDs, links to requirements, `skill-rerun` tags.
- [ ] Ownership for post-launch maintenance defined.
- [ ] Synthesis checklist complete; executive summary written; AGENTS.md and CLAUDE.md written.
- [ ] User has seen the final clarity table and the list of decisions still on them.
