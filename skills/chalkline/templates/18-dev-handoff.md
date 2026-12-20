# Developer Handoff

> 3-line summary: [what this is] · [state of the build] · [what to review first]
> For the human developer joining the project. Coding agents read the root `AGENTS.md` (Claude Code reads it through `CLAUDE.md`). Related: [INDEX](INDEX.md) · [17 decisions](17-decision-log.md) · [02 PRD](02-prd.md) · [05 design](05-system-design.md) · [08 security](08-security-privacy.md) · [16 compliance](16-compliance-profile.md)

## 1. What this is (one paragraph, plain language)
Problem, users, why AI, what exists today.

## 2. State of the build
| Area | Status | Where | Notes |
|---|---|---|---|
| Code | | repo | |
| Deployed environments | | | |
| AI features and evals | | | |
| Data and backups | | | |
| Security and compliance | | | |

## 3. Run it
Prerequisites · setup commands · run · test · evals · deploy · rollback · kill switch · where secrets live (names only).

## 4. Review these decisions first
Decisions made on the founder's behalf (autopilot), ordered by risk or lowest confidence. For each: what was chosen, why, what would make it wrong, and what you should check.
| Decision (D- id) | Why it is on this list | What to check | Who confirms |
|---|---|---|---|

## 5. Assumptions to challenge
Link to A- items; highlight those that would change the architecture if false.

## 6. Shortcuts and waivers
Open waivers (W- ids), known gaps, temporary choices, with owners and expiry.

## 7. Reviewing AI-written code (checklist)
- [ ] No secrets, keys or tokens in code, config files, logs or prompts
- [ ] Authentication and authorisation on every non-public route and object; tenant/user id comes from the session, not the request
- [ ] Input validated; output encoded; queries parameterised; file uploads restricted
- [ ] Every dependency exists, is reputable, is pinned, and is actually used (AI assistants sometimes invent package names)
- [ ] Tests assert behaviour (not just "runs without error"); failure paths tested
- [ ] Error handling does not leak internals or swallow failures
- [ ] Model calls go through the gateway; prompts live in files; model output is verified before use
- [ ] Spend caps, rate limits, timeouts and retries are set
- [ ] Logs redact personal data; audit events exist for sensitive actions
- [ ] Permissions for tools and cloud roles are minimal
- [ ] No dead code, duplicated logic or over-engineering that a future maintainer cannot follow

## 8. Where things are
Open `docs/INDEX.md`. Key docs: PRD (02), system design (05), data model (06), AI requirements (03), threat model (14), deployment (13), compliance (16), evidence (15).

## 9. First week plan
1–5 concrete tasks, ordered; the first tackles the riskiest assumption.

## 9b. Keeping code and blueprint aligned
After each milestone, run a drift review: `drift_check.py` for traceability (requirements with no code or tests, IDs in code the docs do not know, references to superseded decisions, secrets) and Chalkline's drift review for the judgement calls. Reports go to `docs/reviews/`.

## 10. Open questions and who to ask
Link to Q- items; owners and contacts.
