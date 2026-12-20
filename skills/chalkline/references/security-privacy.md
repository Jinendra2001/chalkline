# Phase 7: Security and Data Privacy

**Goal:** authentication, authorisation, data protection, AI-specific threat defences and compliance are designed in, proportionate to the tier and the sensitivity of the data.

**Produces:** `docs/08-security-privacy.md`; risks into `12`.

## Contents
- How to run this phase
- Question bank
- AI-specific threats
- Baseline controls checklist
- Compliance prompts
- Exit criteria

## How to run this phase

Start from the data classification (DA4) and the roles (U2). For non-experts, translate: "Who is allowed to see what, how do we know who they are, what could go wrong if someone malicious or careless got in, and what do the laws say about this data?" Propose defaults from the checklist and let the user adjust. Do not claim the design is "secure" or "compliant"; state what the design addresses and what needs expert or legal review.

## Question bank

### Identity and access
- **SE1 · Authentication** — *Ask:* "How should people sign in: email/password, social login, company single sign-on (SAML/OIDC with Okta, Entra ID, Google), magic links, API keys for machines?" *Default:* Use a managed identity provider rather than building auth; enterprise customers will require SSO; add MFA for admins and sensitive roles.
- **SE2 · Authorisation model** — "What can each role do and see? Is access by role (RBAC), by attributes like department or region (ABAC), or by ownership of records?" *Default:* RBAC with tenant scoping, least privilege, deny by default; document a role-permission matrix.
- **SE3 · Machine and service identity** — "How do services, workers and integrations authenticate? Where are secrets stored and rotated?" *Default:* Secret manager, short-lived credentials, no secrets in code or prompts.
- **SE4 · Sessions and tokens** — "Session length, token storage, revocation, device trust." 
- **SE5 · Admin and support access** — "When our staff access customer data for support, how is it approved, time-limited and logged?"

### Data protection
- **SE6 · Classification and handling** — "For each data class, what are the rules: where it may be stored, who can see it, whether it may go to a model provider, whether it may appear in logs?" 
- **SE7 · Encryption** — "Encrypt in transit (TLS) and at rest; customer-managed keys required by anyone?" 
- **SE8 · PII and sensitive fields** — "Do we need to redact, mask, tokenise or pseudonymise data before sending it to a model or into logs?" *Default:* Minimise data sent to models; redact where possible; keep identifiers out of prompts when not needed.
- **SE9 · Provider terms** — "What do the model providers do with our data: retention, training use, regions? Do we need zero-retention or private deployment?" Check current provider terms via search; do not assume.
- **SE10 · Residency and sovereignty** — "Must data stay in a country or region? Which cloud regions, and do all sub-processors (including model APIs) comply?" 
- **SE11 · Retention and deletion** — "What do we keep, how long, how do we delete including backups, embeddings and logs?" (Links to DA6, K13.)
- **SE12 · Backups and recovery** — "Backups, restore tests, recovery point and time objectives." 

### Application security
- **SE13 · Secure development** — "Dependency scanning, secret scanning, code review, static analysis, security testing before release; who is responsible?" 
- **SE14 · API and input security** — "Input validation, rate limiting, CORS, CSRF, file upload restrictions and malware scanning, SSRF protections for fetch tools." 
- **SE15 · Audit logging** — "Which actions must be logged immutably: logins, data access, config changes, AI decisions, exports, admin actions? Retention?" 
- **SE16 · Infrastructure** — "Network isolation, least-privilege cloud roles, environments (dev/staging/prod) separation, no production data in dev without masking." 
- **SE17 · Incident response** — "Who is on call? What is the plan for a breach or a harmful AI output? Customer notification obligations and timelines?" 

### Privacy and compliance
- **SE18 · Regulations** — run the Compliance Compass (`compliance-compass.md`) and keep the result in `docs/16-compliance-profile.md`; the notes below are a summary. Original prompt: Ask where the users and data subjects are, and which sector applies, then research the actual requirements (e.g. GDPR, India's DPDP Act, CCPA/CPRA, HIPAA, PCI DSS, SOC 2, ISO 27001, sector regulators, the EU AI Act risk categories). *Output:* a compliance checklist labelled 🔎 with sources, and a flag "needs legal review".
- **SE19 · Lawful basis and consent** — "What is the legal basis to process the data? Do users consent, and can they withdraw?" 
- **SE20 · Data subject rights** — "Access, correction, deletion, export: how do we serve these requests across all stores?" 
- **SE21 · Automated decisions and fairness** — "Does the AI materially affect people (hiring, credit, health, access)? Then: human review, explanations, appeal path, bias testing." 
- **SE22 · Transparency** — "How do users know they are interacting with AI, and what is disclosed about data use?" 

## AI-specific threats

This section is the short list. For the full threat model (assets, adversaries, attack catalog, threat register, red-team plan), run `threat-modeling-and-attacks.md` and write `docs/14-threat-model-red-team.md`.

Ask the user "what could an attacker, or a careless insider, try?" then cover these:

- **Prompt injection** (direct and *indirect* via documents, web pages, emails the AI reads). Defences: treat retrieved content as data, not instructions; separate system instructions from untrusted content; least-privilege tools; confirm sensitive actions; output verification; do not let the model decide permissions.
- **Data leakage across tenants or users** via retrieval, caches, shared prompts or fine-tunes. Defences: permission filtering at retrieval, tenant-scoped caches/indexes, no cross-tenant training.
- **Sensitive data exposure** in prompts, logs and outputs. Defences: minimisation, redaction, log scrubbing, output filters.
- **Excessive agency**: tools that can delete, pay, email or change data. Defences: narrowest scopes, human approval, dry-run modes, spend/step limits, reversible actions.
- **Hallucinated or manipulated outputs treated as truth.** Defences: grounding, verification, citations, abstain behaviour.
- **Model/supply-chain risk**: third-party models, plugins, MCP servers, packages. Defences: vetting, pinning versions, allow-lists, review of tool permissions.
- **Denial of wallet / abuse**: attackers or bugs causing huge token spend. Defences: rate limits, budgets, anomaly alerts.
- **Training data and eval-set contamination or poisoning.** Defences: curate, review, provenance.

## Baseline controls checklist (propose by tier)

- Spark: the quality floor in `decision-autopilot.md` (it applies at every tier), which includes managed auth, secrets out of code, HTTPS, minimal data to models, basic input validation, a spend cap and rate limits, backups with a restore test, and a deletion path.
- Standard: add RBAC, audit log, dependency/secret scanning, PII handling policy, environment separation.
- Enterprise: add SSO/SAML + SCIM, tenant isolation tests, customer-managed keys option, immutable audit log, data residency controls, pen test, threat model, DPA/sub-processor list, incident runbooks, compliance mapping (SOC 2 / ISO / sector), AI risk assessment.

## Compliance prompts

Never assert the product "is compliant". Write: "Designed to support [regulation]; requires review by [legal/security] before launch." Mark all regulatory content 🔎 with sources and a date because rules change.

## Cross-questions for this phase

- "Which exact data fields go to the model provider, and what do their terms say about retention? Where did you verify that?"
- "Where is tenant isolation enforced: in the query, the application, or the database? Which test fails if someone forgets it?"
- "Who on your team can see customer data in production today, and how is that access approved and logged?"
- "Which regulations did you actually verify apply, and who will sign off?"
- "If a laptop with a developer's credentials is stolen, what can the thief do?"
- "You decided on role-based access. Show me the matrix for the two roles that conflict most."
- "How do you know your redaction works? What test did you run with fake personal data?"
- "Does anything here make a decision about a person? What is their route to appeal it?"

## Exit criteria

- [ ] Data classification and handling rules.
- [ ] Authentication method and authorisation model with role-permission matrix.
- [ ] Secrets, encryption, retention, deletion, backup approach.
- [ ] What goes to model providers, and under what terms and redaction.
- [ ] AI-specific threat list with mitigations tied to components.
- [ ] Applicable regulations identified with sources; items needing legal/security review listed.
- [ ] Audit logging scope and incident response outline.
