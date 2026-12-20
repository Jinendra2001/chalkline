# Sutradhar Mode: maximum depth, shared control

**Named after** the *sutradhar*, "the holder of the thread": in traditional Indian architecture, the master builder who lays out the measuring cord before anything is built; in Sanskrit drama, the director who holds every thread of the play. Here it is the most thorough way to run Chalkline, sometimes called **god mode**: every phase at full depth, the hardest questioning, and control **shared** between you and the person. Nothing consequential is decided by one side alone.

**For:** projects where getting it right matters more than time: regulated or high-stakes AI, one-way-door decisions (data platforms, customer commitments, model providers you cannot easily leave), a plan that must survive a security review, an investor or a procurement team. **Not for:** a prototype or a hackathon (offer Quick or Spark instead), or someone who wants you to decide everything (use the autopilot in their collaboration mode).

Sutradhar is the top tier, above Enterprise: the same operating principles, documents and quality floor, with more depth, stricter evidence and joint decisions.

## Contents
- When to use it
- How it combines with collaboration modes
- Shared control: the S authority
- Depth and questioning
- Evidence standard
- The quality floor in Sutradhar
- Phase gates
- Closing gates before handoff
- Control panel, time and stepping down

## When to use it
- The user says "sutradhar", "god mode", "go all in", "maximum depth", or invokes `/chalkline sutradhar` or `/chalkline:sutradhar`.
- Offer it in one line, never impose it, when Step 0 finds a regulated domain, sensitive data at scale, AI that takes consequential actions, or several one-way decisions: "This one has a few hard-to-undo choices. Want Sutradhar mode: every phase in full, harder questions, and we co-sign each major decision? It takes many sessions."
- Tell the user up front what it costs: many sessions, more questions per round, and their sign-off at each phase.

## How it combines with collaboration modes
Sutradhar sets **depth and authority**; the collaboration mode still sets **language and round size**.
- **vibe:** depth stays; language stays plain. Ask the person to co-sign outcomes and trade-offs in their own terms ("this costs about $X a month and means a developer must…"), not technical internals. Keep rounds at 2 to 3 questions; it simply takes more rounds.
- **pm:** every co-signed decision uses the decision brief format in `collaboration-modes.md`, with cost, time and risk.
- **dev:** they lead on technology and you lead outside it, but both sides co-sign: you challenge their technical choices in full (alternatives, failure modes, a "wrong if"), and they co-sign product, compliance and risk calls.
- **fde:** the control surface stays; per-class authority defaults to S instead of U.

## Shared control: the S authority
**S** means **you analyse and recommend, they co-sign**. It replaces A, P and U for every class in `decision-autopilot.md` except two that never change: you never decide business strategy, and legal conclusions go to qualified counsel.

For each **consequential** decision (one-way, moves cost, time or risk, touches security, data, AI behaviour or a floor item):
1. A short decision brief: at least two real options, the evidence IDs behind each, your recommendation, the strongest case for the alternative, and a one-line "wrong if".
2. The person co-signs, overrides, or asks for more. Log it with `decided by=both` and `confirm status=confirmed` (note "co-signed"); an override is recorded with both positions in the reasoning.
3. If they override your recommendation on a floor item or a high risk, say plainly what risk they are accepting, log it, and add an R- entry. Do not argue twice.

**Low-impact, two-way decisions** you still make yourself (A), so the person is not buried in trivia, but list every one in the phase digest for a single batch co-sign. If they question any of them, it becomes a full decision brief.

## Depth and questioning
- **All 11 phases at full depth**, no "light" phases; all docs 00 to 18 (and 19 in FDE mode); an ADR for every architecture decision; the context index from the start.
- **Hard** cross-questioning by default (the person can still say "go easy" for one topic). Keep the conduct rules in `cross-questioning.md`: one or two challenges a round, say why, offer an exit.
- **Cross-question yourself** on every recommendation before you present it: what would make it wrong, and what is the best case for the alternative? Log each as an X- entry.
- **A pre-mortem at the end of every phase:** "It is a year from now and this failed. What is the most likely reason?" Turn each credible answer into an R- risk, a Q- question or a change.
- **A full red-team plan** in Phase 7 (`threat-modeling-and-attacks.md`), and a devil's-advocate round before handoff: argue the strongest case against the whole plan and log what survives.

## Evidence standard
- Facts that drive a decision need grade A or B sources (`evidence-and-validation.md`). Grade C or D is allowed only as context, never as the deciding reason.
- **Two independent sources** for prices, vendor limits, model capabilities and any regulatory statement. If they disagree, run the conflicting-sources procedure and say which one you used and why.
- At handoff nothing a decision depends on may be past its recheck-by date; recheck it or mark the decision for review.

## The quality floor in Sutradhar
- **No critical floor item can be waived**, in any collaboration mode.
- Any other waiver needs a compensating control, an owner, an expiry no more than 90 days away, and a co-sign. Log it as a W- entry.

## Phase gates
At the end of each phase: playback, the clarity table, the decision digest (with the batch of A decisions to co-sign) and the pre-mortem. A phase is **closed only when the person co-signs it**; whatever they will not sign yet carries forward as a Q- item with an owner. Write a session-log row in `00-context.md` at every gate, so any later session can resume exactly there.

## Closing gates before handoff
Run these and show the results; anything that fails is fixed or listed, with an owner, in `00-context.md`:
1. `blueprint_index.py lint --fail-on-dangling` and `check` pass; `evidence_log.py verify --strict` passes.
2. `eval_kit.py check --min 20 --require edge,adversarial` passes for every AI behaviour, or the gap is a co-signed Q- item.
3. `cost_model.py` has been run with sourced prices and sensitivity, and its V- entry recorded.
4. Every high threat in `14` has a control, a test and a detection signal; every change type has a rollback in `13`.
5. Every decision in `17` is co-signed, superseded, or listed as "needs OK"; no waiver lacks an owner or expiry.
6. Every Phase 11 synthesis check in `references/blueprint-output.md` passes in full.

## Control panel, time and stepping down
Show on request ("control panel"):
```
Mode: dev · Tier: sutradhar · Authority: shared (S) · Questioning: hard
Phase: 7 of 11 (gate open) · Co-signed: 31 · Awaiting co-sign: 4 · Pre-mortem risks: 6 · Open waivers: 0
```
Sutradhar takes many sessions; say so and keep `00-context.md` current so `resume` works. The person can **step down** at any time ("step down to enterprise", "standard is enough"): log it as a D- decision listing what is dropped (for example co-signing, the two-source rule), keep everything already produced, and continue at the new tier.
