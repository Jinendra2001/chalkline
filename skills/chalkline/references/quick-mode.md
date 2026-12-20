# Quick Mode: a plan in about 15 minutes

**For:** someone about to build (a hackathon, a weekend prototype, "I want to start coding today") who still deserves a plan that will not hurt them later. **Target:** three short rounds, then files. This is a design target, not a measured time; tell the user that it can run longer if the idea is complicated.

Quick mode is a tier, not a different skill: the same operating principles, the same decision autopilot, the same **quality floor**, the same evidence discipline. What shrinks is the number of questions and the depth of each document. Every shortcut is written down, so a later Standard pass can pick up exactly where Quick stopped.

## When to offer it
- An explicit Instant request uses the one-page workflow in `SKILL.md`. On upgrade from Instant, reuse the answers and preserve unresolved approvals.
- The user asks for something fast ("quick plan", "15 minutes", "before the hackathon", "just get me started"), or invokes `/chalkline quick` or `/chalkline:quick`.
- The user is about to start coding and has not planned. Offer it in one line instead of starting a full interview: "Want a 15-minute plan first (three rounds of questions, then a build brief), or should I go straight to the code?"
- A time budget under about 30 minutes.

## The three rounds
Personalise every question to the user's idea and nouns. Give a recommended answer where you have one so a tap or "yes" is enough. "Skip" and "you decide" are always fine; decide well, log it, move on.

**Round 1: the problem (Phase 1, compressed)**
1. Who has the problem, and what do they do today instead? *(Why: tells us whether this is worth building and what it must beat.)*
2. What does success look like after the first week of use? One observable thing. *(Why: the smallest version that proves the idea.)*
3. Why AI, and what is the simplest version without it? *(Why: AI is for fuzzy input and judgment; code is for rules.)*

Then a two-line challenge if the answers are thin (narrow it, buy it, or test it cheaply first) and a go / narrow / no-go decision, logged as the first D- entry.

**Round 2: the AI behaviour (Phase 3, compressed)**
1. What exactly does the AI do, and what must it never do? *(Why: becomes the guardrails and the first eval cases.)*
2. What happens when it is wrong or unsure: who notices, and what is the fallback? *(Why: the failure plan is most of the safety.)*
3. What data does it touch: whose, how sensitive, from where? *(Why: decides the floor items and a light compliance reading.)*

**Round 3: build constraints (light Phases 4, 7, 8 and 9)**
1. Where will it run and who uses it: just you, invited people, or the public? *(Why: decides sign-in, hosting and the spend cap.)*
2. Any stack you already use, or must avoid? *(Why: the easiest stack to finish in is the one you know.)*
3. What is the budget for model and hosting costs per month? *(Why: sets the spend cap; a number avoids a surprise bill.)*

Offer bounded options in chat if there is no structured question tool. In vibe mode keep each round to two or three questions; merge or drop what the user already answered.

## What you decide on autopilot
Everything technical that the user does not want to decide: model class, hosting, sign-in, storage, prompt layout, eval approach, logging. Use the best-decision protocol in `decision-autopilot.md` but compressed: one line of reason each, one research check for anything priced or time-sensitive (logged as an E- entry), and the same confirmation triggers as in the full protocol (at most three requests per round).

## Outputs (write them, do not just describe them)
| File | What Quick puts in it |
|---|---|
| `docs/00-context.md` | Summary, tier Quick, mode, time budget, clarity table, A-/Q-/R- items, next steps, and a "Deferred to a fuller pass" list |
| `docs/02-prd.md` | Lite PRD: sections 1, 2, 3, 5 (one journey), 6 (P0 only, with acceptance criteria), 7, 8 (performance, security, cost at least), 14; every other section "Not applicable at Quick tier: [reason]" |
| `docs/15-evidence-and-validation-log.md` | Every search, fetch and calculation you relied on, and an L- entry for anything you skipped researching |
| `docs/17-decision-log.md` | Every decision, including autopilot ones, with the pending-OK list |
| `AGENTS.md` and `CLAUDE.md` (repo root) | The build brief: rules, the quality floor as checklist items, the first 3 to 5 tasks, how to run evals |
| `evals/<behaviour>.jsonl` | Started with `eval_kit.py init`; turn the Round 2 answers into the first real cases |

Use the Quick output list above for the handoff. Omit references to uncreated files in the build brief. Put the first tasks in `AGENTS.md` and deferred checks in `00-context.md`.

In vibe mode also write a short `docs/18-dev-handoff.md` (sections 1, 4, 6, 7, 9).

## The quality floor still applies
Quick never drops any of it: no secrets in code, logs or prompts; authentication on anything not public; input validation; a spend cap and rate limits; backups of user data with a restore test; a deletion path; human confirmation before irreversible AI actions; no restricted data sent to a model provider without checking its terms; a kill switch for AI that acts; rollback; an eval set (20+ cases per AI behaviour) before launch; and a light compliance reading before collecting personal data (start the eval set now, finish it before launch). Put each as a checklist item in `AGENTS.md` so the coding agent builds it in. A user who wants one waived goes through the waiver rules in `decision-autopilot.md`; critical items stay non-waivable in vibe and PM mode.

## Closing the Quick pass
1. Play back in five lines: what we are building, the riskiest assumption, the three decisions most worth checking, what was deferred, the first task.
2. Show the clarity table and the decision digest.
3. Offer the next step: start building with the brief, or deepen to Spark or Standard later ("say `chalkline resume` any time; nothing is lost").
4. Log a session-log row in `00-context.md`.

## Upgrading later
A later pass reads the "Deferred to a fuller pass" list, the A- items and the pending OKs first, then runs only the missing phases. Do not re-ask what Quick already answered unless an answer looks wrong.
