# Security and Data Privacy

> 3-line summary: [auth model] · [key data protections] · [main threats and compliance scope]
> Which regimes apply and why: [16-compliance-profile](16-compliance-profile.md).
> Threat model, attack catalog and red-team plan: [14-threat-model-red-team](14-threat-model-red-team.md). Evidence for regulations and provider terms: [15-evidence-and-validation-log](15-evidence-and-validation-log.md).
> Status: design intent. Requires security and legal review before launch where marked. Related: [06 data](06-data-model.md) · [12 risks](12-risks-and-scenarios.md)

## 1. Data classification and handling
| Class | Examples | Storage rules | Allowed to model providers? | Logging rules | Retention |
|---|---|---|---|---|---|
Public · Internal · Confidential · Restricted.

## 2. Authentication
Method(s): [SSO SAML/OIDC, email+password, magic link, API keys]; identity provider; MFA policy; session/token rules; service-to-service identity.

## 3. Authorisation
Model: [RBAC/ABAC/ownership]. Role-permission matrix:
| Role | Resources | Actions allowed | Scope (tenant / team / own) |
|---|---|---|---|
Deny by default; least privilege; admin and support access (approval, time limit, audit).

## 4. Data protection
Encryption in transit and at rest; key management (customer-managed keys?); secrets management and rotation; PII minimisation, redaction/masking/tokenisation before model calls and in logs; residency and region constraints; sub-processor list.

## 5. Model-provider data terms 🔎
| Provider | Retention | Training on our data? | Region | Zero-retention option | Source/date |
|---|---|---|---|---|---|

## 6. AI-specific threat model
| Threat | Where in the system | Mitigation | Test (see 09) | Residual risk |
|---|---|---|---|---|
Prompt injection (direct/indirect) · cross-tenant or cross-user leakage · sensitive data exposure · excessive agency/tool misuse · fabricated outputs treated as truth · supply-chain (models, packages, MCP servers) · denial of wallet · poisoned knowledge/eval data.

## 7. Application and infrastructure security
Input validation, rate limiting, file-upload scanning, SSRF protection, dependency and secret scanning, SAST/DAST, environment separation, network isolation, least-privilege cloud roles, no unmasked production data in dev.

## 8. Audit logging
Events logged, immutability, retention, who can read. (Links to 09.)

## 9. Privacy and compliance 🔎
| Regulation / standard | Applies because | Design response | Needs legal/security review? | Source/date |
|---|---|---|---|---|
Lawful basis and consent · data subject rights (access, correction, deletion, export) · automated-decision safeguards and human review · transparency to users about AI use.

## 10. Incident response
Detection, severity levels, on-call, containment (including a kill switch for AI features), notification obligations, post-incident review.

## 11. Backup, recovery and continuity
RPO/RTO, restore tests, provider outage behaviour (link 03).

## 12. Security testing and review plan
Threat-model review, pen test timing, red-team of prompts, access-control tests, tenant-isolation tests.

## 13. Open items needing expert review
