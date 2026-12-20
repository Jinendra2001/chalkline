# Phase 5: Data and Knowledge

**Goal:** know what data exists, who owns it, what shape it has, where it is stored and for how long, and how the knowledge the AI relies on is sourced, governed, kept fresh and reconciled.

**Produces:** `docs/06-data-model.md`, `docs/07-knowledge-management.md`.

## Contents
- Question bank: data
- Question bank: knowledge
- Database selection guide
- Exit criteria

## Question bank: data

- **DA1 · Inventory** — *Ask:* "List the data this product touches: where it comes from, who owns it, format, size, how often it changes, how clean it is." *Why:* Data readiness is the most common hidden blocker. *Probe:* Ask for a sample (anonymised) and read it. Real data is messier than described.
- **DA2 · Quality and gaps** — "What is missing, duplicated, inconsistent or out of date? Who fixes it?" 
- **DA3 · Access** — "Can we actually get it: APIs, exports, database access, approvals, legal agreements? Who grants access and how long does it take?" Record as risk if slow.
- **DA4 · Sensitivity** — "Which fields are personal, confidential, regulated or secret? Classify them (public / internal / confidential / restricted)." Feeds Phase 7.
- **DA5 · Persist vs. generate** — Revisit S8 at field level: which entities and fields are stored, which derived, which cached.
- **DA6 · Lifecycle** — "How long must we keep each kind of data? When must it be deleted (policy, regulation, user request)? Do we need backups, archives, legal hold?"
- **DA7 · Change history** — "Do we need to know what a record looked like at a past date (audit, reproducibility)?" Implies versioning or event/audit tables.
- **DA8 · Identity and keys** — "How do we recognise the same customer/product/document across systems? Who owns the master record?"
- **DA9 · Multi-tenant shape** — "Does every row belong to a tenant/organisation? How is isolation enforced?" (Detailed in Phase 6.)
- **DA10 · Migration and evolution** — "How will the schema change safely over time? Who approves changes?" Default: migration tool with versioned scripts; backward-compatible changes.

## Question bank: knowledge

"Knowledge" means everything the AI relies on that is not in its weights: documents, policies, rules, FAQs, historical cases, domain taxonomies, examples.

- **K1 · Sources** — "What knowledge should the AI use: manuals, policies, past tickets, contracts, databases, web? Which are authoritative and which are just informative?" Rank sources by authority.
- **K2 · Ownership and approval** — "Who owns each source? Who can add, change or retire knowledge? Is there an approval step?" *Why:* Without an owner, knowledge rots and the AI gives outdated answers confidently.
- **K3 · Freshness** — "How quickly does it change? How fast must the AI reflect changes: minutes, days?" Decides push (event-driven) vs. pull (scheduled) ingestion.
- **K4 · Structure** — "Is it structured (tables), semi-structured (JSON, forms) or unstructured (PDF, email)? Does it have headings, tables, images, scans, multiple languages?" Decides parsing and chunking approaches.
- **K5 · Retrieval approach** — Propose: structured questions → database queries run by code; document questions → retrieval (keyword + vector hybrid, metadata filters, re-ranking); relationships → graph only if relationships are the main query. Check with the user whether they need exact figures (use SQL/code) vs. summaries (use retrieval).
- **K6 · Provenance** — "Every fact the AI uses should carry source, version, date and owner. Do users need to click through to the original?" *Default:* Yes; store `source_id`, `version`, `effective_date`, and permissions with every chunk/record.
- **K7 · Access control on knowledge** — "Should two users get different answers because they are allowed to see different documents?" *Rule:* Enforce permissions at retrieval time, never rely on the model to withhold.
- **K8 · Conflicts** — "When sources disagree: newest wins, most authoritative wins, or flag for human?" (Link to A15.) Define a precedence table and a "conflict detected" behaviour that shows both versions with provenance.
- **K9 · Gaps** — "How do we learn what the AI could not answer, and who fills the gap?" Log unanswered questions; review weekly.
- **K10 · Knowledge quality** — "How do we test that the knowledge base is correct and the retrieval works?" Retrieval evals: given a question, did we fetch the right passage?
- **K11 · Improvement over time** — "How does the knowledge grow: new documents, curated Q&A, corrections from users, learned patterns?" Make corrections reviewable and reversible; never let production feedback silently rewrite authoritative knowledge.
- **K12 · Languages** — "Which languages are the sources and users in? Do we need cross-language retrieval?" (Link to Phase 6.)
- **K13 · Deletion and right to be forgotten** — "If a document or person's data is removed, how do we also remove embeddings, caches and logs derived from it?"

## Database selection guide

Choose by access pattern. Explain in plain terms to non-experts.

| Need | Typical choice | Notes |
|---|---|---|
| Transactions, relationships, reporting | Relational (PostgreSQL, MySQL) | Default starting point for most products; strong consistency, mature tooling. |
| Semantic search over text | Vector index (pgvector in Postgres, or dedicated vector DB) | Start inside Postgres if volume is moderate; separate store if scale or features demand it. |
| Flexible, nested documents | Document store (MongoDB, Firestore) or JSONB in Postgres | Good for schema variety; weaker for cross-entity integrity. |
| Cache, queues, rate limits, sessions | Redis or managed equivalent | Not a system of record. |
| Large files | Object storage (S3, GCS, Azure Blob) | Store metadata and permissions in the DB. |
| Metrics, logs, traces | Time-series / observability stack | Keep separate from product data. |
| Many-to-many relationship queries (fraud rings, org graphs) | Graph DB | Only when relationship traversal is the core query. |
| Analytics at scale | Warehouse (BigQuery, Snowflake, ClickHouse) | Separate from OLTP; feed by pipelines. |

State for each choice: why, what we rejected, how we would migrate later. Prefer the fewest stores that meet the need. Check current managed-service options and region availability via search when it matters.

## Cross-questions for this phase

- "Show me a real sample. What share has missing fields, duplicates, or stale values?"
- "Who owns each source, and what happens to the AI's answers when the owner leaves or stops updating?"
- "Two documents contradict each other. Which wins, and who decided that?"
- "A user is not allowed to see document D. Where exactly is that enforced when the AI searches?"
- "If a customer asks you to delete their data, list every place a copy or derivative exists (embeddings, caches, logs, backups)."
- "What do you do when the answer isn't in the knowledge base?"
- "You'll re-embed when the model changes. How long does that take at full size, and what happens to quality and cost?"
- "How do you know retrieval is finding the right passages, not just plausible ones?"

## Exit criteria

- [ ] Data inventory with owners, formats, quality, access status, sensitivity.
- [ ] Persisted/derived/cached decisions at entity level; retention rules.
- [ ] Database choices justified; ERD drafted in `06-data-model.md`.
- [ ] Knowledge sources ranked by authority with owners and freshness rules.
- [ ] Retrieval approach chosen; provenance and permission model defined.
- [ ] Conflict, gap and deletion behaviours defined.
- [ ] Knowledge quality tests identified (feeds Phase 8).
