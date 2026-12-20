# Risks and Scenarios

> 3-line summary: [top 3 risks] · [scenarios walked] · [pre-mortem headline]
> Related: [00 context](00-context.md) · [08 security](08-security-privacy.md) · [09 evals](09-testing-evals-observability.md)

## 1. Risk register
The single home of R- IDs from Standard tier up (add with `tools/chalkline/evidence_log.py add R ...`).
| ID | Risk | Category | L | I | Early-warning signal | Mitigation | Contingency | Owner | Status |
|---|---|---|---|---|---|---|---|---|---|
Always include: data access · accuracy on real data · adoption · vendor/model dependency · cost · security/privacy · key-person dependency · scope creep.

## 2. Scenarios (project-specific)
### S-01: [title]
- **Situation:** 
- **Trigger:** 
- **Current design response:** (link)
- **Impact if it goes badly:** 
- **Detection:** 
- **Response (who does what):** 
- **Prevention / design change:** 
- **Linked:** FR-, NFR-, R-, A-, eval id

(Repeat 6 to 12 times; Spark 3 to 5.)

## 3. Runbook: incorrect recommendation
1. Contain (human review / disable path)
2. Reproduce from trace
3. Locate stage: data → ingestion → retrieval → prompt/context → model → verification → UI → user action
4. Classify cause
5. Fix at the right layer
6. Add regression eval; sweep similar cases
7. Release via gate; monitor
8. Communicate; review

## 4. Runbook: provider outage
## 5. Runbook: suspected data leak
## 6. Runbook: cost spike

## 7. Pre-mortem
"It is 12 months from now and this failed. Why?"
| # | Reason | Angle (users/data/tech/org/money/regulation) | Linked risk | Action now |
|---|---|---|---|---|

## 8. Hardest technical problem and spike plan
Question to answer, timebox, pass/fail criterion, owner.

## 9. Lessons from public cases 🔎
| Case | Lesson | Applied in |
|---|---|---|
