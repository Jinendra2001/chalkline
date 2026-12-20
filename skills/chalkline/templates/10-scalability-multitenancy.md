# Scalability, Multi-Tenancy and Extensibility

> 3-line summary: [tenant model] · [config-over-code approach] · [how new models/data/industries are added]
> Tier note: skip or reduce at Spark/Standard if single-tenant. Related: [04 architecture](04-architecture.md) · [06 data](06-data-model.md) · [08 security](08-security-privacy.md)

## 1. Tenant model
Definition of a tenant; user-to-tenant relationships; isolation level (shared rows / schema / database / deployment) and why; path to dedicated environments for regulated customers.

## 2. Onboarding a new customer
| Step | Self-service or team-assisted | Automation | Time target |
|---|---|---|---|
Sign-up → SSO → admins → connect data → load knowledge → configure rules/branding → test → go live. Target time-to-first-value: [x].

## 3. Configuration over code
| What varies per tenant | Where it lives | Who edits | Versioned? | Default → override layers |
|---|---|---|---|---|
Layering: platform defaults → industry pack → tenant → user.

## 4. New business data without code changes
Connector interface; schema mapping and custom fields; AI-assisted mapping with human confirmation; validation; limits of what needs engineering.

## 5. Supporting multiple industries
Industry pack contents (taxonomies, rules, prompts, eval sets, templates); activation per tenant; precedence rules; what is never customised.

## 6. AI knowledge improving over time
Shared vs. tenant-private learning; what may never cross tenants; evaluation per segment; consent and de-identification rules.

## 7. Adopting new models, data sources and requirements
| Change | Procedure | Gate | Rollback |
|---|---|---|---|
New model/provider (config change → eval suite → canary → rollout) · new data source · new AI capability (registry/plugin) · new business rule/workflow.

## 8. Multi-language support
Languages for UI, input, knowledge, output; mixed-language and RTL; detection/translation approach; per-language evals; localisation of formats and terminology.

## 9. Scale and reliability
Load assumptions (now, 10×, 100×); noisy-neighbour controls (quotas, per-tenant queues); SLAs by tier; regions; DR targets.

## 10. Metering, quotas and billing
Usage meters (requests, tokens, storage, seats); limits; cost allocation per tenant; reporting.

## 11. Release strategy across tenants
Feature flags, canary tenants, staged rollout, version pinning, deprecation policy.

## 12. Operability
Admin console, support tooling with audited impersonation, tenant health dashboards, offboarding and data export/deletion.

## 13. Lock-in and exit plans
| Dependency | Replacement difficulty | Exit plan |
|---|---|---|
