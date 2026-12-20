# Phase 9 (part 2): Deployment, Release Strategy and Operations

**Goal:** the user knows how a change travels from a developer's machine to real users safely, how it is undone, how the system is kept running, and what happens when it breaks. This covers code, database schema, prompts, models, knowledge indexes, configuration and tenants, because AI systems release more kinds of things than ordinary software.

**Produces:** `docs/13-deployment-operations.md`; runbooks; ADRs; risks into `12`.

## Contents
- How to run this phase
- Question bank
- Release strategy selection
- AI-specific releases
- Database migrations
- Day-2 operations
- Pre-release and post-release checklists
- Cross-questions
- Exit criteria

## How to run this phase

Open with the plain-language question: "How does a change get from your laptop to users, safely, and how do you undo it?" Then find the real constraints: where it must run (customer cloud, a region, on-prem), how much operations skill the team has, and how bad a failed release would be. Propose the **simplest setup that meets those constraints** and say what you are trading away. A prototype needs a managed platform and a rollback button, not Kubernetes.

Research current options and pricing (search; log in the evidence log). Never recall platform limits or prices from memory.

For vibe coders, choose for them (managed platform, one environment plus production, feature flag for new AI behaviour, spend cap, one-click rollback) and explain each choice in a line.

## Question bank

### Hosting and runtime
- **DP1 · Hosting model** — *Ask:* "Who runs it, and where: our multi-tenant cloud, a dedicated environment per customer, inside the customer's cloud account (BYOC), on-prem, or air-gapped?" *Why:* Decides packaging, update channels, support access and cost. *Default:* Multi-tenant SaaS, with a documented path to dedicated for regulated customers.
- **DP2 · Runtime** — "Managed platform (PaaS), serverless, containers on a managed service, Kubernetes, or virtual machines? What operations skill does the team have?" *Default:* The most managed option that meets scale and residency needs. Kubernetes only with a platform team or a hard requirement.
- **DP3 · Cloud, regions, residency** — "Which provider and regions? Must data stay in a country? Are the model APIs, vector store and every sub-processor available in those regions? What are the model provider's quotas and rate limits at our volume?" Research and log.
- **DP4 · Self-hosted models?** — "Do any models run on our own infrastructure (GPUs, inference servers)? If so: capacity, cold-start times, upgrade process, licence terms, security patching." *Default:* Managed model APIs unless residency, cost at volume, or confidentiality force self-hosting.

### Environments and pipeline
- **DP5 · Environments** — "Which environments: local, per-pull-request preview, staging, production, tenant sandbox? What data is in each?" *Rule:* No unmasked production data outside production; staging mirrors production shape and configuration. *Default (Standard):* dev, staging, production.
- **DP6 · Infrastructure as code and configuration** — "Is infrastructure defined in code (Terraform, Pulumi, CDK, or similar), reviewed like application code? How do we detect drift? Where does configuration live and how is it changed safely?" 
- **DP7 · CI/CD stages and gates** — "What runs on every change, and what blocks a release?" Propose: lint and type-check → unit tests → dependency and secret scans → container/image scan → integration tests → **evals for any prompt, model, retrieval or knowledge change** → migration check → build and sign artefact → deploy to staging → smoke tests → approval (if needed) → production rollout → post-deploy verification. Record which gates are mandatory.
- **DP8 · Supply chain** — "Are dependencies pinned and scanned? Do we produce a software bill of materials and sign build artefacts? Who may publish to production? Do CI jobs use short-lived credentials (workload identity) instead of long-lived keys?" 
- **DP9 · Secrets** — "Where do secrets live, who can read them, how are they rotated, and how do we prove none are in code, logs or prompts?" 

### Release strategy
- **DP10 · Release method per change type** — "For each kind of change, how is it rolled out and rolled back?" Use the selection table below; fill a matrix of change type × strategy × gate × rollback.
- **DP11 · Rollback and roll-forward** — "How fast can we undo a bad release (target minutes)? Who decides? Is rollback automatic when an SLO is breached? What cannot be rolled back (sent emails, schema changes, data written by new code) and how do we handle it?" 
- **DP12 · Zero-downtime** — "Can users keep working during deploys? How do in-flight requests, long jobs and queues behave? Are handlers idempotent so retries are safe?" 
- **DP13 · Tenant-aware rollout** — "In what order do customers get a release: internal first, canary tenants, then general, with regulated customers last? Can a tenant pin a version or delay an update? How are customers told?" 

### AI-specific release (see section below)
- **DP14 · Prompts, models, retrieval settings as releasable artefacts** — "Are prompts, schemas, model versions, retrieval parameters and thresholds versioned, reviewed, evaluated and rolled back like code?" 
- **DP15 · Shadow and canary for AI** — "Can we run a new prompt or model alongside the old one on real traffic without showing users, compare results, and then expose it to a small share?" 
- **DP16 · Knowledge and index releases** — "How are new documents and re-indexes published and rolled back? Can we build a new index alongside the old and switch over?" 
- **DP17 · Provider changes** — "How do we learn that a provider is deprecating or silently changing a model? Who tracks the deprecation calendar? What is the migration procedure?" 

### Reliability and operations
- **DP18 · SLOs** — "Which promises do we make: availability, latency, answer quality, freshness of knowledge? What is the error budget, and what happens when it is spent (freeze features, fix reliability)?" Tie to NFRs.
- **DP19 · Capacity and autoscaling** — "What signals trigger scaling? What is the load-test plan at 1×, 10×, and the peak? How do model rate limits and queues shape throughput?" 
- **DP20 · Backup and disaster recovery** — "What are the recovery point and recovery time objectives? Are backups tested by restoring? Is there multi-zone or multi-region failover, and have we rehearsed it? What is the dependency map (what breaks if X is down)?" 
- **DP21 · Monitoring, alerting, on-call** — "What pages a human at 2 a.m., and who? What are the severity levels? Where are the runbooks? Is there a status page and a customer communication template?" Link to `09`.
- **DP22 · Incident management** — "Who leads an incident? How do we communicate? Do we hold blameless post-incident reviews? Is there a **kill switch** to disable AI features or fall back to the non-AI path without a deploy?" 
- **DP23 · Cost operations** — "Budgets and alerts for infrastructure and model spend, per tenant and per feature. Tagging for cost allocation. Who reviews monthly? What happens at the cap: degrade, queue, or stop?" 
- **DP24 · Security in operations** — "Least-privilege production access, just-in-time elevation, audited break-glass, patch cadence for OS, runtimes and dependencies, network controls and WAF, key rotation." Link to `08` and `14`.
- **DP25 · Customer-environment deployments (BYOC / on-prem)** — "How do we package, install, update and support it where we cannot see it? Telemetry opt-in? Offline operation? Licence enforcement? Support access?" 
- **DP26 · Decommissioning** — "How do we retire an environment or offboard a tenant, including deletion of data, embeddings, caches, logs and backups, with proof?" 

## Release strategy selection

| Strategy | How | Good for | Watch out for | AI note |
|---|---|---|---|---|
| **Rolling** | Replace instances gradually | Stateless services | Mixed versions live at once | Prompts and code versions must be compatible |
| **Blue/green** | Run new stack beside old, switch traffic | Fast rollback, risky changes | Double infrastructure cost; data sync | Warm caches and indexes before switching |
| **Canary** | Send a small share of traffic first | Detecting problems early | Need good metrics to judge | Judge on quality metrics, not only errors and latency |
| **Feature flags** | Ship code dark, enable per user/tenant | Gradual exposure, kill switches | Flag debt, untested combinations | Flag every new AI behaviour; keep the old path |
| **Dark launch / shadow** | Run new path on real input, hide output | Comparing prompts, models, retrieval | Doubled cost; privacy of shadow data | Primary tool for model and prompt changes |
| **A/B test** | Randomised exposure to compare | Measuring user impact | Needs sample size and clean metrics | Pre-register the metric and the stop rule |
| **Ring / tenant waves** | Internal → canary tenants → general → regulated | Multi-tenant enterprise | Slow for urgent fixes | Pin model versions per ring |
| **Maintenance window** | Planned downtime | Heavy migrations | Customer impact | Avoid unless unavoidable |
| **Recreate** | Stop old, start new | Prototypes | Downtime | Acceptable only for Spark |

Fill the matrix for the project, for example: *code change → canary + automatic rollback on error-rate SLO; prompt change → eval gate + shadow + flag; model change → eval gate + shadow + canary tenants + pinned version; schema change → expand/contract + staging rehearsal; knowledge re-index → dual index + switch; config change → versioned, reviewed, staged.*

## AI-specific releases

- **Treat prompts, schemas, thresholds, retrieval settings and model versions as code:** in the repo, reviewed, tagged, with an owner and a changelog.
- **Eval gate:** no such change ships unless it passes the golden, safety and per-segment suites with no regression beyond agreed tolerance.
- **Pin versions** of external models; never auto-upgrade in production. Test upgrades in shadow first.
- **Shadow then canary:** compare new vs. old outputs on real traffic (respecting privacy), review disagreements, then expose to a small tenant or user cohort.
- **Dual-index cutover:** build a new embedding index or knowledge snapshot, evaluate retrieval, switch with a flag, keep the old for fast rollback.
- **Cache invalidation on release:** semantic and answer caches must be invalidated or versioned when prompts, models or knowledge change.
- **Provider deprecation calendar:** track announced end-of-life dates; schedule migrations with buffer.
- **Budget and rate-limit checks** before enabling a more expensive path.
- **Kill switch:** a flag that turns off an AI feature or routes to a deterministic or human path in seconds.

## Database migrations

- **Expand/contract:** add new columns or tables first (backward compatible), deploy code that writes both, backfill, switch reads, then remove the old in a later release.
- Migrations are versioned, reviewed, tested on production-sized data in staging, and runnable more than once safely.
- Separate schema changes from application releases where possible; never couple a risky migration with a risky feature.
- Long backfills run as background jobs with checkpoints, throttling, and progress reporting.
- Define what rollback means for each migration; some are roll-forward only. Take a verified backup first.
- For multi-tenant systems, test per-tenant isolation after migrations (e.g. row-level policies still apply).

## Day-2 operations

Create a recurring checklist in `13`:
- **Weekly:** error and cost review, unanswered-question review, flagged-output review.
- **Monthly:** dependency and image updates, spend review per tenant, recheck evidence items past due, eval-set refresh from production failures.
- **Quarterly:** restore test, failover or game-day drill, access review, key rotation, threat-model refresh, blueprint audit (`skill-rerun: audit`).
- **On event:** provider deprecation, new regulation, new tenant type, major incident.

## Pre-release checklist

- [ ] Evals pass; no regression in any segment
- [ ] Tests, security scans, and migration checks pass
- [ ] Rollback path verified (and kill switch for AI changes)
- [ ] Monitoring and alerts cover the change; dashboards ready
- [ ] Runbooks updated; on-call informed
- [ ] Cost impact estimated; budgets and quotas set
- [ ] Customer communication prepared (if user-visible)
- [ ] Release timing avoids peak load and unattended hours

## Post-release verification

- [ ] Smoke tests pass in production
- [ ] Error rate, latency, cost, and quality metrics within SLO for the agreed watch period
- [ ] Canary eval run on production-like traffic
- [ ] Feedback channel checked; support aware
- [ ] Decision recorded: proceed to next ring / hold / roll back

## Cross-questions for this phase

- "Walk me through shipping a one-line prompt change. Who reviews it, what tests it, how is it rolled out, and how do I undo it at 2 a.m.?"
- "What is the longest you could tolerate being down? Does your design and budget actually deliver that?"
- "What happens to in-flight jobs when you deploy?"
- "If the model provider changes behaviour overnight, how would you find out before your users do?"
- "Where could a deployment leak production data into a lower environment?"
- "Who can deploy to production, and what stops a compromised CI job from doing it?"
- "You said weekly releases. How many people can fix a failed one?"
- "What does an outage cost per hour? Does your spend on reliability match that?"

## Exit criteria

- [ ] Hosting model, runtime, cloud and regions chosen with reasons and evidence IDs.
- [ ] Environments, IaC, secrets, and CI/CD gates defined.
- [ ] Release-strategy matrix filled for code, schema, prompts, models, knowledge, config, tenants.
- [ ] Rollback and kill-switch procedures defined with target times.
- [ ] Migration approach (expand/contract) and testing defined.
- [ ] SLOs, capacity plan, DR targets, and restore test plan defined.
- [ ] Monitoring, alerting, on-call, incident process, and customer communication defined.
- [ ] Cost operations and security operations defined.
- [ ] Day-2 checklist written; first-release checklists adopted.
