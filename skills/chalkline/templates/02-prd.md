# Product Requirements Document (PRD)

> 3-line summary: [what] · [for whom] · [first release goal]
> Status: [draft | reviewed | approved] · Version: [x.y] · Owner: [name] · Updated: [date]
> Related: [01 brief](01-discovery-brief.md) · [03 AI](03-ai-requirements.md) · [05 design](05-system-design.md) · [09 tests/evals](09-testing-evals-observability.md)
> **Lite PRD (Quick and Spark tiers):** fill sections 1, 2, 3, 5 (the one journey that matters), 6 (P0 only), 7, 8 (at least performance, security and cost), and 14. Mark every other section "Not applicable at [tier] tier: [reason]".

## 1. Purpose and background
Problem, users, why now (link to brief; do not copy).

## 2. Goals and non-goals
**Goals** (measurable, tied to success metrics):
**Non-goals** (explicitly not doing, with reason):

## 3. Success metrics
| Type | Metric | Baseline | Target | Measurement method |
|---|---|---|---|---|
| Outcome | | | | |
| Guardrail (must not worsen) | | | | |
| Adoption | | | | |
| AI quality | | | | (link to eval) |

## 4. Users and roles
| Role | Description | Goals | Key tasks | Permissions summary | Tech comfort / trust in AI |
|---|---|---|---|---|---|
**Stakeholders and decision rights:** 

## 5. Jobs to be done / user journeys
For each journey: trigger → steps → success → failure paths. Include the walking-skeleton journey in full.
### J-01: [name]
1. 

## 6. Functional requirements
Each: ID, statement ("The system shall…"), priority (P0 must / P1 should / P2 could), rationale, acceptance criteria (Given / When / Then), AI-involved? (Y/N → link to 03), source (journey, stakeholder).
| ID | Requirement | Priority | Acceptance criteria | AI? | Notes |
|---|---|---|---|---|---|
| FR-1 | | | Given… When… Then… | | |

### 6.1 Feature specifications
For each major feature: description, user stories, flow, inputs/outputs, business rules, edge cases, error states, empty states, permissions, analytics events, copy/UX notes.

## 7. AI behaviour requirements (summary; detail in 03)
- What the AI does, and what it never does.
- Grounding: sources allowed; abstain behaviour.
- Explanation shown to users.
- Human-in-the-loop points.
- Confidence handling.

## 8. Non-functional requirements
| ID | Category | Requirement (measurable) |
|---|---|---|
| NFR-1 | Performance | e.g. p95 latency < X s for Y |
| NFR-2 | Availability | |
| NFR-3 | Scalability | users, records, tenants now and 12 months |
| NFR-4 | Accuracy / quality | link to eval thresholds |
| NFR-5 | Security and privacy | link to 08 |
| NFR-6 | Accessibility | e.g. WCAG 2.2 AA |
| NFR-7 | Localisation | languages, locales |
| NFR-8 | Observability / auditability | |
| NFR-9 | Cost | cost per request / per tenant / monthly cap |
| NFR-10 | Compliance | regulations (link to 08) |

## 9. UX and design notes
Key screens and states, wireframe links, interaction principles, tone of AI responses, how uncertainty and sources are shown.

## 10. Data requirements
Entities, sources, volumes, sensitivity (link to 06, 07).

## 11. Integrations and dependencies
| System | Purpose | Direction | Owner | Constraints |
|---|---|---|---|---|

## 12. Release plan
First release scope, phased rollout, pilot group, feature flags, rollback (link to 11).

## 13. Analytics and feedback
Events tracked, dashboards, in-product feedback, support channels.

## 14. Risks, assumptions, dependencies, open questions
Link to R-, A-, Q- in `00-context.md`.

## 15. Out of scope and future ideas
Parked items with reasons; each may carry a `skill-rerun` tag in the backlog.

## 16. Approval and change log
| Version | Date | Change | Approved by |
|---|---|---|---|
