# Delivery, Roadmap and Backlog

> 3-line summary: [current milestone] · [next 3 tasks] · [riskiest assumption being tackled]
> Related: [00 context](00-context.md) · [05 design](05-system-design.md) · [09 tests](09-testing-evals-observability.md)

## 1. Team, workflow and ownership
Roles, review process, branching, who ships, post-launch owners (knowledge, prompts, evals, dependencies, model upgrades).

## 2. Stack and code organisation
Chosen stack with reasons; repo layout (link to 05 C1); coding conventions; how to run, test, eval locally.

## 3. Environments and CI/CD
Summary only; full detail in [13-deployment-operations](13-deployment-operations.md).
| Environment | Purpose | Data | Deploy trigger | Approvals |
|---|---|---|---|---|
Pipeline stages: lint, types, unit tests, security scans, evals on prompt/model/pipeline changes, build, deploy, smoke test. Rollback procedure.

## 4. Deployment
Summary only; see [13-deployment-operations](13-deployment-operations.md). Target platform and why; infrastructure as code; secrets; regions; scaling; cost at pilot and at target scale.

## 5. Rollout plan
Pilot → limited → GA; feature flags; communication and training; success gates between stages.

## 6. Milestones
| Milestone | Goal | Scope | Exit criteria | Target date | Risks addressed |
|---|---|---|---|---|---|
M0 Foundations · M1 Walking skeleton · M2 Core capabilities · M3 Hardening · M4 Pilot · M5+ Scale/expansion.

## 7. First build tasks (for Claude Code / dev)
| # | Task | Linked FR/NFR | Definition of done | Est. |
|---|---|---|---|---|
1–5 ordered; the first tackles the riskiest assumption. Export to a checklist, CSV (Jira, Linear) or reviewable `gh issue create` commands with `export_tasks.py`.

## 8. Backlog
| ID | Item | Linked requirement | Priority | Est. | Depends on | Owner | `skill-rerun` tag |
|---|---|---|---|---|---|---|---|
Tags: `feature` · `tenant` · `model` · `data` · `audit` · `drift` (run Chalkline's matching focused flow before starting).

## 9. External dependencies and approvals
| Need | From | By when | Status | Risk |
|---|---|---|---|---|

## 10. Operations and support
Incident ownership, on-call, user support, documentation and training.

## 11. Traceability matrix
| Requirement | Component(s) | Data | Test/Eval | Task/Backlog id |
|---|---|---|---|---|

## 12. Review cadence
When to revisit this blueprint: after each milestone; on any `skill-rerun` trigger; at least quarterly.
