# Project Context (living document)

> 3-line summary: [project and goal] · [current phase and milestone] · [top open decisions]
> **Read this first.** Source of truth for where the project stands. Update after every phase and every working session.
> Context index: [INDEX](INDEX.md) · last indexed root hash: `[hash]` · Compliance: [16-compliance-profile](16-compliance-profile.md)

**Project:** KidTutor (fictional) · **Work mode:** new project · **Collaboration mode:** vibe (simulated founder) · **Autopilot:** on for technical, AI, security, operations · **Tier:** Standard
**Evidence log:** [15-evidence-and-validation-log](15-evidence-and-validation-log.md) · **Questioning intensity:** [Light | Standard | Hard] · **Owner:** [person] · **Last updated:** [YYYY-MM-DD] · **Current phase:** [n: name] · **Current milestone:** [M#]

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
Every decision, including those made on the founder's behalf, lives in [17-decision-log](17-decision-log.md). Highlights: the narrow pilot is D-001; the strict child-data baseline is D-002; model routing is D-003.
Decisions waiting for the founder's OK: see the top of 17.

## 5. Assumptions (A-)
Mark 🟡. Each needs a validation plan.
| ID | Assumption | If false, what changes | How to validate | Owner | Due |
|---|---|---|---|---|---|
| A-001 | 20,000 monthly active students | cost scales linearly (V-001) | measure in pilot | founder | pilot |
| A-002 | 12 sessions per student per month; 10 turns per session | cost scales linearly (V-001) | pilot analytics | founder | pilot |
| A-003 | 1500 input and 350 output tokens per turn | cost changes (V-001) | log real token counts | engineering | M1 |
| A-004 | Haiku-class prompts stay under 100K tokens | price rises above that tier (E-009) | monitor prompt sizes | engineering | M1 |

## 6. Open questions (Q-)
| ID | Question | Why it matters | Owner | Needed by |
|---|---|---|---|---|
| Q-001 | Does an education exemption cover a direct-to-parent tutoring app (DPDP)? | decides if any analytics is allowed (L-002) | counsel | before launch |

## 6b. Cross-check items (X-)
Contradictions or gaps found by cross-questioning and their resolution; details in the evidence log.
| ID | Tension | Resolution | Docs changed |
|---|---|---|---|

## 7. Risks (R-) summary
Top risks only; full register in `12-risks-and-scenarios.md`.
| ID | Risk | L | I | Mitigation | Owner |
|---|---|---|---|---|---|
| R-001 | Child-data duties start about May 2027 while launch is earlier; tracking SDKs conflict | M | H | strict baseline D-002, no tracking SDKs | founder |

## 8. Glossary
| Term | Meaning in this project |
|---|---|

## 9. Confidence legend
✅ confirmed by user · 🔎 researched (evidence-log ID required) · 🟡 assumed · ❓ unknown

## 10. Next steps
1. [Next 3 to 5 concrete actions, with owners]

## 11. Session log
| Date | Phase(s) | What happened | Files changed | Next |
|---|---|---|---|---|
