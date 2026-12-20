# Customer Engagement Pack (FDE mode)

> 3-line summary: [customer and goal] · [pilot scope and success criteria] · [deployment target and status]
> Internal working document. Anything shared with the customer must be copied into a customer-facing version that omits internal rationale, other customers' details and pricing. Related: [16 compliance](16-compliance-profile.md) · [13 deployment](13-deployment-operations.md) · [14 threat model](14-threat-model-red-team.md) · [17 decisions](17-decision-log.md)

## 1. Customer discovery brief
Customer, sector, jurisdictions, problem in their words, current process and baseline, cost of doing nothing, executive sponsor, success metrics with numbers, constraints and deadlines. Evidence: [U-/C-/E- ids].

## 2. Stakeholders and decision-makers
| Name/role | Influence | Wants | Worries | Owns | Contact cadence |
|---|---|---|---|---|---|
Economic buyer · champion · users · IT/security · legal/privacy · procurement · data owners · blockers.

## 3. Data readiness and access plan
| Dataset | Owner | Format and volume | Quality issues | Sensitivity | Access method | Approval needed | Status |
|---|---|---|---|---|---|---|---|

## 4. Integration inventory
| System | Purpose | Direction | Protocol/API | Auth | Rate limits | Owner | Risk |
|---|---|---|---|---|---|---|---|

## 5. Environment and deployment target
Hosting model (their cloud, our SaaS, on-prem, air-gapped), network and access constraints, residency, change-control process, how we deploy, update and support it there, rollback, support access and its audit. Runbook link.

## 6. Security and procurement pack
| Question / control requested | Our answer (draft) | Evidence (E-/V-/VAL- ids) | Gap? | Reviewer |
|---|---|---|---|---|
Draft answers only from evidence; flag gaps; a human reviews before sending. Certifications and contracts: DPA, sub-processors, pen test summary, residency commitments.

## 6b. Compliance for this customer
Jurisdictions, sector rules, contractual obligations (kept separate from legal ones): link to `16`. Customer-specific policy pack: [id].

## 7. Pilot plan
Scope, users, duration, success criteria with baseline and target, **kill criteria**, evals on the customer's own data (set, owner, bar), feedback channel, risks, decision gate and who decides.

## 8. Customer configuration (no forks)
Tenant config, policy pack, industry pack, prompts and thresholds that differ; confirmation that nothing customer-specific lives in the core code. Exceptions recorded as decisions (D- ids).

## 9. Handover and training
Docs delivered, runbooks, training sessions, support model and SLAs, ownership after handover, knowledge base owners, model/provider upgrade responsibilities.

## 10. Commitments log
Every verbal or written commitment made to the customer: date, who, what, owner, due, linked decision (D- id). Unrecorded agreements are risks.

## 11. Expansion and reuse
Expansion opportunities; reusable assets extracted (regime cards, industry pack content, eval sets, runbooks, org-standard changes) and the pull requests proposed to the team library.

## 12. Readout
Results against success criteria, what we learned, what changes in the product or playbook.
