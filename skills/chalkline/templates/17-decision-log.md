# Decision Log

> 3-line summary: [N decisions] · [N waiting for your OK] · [riskiest or least certain decisions]
> The single home for every decision, including the ones made on your behalf. Related: [00 context](00-context.md) · [15 evidence](15-evidence-and-validation-log.md) · [18 dev handoff](18-dev-handoff.md) · [adr/](adr/)
> **Decided by:** user · autopilot (I decided) · autopilot+confirmed · both (co-signed, Sutradhar tier) · dev · customer. **Confirm status:** confirmed · needs OK · not needed (low impact) · overridden by D-nnn · superseded by D-nnn · waived. Rules: `decision-autopilot.md`.

## 1. Pending your OK
Pending confirmations (IDs): [none yet]. Unresolved items are repeated at every phase end. Silence is never treated as confirmation.

## 2. Decision log
| ID | Decision | Class | Decided by | Mode | Options considered | Why (deciding criteria) | Evidence | Reversibility | Risk if wrong | Confidence | Confirm status | Revisit when | Date |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D-001 | | | | | | | | | | | | | |
Classes: product · business · technical · data · AI · security · compliance · operations · customer.
Add with `python tools/chalkline/evidence_log.py add D --set decision="..." --set class=technical --set "decided by=autopilot" ...` (the date fills itself). Change only the tracking fields in place: `update D-nnn --set "confirm status=confirmed" --note "user OK in chat"` (confirm status, decided by, confidence, revisit when). A changed decision is a new decision: `supersede D-nnn --set decision="..." ...` (add `--overridden` when the user overrode it). Every change lands in section 7.

## 3. Waivers of the quality floor
| ID | Floor item | Requested by | Mode | Reason | Risk accepted | Compensating control | Owner | Expiry | Status |
|---|---|---|---|---|---|---|---|---|---|
| W-001 | | | | | | | | | |
Waivers expire. Critical floor items cannot be waived in vibe or PM mode. Renewing or changing a waiver is a new waiver: `supersede W-nnn --set ...`.

## 4. Digest history
| Date | Phase | Decisions made | By autopilot | Needing OK | Open waivers | Notes |
|---|---|---|---|---|---|---|

## 5. Review first (for a human developer or reviewer)
Highest risk or lowest confidence decisions, and every autopilot security or compliance decision: [IDs with a one-line reason each].

## 6. Revisit schedule
Decisions with a "revisit when" trigger that is date- or volume-based: [IDs and dates].

## 7. Change history
Written by `evidence_log.py update` and `supersede`. Newest last; do not edit earlier rows.
| Date | Entry | Field | Old value | New value | Note |
|---|---|---|---|---|---|
