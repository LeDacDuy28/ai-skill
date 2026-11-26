#!/usr/bin/env python3
"""
Antigravity Data Pipeline & SQL Quality Checker
Scans SQL, dbt models, and ETL scripts for high-cost data engineering pitfalls:
- SELECT * in staging/production models (schema drift and high I/O cost in columnar engines)
- Cross joins / cartesian products (cluster OOM)
- Missing date/tenant partition filters on large queries
Zero external dependencies.
"""

import sys
import re
import argparse
from pathlib import Path

DATA_RULES = [
    {
        'id': 'DATA-SELECT-STAR',
        'title': 'SELECT * in Columnar Data Warehouse Model',
        'severity': 'MEDIUM',
        'pattern': re.compile(r'(?i)\bSELECT\s+\*\s+FROM\b'),
        'message': 'SELECT * negates the columnar optimization of BigQuery, Snowflake, and Parquet/Iceberg. Explicitly select only necessary columns.'
    },
    {
        'id': 'DATA-CROSS-JOIN',
        'title': 'Explicit or Implicit Cross Join',
        'severity': 'HIGH',
        'pattern': re.compile(r'(?i)\bCROSS\s+JOIN\b|FROM\s+[a-zA-Z0-9_]+\s*,\s*[a-zA-Z0-9_]+\b'),
        'message': 'Cross join produces cartesian product (N x M rows), risking distributed worker memory exhaustion (OOM).'
    },
    {
        'id': 'DATA-NO-PARTITION',
        'title': 'Querying Fact Table Without Partition Filter',
        'severity': 'HIGH',
        'pattern': re.compile(r'(?i)FROM\s+`?[a-zA-Z0-9_.]*(events|transactions|logs|impressions)`?(?!\s+WHERE\b.*?(date|dt|created_at|timestamp))'),
        'message': 'Querying high-volume event/transaction table without explicit partition filter causes costly full-table scans.'
    }
]

def main():
    parser = argparse.ArgumentParser(description="Antigravity Data Pipeline Checker")
    parser.add_argument('target', nargs='?', default='.', help="Directory of SQL/dbt/pipeline files")
    args = parser.parse_args()

    root = Path(args.target).resolve()
    print(f"=== 📊 Data Pipeline Audit: {root} ===")

    findings = []
    files_scanned = 0
    for p in root.rglob('*.sql'):
        files_scanned += 1
        try:
            content = p.read_text(encoding='utf-8', errors='ignore')
            for r in DATA_RULES:
                if r['pattern'].search(content):
                    findings.append((r, p))
                    print(f"[{r['severity']}] {r['id']} - {r['title']} in {p.name}")
                    print(f"  Advice: {r['message']}\n")
        except Exception:
            pass

    print(f"Scanned {files_scanned} SQL files. Total findings: {len(findings)}")

if __name__ == '__main__':
    main()
