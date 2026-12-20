# Project Context (living document)

> 3-line summary: [project and goal] · [current phase and milestone] · [top open decisions]
> **Read this first.** Source of truth for where the project stands. Update after every phase and every working session.
> Context index: [INDEX](INDEX.md) · last indexed root hash: `[hash]` · Compliance: [16-compliance-profile](16-compliance-profile.md)

**Project:** [name] · **Work mode:** [new project | new feature | resume | audit | drift review] · **Collaboration mode:** [vibe | pm | dev | fde] · **Autopilot:** [on | off | per class] · **Tier:** [Quick | Spark | Standard | Enterprise | Sutradhar]
**Evidence log:** [15-evidence-and-validation-log](15-evidence-and-validation-log.md) · **Decision log:** [17-decision-log](17-decision-log.md) · **Questioning intensity:** [Light | Standard | Hard] · **Time budget:** [for example 15 min today; rough targets, not measured] · **Owner:** [person] · **Last updated:** [YYYY-MM-DD] · **Current phase:** [n: name] · **Current milestone:** [M#]

## 1. One-paragraph summary
[What we are building, for whom, why, and why AI. Plain language.]

## 2. Status snapshot
| Area | Status (not started / in progress / done) | Doc | Notes |
|---|---|---|---|
| Discovery | | 01 | |
| PRD | | 02 | |
| AI requirements | | 03 | |
| Architecture / system design | | 04, 05 | |
| Data and knowledge | | 06, 07 | |
| Security and privacy | | 08 | |
| Testing, evals, observability | | 09 | |
| Scale and multi-tenancy | | 10 | |
| Delivery and roadmap | | 11 | |
| Risks and scenarios | | 12 | |
| Deployment and operations | | 13 | |
| Threat model and red team | | 14 | |
| Evidence and validation log | | 15 | |
| Compliance profile | | 16 | |
| Decision log | | 17 | |
| Developer handoff | | 18 | |
| Customer engagement (FDE) | | 19 | |
| Code / implementation | | repo | |

## 3. Clarity table (0 unknown · 1 vague · 2 clear, unvalidated · 3 clear, validated)
| Dimension | Score | What would raise it |
|---|---|---|
| Problem | | |
| Users | | |
| Scope | | |
| AI fit | | |
| Architecture | | |
| Data | | |
| Security | | |
| Evals | | |
| Delivery | | |

## 4. Decisions
Every decision, including those made on your behalf, lives in [17-decision-log](17-decision-log.md), the single source of truth. Highlights (by ID, one line each, no table here): [for example, "go / narrow / no-go: see D-nnn"].
Decisions waiting for your OK: see the top of 17.

## 5. Assumptions (A-)
Mark 🟡. Each needs a validation plan.
| ID | Assumption | If false, what changes | How to validate | Owner | Due |
|---|---|---|---|---|---|
| A-001 | | | | | |

## 6. Open questions (Q-)
| ID | Question | Why it matters | Owner | Needed by |
|---|---|---|---|---|
| Q-001 | | | | |

## 6b. Cross-check items (X-)
Contradictions or gaps found by cross-questioning and their resolution; details in the evidence log.
| X- id | Tension | Resolution | Docs changed |
|---|---|---|---|

## 7. Risks (R-) summary
At Quick and Spark tiers this is the risk register. Once `12-risks-and-scenarios.md` exists (Standard and up), move these rows into its register (the helper then writes new R- entries there) and keep only a one-line list of the top risk IDs here, so each R- ID is defined in one place.
| ID | Risk | L | I | Mitigation | Owner |
|---|---|---|---|---|---|
| R-001 | | | | | |

## 8. Glossary
| Term | Meaning in this project |
|---|---|

## 9. Confidence legend
✅ confirmed by user · 🔎 researched (evidence-log ID required) · 🟡 assumed · ❓ unknown

## 10. Next steps
1. [Next 3 to 5 concrete actions, with owners]

## 11. Session log
| Date | Phase(s) | What happened | Decisions made (auto / need OK) | Files changed | Next |
|---|---|---|---|---|---|

## 12. Change history
Written by `evidence_log.py update` for the A-, Q- and R- ledgers. Newest last; do not edit earlier rows.
| Date | Entry | Field | Old value | New value | Note |
|---|---|---|---|---|---|
