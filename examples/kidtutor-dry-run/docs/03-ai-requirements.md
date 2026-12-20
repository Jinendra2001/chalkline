# AI Requirements

> 3-line summary: [where AI is used] · [where it is not] · [key guardrails]
> Related: [02 PRD](02-prd.md) · [05 design](05-system-design.md) · [07 knowledge](07-knowledge-management.md) · [09 evals](09-testing-evals-observability.md)

## 1. Capability map: AI vs. code
| Step / capability | Code / AI / Hybrid | Why | Autonomy (auto / review / human-only) | Failure impact | FR ids |
|---|---|---|---|---|---|

## 2. AI task specifications
Repeat per AI task.
### AI-1: [name]
- **Purpose:** 
- **Input:** (fields, size, language, sources)
- **Output:** (schema/format; structured output definition)
- **Definition of good:** (rubric) · **Unacceptable outputs:** 
- **Examples:** 2 good, 2 bad, 1 edge case
- **Context needed:** (retrieved docs, DB records, user profile)
- **Verification after generation:** (schema check, reference check, rule check, permission check)
- **Confidence handling:** high → … · medium → … · low → …
- **Abstain / ask-for-more behaviour:** 
- **Eval suite:** (link to 09) · **Quality bar:** 

## 3. Model strategy
| Task | Candidate | Why | Cost per call | Source |
|---|---|---|---|---|
| Simple hints and quiz grading | Haiku 5.5 class | 20x cheaper than Sonnet class | about 0.0002 USD per 1.5k in / 350 out | E-009, V-001 |
| Harder explanations | Sonnet 5.5 class | stronger reasoning | about 0.0065 USD per turn | E-009, V-001 |
Routing 80/20 gives about 3.7k USD per month at 20k students (V-001). Prices 🔎 E-009 (2026-10-31); cache-read price unresolved (L-004). Data terms for the provider vs child data: not yet researched (needs E- entry).

## 4. AI gateway requirements
Routing, retries and timeouts, fallbacks, caching, rate limits and budgets, prompt versioning, logging and redaction, provider abstraction, usage metering per tenant.

## 5. Prompt and tool management
- Where prompts live (`prompts/`), naming, versioning, review process, rollback.
- Tool/function contracts: name, purpose, input/output schema, permissions, side effects, approval needed?
- Structured-output schemas.

## 6. Grounding, trust and explainability
- Allowed sources and precedence (see 07).
- Citation requirements.
- Conflict handling; missing-data handling.
- Explanation content shown to users (evidence, deterministic steps, assumptions, what would change the answer).
- Audit record per decision (inputs, evidence ids, model/prompt/config versions, output, user action).

## 7. Cost and latency budget
| Flow | Calls per request | Tokens in/out | Cost per request | Monthly volume | Monthly cost | Latency p95 target |
|---|---|---|---|---|---|---|
Call-reduction measures adopted: [deterministic pre-checks, caching, precompute, smaller models, batch, prompt caching, limits].
Budgets and alerts: per request, per user, per tenant, per month.

## 8. Resilience
Degradation ladder: primary → fallback model/provider → cached/rule-based → clear unavailable message + manual path. Queue-and-retry policy. Behaviour on partial failure.

## 9. Safety and misuse
Scope limits, refusal behaviour, harmful-content policy, prompt-injection defences (link to 08), human approval for sensitive actions.

## 10. Improvement loop
How feedback, corrections and failures become new evals, knowledge updates, prompt/model changes, and verified releases. Owner and cadence.

## 11. Key decisions (ADR links)
Top 3 hardest-to-reverse decisions and the trade-offs considered.

## 12. Open questions and assumptions
