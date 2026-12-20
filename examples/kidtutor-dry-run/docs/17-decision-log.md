# Decision Log

> 3-line summary: [N decisions] · [N waiting for your OK] · [riskiest or least certain decisions]
> The single home for every decision, including the ones made on your behalf. Related: [00 context](00-context.md) · [15 evidence](15-evidence-and-validation-log.md) · [18 dev handoff](18-dev-handoff.md) · [adr/](adr/)
> **Decided by:** user · autopilot (I decided) · autopilot+confirmed · dev · customer. **Confirm status:** confirmed · needs OK · not needed (low impact) · overridden · waived. Rules: `decision-autopilot.md`.

## 1. Pending your OK
Pending confirmations (IDs): D-002, D-003, D-005. Unresolved items are repeated at every phase end. Silence is never treated as confirmation.

## 2. Decision log
| ID | Decision | Class | Decided by | Mode | Options considered | Why (deciding criteria) | Evidence | Reversibility | Risk if wrong | Confidence | Confirm status | Revisit when | Date |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D-001 | Narrow pilot for ages 10-17 with parent-created accounts | product | user (simulated) | vibe | broad launch vs narrow pilot | static worksheets cannot give feedback; pilot limits legal and cost exposure | U-001 | two-way | pilot too small to learn from | medium | confirmed | pilot analytics available | 2026-10-31 |
| D-002 | Adopt a strict child-data baseline: no behavioural tracking or remarketing, parent consent for every child account in every country | compliance | autopilot | vibe | follow each country's minimum vs one strict baseline | broad reach and mixed ages; strictest rule is safest and avoids per-country forks; counsel not yet consulted | E-001, E-004, E-007; Q-001 | two-way | over-restricts analytics and marketing | medium | needs OK | counsel answers Q-001 or before launch | 2026-10-31 |
| D-003 | Route about 80% of turns to a small model and 20% to a larger one | AI | autopilot | vibe | large model only vs small only vs routed | routed is about 4x cheaper than large-only at the same volume (V-001); eval gate protects quality | V-001, E-009 | two-way | quality dips on hard questions | medium | needs OK | pilot evals show routing errors above the bar | 2026-10-31 |
| D-004 | Exclude prompt caching from cost plans until the cache-read price is confirmed | operations | autopilot | vibe | assume 0.20 vs assume 0.10 vs exclude | sources conflict (L-004); excluding is the safe, low-impact choice | E-008, E-009, L-004 | two-way | overestimates cost slightly | high | not needed (low impact) | official Sonnet 5.5 pricing page read | 2026-10-31 |
| D-005 | Text-only product for now; no voice features until reviewed | product | autopilot | vibe | add voice tutoring now vs defer | the amended US rule treats voiceprints as personal information (E-007); adds consent and retention duties | E-007 | two-way | slower feature roadmap | medium | needs OK | counsel review of biometric duties | 2026-10-31 |
Classes: product · business · technical · data · AI · security · compliance · operations · customer.
Add with: `python scripts/evidence_log.py add D --set decision="..." --set class=technical --set "decided by=autopilot" ...`; change status with `update <ID> --set "confirm status=confirmed"`.

## 3. Waivers of the quality floor
| ID | Floor item | Requested by | Mode | Reason | Risk accepted | Compensating control | Owner | Expiry | Status |
|---|---|---|---|---|---|---|---|---|---|
| W-001 | | | | | | | | | |
Waivers expire. Critical floor items cannot be waived in vibe or PM mode.

## 4. Digest history
| Date | Phase | Decisions made | By autopilot | Needing OK | Open waivers | Notes |
|---|---|---|---|---|---|---|
| 2026-10-31 | 7 compass, 3 AI fit | 5 | 4 | 3 | 0 | simulated vibe-mode founder; floor items not waivable |

## 5. Review first (for a human developer or reviewer)
Review first: D-002 (compliance, medium confidence, counsel pending), D-003 (recurring model spend), D-005 (scope limit tied to biometric rules).

## 6. Revisit schedule
Decisions with a "revisit when" trigger that is date- or volume-based: [IDs and dates].
