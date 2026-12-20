# Threat Model and Red-Team Plan

> 3-line summary: [top 3 threats] · [main defences] · [red-team cadence]
> Related: [05 design](05-system-design.md) · [08 security](08-security-privacy.md) · [09 evals](09-testing-evals-observability.md) · [12 risks](12-risks-and-scenarios.md)
> Evidence: framework versions and incident references logged as E- ids in `15`.

## 1. Scope and method
System boundary · method used (data-flow + STRIDE + LLM-specific catalog) · frameworks referenced with versions 🔎 (OWASP LLM Top 10, OWASP web/API, MITRE ATLAS, NIST AI RMF, ISO/IEC 42001): [E- ids] · date · participants.

## 2. Assets (ranked)
| Asset | Why valuable | Where it lives | Owner |
|---|---|---|---|

## 3. Adversaries
| Adversary | Motivation | Capability | Access level | Most likely target |
|---|---|---|---|---|
External attacker · malicious/curious user · malicious tenant · insider · compromised vendor or dependency · competitor · bots · careless employee.

## 4. Data-flow diagram with trust boundaries
```mermaid
flowchart LR
    subgraph Untrusted
      U[Users]
      Docs[Uploaded docs / web / email]
    end
    subgraph TrustedCore[Our system]
      API --> Orchestrator --> Gateway[AI Gateway]
      Orchestrator --> Retrieval --> Stores[(Data stores)]
      Orchestrator --> Tools[Tools / actions]
    end
    subgraph ThirdParty
      Model[Model provider]
      Ext[External APIs / MCP servers]
    end
    U --> API
    Docs --> Retrieval
    Gateway --> Model
    Tools --> Ext
```
[Replace with the real system; mark where untrusted text reaches a model and where actions occur.]

## 5. Untrusted-text paths and action surface
| Path / action | Source of text or trigger | Reaches model? | Can it cause actions? | Blast radius | Reversible? | Controls |
|---|---|---|---|---|---|---|

## 6. "Three legs" check per AI feature
| Feature | Private data access | Untrusted content exposure | External communication | Leg removed or gated | Notes |
|---|---|---|---|---|---|

## 7. Threat register
| ID | Asset | Threat | Attacker | Entry point | L | I | Controls | Test id | Detection signal | Response | Residual risk | Owner | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T-01 | | | | | | | | | | | | | |

## 8. Attack catalog coverage
| Category | Applies? | If no, why | Threat ids |
|---|---|---|---|
Direct injection · indirect injection · prompt/config leakage · sensitive disclosure · exfiltration via output · improper output handling · excessive agency · tool/MCP poisoning · RAG/vector attacks · data/model poisoning · supply chain · unbounded consumption · model extraction · misinformation · multi-modal injection · memory poisoning · multi-agent trust · social engineering · bias manipulation · access control/IDOR/tenant escape · authentication · injection (SQL/command/template) · SSRF · file upload · XSS/CSRF · secrets · misconfiguration · dependencies/CI-CD · webhook/API abuse · DoS · insider misuse · logging.

## 9. Abuse cases (stories)
### AC-1: [title]
Attacker goal · steps · what the system does today · gap · fix.

## 10. Defence layers applied
Design · input · model · output · action · data · runtime · process: what we do at each layer for the top threats.

## 11. Detection and response
| Signal | Source | Threshold | Alert to | Immediate containment |
|---|---|---|---|---|
Kill switch and authority: [who, how fast].

## 12. Red-team plan
- Scope and rules of engagement
- Automated attack suite (corpus, tools chosen 🔎 with E- id, CI subset, schedule)
- Manual red-team: who (independent), when
- Findings workflow and regression tests
- Cadence · external pen test (Enterprise) · disclosure policy
- Metrics: attack success rate, time to detect, time to contain, retest pass rate

## 13. Residual risk acceptance
| Threat ids | Residual risk | Accepted by | Date | Review date |
|---|---|---|---|---|

## 14. Review cadence
Refresh on: new tool/connector/data source, new model or provider, new tenant type, significant incident, and at least quarterly (Enterprise).
