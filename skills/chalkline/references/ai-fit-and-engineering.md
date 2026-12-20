# Phase 3: AI Fit and AI Engineering Thinking

**Goal:** a clear map of which parts use AI and which use ordinary code, with a cost and latency budget, a plan for wrong answers, outages and conflicting information, and an explicit set of the few architectural decisions that matter most.

**Produces:** `docs/03-ai-requirements.md`; seeds ADRs.

## Contents
- How to run this phase
- Question bank
- The three decisions that matter most
- Cost and call-reduction toolbox
- Trust, explainability and failure patterns
- Exit criteria

## How to run this phase

Take the user's feature list from the PRD and walk it step by step, labelling each capability *code*, *AI* or *hybrid* with a reason. Do this together on a table; it is the single most clarifying exercise for non-technical users. Then ask about quality, cost, trust and failure for each AI capability.

For vibe coders, ask outcome questions ("what should happen when the AI is wrong?") and choose technical patterns for them, explaining the default in one line.

## Question bank

### AI vs. traditional logic
- **A1 · Capability map** — *Ask:* "Let's list what the product does, step by step. For each step: could a clear rule do it exactly, or does it need judgment over messy input?" *Why:* Reserving AI for judgment and language cuts cost, risk and hallucination surface. *Output:* a table (step · code/AI/hybrid · why · failure impact).
- **A2 · Precision-critical steps** — "Which steps must be exactly right every time (money, legal, safety, access)? Those get code or a verified check around any AI output." 
- **A3 · AI task definition** — For each AI step: input, output format, what "good" means, an example of a great answer, an example of an unacceptable one. *Why:* This becomes the eval set seed.
- **A4 · Autonomy level** — *Ask:* "For each AI output: does a person review it before it takes effect, can they undo it, or does it act on its own?" *Why:* Autonomy should rise with measured reliability and falls with stakes. *Default:* Human review for high-stakes or irreversible actions; auto for low-stakes and reversible; ramp up after evals pass.
- **A5 · Agent or workflow?** — *Ask:* (engineers) "Is the sequence of steps known in advance?" *Why:* Fixed sequence means a workflow/pipeline with LLM calls at known points, which is cheaper, testable and debuggable. Use agents only where the path genuinely depends on intermediate results; bound them with step, time and cost limits.

### Model strategy
- **A6 · Capability needs** — "Reasoning depth, languages, document sizes, images/audio, tool use, structured output, latency expectations?" Search for current model options; do not recall from memory.
- **A7 · Model routing** — "Can simple tasks (classification, extraction) go to a small fast model and only hard tasks to a large one?" *Default:* Yes; design a model-agnostic interface so routing is configuration.
- **A8 · Hosting and data rules** — "Can data go to a third-party API, or must it stay in your cloud/region/on-prem? Any zero-data-retention need?" *Why:* Decides API vs. private deployment.
- **A9 · Build/buy per component** — "Which parts (OCR, speech, search, guardrails, eval tooling) should you buy or use managed, versus build?"

### Reducing unnecessary LLM calls (cost and speed)
- **A10 · Call budget** — "What is an acceptable cost per request/user/month and a latency target?" Compute a rough per-request cost (tokens in × price + tokens out × price × calls), show it, and sanity-check against value from D13. Use `scripts/cost_model.py` with prices from logged E- entries (it has no built-in prices on purpose): it supports model routing and caching, prints a second-method sanity check and a sensitivity table, and `--record` writes the V- entry.
- **A11 · Avoidable calls** — Walk through the toolbox below and ask which apply: "Can we answer this from a cache, a rule, a database lookup, or a previous result?"

### Trust and explainability
- **A12 · What does "trust" require here?** — "For this user, what would they need to see to accept a recommendation: sources, a reason, a confidence level, a way to check?" 
- **A13 · Explanation design** — "When the system recommends X, what exactly should it show: the evidence used, the rule or reasoning, what it ignored, what would change the answer?" *Pattern:* Cite source records, show the steps that were deterministic, and separate facts (from data) from inferences (from the model).
- **A14 · Grounding** — "Where must answers come from (your documents, database, approved sources)? What should the system do when evidence is missing: say it doesn't know, ask, or escalate?" *Default:* Abstain and ask, rather than guess.

### Conflicting or incomplete information
- **A15 · Conflicts** — "If two sources disagree (an old policy and a new one, two systems with different values), who wins? Newest, most authoritative, or ask a human?" *Output:* a source-precedence rule and a "show both with provenance" fallback.
- **A16 · Gaps** — "What should happen when required data is missing or low quality: refuse, ask a follow-up, proceed with a flagged assumption?"
- **A17 · Uncertainty** — "How should the system express low confidence, and what happens at each confidence level (auto, review, reject)?"

### Failure and resilience
- **A18 · Provider outage** — *Ask:* "If the model provider is down or slow, what must keep working? What can degrade?" *Patterns:* fallback model/provider, cached answers, queue-and-retry, read-only mode, a non-AI degraded path, clear user messaging.
- **A19 · Wrong answers** — "How will a user flag a wrong output? Who sees it? How does it feed back into the system?"
- **A20 · Abuse and misuse** — "What could a user or an attacker try to make it do?" (Detail in Phase 7.)

### Improvement over time
- **A21 · Feedback loop** — "How will the system get better: user corrections, reviewed outputs, new documents, prompt/model updates? Who owns improvement?" *Output:* a loop from production → evals → change → release.
- **A22 · Monitoring correctness** — "What signals tell us quality is slipping: edit rates, thumbs-down, escalations, eval scores, retrieval hit rates, drift in inputs?" (Detailed in Phase 8.)

## The three decisions that matter most

Ask the user (or, for non-experts, propose and explain) which three architectural decisions will be hardest to change later. Common candidates; pick those that apply:

1. **Where the truth lives**: structured data vs. documents vs. both, and who governs it.
2. **AI/code boundary**: what the model may decide vs. only propose.
3. **Tenancy and data isolation model** (enterprise).
4. **Model abstraction**: ability to swap models and providers.
5. **Sync vs. async processing**: user waits vs. background jobs.
6. **Build vs. buy for the core differentiator.**
7. **Human-in-the-loop design** and audit trail.

For each, record an ADR: options, choice, why, what would make us revisit.

## Cost and call-reduction toolbox

Offer the ones that fit; explain the trade-off in one line each.

- Deterministic pre-checks and routing before any LLM call.
- Cache exact repeats; semantic cache for near-duplicates (with care for staleness and tenant isolation).
- Precompute and store results that do not change often (generate once, reuse) vs. generate on demand.
- Smaller models for easy steps; larger models only when a cheap check says the task is hard.
- Shorter prompts: retrieve only needed context; compress history; avoid resending static content (use provider prompt caching where available).
- Batch non-urgent work; use async batch APIs for large jobs.
- Limit output length and use structured outputs.
- Stop conditions and budgets for agent loops.
- Per-tenant and per-user usage limits, with metering.

## Trust, explainability and failure patterns

- **Propose, then verify:** model output is checked by code (schema, ranges, references exist, permission allowed) before it is used.
- **Cite or abstain:** answers without supporting evidence are not shown as facts.
- **Confidence tiers:** high → automate; medium → human review; low → ask for more info.
- **Audit trail:** log input, retrieved evidence, model/prompt version, output, and what the user did.
- **Graceful degradation ladder:** primary model → fallback model → cached/rule-based → clear "unavailable" message with a manual path.

## Cross-questions for this phase

- "You want the AI to decide X automatically. What is the cost of one wrong decision, and how often can you afford it?"
- "Which of these AI steps would a simple rule or query handle just as well?"
- "Your cost estimate assumes N calls per request. Walk me through the calls; what if a retry or agent loop doubles it?"
- "You said it must be accurate. What does the system do when it isn't sure?"
- "If two sources disagree, who wins? Has the owner of each source agreed?"
- "The model provider is down for four hours. What do your users see?"
- "What evidence would convince you that fine-tuning is needed rather than better retrieval or prompting?"
- "Is a human reviewer realistically able to catch the errors, or will they click approve after the first week?"

## Exit criteria

- [ ] Capability map table complete with code/AI/hybrid and autonomy level per step.
- [ ] Each AI step has input, output format, "good" and "bad" examples.
- [ ] Model strategy and hosting constraints decided or logged as assumptions.
- [ ] Cost per request and monthly estimate exist, with latency target.
- [ ] Grounding, conflict, gap and uncertainty behaviours defined.
- [ ] Outage and wrong-answer handling defined.
- [ ] Top 3 hardest-to-reverse decisions identified, each with an ADR.
- [ ] Feedback loop for improvement described.
