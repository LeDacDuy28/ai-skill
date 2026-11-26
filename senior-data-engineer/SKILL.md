---
name: senior-data-engineer
description: >-
  Senior data engineering and analytics infrastructure skill for building reliable, scalable batch and streaming pipelines. Covers Medallion Lakehouse architecture (Apache Iceberg, Delta Lake, Snowflake, BigQuery), dbt transformations, Apache Spark performance tuning, partition pruning, idempotent backfills, and data quality testing. Activate when designing ETL/ELT pipelines, writing complex SQL/dbt models, optimizing Spark/BigQuery queries, debugging pipeline failures, or enforcing data quality contracts.
---

# Senior Data Engineer Skill for Antigravity IDE

Production data engineering, lakehouse architecture, and pipeline optimization toolkit tailored for Google Antigravity IDE. Guides ETL/ELT design, columnar storage tuning, and data quality testing.

---

## 1. Automated Pipeline & SQL Quality Checker

Audit data pipelines, dbt SQL models, and queries for expensive full-table scans, cartesian cross joins, and columnar anti-patterns:

```bash
# Scan SQL and pipeline models for performance and cost hazards
python ~/.gemini/config/skills/senior-data-engineer/scripts/pipeline_quality_checker.py ./models
```

---

## 2. In-Depth Reference Documentation

- [Data Pipeline Patterns & Lakehouse Architecture](./references/data_pipeline_patterns.md): Medallion architecture (Bronze, Silver, Gold), atomic partition overwrites for idempotent backfills, and dbt data quality test suites.

---

## 3. Core Data Engineering Standards

1. **Avoid `SELECT *` in Production Warehouses:** In BigQuery, Snowflake, and Iceberg, query cost and execution time are proportional to the number of columns scanned. Always project specific columns.
2. **Design Every Step to be Idempotent:** Batch jobs must safely re-run without causing duplicate records or partial state corruption. Use `INSERT OVERWRITE` or Merge operations keyed on unique business keys.
3. **Partition & Cluster Judiciously:** Filter on partitioned date columns (`WHERE dt = ...`) in every query touching historical event facts.
4. **Enforce Schemas Early:** Validate data contracts at the ingestion boundary (Bronze to Silver) to prevent malformed data from polluting downstream reporting.
