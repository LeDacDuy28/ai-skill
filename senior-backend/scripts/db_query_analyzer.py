#!/usr/bin/env python3
"""
Antigravity Database Query & Migration Safety Analyzer
Inspects database schemas, ORM usage (Prisma, TypeORM, SQLAlchemy, Mongoose, Django),
raw SQL queries, and migration files.
Detects:
- N+1 query patterns inside loops
- Dangerous/locking zero-downtime migration anti-patterns (DROP/RENAME, NOT NULL without default)
- Unbounded queries leading to Out-Of-Memory
- Missing foreign key indexes in schemas
- Raw SQL injection vulnerabilities
Zero external dependencies (Standard Library only).
"""

import os
import sys
import re
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

IGNORED_DIRS = {
    '.git', '.svn', 'node_modules', 'dist', 'build', 'out',
    '__pycache__', '.pytest_cache', '.venv', 'venv', 'env',
    '.next', 'coverage', '.idea', '.vscode'
}

QUERY_EXTENSIONS = {
    '.ts': 'typescript',
    '.js': 'javascript',
    '.py': 'python',
    '.sql': 'sql',
    '.prisma': 'prisma'
}

DB_RULES = [
    # --- Performance: N+1 Loop Detection ---
    {
        'id': 'DB-PERF-N1',
        'title': 'Potential N+1 Query in Loop',
        'severity': 'HIGH',
        'category': 'Performance',
        'multiline_pattern': re.compile(
            r'''(?s)(for\s*\([^)]+\)|for\s+[a-zA-Z0-9_]+\s+in\s+[^:]+:|\.(forEach|map)\s*\(\s*async)\s*\{?[^{}]*?\b(await\s+(?:prisma\.[a-zA-Z]+\.(?:find|update|create|delete)|db\.query|[a-zA-Z]+Repository\.(?:find|findOne))|await\s+[a-zA-Z0-9_]+\.(?:query|execute))\b'''
        ),
        'message': 'Database query executed inside iteration loop. This causes N+1 roundtrips. Use batch fetching (e.g. Prisma `in: [...]`, Dataloader, or SQL `WHERE id IN (...)`).',
        'languages': ['typescript', 'javascript', 'python']
    },
    # --- Performance: Unbounded Queries ---
    {
        'id': 'DB-PERF-UNBOUNDED',
        'title': 'Unbounded Query Without LIMIT / Pagination',
        'severity': 'MEDIUM',
        'category': 'Resource Consumption',
        'pattern': re.compile(
            r'''(?i)(SELECT\s+.*?\s+FROM\s+[a-zA-Z0-9_]+(?:\s+WHERE\s+[^;]+)?)(?!.*?\bLIMIT\b)[^;]*;$'''
        ),
        'message': 'Raw SQL query lacks a LIMIT clause. On production datasets, this may cause memory exhaustion and thread stalling.',
        'languages': ['sql']
    },
    # --- Security: Raw SQL Injection ---
    {
        'id': 'DB-SEC-INJECT',
        'title': 'Unsafe Raw SQL String Interpolation',
        'severity': 'CRITICAL',
        'category': 'Security',
        'pattern': re.compile(
            r'''(?i)(\$queryRawUnsafe|\.rawQuery|\.query)\s*\(\s*`[^`]*?\$\{[a-zA-Z0-9_.]+\}[^`]*?`|\.execute\s*\(\s*f['"][^'"]*?\{[a-zA-Z0-9_.]+\}'''
        ),
        'message': 'Dynamic parameter directly interpolated into raw SQL. Use parameterized queries ($1, $2 or Prisma $queryRaw tagged template).',
        'languages': ['typescript', 'javascript', 'python']
    },
    # --- Migration Safety: Destructive DDL ---
    {
        'id': 'DB-MIGR-DROP',
        'title': 'Destructive DROP Operation in Migration',
        'severity': 'HIGH',
        'category': 'Zero-Downtime Migration',
        'pattern': re.compile(
            r'''(?i)\bDROP\s+(TABLE|COLUMN)\b'''
        ),
        'message': 'Direct DROP TABLE/COLUMN breaks backwards compatibility with running instances during rolling deployment. Follow the Expand & Contract pattern.',
        'languages': ['sql', 'typescript']
    },
    {
        'id': 'DB-MIGR-NOTNULL',
        'title': 'Adding NOT NULL Column Without Default Value',
        'severity': 'HIGH',
        'category': 'Zero-Downtime Migration',
        'pattern': re.compile(
            r'''(?i)ALTER\s+TABLE\s+[a-zA-Z0-9_."']+\s+ADD\s+(COLUMN\s+)?[a-zA-Z0-9_."']+\s+[a-zA-Z0-9_()]+\s+NOT\s+NULL(?!\s+DEFAULT)'''
        ),
        'message': 'Adding NOT NULL column without a DEFAULT will fail on tables with existing rows or cause full table locking in PostgreSQL/MySQL.',
        'languages': ['sql']
    },
    {
        'id': 'DB-MIGR-RENAME',
        'title': 'Renaming Column / Table Breaks Running Services',
        'severity': 'HIGH',
        'category': 'Zero-Downtime Migration',
        'pattern': re.compile(
            r'''(?i)ALTER\s+TABLE\s+[a-zA-Z0-9_."']+\s+RENAME\s+(COLUMN|TO)'''
        ),
        'message': 'Renaming columns in-place immediately crashes running application replicas looking for the old column name. Add new column, dual-write, then deprecate old.',
        'languages': ['sql']
    }
]

class DatabaseQueryAnalyzer:
    def __init__(self, root_dir: str, verbose: bool = False):
        self.root_dir = Path(root_dir).resolve()
        self.verbose = verbose
        self.findings: List[Dict[str, Any]] = []
        self.stats = {
            'files_scanned': 0,
            'prisma_models': 0,
            'violations_by_severity': {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
        }

    def run(self) -> Dict[str, Any]:
        if not self.root_dir.exists():
            raise FileNotFoundError(f"Directory not found: {self.root_dir}")

        self._scan_directory(self.root_dir)

        return {
            'target': str(self.root_dir),
            'files_scanned': self.stats['files_scanned'],
            'total_findings': len(self.findings),
            'severity_summary': self.stats['violations_by_severity'],
            'findings': self.findings
        }

    def _scan_directory(self, current_dir: Path):
        for entry in current_dir.iterdir():
            if entry.is_dir():
                if entry.name not in IGNORED_DIRS and not entry.name.startswith('.'):
                    self._scan_directory(entry)
            elif entry.is_file():
                ext = entry.suffix.lower()
                if ext in QUERY_EXTENSIONS:
                    self._scan_file(entry, QUERY_EXTENSIONS[ext])

    def _scan_file(self, file_path: Path, lang: str):
        self.stats['files_scanned'] += 1
        try:
            content = file_path.read_text(encoding='utf-8', errors='replace')
        except Exception:
            return

        lines = content.splitlines()

        # Prisma Schema Specific checks
        if lang == 'prisma':
            self._check_prisma_schema(content, file_path)

        # General DB Rules
        for rule in DB_RULES:
            if rule['languages'] and lang not in rule['languages']:
                continue

            if 'multiline_pattern' in rule:
                for match in rule['multiline_pattern'].finditer(content):
                    line_num = content[:match.start()].count('\n') + 1
                    snippet = match.group(0).strip().replace('\r', '')
                    if len(snippet) > 140:
                        snippet = snippet[:140] + '...'
                    self._record_finding(rule, file_path, line_num, snippet)
            elif 'pattern' in rule:
                pattern: re.Pattern = rule['pattern']
                for idx, line in enumerate(lines, 1):
                    if pattern.search(line):
                        self._record_finding(rule, file_path, idx, line.strip())

    def _check_prisma_schema(self, content: str, file_path: Path):
        # Detect models with foreign keys missing @@index
        models = re.findall(r'model\s+([a-zA-Z0-9_]+)\s*\{([^}]+)\}', content)
        for model_name, body in models:
            self.stats['prisma_models'] += 1
            # Look for fields ending with Id or referencing relations
            fk_matches = re.findall(r'^\s*([a-zA-Z0-9_]+Id)\s+[a-zA-Z0-9_]+', body, re.MULTILINE)
            indexes = re.findall(r'@@index\(\[([^\]]+)\]\)', body)
            indexed_fields = set()
            for idx_str in indexes:
                for f in idx_str.split(','):
                    indexed_fields.add(f.strip())

            for fk in fk_matches:
                if fk not in indexed_fields and 'id' not in fk.lower() == False:
                    self.findings.append({
                        'id': 'DB-PRISMA-FK-NOINDEX',
                        'title': f'Foreign Key `{fk}` Lacks Index in Model `{model_name}`',
                        'severity': 'MEDIUM',
                        'category': 'Database Indexing',
                        'message': f'Prisma model `{model_name}` has relation key `{fk}` without an `@@index([{fk}])`. PostgreSQL/MySQL do NOT auto-index foreign keys!',
                        'file': str(file_path),
                        'line': content[:content.find(f"model {model_name}")].count('\n') + 1,
                        'snippet': f'model {model_name} {{ ... {fk} ... }}'
                    })
                    self.stats['violations_by_severity']['MEDIUM'] += 1

    def _record_finding(self, rule: Dict[str, Any], file_path: Path, line: int, snippet: str):
        finding = {
            'id': rule['id'],
            'title': rule['title'],
            'severity': rule['severity'],
            'category': rule['category'],
            'message': rule['message'],
            'file': str(file_path),
            'line': line,
            'snippet': snippet
        }
        self.findings.append(finding)
        self.stats['violations_by_severity'][rule['severity']] += 1

def format_markdown(results: Dict[str, Any]) -> str:
    md = []
    md.append("# 🗄️ Antigravity Database & Query Audit Report\n")
    md.append(f"**Target:** `{results['target']}` | **Files Scanned:** {results['files_scanned']}  \n")

    summary = results['severity_summary']
    md.append("### 📊 Database Health Summary")
    md.append(f"- 🔴 **CRITICAL (Security/Corruption):** {summary.get('CRITICAL', 0)}")
    md.append(f"- 🟠 **HIGH (N+1 / Downtime Risks):** {summary.get('HIGH', 0)}")
    md.append(f"- 🟡 **MEDIUM (Indexing / Memory):** {summary.get('MEDIUM', 0)}")
    md.append(f"- ⚪ **LOW:** {summary.get('LOW', 0)}\n")

    if not results['findings']:
        md.append("> [!TIP]\n> **Clean Database layer!** No N+1 queries, unindexed foreign keys, or unsafe migration DDL patterns detected.\n")
        return "\n".join(md)

    md.append("### ⚠️ Query & Migration Hotspots\n")
    for f in results['findings']:
        sev = f['severity']
        icon = "🔴" if sev == "CRITICAL" else ("🟠" if sev == "HIGH" else "🟡")
        file_path_unix = f['file'].replace('\\', '/')
        link = f"[{Path(f['file']).name}:{f['line']}](file:///{file_path_unix}#L{f['line']})"
        md.append(f"#### {icon} `[{f['id']}]` {f['title']}")
        md.append(f"- **File:** {link}")
        md.append(f"- **Category:** `{f['category']}` | **Severity:** `{sev}`")
        md.append(f"- **Recommendation:** {f['message']}")
        md.append(f"```sql\n{f['snippet']}\n```\n")

    return "\n".join(md)

def main():
    parser = argparse.ArgumentParser(description="Antigravity Database Query & Migration Safety Analyzer")
    parser.add_argument('target', nargs='?', default='.', help="Target directory to analyze")
    parser.add_argument('--format', choices=['cli', 'markdown', 'json'], default='cli')
    parser.add_argument('--output', '-o', help="Output file path")
    parser.add_argument('--verbose', '-v', action='store_true')

    args = parser.parse_args()
    analyzer = DatabaseQueryAnalyzer(args.target, verbose=args.verbose)
    results = analyzer.run()

    if args.format == 'json':
        output = json.dumps(results, indent=2)
    elif args.format == 'markdown':
        output = format_markdown(results)
    else:
        output_lines = [
            f"=== 🗄️ Database & Migration Audit: {results['target']} ===",
            f"Files Scanned: {results['files_scanned']} | Findings: {len(results['findings'])}",
            f"Violations: Critical={results['severity_summary']['CRITICAL']}, High={results['severity_summary']['HIGH']}, Med={results['severity_summary']['MEDIUM']}",
            "=" * 55
        ]
        for f in results['findings']:
            output_lines.append(f"[{f['severity']}] {f['id']} - {f['title']}")
            output_lines.append(f"  {f['file']}:{f['line']}")
            output_lines.append(f"  Snippet: {f['snippet']}")
            output_lines.append(f"  Recommendation: {f['message']}\n")
        output = "\n".join(output_lines)

    if args.output:
        Path(args.output).write_text(output, encoding='utf-8')
        print(f"Database audit report written to {args.output}")
    else:
        print(output)

if __name__ == '__main__':
    main()
