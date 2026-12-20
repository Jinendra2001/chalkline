# Evidence and Validation Log

> 3-line summary: [number of sources and connector reads] · [weakest evidence behind the biggest decision] · [open limitations]
> Audit trail of everything researched, read, calculated, validated and cross-questioned in building this blueprint. Append-only. If a claim is marked 🔎 in any doc, its ID is here.
> **Privacy:** this log may reference internal systems and documents. Keep it private. Contents of connector reads are never copied here, only identifiers and summaries.
> **Integrity:** add entries with `tools/chalkline/evidence_log.py add` (it assigns the ID and the Seal and updates the hidden seal head at the end of this file). **Never edit or delete an existing entry**; append a new entry that supersedes it. `evidence_log.py verify` checks the seals; `blueprint_index.py check --base <branch>` compares every entry with git history. Protocol: the skill's `references/evidence-and-validation.md`.

## 0. Summary (refreshed at each phase end and at final audit)
| Item | Count |
|---|---|
| Web searches / fetches (E-) | |
| Connector reads (C-) | |
| User-provided evidence (U-) | |
| Calculations / analyses (V-) | |
| Validation checks (VAL-) | pass / partial / fail: |
| Cross-questions (X-) | contradictions found / resolved / parked: |
| Limitations (L-) | open: |
| Evidence grade mix | A: B: C: D: |
| Items past recheck date | |
**Weakest evidence behind the biggest decision:** [decision D-nnn rests on … (grade/status); to strengthen: …]

## 1. Web research log (E-)
| ID | Date accessed | Phase | Question | Tool + query / URL | Source (title, publisher, URL, pub. date) | Grade | Finding (paraphrase) | Effect on project | Status | Used in | Recheck by | Seal |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E-001 | | | | | | | | | | | | |
Grade: A primary · B reputable secondary · C marketing or community · D unverified. Status: primary-confirmed · cross-checked · single-source · unverified.

### Null and inconclusive searches
| ID | Date | Queries tried | Result | What we concluded (and its limit) | Seal |
|---|---|---|---|---|---|
Add with `evidence_log.py add N ...`; null searches share the E- numbering.

## 2. Connector / MCP log (C-)
| ID | Date | Connector + tool | Action | Object (title / ID / key, not contents) | Why (request or consent) | What we learned | Sensitivity | Copied into docs | Status | Seal |
|---|---|---|---|---|---|---|---|---|---|---|
| C-001 | | | | | | | | | | |
Sensitivity: public · internal · confidential · restricted. Copied into docs: summary only · nothing. Status: ok · empty · error · permission denied.

## 3. User-provided evidence (U-)
| ID | Date | What the user provided | How used | Corroborated by | Contradictions | Seal |
|---|---|---|---|---|---|---|
| U-001 | | | | | | |

## 4. Data-backed analyses (V-)
| ID | Date | What was computed | Inputs (with ids) | Method / formula | Result | Assumptions | Reproduce | Sanity check | Sensitivity | Seal |
|---|---|---|---|---|---|---|---|---|---|---|
| V-001 | | | | | | | | | | |
Cost models: `tools/chalkline/cost_model.py ... --record` computes, sanity-checks and logs a V- entry in one step.

## 5. Validation checks (VAL-)
| ID | Date | Check type | Scope | Method | Result | Findings | Action | Re-run when | Seal |
|---|---|---|---|---|---|---|---|---|---|
| VAL-001 | | | | | | | | | |
Check types: Consistency · Traceability · Completeness · Numeric sanity · Source support · Cross-source · Assumption test · Scenario walk · Threat coverage · Deployment readiness · Privacy hygiene · Integrity · Drift. Result: pass · partial · fail.

## 6. Cross-question log (X-)
| ID | Date | Phase(s) | Trigger | Question asked | User's answer | Outcome | Docs changed | Seal |
|---|---|---|---|---|---|---|---|---|
| X-001 | | | | | | | | |
Outcome: confirmed · revised · resolved · parked (as a Q- item).

## 7. Limitations and unverified items (L-)
| ID | Item | Why unverified | Impact | Plan | Owner | Seal |
|---|---|---|---|---|---|---|
| L-001 | | | | | | |

## 8. Citation ledger (claims → evidence)
| Claim (short) | Doc and section | Evidence ids | Grade / status | Load-bearing? | Recheck by |
|---|---|---|---|---|---|

## 9. Assumption validation status
Assumptions are *defined* in `00-context.md`; here, refer to them in text (for example "A-nnn (see 00)") so the index does not treat this table as a second definition.
| Assumption | Validation evidence | Result | Date | Changes made |
|---|---|---|---|---|
| [A-id from 00-context] | | confirmed / refuted / inconclusive | | |

## 10. Recheck schedule
| Evidence ids | Why it decays | Recheck by | Owner |
|---|---|---|---|
Models, prices, limits (30 days) · libraries (30 days) · regulations (90 days and pre-launch) · competitors (90 days) · case studies (12 months).

## 11. Final audit (Phase 11)
- [ ] Every 🔎 claim has an existing ID
- [ ] Load-bearing claims were opened from the primary source (not snippet only)
- [ ] Single-source, grade C/D, and unverified items behind key decisions are flagged to the user
- [ ] Items past recheck date listed
- [ ] `evidence_log.py verify` passes; no secrets, personal data, or confidential content in this log
- [ ] Summary (section 0) refreshed
Auditor: [actual reviewer or agent] · Date: · Notes for the user: [spot-check these entries; get expert review for legal/medical/financial/safety/compliance claims]
