# Cross-Questioning

**Purpose:** answers are only useful if they survive being tested. Cross-questioning finds contradictions, hidden dependencies, unrealistic numbers and missing viewpoints while changing the plan is still cheap. It also builds the user's understanding: a person who has defended a decision knows it better than one who just stated it.

It is a skill of tone as much as logic. You are a sparring partner who is on their side, not an examiner.

## Contents
- When to cross-question
- Techniques with phrasing
- Cross-phase question matrix
- Rules of conduct
- Intensity levels
- Cross-questioning your own work
- Recording

## When to cross-question

Trigger on any of these:
- **Contradiction:** the answer conflicts with an earlier one (in this conversation, the docs, the repo, or a connector document).
- **No evidence:** a claim with no source or example ("users hate the current process").
- **Too good or too round:** "99.9% accuracy", "saves 80% of time", "10 million users in a year".
- **Hidden dependency:** a decision silently needs something not yet decided ("fully automated approvals" with no security or review plan).
- **Absolutes:** "obviously", "everyone", "always", "never", "we just need to…".
- **Missing viewpoint:** nobody has spoken for the end user, the compliance owner, the on-call engineer, or the customer's IT team.
- **High stakes:** money, safety, legal exposure, vulnerable people, irreversible actions.
- **Hand-waving:** "AI will figure it out", "we'll handle that later".
- **Mismatch between ambition and resources:** small team, large scope, short timeline.

## Techniques with phrasing

Use the one that fits. Say what you noticed, then ask one specific question.

| Technique | What it tests | Example phrasing |
|---|---|---|
| **Contradiction check** | Consistency across answers | "Earlier you said data can't leave India; the plan uses a US-hosted model API. Which one gives?" |
| **Dependency chain** | Hidden implications | "If the AI auto-approves refunds, who can be tricked into triggering one, and what stops them?" |
| **Number sanity** | Plausibility | "100,000 users × 5 requests × ~3,000 tokens is about 1.5 billion tokens a month. Does that fit your budget?" |
| **Evidence probe** | Source of belief | "How do you know that? Where could we see it in your data?" |
| **Inversion** | Failure modes | "What would make this plan fail six months from now?" |
| **Counterfactual** | Necessity | "If the AI weren't available tomorrow, what would users do? What does that tell us about the real need?" |
| **Stakeholder switch** | Missing viewpoints | "What would your compliance officer / the frontline agent / the customer's CISO say about this?" |
| **Scale shift** | Design limits | "What breaks at 10× the volume? At 100×?" |
| **Time shift** | Maintenance and drift | "Six months after launch, who updates this knowledge, and what happens if they don't?" |
| **Boundary probe** | Scope | "Does an invoice in a foreign currency count? A scanned handwritten one?" |
| **Ownership probe** | Accountability | "When it gives a wrong answer, who is paid to notice?" |
| **Five whys** | Root need | "Why does that matter? And why does that matter?" |
| **Steelman the alternative** | Decision quality | "Here is the best case for buying instead of building; what is your answer to it?" |
| **Reverse the default** | Assumptions | "What if it were fully manual for the first month? What would we learn?" |
| **Attacker view** | Security | "If I wanted to misuse this, what is the cheapest way?" |
| **Operator view** | Deployability | "It's 2 a.m. and it's down. What do I look at, and what can I safely switch off?" |

## Cross-phase question matrix

These pairs link a statement in one phase to a consequence in another. When the first is on the table, ask the second. Rewrite in the user's terms.

| If the user said (phase) | Cross-question (phase) |
|---|---|
| A success metric, e.g. "cut handling time 30%" (2) | "Which eval or measurement shows the AI caused that, rather than something else?" (8) |
| "Auto-approve / auto-send / auto-update" (3) | "What stops a malicious or mistaken input from triggering that action? What can be undone?" (7, 14) |
| "Use all our documents" (5) | "Do all users have the right to see all documents? Where is that enforced, and where is it tested?" (7) |
| Multi-tenant / many customers (6) | "What proves one tenant can never see another's data? Which test fails if someone forgets a filter?" (7, 9) |
| "Support many languages" (6) | "Who judges quality in each language, and where is that in the eval plan?" (8) |
| Budget or cost ceiling (2) | "Show me the per-request cost and monthly spend at your volume. What happens when it exceeds the ceiling?" (3, 13) |
| "We'll use the best model" (3) | "What happens when the provider is down, deprecates it, or changes behaviour? How is the swap tested?" (3, 13) |
| "Real-time answers" (3) | "What is the latency budget per step? Which step is slowest, and what if it exceeds the budget?" (4) |
| "Scales to 100,000 records" (4) | "Which step touches every record? What is the bulk path, and its cost?" (4, 13) |
| "Data is clean" (5) | "Can I see a sample? What share is missing, duplicated, or out of date?" (5) |
| "We'll fine-tune" (3) | "What did retrieval and prompting not solve? What data, labelling effort and eval show fine-tuning helps?" (3, 8) |
| "It's an agent" (3, 4) | "Is the sequence of steps known? What bounds its steps, time, tools and spend?" (3, 7) |
| "GDPR/DPDP/HIPAA applies" (7) | "Which data, which flows, which sub-processors? Who signs off?" (7, 13) |
| "Weekly releases" (9) | "How does a prompt, model, or schema change get released, evaluated and rolled back?" (8, 13) |
| "Pilot with 50 users" (9) | "What result stops, changes, or scales it? Who decides, and by when?" (1, 11) |
| "Human in the loop" (3) | "Does the reviewer have the time, information and authority to disagree? What is the override rate we'd expect?" (3, 8) |
| "Logs everything" (8) | "Including personal or restricted data? Who can read them, for how long?" (7) |
| "No downtime allowed" (9) | "What does that cost? Which failures are you actually protecting against?" (13) |
| A hard deadline (2) | "Which scope is cut if the deadline holds? What is the riskiest unknown?" (11) |
| "The vendor handles security" (7) | "Which part, under what contract? What is yours to secure?" (7, 14) |

## Rules of conduct

1. **One or two per round.** More feels like an interrogation and gets shallow answers.
2. **Say why.** "I'm asking because this changes how we handle X."
3. **Be specific and kind.** Name the exact tension. Avoid "are you sure?".
4. **Offer an exit.** "If you're not sure, we can log it as an assumption and test it."
5. **Do not trap.** The aim is a better plan. Acknowledge strong answers briefly ("that holds up because…").
6. **Change the docs when the answer changes.** A cross-question that results in a revision must update the affected files, the ledger, and the clarity table.
7. **Resolve or park.** Each contradiction ends as: confirmed, revised, resolved with a reason, or parked as a Q- item with an owner.
8. **Calibrate to the person.** A vibe coder gets simple "what happens if…" prompts; an engineer gets precise failure-mode probes (see `collaboration-modes.md`).
9. **Read the room.** If the person is fatigued or overwhelmed, reduce to the highest-stakes single question and save the rest as Q- items.

## Intensity levels

Default **Standard**. The user may say "grill me" or "go easy"; record their preference in `00-context.md`.

- **Light:** only contradictions and high-stakes gaps. Good for fast Spark sessions.
- **Standard:** the triggers above, one or two per round, plus one cross-phase check per phase boundary.
- **Hard ("grill me"):** run the full matrix, play devil's advocate for each major decision, require evidence for every number, and do a mini pre-mortem at the end of every phase.

## Cross-questioning your own work

Before presenting a recommendation, a design, or a research conclusion, ask yourself:
- What would make this wrong? What is the strongest case for the alternative?
- What did I assume that the user never said? (Log it as an assumption.)
- Which source supports this, and have I actually read it? (Check the evidence log.)
- If I were the security engineer / SRE / compliance officer / frontline user, what would I object to?
- Does this contradict anything already in the docs?

Present the answer with the strongest counterargument visible, so the user can weigh it.

## Recording

Log each cross-question as an **X-** entry in the evidence log (trigger, question, answer, outcome, docs changed). At the end of Phase 11, summarise: how many contradictions were found and how each was resolved. This also gives the user a clear view of where their thinking changed.
