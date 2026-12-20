# Testing, Evals, Logging and Observability

> 3-line summary: [test layers] · [eval approach and bar] · [production monitoring]
> Related: [03 AI](03-ai-requirements.md) · [02 PRD](02-prd.md) · [11 delivery](11-delivery-roadmap.md)

## 1. Definition of "correct" and launch bar
| AI task | Correctness criteria | Quality bar to launch | Zero-tolerance failures |
|---|---|---|---|

## 2. Test strategy (code)
| Layer | Scope | Tools | When run | FR/NFR coverage |
|---|---|---|---|---|
Unit · integration · contract · data · migration · end-to-end · load/stress/soak · failure-injection (chaos) · security (access control, injection corpora, uploads) · accessibility/localisation · acceptance/UAT · backup-restore drills · deployment smoke and rollback rehearsal.
How model calls are handled in tests (mocks, record/replay, scheduled live smoke tests).

## 3. Evals (AI behaviour)
### 3.1 Eval sets
| Set | Purpose | Source | Size | Owner | Frozen? |
|---|---|---|---|---|---|
Golden · failures (grows with every bug) · adversarial/safety · multilingual · per-tenant/industry slices.
Files: one `evals/<behaviour>.jsonl` per AI behaviour (schema in `evals/README.md`). Scaffold with `eval_kit.py init <behaviour>`; the quality-floor gate is `eval_kit.py check` (20+ non-draft cases, including edge and adversarial ones); run with `python evals/run_evals.py --target <module:function>`.
### 3.2 Rubrics and scoring
| Criterion | Definition | Pass example | Fail example | Method (code / judge / human) |
|---|---|---|---|---|
Judge calibration against human labels; agreement tracked.
### 3.3 Component-level evals
Retrieval, generation, tools, verification, end-to-end.
### 3.3b RAG, agent and safety evals
RAG: faithfulness, answer relevance, context precision/recall, citation correctness, abstain correctness. Agents: task success, trajectory quality, wrong tool calls, loops, budget adherence, side-effect safety. Safety/security: injection success rate, exfiltration attempts, cross-tenant probes, over-refusal. Fairness (if decisions affect people).
### 3.3c Online and shadow evals
Sampled production scoring, human review workflow and calibration, shadow runs for candidate prompts/models, canary evals against pinned models.
### 3.4 Release gate
Which changes must pass which suites; thresholds; no-regression rules; who can override.

## 4. Pre-demo and pilot checklist
- [ ] Demo path run 20×; worst-case inputs tried; fallback rehearsed
- [ ] Pilot group, duration, success metrics, feedback channel defined

## 5. Logging and tracing
### 5.0 Log streams
| Stream | Purpose | Retention | Who can read | Immutable? |
|---|---|---|---|---|
Application · AI interaction trace · Audit · Security · Data access · Cost and usage.
### 5.1 Logging rules
Correlation ID on every request and job · structured JSON schema · tenant and pseudonymised user id on every line · what is never logged · redaction before storage and how it is tested · tamper-evidence for audit logs · access to logs is itself logged · sampling rules (100% for errors, low confidence, escalations, security events) · deletion and retention alignment · logging-pipeline health alerts.
### 5.2 Event fields
| Event | Fields | Retention | Access | Redaction |
|---|---|---|---|---|
Per AI interaction: request id, tenant, user (pseudonymised), input, evidence ids, prompt/model/config versions, output, latency, tokens, cost, verification result, user action.
Audit logs vs. debug logs. Tracing approach.

### 5.3 Online quality signals
Thumbs up/down, edit distance, escalation rate, abstain rate, citation clicks, complaint tickets, sampled expert review.

## 6. Monitoring and alerting
| Metric | Threshold | Alert to | Runbook |
|---|---|---|---|
Latency p50/p95/p99 · error and timeout rate · fallback rate · queue depth · cost per request/tenant · quality scores · drift indicators · retrieval hit rate.

## 7. Drift and regression management
Model-version pinning; provider-update canaries; scheduled eval re-runs; input-distribution monitoring; knowledge-change impact checks.

## 8. Failure-to-fix loop
Flag → triage → reproduce from trace → locate stage → fix at right layer → add eval → release through gate → verify in production. Target turnaround.

## 9. Debugging runbook: incorrect recommendation
(Adapted from `12-risks-and-scenarios.md`.)

## 10. Business-outcome tracking
Mapping AI quality metrics to product/business metrics from the PRD.
