# Deployment and Operations

> 3-line summary: [hosting and runtime] · [release strategy and rollback target] · [SLOs and incident approach]
> Related: [05 design](05-system-design.md) · [08 security](08-security-privacy.md) · [09 observability](09-testing-evals-observability.md) · [11 roadmap](11-delivery-roadmap.md) · [14 threat model](14-threat-model-red-team.md)
> Evidence: [E-/C-/V- ids for platform choices, prices, quotas]

## 1. Hosting and runtime
| Decision | Choice | Alternatives rejected | Why | Evidence | ADR |
|---|---|---|---|---|---|
Hosting model (SaaS / dedicated / BYOC / on-prem / air-gapped) · runtime (PaaS / serverless / containers / Kubernetes / VMs) · cloud and regions · residency · self-hosted models (if any).
Model-provider quotas and rate limits at target volume 🔎:

## 2. Environments
| Environment | Purpose | Data (synthetic / masked / real) | Who can deploy | Parity with prod |
|---|---|---|---|---|
Local · preview per PR · staging · production · tenant sandbox.

## 3. Infrastructure as code, configuration and secrets
Tool and repo layout · drift detection · config management and review · secret manager, rotation and access · no secrets in code, logs or prompts.

## 4. CI/CD pipeline
| Stage | What runs | Blocking? | Owner |
|---|---|---|---|
Lint/types · unit · dependency, secret and image scans · integration · **evals (prompt/model/retrieval/knowledge changes)** · migration check · build, SBOM, sign · deploy staging · smoke · approval · production rollout · post-deploy verification.
Pipeline credentials (short-lived, least privilege) · protected branches · who can publish.

## 5. Release strategy matrix
| Change type | Strategy (rolling / blue-green / canary / flag / shadow / A-B / ring) | Gate | Watch period and metrics | Rollback method | Rollback target time |
|---|---|---|---|---|---|
Code · database schema · prompt/schema/threshold · model version · retrieval settings · knowledge/index · configuration · tenant waves.

## 6. AI-specific release rules
Prompts and models versioned and pinned · eval gate · shadow then canary · dual-index cutover · cache invalidation on release · provider deprecation calendar (owner, source, next check) · cost and rate-limit check · **kill switch** (flag name, who can flip, expected effect, fallback path).

## 7. Database migrations
Expand/contract policy · testing on production-size data · backfill approach · rollback meaning per migration · pre-migration backup · tenant isolation re-check.

## 8. Rollback and roll-forward
Decision owner · automatic triggers (SLO breach) · what cannot be rolled back and how it is handled.

## 9. Tenant-aware rollout
Rings (internal → canary tenants → general → regulated) · version pinning · customer notification process · emergency fix path.

## 10. SLOs and error budgets
| SLO | Target | Measurement | Error budget policy |
|---|---|---|---|
Availability · latency p95/p99 · answer quality (from evals/online signals) · knowledge freshness.

## 11. Capacity and scaling
Scaling signals and limits · load-test plan (1×, 10×, peak) · queues and backpressure · model rate-limit handling · cost caps.

## 12. Backup and disaster recovery
| Data/service | RPO | RTO | Backup method | Restore test cadence | Failover design |
|---|---|---|---|---|---|
Dependency map · game-day plan.

## 13. Monitoring, alerting and on-call
Link to `09` for metrics. Severity levels · paging rules · on-call rota and escalation · status page · customer communication templates.

## 14. Incident management
Roles (commander, communications, scribe) · process · blameless review template · kill-switch use · links to runbooks (`12`).

## 15. Cost operations
Budgets and alerts (infrastructure, model spend) per tenant and per feature · tagging · monthly review owner · behaviour at cap (degrade / queue / stop).

## 16. Security in operations
Production access (just-in-time, break-glass, audited) · patch cadence · key rotation · network controls and WAF · supply-chain controls. (Details in `08`, `14`.)

## 17. Customer-environment deployments (if applicable)
Packaging · installation · update channel · telemetry (opt-in) · offline operation · licence · support access.

## 18. Decommissioning and offboarding
Steps and proof of deletion (data, embeddings, caches, logs, backups).

## 19. Runbooks
| Runbook | Location | Owner | Last tested |
|---|---|---|---|
Deploy · rollback · kill switch · provider outage · database restore · secret rotation · cost spike · suspected data leak · tenant isolation breach.

## 20. Day-2 operations checklist
Weekly · monthly · quarterly · on-event (see list in the deployment reference). Owners and calendar.

## 21. Release checklists
Pre-release and post-release (copy and tick per release).
