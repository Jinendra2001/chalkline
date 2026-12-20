# Phase 6: Scale, Multi-Tenancy and Extensibility

**Goal:** a plan for hundreds of organisations across industries: easy onboarding, new data and new industries without code changes, multiple languages, AI that keeps improving, and the ability to adopt new models and capabilities without redesign.

**Produces:** `docs/10-scalability-multitenancy.md`.

**Tier note:** Spark skips this phase (write one line in `00-context.md`). Standard covers tenancy and config only if more than one customer/team is planned. Enterprise runs it fully.

## Contents
- How to run this phase
- Question bank
- Patterns to offer
- Exit criteria

## How to run this phase

Frame it as a story: "Imagine you have 300 customers in six industries a year from now. A new customer signs on Monday. What has to be true for them to be live by Friday without an engineer changing code?" Then work backwards. Be honest about the boundary between configuration and engineering.

## Question bank

### Tenancy and onboarding
- **M1 · Who is a tenant?** — "Is a tenant a company, a team, a brand, a country? Can a user belong to several?" 
- **M2 · Isolation level** — "How strictly must tenants be separated: shared database with tenant id on every row, separate schema, separate database, or separate deployment? Any customers demanding their own environment or region?" *Trade-off:* cost and ease of operation vs. isolation and blast radius. *Default:* shared infrastructure with row-level isolation, with an upgrade path to dedicated for regulated customers.
- **M3 · Onboarding flow** — "Walk me through onboarding a new customer: sign-up, SSO, creating admins, connecting data, loading knowledge, configuring branding/rules, going live. Which steps can be self-service? Which need our team?" Target: a checklist and a measured time-to-first-value.
- **M4 · Tenant configuration** — "What differs per customer: terminology, rules, thresholds, workflows, roles, prompts, languages, data connections, branding?" *Principle:* Everything that varies by customer belongs in tenant config or data, not in code.
- **M5 · Per-tenant cost and limits** — "How do we meter usage (requests, tokens, storage, seats) and enforce quotas? Who sees the bill?" 
- **M6 · Offboarding** — "How does a customer export or delete all their data, including embeddings and logs?"

### New data and new industries without code changes
- **M7 · Data connectors** — "What source types will customers bring (files, APIs, databases, SaaS apps)? Can each be added as a connector that implements one interface?" 
- **M8 · Schema flexibility** — "How do we handle each customer's own fields and formats: mapping UI, schema registry, custom fields (typed JSON), AI-suggested mappings with human confirmation?" 
- **M9 · Industry packs** — "Can industry-specific knowledge be packaged (taxonomies, rules, prompts, evaluation sets, templates) and switched on per tenant?" *Pattern:* core platform + industry packs + tenant overrides, layered with clear precedence.
- **M10 · Domain adaptation of AI** — "How does the AI learn a new industry's vocabulary and rules: knowledge base content, few-shot examples, tenant-specific prompts, fine-tuning only when evals show retrieval and prompting are not enough?" 
- **M11 · Core vs. custom boundary** — "What will we never customise per customer, so the product stays maintainable?"

### Continuous improvement
- **M12 · Shared vs. tenant-private learning** — "Can improvements from one customer benefit others? What may never cross tenant lines (data, corrections, embeddings)?" *Default:* Learn from de-identified, consented aggregates only; keep tenant data isolated.
- **M13 · Evaluation per tenant and per industry** — "How do we measure quality for each segment, so improvement for one does not regress another?" Segmented eval sets and dashboards.
- **M14 · Release strategy** — "How do we roll out changes safely across hundreds of tenants: feature flags, canary tenants, staged rollout, per-tenant version pinning?"

### Models and capabilities
- **M15 · Model swap** — *Ask:* "When a better or cheaper model arrives, what do we have to do to adopt it?" *Target answer:* change a config entry, run the eval suite, canary, roll out. *Requires:* AI gateway, provider-agnostic interfaces, prompt versioning, regression evals.
- **M16 · New AI capabilities** — "When we want to add a new capability (a new task, tool, modality), what is the extension point: a new pipeline definition, a tool registry, a new skill/plugin?" 
- **M17 · New business requirements** — "How do we add a new rule or workflow: configuration/rules engine, workflow definitions, feature flags, or code?" Name which is which.
- **M18 · Vendor and lock-in** — "Which dependencies would be painful to replace (model provider, cloud, vector DB, auth)? What is the exit plan?" 

### Languages
- **M19 · Language scope** — "Which languages for UI, for user input, for source knowledge, and for AI output? Right-to-left scripts? Mixed-language input (e.g. Hinglish)?" 
- **M20 · Multilingual quality** — "How do we evaluate quality per language? Do we need language detection, translation, or multilingual embeddings? How are terms and tone localised?" *Rule:* Test each supported language with native-speaker eval sets; do not assume English performance transfers.
- **M21 · Localisation beyond language** — "Dates, numbers, currencies, units, legal text, cultural norms?" 

### Scale beyond the basics
- **M22 · Availability and reliability** — "What uptime does each tier of customer expect (SLA)? Which regions? Disaster recovery targets (RPO/RTO)?" 
- **M23 · Noisy neighbours** — "How do we stop one tenant's heavy use from slowing others: queues per tenant, rate limits, resource quotas?" 
- **M24 · Operability** — "How does support see what happened for a given tenant without seeing data they shouldn't? Admin tools, impersonation with audit?" 
- **M25 · Anything else that would break at 100x** — "Which assumption in the design worries you most at 100 times today's size?"

## Patterns to offer

- **Control plane vs. data plane** split: tenant management/config separate from request-serving.
- **Config over code:** tenant settings, rules, prompts, workflows, taxonomies stored and versioned as data.
- **Plugin/adapter architecture** for connectors, models, tools.
- **Layered configuration:** platform defaults → industry pack → tenant → user.
- **Feature flags** and staged rollouts.
- **Policy-as-data** for access and guardrails.
- **Evaluation-gated releases:** no model or prompt change ships without passing the relevant per-segment eval suites.

## Cross-questions for this phase

- "Customer #50 has a field you have never seen. Walk me through what happens, and who does the work."
- "A regulated customer demands a separate database. Does the design allow that, and at what cost?"
- "Which settings are in config and which are quietly in code? Show me three."
- "One tenant starts a bulk import of 5 million records at peak time. What do the other tenants experience?"
- "You support Hindi and English. What evidence do you have that quality in the second language meets the bar?"
- "Which improvements learned from one customer may be used for another, and is that in their contract?"
- "When a better model is released, what is the exact procedure and how long does it take?"
- "What would you never customise per customer, and who enforces that when sales asks?"

## Exit criteria

- [ ] Tenant definition, isolation level and onboarding steps agreed, with a time-to-onboard target.
- [ ] List of what varies per tenant and where it lives (config/data, not code).
- [ ] Connector and schema-flexibility approach defined; limits stated honestly.
- [ ] Industry-pack and domain-adaptation approach defined.
- [ ] Model-swap and new-capability procedure written.
- [ ] Language scope and per-language evaluation plan.
- [ ] Metering, quotas, noisy-neighbour and release strategies defined.
- [ ] Lock-in risks and exit plans noted.
