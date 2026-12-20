# Compliance Profile

> 3-line summary: [jurisdictions in scope] · [regimes that apply or likely apply] · [items needing legal review]
> **Not legal advice.** Engineering planning only; requires review by qualified counsel. Wording is "designed to support", never "compliant".
> Related: [02 PRD](02-prd.md) · [06 data](06-data-model.md) · [08 security](08-security-privacy.md) · [10 scale](10-scalability-multitenancy.md) · [13 deployment](13-deployment-operations.md) · [15 evidence](15-evidence-and-validation-log.md)

## 1. Compass reading
| Axis | Answer | Source (U-/E- id) | Confidence |
|---|---|---|---|
| 1. Who: people and locations (countries, US states), consumer/employee/child/patient | | | |
| 2. What: data categories, sensitive data, prompts/uploads/logs | | | |
| 3. Where: storage, processing, vendors, model-provider regions, staff access locations | | | |
| 4. Who we are: registration, team locations, sector, role (decides purposes / processes for customers / both), customer sectors | | | |
| 5. What the AI does: decisions about people, profiling, interaction, generated content, biometrics | | | |
Planned reach in 12 to 24 months: 
Sign-up open to anyone? [yes / no]

## 2. Team library check
| Regime card used | Status | Last verified | Age at use | Re-verified now? (E- id) |
|---|---|---|---|---|

## 3. Regime register
Status: applies · likely applies · might apply · does not apply (reason) · unknown.
| Regime | Jurisdiction | Triggered by (axis) | Status | Why / evidence (E- ids) | Last verified | Legal review needed? | Owner |
|---|---|---|---|---|---|---|---|

### 3.1 Negative findings (why something does not apply)
| Regime | Reason | Evidence | Confirmed by | Date |
|---|---|---|---|---|

## 4. Baseline (if jurisdiction is unknown or broad)
Highest-water-mark controls adopted, and their cost: data minimisation · purpose limitation · lawful basis/consent records · access, correction, deletion, export across all stores · retention schedule · encryption · audit logging · vendor register · transparency notices · human review for consequential decisions · impact-assessment records · breach-response procedure · configurable residency.
Decision: [D- id]. Narrowed launch scope (if any): 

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
| Obligation (own words) | Regime and source (E- id) | Requirement id (FR/NFR) | Control (08) | Data impact (06) | Test/eval (09) | Owner | Status |
|---|---|---|---|---|---|---|---|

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
