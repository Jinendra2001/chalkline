# Data Model and Database Design

> 3-line summary: [stores used] · [core entities] · [retention approach]
> Related: [05 design](05-system-design.md) · [07 knowledge](07-knowledge-management.md) · [08 security](08-security-privacy.md)

## 1. Data inventory
| Data | Source | Owner | Format | Volume / growth | Quality notes | Sensitivity | Access status |
|---|---|---|---|---|---|---|---|

## 2. Persisted vs. generated vs. cached
| Entity / field group | Class | Reason | Invalidation / retention |
|---|---|---|---|
Persist: source data, user decisions, audit logs, approved outputs, inputs behind each decision, eval data. Generate on demand: cheap, fresh, personalised outputs. Cache/precompute: expensive, stable outputs.

## 3. Database choices
| Data type | Store | Why | Alternatives rejected | Scale limit / migration path |
|---|---|---|---|---|

## 4. Entity-relationship diagram
```mermaid
erDiagram
    TENANT ||--o{ USER : has
    TENANT ||--o{ DOCUMENT : owns
    DOCUMENT ||--o{ CHUNK : splits_into
    USER ||--o{ REQUEST : makes
    REQUEST ||--|| DECISION_RECORD : produces
```
[Replace with real entities.]

## 5. Schema definitions
Per table/collection: purpose, columns (name, type, null, default, constraint), keys, indexes, tenant column, sensitivity tags, retention, example row.

## 6. Multi-tenancy in data
Tenant key on every table, isolation mechanism (row-level security, schema, database), test approach.

## 7. Versioning and history
What is versioned (documents, prompts, configs, decisions), audit/event tables, soft vs. hard delete.

## 8. Indexing, partitioning and performance
Query patterns, indexes, partition strategy, pagination, expected sizes at 10× and 100×.

## 9. Lifecycle, retention and deletion
| Data class | Retention | Deletion method | Includes embeddings/caches/logs/backups? |
|---|---|---|---|

## 10. Migrations and change control
Tool, naming, review, backward compatibility, rollback.

## 11. Backup and recovery
Frequency, location, restore tests, RPO/RTO.

## 12. Data quality rules
Validation, deduplication, reconciliation, owners.
