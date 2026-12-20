# Phase 4: Architecture and System Design

**Goal:** an architecture the user can explain and a dev can build: how information flows from input to the final AI response, the major components, what is stored vs. generated, and how the system grows without being redesigned.

**Produces:** `docs/04-architecture.md` (principles, decisions, trade-offs) and `docs/05-system-design.md` (data flow, HLD, LLD with Mermaid diagrams); ADRs.

## Contents
- How to run this phase
- Question bank
- 100 to 100,000 records: what changes
- HLD and LLD checklists
- Common reference patterns
- Exit criteria

## How to run this phase

Do not start from technology. Start from the walking-skeleton story (B8) and trace one request end to end in plain words: "a user does X → system does Y → AI does Z → user sees W." Draw it in Mermaid and show it. Only then name components, then technologies. Offer 2 or 3 architecture options with trade-offs when there is a real choice; recommend one.

Tailor to existing context: for a feature, read the current architecture first and constrain yourself to its conventions unless there is a reason to deviate (record it).

## Question bank

### Overall shape and flow
- **S1 · One request, end to end** — *Ask:* "Walk me through one real example: what does the user give the system, what happens next, and what do they get back?" *Output:* sequence diagram of input → validation → retrieval/data → AI step(s) → verification → response → logging.
- **S2 · Sync or async** — "Does the user wait for the answer, or can it arrive later (email, notification, dashboard)?" Long jobs imply queues and status tracking.
- **S3 · Channels and integrations** — "Where does it live (web app, Slack/Teams, API, email, existing system)? What must it connect to (ERP, CRM, databases, SSO, file stores)?" Capture each integration with direction, protocol, owner, rate limits.
- **S4 · Architecture style** — Propose by tier: Spark → a simple monolith; Standard → modular monolith with clear module boundaries; Enterprise → modular monolith or services split only where scale/ownership demands. *Why:* Premature microservices are a common, expensive mistake.

### Components
- **S5 · Major components** — *Ask / propose:* "Here is the set I expect: [interface layer, API/orchestrator, auth, domain logic, AI gateway, retrieval/knowledge service, data stores, background workers, integrations, observability, admin/config]. Which are missing or unnecessary for you?" Describe each in one line: responsibility, inputs, outputs, owner.
- **S6 · AI gateway** — "Should all model calls go through one internal layer (routing, retries, fallbacks, caching, logging, budgets, prompt versions)?" *Default:* Yes for Standard and above. It is what makes model swaps and cost control possible.
- **S7 · Prompts and config as assets** — "Where will prompts, schemas, thresholds and rules live, and how are they versioned and rolled back?" *Default:* In versioned files/config tables, not hard-coded in business logic.

### Stored vs. generated
- **S8 · Persist or generate** — *Ask:* "For each piece of information: is it a source of truth that must be kept, a derived value we can recompute, or a one-off answer?" *Rule of thumb:* Persist source data, user decisions, audit logs, approved outputs, evaluation data and the exact inputs used for a decision. Generate on demand: cheap, fresh, personalised or rarely-reused outputs. Cache/precompute: expensive and stable outputs, with an invalidation rule. *Output:* a table (information · persisted/derived/cached · why · retention).
- **S9 · Reproducibility** — "If someone asks 'why did it say that last Tuesday?', can we reconstruct it?" Store model + prompt version, inputs, retrieved evidence and output ids.

### Databases (detail in Phase 5)
- **S10 · Database types and why** — "What kinds of data do we have: relational/transactional, documents/unstructured, vectors/embeddings, time-series/logs, graph relationships, files?" Choose by access pattern, not fashion. *Default:* Start with one relational database (with a vector extension if needed) before adding specialised stores; add more only with a demonstrated need.

### Extensibility
- **S11 · Adding features without redesign** — *Ask:* "What kinds of change do you expect in the next year: new document types, new data sources, new tenants, new AI tasks, new channels, new models?" Then design the extension points for *those*: plugin/adapter interfaces, registries, config-driven pipelines, schema-flexible data handling. *Principle:* Open for extension at known seams; do not abstract speculatively beyond them.
- **S12 · New data without code changes** — *Ask:* "When a new data source or a completely new data format arrives, what should be needed: a config file, a mapping, a connector, or a code change?" *Patterns:* connector/adapter interface; declarative schema mapping; ingestion pipeline with a schema-inference step plus human confirmation; metadata-driven processing; AI-assisted mapping with verification. *Be honest:* fully code-free analysis of arbitrary data is a spectrum; state where the limits are.

### Scale in the architecture
- **S13 · Expected load** — "How many users, requests, records, documents, and how big, now and in 12 months? Peaks?" *Default:* Ask for a 10x and 100x scenario.
- **S14 · Going from 100 to 100,000 records** — see section below. Ask: "Which parts of the flow touch every record? Which could be batched, indexed, sampled or incrementally updated?"

### Trustworthy answers in the architecture
- **S15 · Grounding architecture** — "How does the system make sure answers rest on real data: retrieval with citations, database queries run by code, rule checks, verification step, abstain path?" (Defined in Phase 3, placed in the flow here.)
- **S16 · Explanation architecture** — "Where in the flow do we capture the evidence and reasoning so the explanation is real, not invented afterwards?" *Rule:* Explanations must be assembled from logged evidence and deterministic steps, not generated after the fact by asking the model to justify itself.

### Trade-off conversation (always do one)
- **S17 · A trade-off you are making** — "Pick the decision where we gave up something to gain something (accuracy vs. cost, speed vs. freshness, flexibility vs. simplicity, build vs. buy). What were the options and why this one?" Write it as an ADR. This is where the user's understanding deepens most.

## 100 to 100,000 records: what changes

Ask which of these the user's design needs; explain each in one line.

- **Don't loop the LLM over everything.** Filter and rank with code or indexes first; use AI on the shortlist.
- **Batch and queue.** Move from synchronous request handling to background jobs, with progress, retries, idempotency and dead-letter handling.
- **Index and partition.** Proper database indexes, pagination, partitioning by tenant or date; avoid loading full tables in memory.
- **Incremental processing.** Process only new/changed records; store checkpoints and content hashes.
- **Pre-compute and cache** stable derived data; define invalidation.
- **Embeddings at scale.** Batch embedding jobs; approximate nearest-neighbour index; metadata filters; plan for re-embedding when the model changes.
- **Rate limits and cost.** Backpressure, per-tenant quotas, spend alerts, batch APIs for bulk work.
- **Sampling and review.** For quality checks at scale, sample and use automated evals rather than human review of everything.
- **Observability.** Throughput, queue depth, failure rate, cost per record.

## HLD and LLD checklists

**HLD (in `05-system-design.md`)**: context diagram (users, external systems); container/component diagram; data-flow diagram per major flow; deployment view; data stores and ownership; integration points; cross-cutting concerns (auth, logging, config, errors); key technology choices with ADR links; non-functional targets (latency, availability, scale, cost).

**LLD (in `05-system-design.md`)**: for each module: responsibility, public interface (functions/endpoints with request/response shapes), internal structure, key classes/functions, state and persistence, error handling and retries, configuration, dependencies; sequence diagrams for critical paths; state machines for long-running workflows; schema references to `06-data-model.md`; prompt and tool contracts (inputs, outputs, schemas); pseudocode for non-obvious logic; directory/module layout.

Use Mermaid (`flowchart`, `sequenceDiagram`, `erDiagram`, `stateDiagram-v2`) and keep each diagram small enough to read.

## Common reference patterns (offer when they fit)

- **RAG with citations** for question-answering over documents.
- **Extract → validate → store → act** for document and data processing.
- **Classify → route → handle** for triage and support.
- **Retrieve → rank → recommend → explain** for recommendations.
- **Plan → execute (bounded) → verify** for agents with tools.
- **Human-in-the-loop queue** for medium-confidence or high-stakes decisions.

## Cross-questions for this phase

- "Trace one real request through the diagram. Where does it wait, where can it fail, and where is the evidence for the answer captured?"
- "Which component here exists only because it is fashionable? What breaks if we remove it?"
- "You chose microservices (or an agent framework, or a graph DB). What specific problem forces that today, and who will operate it?"
- "What is the single table or service that every request touches? What happens when it's slow?"
- "Which parts of the design assume a single tenant, a single language, or a single model?"
- "You said new data should need no code changes. Show me the steps for a data format we have never seen."
- "Which decision here would be most expensive to reverse in a year?"
- "Where does the explanation come from: logged evidence, or the model describing itself?"

## Exit criteria

- [ ] End-to-end flow diagram agreed by the user in plain words.
- [ ] Component list with responsibilities, integrations listed.
- [ ] Persist/derive/cache table complete.
- [ ] Database approach chosen with reasons (or deferred to Phase 5 with a note).
- [ ] Extension points defined for the expected kinds of change.
- [ ] Scale plan covers the 10x and 100x case, including the bulk-records path.
- [ ] Grounding and explanation placed in the flow.
- [ ] At least one trade-off recorded as an ADR; major decisions have ADRs.
- [ ] HLD done; LLD done to the level the tier requires (Spark: key modules only).
