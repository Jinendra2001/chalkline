# System Design: Flow, HLD, LLD

> 3-line summary: [main flow] · [main components] · [critical LLD notes]
> Related: [04 architecture](04-architecture.md) · [06 data model](06-data-model.md) · [03 AI](03-ai-requirements.md)

## Part A: Data and information flow
### A1. Main flow (user input → final AI response)
```mermaid
sequenceDiagram
    participant U as User
    participant UI as Interface
    participant API as API/Orchestrator
    participant D as Domain logic
    participant K as Retrieval/Data
    participant G as AI Gateway
    participant V as Verifier
    participant L as Audit log
    U->>UI: input
    UI->>API: request
    API->>D: validate, authorise, route
    D->>K: fetch evidence
    K-->>D: evidence + provenance
    D->>G: prompt + context
    G-->>D: draft output
    D->>V: verify (schema, references, rules)
    V-->>D: pass / fail
    D->>L: record decision trail
    D-->>UI: answer + explanation + sources
```
[Replace with this project's real flow. Describe each step in a numbered list beneath it.]

### A2. Other flows
Ingestion flow · background jobs · feedback/correction flow · onboarding flow · failure/fallback flow. One diagram each.

## Part B: High-level design (HLD)
### B1. System context
```mermaid
flowchart LR
    Users --> App[Our system]
    App --> ExtA[External system A]
    App --> LLM[Model providers]
```
### B2. Components / containers
```mermaid
flowchart TB
    subgraph Interface
      Web[Web/API]
    end
    subgraph Core
      Orchestrator --> Domain
      Domain --> Gateway[AI Gateway]
      Domain --> Retrieval
    end
    subgraph Data
      DB[(Relational DB)]
      Vec[(Vector index)]
      Obj[(Object storage)]
    end
    Web --> Orchestrator
    Retrieval --> DB
    Retrieval --> Vec
```
[Replace with real components.]

### B3. Deployment view
Environments, hosting, networking, regions, scaling units, secrets.

### B4. Cross-cutting concerns
Authn/z (08) · logging/tracing (09) · configuration · error handling · feature flags · rate limits.

### B5. Non-functional targets and how the design meets them
| NFR | Target | Design response |
|---|---|---|

## Part C: Low-level design (LLD)
### C1. Repository layout
```
repo/
  AGENTS.md         build brief for coding agents
  CLAUDE.md         imports AGENTS.md for Claude Code
  docs/
  src/
    interface/      # API / UI adapters
    domain/         # business logic by module
    ai/             # gateway, prompt loader, verifiers
    knowledge/      # ingestion, retrieval
    adapters/       # connectors to external systems
    config/
  prompts/          # versioned prompts and schemas
  evals/            # eval sets, runners, rubrics
  tests/
  infra/
```
[Adjust to the chosen stack.]

### C2. Module specifications
Repeat per module:
#### Module: [name]
- **Responsibility:** 
- **Public interface:** functions/endpoints with request/response shapes (types or JSON schema)
- **Internal structure:** key classes/functions
- **State/persistence:** tables/collections (link 06)
- **Error handling and retries:** 
- **Configuration:** 
- **Dependencies:** 
- **Tests/evals:** (link 09)

### C3. API specification
Endpoint list with method, path, auth, request/response, errors, rate limits. (OpenAPI link if generated.)

### C4. AI contracts
Prompt templates (file paths and versions), tool schemas, structured-output schemas, retrieval parameters, verification rules.

### C5. Critical sequences and state machines
```mermaid
stateDiagram-v2
    [*] --> Received
    Received --> Processing
    Processing --> NeedsReview: low confidence
    Processing --> Completed: verified
    NeedsReview --> Completed: approved
    NeedsReview --> Rejected
```
[Replace with real workflow states.]

### C6. Non-obvious algorithms
Pseudocode for ranking, scoring, conflict resolution, chunking, caching/invalidation.

### C7. Configuration and feature flags
Config schema, defaults, per-tenant overrides, flag list.

### C8. Failure handling matrix
| Failure | Detection | Automatic response | User-visible behaviour | Alert |
|---|---|---|---|---|
