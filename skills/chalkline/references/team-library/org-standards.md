# Organisation Standards (team defaults)

> **Status: TEMPLATE.** Replace every `[...]` with your organisation's real standards, then delete this banner. While placeholders remain, the skill ignores this file.

The skill reads this at Step 0 and uses it as the default for decisions it would otherwise make generically. Keep it short and factual; link to full policies instead of pasting them.

## Ownership
- Owner: [name/team] · Last reviewed: [YYYY-MM-DD] · Review cadence: [e.g. quarterly]

## Platform and hosting
- Approved clouds and regions: [...]
- Approved runtime patterns (PaaS, containers, Kubernetes, serverless): [...]
- Infrastructure as code standard: [...]
- Environments and promotion rules: [...]

## Identity and security baseline
- Identity provider and SSO standard: [...]
- Authorisation model standard: [...]
- Secret management: [...]
- Mandatory scans and gates in CI: [...]
- Logging and audit standard: [...]
- Data classification scheme (labels and handling): [...]
- Security review and threat-model requirement: [when required, who reviews]

## AI standards
- Approved model providers and approved models/regions: [...]
- Providers or models that are not approved: [...]
- Data that may never go to external model providers: [...]
- Required guardrails, evals and human-review rules for high-impact use cases: [...]
- AI risk assessment or governance process: [...]

## Engineering defaults
- Preferred languages and frameworks: [...]
- Banned or restricted libraries and services: [...]
- Repo, branching and review conventions: [...]
- ADR and documentation conventions: [...]
- Cost and budget guardrails: [...]

## Compliance and procurement
- Legal and compliance contacts: [...]
- Data protection officer or equivalent: [...]
- Standard contract terms and DPAs: [...]
- Certifications held or planned (for example SOC 2, ISO 27001): [...]
- Vendor review process and lead time: [...]
- Jurisdictions the organisation already operates in: [...]

## Exceptions
- How to request an exception and who approves it: [...]
