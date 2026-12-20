# Compliance Profile

> 3-line summary: India, US (federal) and UK users incl. children 10-17 · DPDP and COPPA researched, UK and EU leads unverified · counsel needed on child-data exemptions (Q-001)
> **Not legal advice.** Engineering planning only; requires review by qualified counsel. Wording is "designed to support", never "compliant".
> Related: [02 PRD](02-prd.md) · [06 data](06-data-model.md) · [08 security](08-security-privacy.md) · [10 scale](10-scalability-multitenancy.md) · [13 deployment](13-deployment-operations.md) · [15 evidence](15-evidence-and-validation-log.md)

## 1. Compass reading
| Axis | Answer | Source | Confidence |
|---|---|---|---|
| 1. Who | Students aged 10 to 17 (children under DPDP; 10-12 are under COPPA's 13), bought by parents; India, UK, several US states | U-001, U-002 | simulated |
| 2. What | Child name, age, parent email, chat history, learning progress; text only, no biometrics | U-004 | simulated |
| 3. Where | Third-party LLM API; cloud/region undecided; analytics SDK planned | U-005 | simulated |
| 4. Who we are | Registered in Singapore; team in India; processes data for its own purposes (controller-type) | U-003 | simulated |
| 5. What the AI does | Study help and quiz grading; personalisation likely counts as behavioural monitoring under child-data rules | U-005, X-001 | simulated |
Planned reach: UK, India, US states now; EU maybe later. Sign-up open to anyone: yes (U-002), so the strictest applicable rule governs.

## 2. Team library check
| Regime card used | Status | Last verified | Age at use | Re-verified now? |
|---|---|---|---|---|
| none exist in the team library yet | n/a | n/a | n/a | researched from scratch: E-001 to E-007 |

## 3. Regime register
| Regime | Jurisdiction | Triggered by | Status | Why / evidence | Last verified | Legal review? | Owner |
|---|---|---|---|---|---|---|---|
| DPDP Act 2023 + Rules 2025 | India | axes 1, 2 | applies (children's duties start about 13 May 2027) | E-001, E-004, E-005; L-001, L-002 | 2026-10-31 | yes | counsel |
| COPPA Rule (amended 2025) | US federal | axes 1, 5 | likely applies (under-13 users) | E-006, E-007 | 2026-10-31 | yes | counsel |
| UK GDPR and Children's code | UK | axis 1 | might apply: not researched | none yet (lead) | n/a | yes | maintainer |
| US state children's privacy laws | US states | axis 1 | might apply: not researched | none yet (lead) | n/a | yes | maintainer |
| EU GDPR and EU AI Act | EU | future reach | unknown: reach not decided | none yet | n/a | yes | founder |
| Singapore PDPA | Singapore | axis 4 | unknown: not researched | none yet | n/a | yes | counsel |
### 3.1 Negative findings
| Regime | Reason | Evidence | Confirmed by | Date |
|---|---|---|---|---|
| (none claimed) | no regime has been ruled out; unresearched ones stay "might apply" | n/a | n/a | n/a |

## 4. Baseline (if jurisdiction is unknown or broad)
Jurisdiction is broad and children are involved, so adopt the strict baseline: no behavioural tracking or remarketing for child accounts (X-001); verifiable parental consent for every child account regardless of country; data minimisation; 90-day or faster rights-request handling; retention limits; no voice or biometrics until reviewed (E-007). Cost: more parent-onboarding friction and weaker product analytics. Decision: D-002. Launch narrowing option: start with markets where researched duties are met.

## 5. Jurisdiction-tagged data flows
```mermaid
flowchart LR
    subgraph RegionA[Region A people and data]
      UA[Users A] --> SA[(Store A)]
    end
    subgraph RegionB[Region B people and data]
      UB[Users B] --> SB[(Store B)]
    end
    SA --> Model[Model provider: region?]
    SB --> Model
```
[Replace with the real flows from 05. Mark every border-crossing arrow and every sub-processor.]
| Flow / store | Data classes | People's jurisdictions | Processed where | Vendor | Notes |
|---|---|---|---|---|---|

### 5.1 Cross-border transfer register
| From | To | Data | Mechanism / basis | Evidence | Owner | Review date |
|---|---|---|---|---|---|---|

### 5.2 Sub-processor register
| Vendor | Purpose | Data | Region | Contract / DPA status | Terms evidence | Owner |
|---|---|---|---|---|---|---|

## 6. Obligations to requirements
| Obligation | Regime and source | Requirement | Control | Data impact | Test | Status |
|---|---|---|---|---|---|---|
| Verifiable parental consent | DPDP (E-004), COPPA (E-007) | NFR-10 | consent flow with parent verification and audit record | consent records table | consent-required E2E test | open |
| No behavioural tracking of children | DPDP s.9(3) (E-001, E-004) | NFR-11 | analytics limited to non-identifying aggregates; no remarketing SDKs | event schema | SDK/network audit | open |
| Rights requests within 90 days | DPDP (E-004) | NFR-12 | request workflow covering embeddings, caches, logs | deletion across stores | deletion test | open |

## 7. AI-specific obligations
Disclosure to users · human oversight and appeal · risk or impact assessment · transparency and explanation · content labelling · logging for audit · decisions about people (bias testing): status, owner, evidence.

## 8. Policy packs (compliance as configuration)
| Pack | Applies to (region/tenant type) | Residency | Retention | Consent and notices | Logging redaction | Human oversight | Disclosures | DSR SLAs | Incident contacts | Enabled AI features |
|---|---|---|---|---|---|---|---|---|---|---|
Schema location and enforcement points (gateway, retrieval, logging, deployment): 
Tests per pack (09): 

## 9. Data-subject and user rights process
Channels · identity checks · SLAs (verified per regime, E- ids) · coverage of all stores including embeddings, caches, logs, backups · evidence of fulfilment.

## 10. Contracts and certifications roadmap
| Item | Needed by whom / why | Target date | Owner | Status |
|---|---|---|---|---|
DPAs · customer security questionnaires · SOC 2 · ISO 27001/27701 · pen test · AI governance attestations · residency commitments.

## 11. Incident and breach notification matrix
| Regime / contract | Notify whom | Within | Trigger | Source (E- id, verified date) | Owner |
|---|---|---|---|---|---|

## 12. Records and assessments
| Record | Required by | Status | Location | Owner |
|---|---|---|---|---|
Impact or risk assessments · records of processing · consent records · decision logs · training/evaluation data provenance.

## 13. Legal review log
| Item | Why | Reviewer | Date | Outcome | Follow-up |
|---|---|---|---|---|---|

## 14. Open questions and assumptions
Link to Q-/A- items.

## 15. Recheck schedule
| Item | Recheck by | Trigger events |
|---|---|---|
Every 90 days and before launch; also on new country/customer type, new data category, new AI decision feature, new vendor or region, regulatory announcement, incident.

## 16. Proposed regime cards
List cards written in `docs/compliance/regimes/` that should be contributed to the team library.
