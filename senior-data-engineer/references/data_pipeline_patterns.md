# Senior Data Engineering: Modern Pipeline & Lakehouse Patterns

Best practices for building robust, scalable batch and streaming data pipelines.

---

## 1. Medallion Lakehouse Architecture (Delta / Iceberg)

```mermaid
graph LR
    Raw[Raw Ingestion] --> Bronze[Bronze: Raw Append-Only]
    Bronze --> Silver[Silver: Cleaned, Deduplicated, Conformed]
    Silver --> Gold[Gold: Business Aggregations & Metrics Marts]
    Gold --> BI[BI Dashboards / ML Models]
```

- **Bronze Layer:** Raw data stored in Parquet/Delta format with original payload preserved, plus metadata columns (`_ingested_at`, `_source_file`).
- **Silver Layer:** Cleaned, schema-enforced, and deduplicated tables. Nulls handled, types cast, SCD Type 2 applied.
- **Gold Layer:** Optimized dimensional marts (Star Schema: Fact and Dimension tables) ready for low-latency BI and downstream consumers.

---

## 2. Idempotent Backfills & Partition Pruning

1. **Strict Partitioning Strategy:** Partition large fact tables by date (`dt=YYYY-MM-DD`) or hour, plus coarse-grained tenant ID.
2. **Dynamic Partition Overwrites:** Always write batch jobs using atomic partition replacement:
   ```sql
   INSERT OVERWRITE TABLE events PARTITION (dt = '2026-10-19')
   SELECT ... FROM staging_events WHERE dt = '2026-10-19';
   ```
   This ensures re-running a failed Airflow DAG is naturally idempotent and cannot produce duplicate records.

---

## 3. Data Quality & Contract Testing (dbt / Great Expectations)

Define expectations at pipeline boundaries:
- **Uniqueness & Non-null:** Primary keys (`id`, `order_id`) must be strictly unique and non-null.
- **Referential Integrity:** Foreign keys in Fact tables must resolve to Dimension tables.
- **Accepted Values & Ranges:** Categorical columns must adhere to allowed enum values; monetary values must be non-negative.
