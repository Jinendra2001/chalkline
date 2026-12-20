# Work Modes: New Feature, Resume/Update, Audit, Drift Review

These describe the *kind of work* (not the person). The person's collaboration mode (vibe, pm, dev, fde) is in `collaboration-modes.md`; combine them freely.

Default flow is "new project". Use these variations when the situation differs. In every mode, read what exists first.

## New feature in an existing product

**Read first:** repo structure, README, existing `docs/`, architecture, data model, API surface, recent issues, analytics/metrics if accessible, design system. Summarise "what exists today" back to the user in 5 to 8 lines.

**Emphasis changes:**
- Phase 1: problem and impact on the existing product are the centre (D18). Find the touch points: flows, screens, tables, services, metrics, support load, permissions. Ask who currently owns each.
- Phase 2: reuse the existing personas; ask only what is new.
- Phase 3 to 5: constrain to the existing stack and conventions; justify any deviation as an ADR. Reuse existing auth, data stores, logging, deployment. Identify what must change vs. what is added.
- Phase 6 to 7: check for regressions in tenancy, permissions, privacy posture, cost per user.
- Phase 9: feature flag, staged rollout, rollback, migration for existing data, backward compatibility, deprecation plan.
- Docs: produce a **feature folder** `docs/features/<feature-name>/` with `brief.md`, `prd.md`, `design.md`, `ai.md`, `evals.md`, `rollout.md` (short forms of the same templates), and update the root docs (`00-context.md`, architecture, data model) with changes. Do not duplicate content; link.

**Extra questions:** "What breaks if this feature is turned off tomorrow? Which existing metrics could move, up or down? Which existing users get a different experience? Is there anything we should delete to make room?"

## Resume / update

Triggered when `docs/00-context.md` or a blueprint exists, or the user says "continue", "update the plan", "we built X, what next".

0. If `docs/INDEX.md` exists, read it first and run `blueprint_index.py diff` (see `context-management.md`) to see what changed since the last index; load only those sections. Run `evidence_log.py verify`; if a seal is broken, tell the user before relying on the log.
1. Read `00-context.md`, the clarity table, open Q-, A-, R- items, the backlog, and the session log.
2. Check reality: has code shipped? Read the repo; compare with the docs; list drift (for more than a quick look, run the drift review below). Open the evidence log: list entries past their recheck date (model prices, versions, regulations) and re-verify them before relying on them; log the re-checks as new entries.
3. Tell the user, briefly: where we left off, what has changed, what is stale.
4. Ask only about: open questions now answerable, assumptions that can be tested (what did we learn?), risks that materialised, and new goals.
5. Update the affected docs, add a dated entry to the session log, update the clarity table, and refresh the next-steps list.
6. If a backlog item carries a `skill-rerun` tag, run the matching focused flow (feature, tenant, model, data, audit, drift).

## Focused re-runs (from `skill-rerun` tags)

- **model:** goals, evals for the new model, cost/latency comparison, rollout plan, rollback; update `03`, `09`, ADR.
- **tenant:** new industry/customer type; M-bank questions, data connectors, industry pack, evals per segment, security/compliance delta; update `10`, `08`, `07`.
- **data:** new source; K-bank questions; ingestion, provenance, permissions, retrieval tests; update `06`, `07`.
- **feature:** the new-feature flow above.
- **audit:** the audit flow below.
- **drift:** the drift review below.

## Audit / rescue

For a plan or system that exists but is unproven, late or struggling.

1. Gather artifacts: docs, code, prompts, eval results, logs, incident reports, user feedback, cost data.
2. Walk the phase map as a **review**, not an interview: for each phase, mark what exists, what is missing, what is wrong. Score the clarity table.
3. Open the evidence log (if any) and test it: are claims cited, were primary sources read, what is stale? Log your own findings as VAL- entries.
3b. Look especially for the usual culprits: no clear problem or metric; AI used where code would do; no evals; no grounding or provenance; prompts hard-coded; no fallback for provider failure; no tenant isolation tests; unbounded cost; stale knowledge; no owner.
4. Produce a prioritised findings list: **stop / fix now / fix soon / watch**, each with evidence and a recommended action.
5. Offer to generate the missing blueprint docs from what you learned, labelling confidence honestly.
6. Output `docs/audit-YYYY-MM-DD.md` and update `00-context.md`.

## Drift review

For a project whose code exists: does it still match the blueprint, and did the quality floor make it into the code? Run `scripts/drift_check.py` for the traceability signals, then review the riskiest items by hand. Full procedure: `drift-review.md`. Output `docs/reviews/drift-YYYY-MM-DD.md`; decisions that changed are recorded with `supersede`, never edited.
