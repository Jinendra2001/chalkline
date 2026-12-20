# Knowledge Management

> 3-line summary: [sources] · [retrieval approach] · [governance]
> Related: [03 AI](03-ai-requirements.md) · [06 data](06-data-model.md) · [09 evals](09-testing-evals-observability.md)

## 1. Knowledge sources
| Source | Type (structured / semi / unstructured) | Authority rank | Owner | Freshness need | Update method | Language(s) |
|---|---|---|---|---|---|---|

## 2. Ingestion pipeline
Steps: acquire → parse (tables, scans, images) → clean → chunk → enrich metadata → embed/index → validate → publish. For each: tool, failure handling, idempotency, incremental updates (content hashes).

## 3. Metadata and provenance
Every unit of knowledge carries: `source_id`, `version`, `effective_date`, `owner`, `language`, `tenant_id`, `permissions`, `authority_rank`. Users can open the original from any cited fact.

## 4. Retrieval design
| Question type | Method (SQL by code / keyword / vector / hybrid / graph) | Filters | Re-ranking | Top-k | Notes |
|---|---|---|---|---|---|
Exact figures come from code/queries, not from model recall.

## 5. Access control
Permission filtering at retrieval time; tenant isolation of indexes and caches; no reliance on the model to withhold.

## 6. Conflict resolution
Precedence table (e.g. regulation > current policy > department guideline > historical case). Behaviour when conflict is detected: show both with provenance and flag.

## 7. Gaps and unanswered questions
Logging of unanswered/low-confidence queries; weekly review; who fills gaps.

## 8. Freshness and lifecycle
Review cadence per source, expiry dates, retirement, re-embedding triggers (model change), deletion propagation (embeddings, caches, logs).

## 9. Quality evaluation
Retrieval evals: question → expected source; metrics (hit rate, MRR); sampling reviews; regressions after re-indexing.

## 10. Improvement
How corrections and new content are proposed, reviewed, approved, and rolled back.

## 11. Multilingual handling
Language detection, cross-language retrieval, term glossary, evals per language.

## 12. Ownership
RACI for knowledge: author, approver, operator, consumer.
