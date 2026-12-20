# Architecture Overview, Principles and Decisions

> 3-line summary: [style] · [key components] · [the main trade-off]
> Related: [05 system design](05-system-design.md) · [06 data](06-data-model.md) · [10 scale](10-scalability-multitenancy.md) · [adr/](adr/)

## 1. Context and goals
Drivers from the PRD (FR/NFR ids) that shape the architecture: scale, latency, compliance, team size, timeline.

## 2. Architecture principles
Short, testable, project-specific (e.g. "Code decides what is allowed; AI proposes." "All model calls go through the gateway." "Config over code for tenant variation.").

## 3. Architecture style and options considered
| Option | Pros | Cons | Verdict |
|---|---|---|---|
Chosen: [style] because [reasons]. Revisit when [trigger].

## 4. System overview (narrative)
Plain-language description of how the system works end to end, for a non-engineer.

## 5. Major components
| Component | Responsibility | Inputs → Outputs | Tech | Owner |
|---|---|---|---|---|

## 6. Stored vs. generated information
| Information | Persisted / derived / cached | Why | Retention |
|---|---|---|---|

## 7. Technology choices
| Concern | Choice | Alternatives rejected | Why | ADR |
|---|---|---|---|---|
Language/framework · database(s) · vector/search · queue/jobs · cache · auth · hosting · AI gateway/models · observability · CI/CD.

## 8. Extensibility
| Expected change | Extension point | What a developer or admin does |
|---|---|---|
New feature · new data source/format · new AI task · new model · new tenant/industry · new channel · new language.
Where data-driven behaviour replaces code changes, and the honest limits.

## 9. Scalability approach
Current → 10× → 100× analysis. Bottlenecks and remedies. Bulk path for large record counts (batching, queues, incremental processing, indexing, caching, embeddings at scale).

## 10. Reliability and failure handling
Timeouts, retries, idempotency, circuit breakers, degradation ladder, backups, RPO/RTO.

## 11. Trust architecture
Where grounding, verification, explanation capture and audit logging sit in the flow.

## 12. Trade-offs made
At least one fully worked trade-off: options, criteria, choice, consequences, revisit trigger.

## 13. Decision log
List of ADRs with status.
