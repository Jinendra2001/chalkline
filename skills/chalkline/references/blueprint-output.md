# Blueprint files and handoff

Apply the output list for the chosen tier. For Quick, use `references/quick-mode.md` for the closing sequence. For other tiers, apply the checks below to the documents in scope, recording deferred checks once in the context file. Never invent an artifact or claim an unrun check passed.

## Output: the blueprint

Write files from `templates/` into `docs/` in the project, and the two build briefs at the repo root (in a hosted chat with file tools, use its supported output directory and present the files). Fill every section with project-specific content. Where a section does not apply at this tier, write "Not applicable at [tier] tier: [reason]" instead of deleting it, so the next reader knows it was considered. If `AGENTS.md` or `CLAUDE.md` already exists, merge into it instead of overwriting, and say what changed. In the build brief, link only to files present in the project. Mark missing phases as deferred and point to the current source of each decision.

| File | Purpose | Template |
|---|---|---|
| `AGENTS.md` (repo root) | Build brief for any coding agent and for people: read order, rules, quality floor, definition of done | `templates/AGENTS.md` |
| `CLAUDE.md` (repo root) | Imports `AGENTS.md` for Claude Code, plus Claude-specific notes | `templates/CLAUDE.md` |
| `docs/00-context.md` | Living progress report, ledgers, clarity table, session log, next step | `templates/00-context.md` |
| `docs/01-discovery-brief.md` | Problem, validation, prior art, impact, go/no-go | `templates/01-discovery-brief.md` |
| `docs/02-prd.md` | Very detailed PRD (lite at Quick and Spark) | `templates/02-prd.md` |
| `docs/03-ai-requirements.md` | AI vs deterministic map, models, prompts, guardrails, cost/latency budgets | `templates/03-ai-requirements.md` |
| `docs/04-architecture.md` | Principles, decisions, trade-offs, extensibility | `templates/04-architecture.md` |
| `docs/05-system-design.md` | Data flow, HLD, LLD (Mermaid diagrams) | `templates/05-system-design.md` |
| `docs/06-data-model.md` | DBMS choices, schemas, persisted vs generated, retention | `templates/06-data-model.md` |
| `docs/07-knowledge-management.md` | Knowledge sources, ingestion, grounding, conflict handling | `templates/07-knowledge-management.md` |
| `docs/08-security-privacy.md` | Authn/z, data protection, AI threats, compliance | `templates/08-security-privacy.md` |
| `docs/09-testing-evals-observability.md` | Test strategy, eval suites, logging, monitoring | `templates/09-testing-evals-observability.md` |
| `docs/10-scalability-multitenancy.md` | Tenancy, onboarding, industries, i18n, model swaps | `templates/10-scalability-multitenancy.md` |
| `docs/11-delivery-roadmap.md` | Code layout, CI/CD, milestones, backlog, re-run triggers | `templates/11-delivery-roadmap.md` |
| `docs/12-risks-and-scenarios.md` | Risk register, scenario runbooks, pre-mortem | `templates/12-risks-and-scenarios.md` |
| `docs/13-deployment-operations.md` | Hosting, environments, CI/CD, release strategy per change type, rollback, SLOs, incidents, day-2 | `templates/13-deployment-operations.md` |
| `docs/14-threat-model-red-team.md` | Assets, adversaries, attack catalog coverage, threat register, red-team plan | `templates/14-threat-model-red-team.md` |
| `docs/15-evidence-and-validation-log.md` | Citations, connector use, calculations, validations, cross-questions, limitations (sealed) | `templates/15-evidence-and-validation-log.md` |
| `docs/16-compliance-profile.md` | Compass reading, regime register, jurisdiction-tagged data flows, transfer and sub-processor registers, policy packs, legal-review log | `templates/16-compliance-profile.md` |
| `docs/17-decision-log.md` | Every decision, including those made on the user's behalf, with reasons, confidence, reversibility, OK status, waivers, digest history and change history | `templates/17-decision-log.md` |
| `docs/18-dev-handoff.md` | What a developer joining needs: state, run steps, decisions to review first, shortcuts, AI-written-code checklist | `templates/18-dev-handoff.md` |
| `docs/19-customer-engagement.md` | FDE mode: discovery, stakeholders, data and integration plans, security pack, pilot, deployment, handover, reuse | `templates/19-customer-engagement.md` |
| `evals/<behaviour>.jsonl` | Eval cases per AI behaviour, with the runner and a README | `scripts/eval_kit.py` |
| `docs/tasks.md` | Exported build order and backlog (optional) | `scripts/export_tasks.py` |
| `docs/reviews/drift-YYYY-MM-DD.md` | Drift review reports | `scripts/drift_check.py`, `references/drift-review.md` |
| `docs/INDEX.md`, `docs/.blueprint/manifest.json` | Generated context index and Merkle manifest (never hand-edited) | `scripts/blueprint_index.py` |
| `docs/compliance/regimes/*.md` | Working regime cards, proposed for the team library | `references/team-library/regimes/_TEMPLATE.md` |
| `docs/adr/ADR-NNN-*.md` | One file per significant decision | `templates/ADR.md` |
| `docs/research/*.md` | Dated research notes with sources | (free-form) |

Writing rules for the docs:

- **Specific and testable.** "Fast" becomes "p95 under 3 s for a 10-page document". Requirements get IDs (FR-1, NFR-1) so tests, components and tasks can trace back to them.
- **Why, not just what.** Each significant decision states the options considered and why one won (that is what an ADR is).
- **Honest about gaps.** Unconfirmed content carries its confidence label. Never fill a section with plausible-sounding invention.
- **Cited by ID.** Every 🔎 claim points to an evidence-log entry.
- **Written for two readers**: a human skimming for the decision, and a coding agent loading it as context. Lead each file with a 3-line summary and link related docs.
- **Mermaid for diagrams**, so they render in GitHub and are diffable.

## Synthesis and handoff (Phase 11)

Before declaring done, run these checks and log each as a VAL- entry in the evidence log:

1. **Consistency pass.** Every PRD requirement maps to a component (05), a data entity (06) and a test or eval (09). Every risk has a mitigation and owner. Every assumption has a "how we'll validate" note. Terms are used consistently (add to the glossary in `00-context.md`).
2. **Threat and deployment coverage.** Every high threat in `14` has a control, a test and a detection signal. Every kind of change (code, schema, prompt, model, knowledge, config) has a release strategy and a rollback in `13`. A kill switch exists for each AI feature that can take actions.
3. **Compliance and context checks.** Every regime marked applies or likely applies in `16` has obligations mapped to requirement IDs, controls and tests, and an evidence ID with a last-verified date; negative findings have evidence; legal-review items are listed for the user. Run `evidence_log.py verify`. If the Context Tree is in use, run `update`, resolve every *Impacted* section and stale summary, confirm there are no dangling IDs for anything you introduced, and note the final root hash in `00-context.md`.
4. **Decision audit.** Every decision, yours and the user's, is in `17` with class, decider, reason, evidence where facts mattered, reversibility, confidence and status. No "needs OK" item is left silently open; every waiver has an owner and expiry; the "review first" list exists. If a developer will take over (always in vibe mode), `18-dev-handoff.md` is complete.
5. **Evidence audit.** Every 🔎 claim has an existing log ID. Load-bearing claims were opened from the primary source, not just seen in a snippet. Single-source, grade C/D and unverified items behind key decisions are flagged to the user. Items past their recheck date are listed. No secrets or restricted data are in the docs or the log. Refresh the summary at the top of `15`.
6. **Cross-question summary.** Report how many contradictions or gaps cross-questioning found, how each was resolved, and which are parked as Q- items.
7. **Pre-mortem.** "It is a year from now and this failed. Why?" Add the top answers to `12`.
8. **Executive summary.** One page in plain business language: the problem, the solution, why AI, what it costs, what could go wrong, what you need decided. Put it at the top of `01-discovery-brief.md`.
9. **Build order.** Write the first 3 to 5 tasks a coding agent or dev should do, in `11`, plus the root `AGENTS.md` and `CLAUDE.md`. Offer `export_tasks.py`, a started eval set, and a drift review after the first milestone.
10. **Re-run hooks.** In the backlog, tag items that need another pass of this skill (new feature, new tenant type, new model, new data source, periodic review) with `skill-rerun: feature|tenant|model|data|audit|drift`.
11. **Show the final clarity table**, the evidence summary, and a short list of what the user should decide or validate next.
