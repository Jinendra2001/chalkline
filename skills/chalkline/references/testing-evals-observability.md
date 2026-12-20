# Phase 8: Testing, Evals, Logging and Observability

**Goal:** the user knows how they will tell whether the AI is correct before launch and keep knowing after launch: automated tests for code, evals for AI behaviour, logs and metrics for production, and a loop that turns failures into improvements.

**Produces:** `docs/09-testing-evals-observability.md`.

## Contents
- How to run this phase
- Question bank
- Eval design guide
- Observability checklist
- Exit criteria

## How to run this phase

Explain the difference early, in plain words: **tests** check that code does what it should (same input, same output); **evals** check that AI behaviour is good enough (outputs vary, so we score them on a set of examples). Both are needed. Start from the "good" and "bad" examples captured in Phase 3 (A3), and from the scenarios the user is worried about; they become the first eval set. For vibe coders, offer a "starter pack": 20 real examples, a simple scoring rubric, and a script that runs them. The eval kit provides it: `scripts/eval_kit.py init <behaviour>` creates `evals/<behaviour>.jsonl` (draft examples, a schema README and the `run_evals.py` runner), you turn the user's good and bad examples into real cases, and `eval_kit.py check` is the quality-floor gate (20+ non-draft cases per behaviour, with edge and adversarial cases). The runner calls the project's own function, so it works with any model or framework.

## Question bank

### Defining quality
- **T1 · What does "correct" mean?** — "For each AI task, how do we decide an output is good: matches a known answer, follows a rubric (accurate, complete, grounded, safe, right tone), or is approved by an expert?" 
- **T2 · Quality bar** — "What score is good enough to launch? What is the worst acceptable failure, and how often can it happen?" Distinguish average quality from tail risk; for high-stakes tasks, define zero-tolerance failures.
- **T3 · Who judges?** — "Who are the domain experts who can label examples and review disagreements, and how much of their time can we have?" 

### Test strategy for the code
- **T4 · Test layers** — "Unit tests for logic, integration tests for connectors and database, contract tests for APIs and tool schemas, end-to-end tests for key journeys, load tests for the scale target, security tests." Map to PRD requirements (FR-/NFR- IDs).
- **T5 · Determinism around AI** — "How do we test code that calls models: mock/record-replay for fast tests; a small live smoke test on a schedule." 

### Evals for the AI
- **T6 · Eval set** — "Where will the examples come from: real data, expert-written, synthetic (labelled as such), production failures? How many to start (30 to 100 beats zero), and how do we grow it?" Include: typical cases, edge cases, adversarial cases, multilingual cases, and every bug ever found.
- **T7 · Scoring methods** — Choose per task: exact/regex/schema checks; retrieval metrics (did we fetch the right source); LLM-as-judge with a written rubric (calibrated against human labels, and not the same model grading itself blindly); human review for samples. 
- **T8 · Component-level and end-to-end** — "Can we evaluate retrieval, generation, tools and final answer separately so we know where a failure came from?" 
- **T9 · Safety and abuse evals** — "Prompt-injection attempts, data-leak attempts, off-topic or harmful requests, refusal correctness." 
- **T10 · Regression gate** — "Which changes (prompt, model, retrieval, config) must pass evals before release? What blocks a release?" *Default:* Any prompt/model/knowledge-pipeline change runs the suite in CI; thresholds and no-regression rules documented.
- **T11 · Per-segment evals** — "Per language, tenant type, industry, document type, so averages don't hide failures." 
- **T12 · Pre-demo and pilot** — "Before showing this to stakeholders or customers, what must we have tested: the demo path 20 times, worst-case inputs, offline fallback, a rehearsed explanation of failures?" Define a pilot with a small group, success metrics and a feedback channel.

### Logging and tracing
- **T13 · What to log** — "For every AI interaction: request id, tenant/user (pseudonymised if needed), input, retrieved evidence ids, prompts and model/version, output, latency, token counts, cost, verification results, user action afterwards." Balance with privacy (SE6, SE8): redact, restrict access, set retention.
- **T14 · Tracing** — "Can we follow one request across components and model calls?" Use distributed tracing (OpenTelemetry-style) and an LLM-observability tool if the stack suits.
- **T15 · Audit vs. debug logs** — "Which logs are legal/audit records (immutable, long retention) vs. debug (short retention)?" 

### Monitoring over time
- **T16 · Quality signals** — "Online signals: thumbs up/down, edit distance between AI draft and final, escalation rate, abstain rate, citation click-through, repeat questions, complaint tickets." Plus sampled expert review and scheduled eval re-runs on a fixed set.
- **T17 · Drift** — "What could change under us: user inputs, knowledge base, provider model updates, data distributions? How will we notice?" Pin model versions; run canary evals daily or after provider updates; monitor input distribution and retrieval hit rates.
- **T18 · Operational metrics** — "Latency (p50/p95/p99), error rate, timeouts, fallback rate, queue depth, cost per request/tenant, token use, rate-limit hits." 
- **T19 · Alerts and ownership** — "Which thresholds page someone? Who owns quality, cost, and uptime?" 
- **T20 · Feedback to improvement** — "How does a flagged failure become a new eval case, a fix, and a verified release? How long should that take?" 
- **T21 · Debugging wrong recommendations** — see runbook in `scenarios-and-risks.md`: reproduce from logs, locate the failing stage (data, retrieval, prompt, model, verification, UI), fix at the right layer, add an eval, release, monitor.
- **T22 · Business outcome tracking** — "Do the product metrics from B1 improve? Connect AI quality metrics to business metrics." 

## Eval design guide

1. Write 20 to 50 real or realistic cases before building much. Include expected behaviour, not only expected text.
2. Use a rubric with 3 to 6 criteria (accuracy, groundedness, completeness, safety, format, tone). Define each with a pass/fail example.
3. Use code checks wherever possible (schema valid, citations exist, numbers match source); use judges only for what code cannot check.
4. Calibrate any model judge on 20+ human-labelled cases; track judge agreement.
5. Keep a frozen "golden" set that never trains or tunes prompts, plus a growing "failures" set.
6. Report by slice (language, tenant type, task), not just overall.
7. Version everything: eval set, prompts, model, config, results.
8. Treat flaky evals as bugs; run multiple samples for stochastic tasks.

## Observability checklist

- [ ] Structured logs with request IDs and tenant IDs.
- [ ] Traces across API, retrieval, model calls, tools.
- [ ] Dashboards: quality, latency, cost, errors, usage by tenant.
- [ ] Alerts with owners and runbooks.
- [ ] Retention and redaction policy applied to logs.
- [ ] Prompt, model, config and knowledge versions recorded on every response.
- [ ] Feedback capture in the UI.
- [ ] Scheduled eval runs and drift checks.

## Logging deep dive

Logging is where privacy, security, debugging and audit collide. Decide it deliberately.

**Log streams (keep them separate, with different retention and access):**

| Stream | Purpose | Examples | Retention | Who can read |
|---|---|---|---|---|
| Application | Debugging | errors, timings, job states | short (days to weeks) | engineers |
| AI interaction trace | Reproduce and evaluate AI behaviour | prompt/model/config versions, retrieved evidence ids, outputs, verification result, tokens, cost | per policy; consider sampling | limited, audited |
| Audit | Legal and accountability | logins, permission changes, data exports, AI-driven decisions, admin actions | long, immutable | security, compliance |
| Security | Detection and forensics | auth failures, rate-limit hits, blocked injections, tool-call anomalies | long | security |
| Data access | Who saw what | reads of restricted data, support access, cross-tenant checks | long | security, compliance |
| Cost and usage | Metering and FinOps | tokens, calls, storage per tenant | billing period plus | finance, product |

**Design rules:**
- A **correlation/trace ID** on every request, carried through queues, workers, model calls and tool calls.
- **Structured** (JSON) logs with a stable schema; tenant ID and pseudonymised user ID on every line.
- **What not to log:** secrets, credentials, full raw personal or restricted data, whole documents. Log IDs, hashes, and redacted excerpts. Decide explicitly whether prompts and outputs may be stored, and for how long; offer per-tenant settings (e.g. "do not retain content").
- **Redaction before storage**, not after; test it with seeded fake secrets and PII.
- **Tamper-evidence** for audit logs (append-only storage, hash chaining, or write-once storage).
- **Access to logs is access to data:** apply least privilege; log access to the logs.
- **Sampling** for high-volume traces, with 100% capture for errors, low-confidence outputs, escalations, security events and flagged items.
- **Deletion:** logs must be covered by retention and data-subject deletion rules (or be de-identified).
- **Pipeline health:** alert if logging itself stops, drops events, or lags.
- **Security monitoring:** forward security and audit streams to a monitoring system; define detections (see `threat-modeling-and-attacks.md`).
- **Usability:** a support person can answer "what happened for this request?" in minutes, without database access to raw data.

**AI trace schema (minimum):** trace id · timestamp · tenant · user (pseudonymised) · feature · input reference (or redacted input) · retrieved evidence ids with scores and permission filter applied · prompt template id and version · model and version · parameters · output reference · verification results · confidence · latency by stage · tokens in/out · cost · fallback used · user action afterwards (accepted, edited, rejected, escalated).

## Test types to plan

Beyond unit and end-to-end tests, ask which of these this system needs:

- **Contract tests** for APIs, tool schemas and connectors, so changes on either side fail fast.
- **Data tests**: validation of ingested data, schema drift detection, freshness checks, deduplication rules.
- **Migration tests** on production-sized data, including rollback and tenant-isolation checks afterwards.
- **Load, stress and soak tests** at 1×, 10× and peak, including model rate-limit behaviour and queue backlogs.
- **Failure-injection / chaos tests:** provider timeouts and errors, slow retrieval, partial outages, malformed tool output; confirm the degradation ladder works.
- **Security tests:** access control and cross-tenant tests, injection corpora, upload tests, dependency and secret scans, penetration tests (see `threat-modeling-and-attacks.md`).
- **Accessibility and localisation tests** where in scope.
- **Usability / acceptance tests** with real users on real tasks; **UAT sign-off** criteria for enterprise customers.
- **Backup restore and disaster-recovery drills.**
- **Deployment tests:** smoke tests after release, rollback rehearsal, kill-switch test.

## Eval types to plan

- **Component evals:** retrieval (hit rate, recall at k, precision, ranking quality), parsing/OCR accuracy, classification accuracy, extraction field-level accuracy.
- **RAG evals:** *faithfulness/groundedness* (is every claim supported by retrieved evidence), *answer relevance*, *context precision and recall*, *citation correctness*, *abstain correctness* (does it refuse when evidence is missing).
- **Agent evals:** task success; **trajectory quality** (steps taken, wrong tool calls, loops); tool-argument correctness; budget and step-limit adherence; recovery from tool errors; side-effect safety (did it do anything it should not).
- **Safety and security evals:** injection success rate, exfiltration attempts, cross-tenant probes, harmful-request handling, over-refusal rate.
- **Fairness evals** (where decisions affect people): outcomes by group, counterfactual swaps.
- **Multilingual and segment evals:** per language, tenant type, industry, document type.
- **Regression evals** on every prompt, model, retrieval or knowledge change; **canary evals** on a schedule against pinned models to catch silent provider changes.
- **Online evals:** live quality signals (edits, rejections, thumbs, escalations), sampled human review, and LLM-judge scoring on sampled production traces.
- **Shadow evals:** run candidate prompt/model on real traffic invisibly and compare to the current one.
- **Human review workflow:** reviewer guidelines, calibration sessions, inter-reviewer agreement, escalation of disagreements.
- **Eval hygiene:** keep a frozen golden set out of prompt tuning; watch for contamination; version eval sets; estimate the cost and runtime of evals so they actually run in CI.

## Cross-questions for this phase

- "You said 'accuracy above 90%'. On which examples, scored by whom, and what happens in the other 10%? Which wrong answers are unacceptable?"
- "Show me where in the plan a wrong answer in Hindi (or another supported language) would be noticed."
- "If the provider updates the model next week, which test tells you before users do?"
- "Your logs capture prompts. Do any contain personal data? Who can read them, and for how long?"
- "Can support explain a single bad answer from the trace without seeing raw customer data?"
- "How many of your eval cases came from real failures versus examples you invented?"
- "Which eval fails if retrieval returns the wrong document but the model answers fluently?"
- "What is your plan if eval scores and user complaints disagree?"

## Exit criteria

- [ ] Definition of "correct" and launch bar per AI task.
- [ ] Test layers mapped to requirements.
- [ ] Initial eval set plan with sources, size, owners; scoring methods chosen.
- [ ] Release gate defined.
- [ ] Logging, tracing and retention defined within privacy rules.
- [ ] Production quality, drift, cost and reliability monitoring defined with owners.
- [ ] Log streams, retention, redaction, access and tamper-evidence defined; AI trace schema agreed.
- [ ] Test types selected beyond unit/e2e (contract, data, migration, load, failure-injection, security, deployment).
- [ ] Eval types selected (component, RAG, agent, safety, multilingual, online, shadow) with owners.
- [ ] Failure-to-fix loop and pilot plan defined.
