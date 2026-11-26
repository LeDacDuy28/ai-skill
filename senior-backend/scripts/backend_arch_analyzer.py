#!/usr/bin/env python3
"""
Antigravity Senior Backend Architecture & API Analyzer
Performs comprehensive static analysis on backend services across Node.js/TypeScript,
Python (FastAPI/Django/Flask), Go, and Java.
Analyzes endpoint design, architecture layering, security guards, input validation,
error handling, and CORS configurations.
Uses standard library only for zero-dependency execution.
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
    '.next', 'coverage', '.idea', '.vscode', 'vendor'
}

BACKEND_EXTENSIONS = {
    '.ts': 'typescript',
    '.js': 'javascript',
    '.py': 'python',
    '.go': 'go',
    '.java': 'java'
}

ARCH_RULES = [
    # --- Security: Route Authentication & Guards ---
    {
        'id': 'SEC-ROUTE-001',
        'title': 'Sensitive Route Without Explicit Auth Guard',
        'severity': 'HIGH',
        'category': 'Authentication',
        'pattern': re.compile(
            r'''(?i)(app|router)\.(post|put|delete|patch)\s*\(\s*['"]/(admin|users|payments|billing|orders|settings|account)'''
        ),
        'check_context': True,
        'context_missing': [
            r'(auth|authenticate|verifyToken|jwt|protect|guard|requireAuth|canActivate)',
            r'(@UseGuards|Depends\(get_current_user\)|@login_required|@jwt_required)'
        ],
        'message': 'Sensitive write/delete endpoint defined without apparent authentication middleware or guard in file context.',
        'languages': ['typescript', 'javascript', 'python']
    },
    {
        'id': 'SEC-CORS-001',
        'title': 'Wildcard CORS Origin in Backend Configuration',
        'severity': 'HIGH',
        'category': 'Security',
        'pattern': re.compile(
            r'''(?i)(cors\s*\(\s*\{\s*origin\s*:\s*['"]\*['"]|allow_origins\s*=\s*\[\s*['"]\*['"]\s*\]|Access-Control-Allow-Origin['"]?\s*:\s*['"]\*['"])'''
        ),
        'message': 'CORS configured with wildcard origin "*". In production, specify explicit trusted origins especially when credentials/cookies are enabled.',
        'languages': ['typescript', 'javascript', 'python', 'go']
    },
    {
        'id': 'SEC-MASS-001',
        'title': 'Potential Mass Assignment Vulnerability',
        'severity': 'MEDIUM',
        'category': 'Data Validation',
        'pattern': re.compile(
            r'''(?i)\.(create|update|insert)\s*\(\s*req\.body\s*\)|\.(create|update)\s*\(\s*\*\*request\.json'''
        ),
        'message': 'Directly passing unvalidated raw request body into ORM create/update. Use strict DTOs (Zod, Pydantic, class-validator) to prevent mass assignment.',
        'languages': ['typescript', 'javascript', 'python']
    },
    # --- Architecture: Layering & Separation of Concerns ---
    {
        'id': 'ARCH-LAYER-001',
        'title': 'Direct Database Query Inside Controller / Route Handler',
        'severity': 'MEDIUM',
        'category': 'Architecture',
        'pattern': re.compile(
            r'''(?i)(app|router)\.(get|post|put|delete|patch)\s*\([^)]*?async\s*\(req,\s*res\)\s*=>\s*\{[^}]*?\b(prisma\.[a-zA-Z]+\.(find|create|update|delete)|db\.query|SELECT\s+.*?\s+FROM)'''
        ),
        'message': 'Database query executed directly inside controller/route handler. Violates separation of concerns. Delegate business & data access to service/repository layers.',
        'languages': ['typescript', 'javascript']
    },
    {
        'id': 'ARCH-ERR-001',
        'title': 'Exposing Internal Error Details in HTTP Response',
        'severity': 'HIGH',
        'category': 'Error Handling',
        'pattern': re.compile(
            r'''(?i)res\.(status\s*\(\s*500\s*\)\s*\.json|\.send)\s*\(\s*\{[^}]*?(error\s*:\s*err\.message|stack\s*:\s*err\.stack|message\s*:\s*err)'''
        ),
        'message': 'Raw error message or stack trace sent to client. In production, return an RFC 7807 problem details object or opaque error ID, logging details securely server-side.',
        'languages': ['typescript', 'javascript']
    },
    {
        'id': 'ARCH-ERR-002',
        'title': 'Generic Catch Block Silently Swallowing Error',
        'severity': 'MEDIUM',
        'category': 'Reliability',
        'pattern': re.compile(
            r'''(?i)catch\s*\(\s*([a-zA-Z0-9_]+)\s*\)\s*\{\s*(//[^\n]*\n\s*)*\}'''
        ),
        'message': 'Empty catch block silently swallowed exception. Log error with context, record metrics, or bubble up as mapped domain error.',
        'languages': ['typescript', 'javascript', 'python', 'java']
    },
    # --- Performance & Resiliency ---
    {
        'id': 'PERF-SYNC-001',
        'title': 'Blocking Synchronous I/O in Async Server Event Loop',
        'severity': 'HIGH',
        'category': 'Performance',
        'pattern': re.compile(
            r'''\b(fs\.readFileSync|fs\.writeFileSync|fs\.existsSync|fs\.appendFileSync|time\.sleep\()\b'''
        ),
        'message': 'Synchronous blocking I/O used in server thread. This blocks Node.js event loop or async worker. Use asynchronous non-blocking alternatives.',
        'languages': ['typescript', 'javascript', 'python']
    },
    {
        'id': 'PERF-PAG-001',
        'title': 'Query Without Pagination or Limit',
        'severity': 'LOW',
        'category': 'Performance',
        'pattern': re.compile(
            r'''(?i)\.(findMany|findAll|find)\s*\(\s*(\{\s*\})?\s*\)'''
        ),
        'message': 'Unbounded collection query. In large datasets, unbounded queries cause memory exhaustion (OOM). Enforce default page limit.',
        'languages': ['typescript', 'javascript']
    }
]

class BackendArchitectureAnalyzer:
    def __init__(self, root_dir: str, verbose: bool = False):
        self.root_dir = Path(root_dir).resolve()
        self.verbose = verbose
        self.findings: List[Dict[str, Any]] = []
        self.stats = {
            'files_scanned': 0,
            'routes_found': 0,
            'violations_by_severity': {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0},
            'frameworks_detected': set()
        }

    def run(self) -> Dict[str, Any]:
        if not self.root_dir.exists():
            raise FileNotFoundError(f"Target directory does not exist: {self.root_dir}")

        self._detect_frameworks()
        self._scan_directory(self.root_dir)

        return {
            'target': str(self.root_dir),
            'frameworks': sorted(list(self.stats['frameworks_detected'])),
            'files_scanned': self.stats['files_scanned'],
            'routes_found': self.stats['routes_found'],
            'total_findings': len(self.findings),
            'severity_summary': self.stats['violations_by_severity'],
            'findings': self.findings
        }

    def _detect_frameworks(self):
        # Inspect package.json, requirements.txt, go.mod, etc.
        pkg_json = self.root_dir / 'package.json'
        if pkg_json.exists():
            try:
                data = json.loads(pkg_json.read_text(encoding='utf-8', errors='ignore'))
                deps = {**data.get('dependencies', {}), **data.get('devDependencies', {})}
                if 'express' in deps: self.stats['frameworks_detected'].add('Express')
                if '@nestjs/core' in deps: self.stats['frameworks_detected'].add('NestJS')
                if 'fastify' in deps: self.stats['frameworks_detected'].add('Fastify')
                if '@prisma/client' in deps: self.stats['frameworks_detected'].add('Prisma ORM')
                if 'typeorm' in deps: self.stats['frameworks_detected'].add('TypeORM')
                if 'mongoose' in deps: self.stats['frameworks_detected'].add('Mongoose')
            except Exception:
                pass

        req_txt = self.root_dir / 'requirements.txt'
        pyproject = self.root_dir / 'pyproject.toml'
        if req_txt.exists() or pyproject.exists():
            content = ""
            if req_txt.exists():
                content += req_txt.read_text(encoding='utf-8', errors='ignore')
            if pyproject.exists():
                content += pyproject.read_text(encoding='utf-8', errors='ignore')
            if 'fastapi' in content.lower(): self.stats['frameworks_detected'].add('FastAPI')
            if 'django' in content.lower(): self.stats['frameworks_detected'].add('Django')
            if 'flask' in content.lower(): self.stats['frameworks_detected'].add('Flask')
            if 'sqlalchemy' in content.lower(): self.stats['frameworks_detected'].add('SQLAlchemy')

        go_mod = self.root_dir / 'go.mod'
        if go_mod.exists():
            content = go_mod.read_text(encoding='utf-8', errors='ignore')
            if 'gin-gonic/gin' in content: self.stats['frameworks_detected'].add('Gin')
            if 'gofiber/fiber' in content: self.stats['frameworks_detected'].add('Fiber')
            self.stats['frameworks_detected'].add('Go')

    def _scan_directory(self, current_dir: Path):
        for entry in current_dir.iterdir():
            if entry.is_dir():
                if entry.name not in IGNORED_DIRS and not entry.name.startswith('.'):
                    self._scan_directory(entry)
            elif entry.is_file():
                ext = entry.suffix.lower()
                if ext in BACKEND_EXTENSIONS:
                    self._scan_file(entry, BACKEND_EXTENSIONS[ext])

    def _scan_file(self, file_path: Path, lang: str):
        self.stats['files_scanned'] += 1
        try:
            content = file_path.read_text(encoding='utf-8', errors='replace')
        except Exception:
            return

        lines = content.splitlines()

        # Count routes
        route_patterns = [
            r'''(?i)(app|router)\.(get|post|put|delete|patch|options|head)\s*\(\s*['"]([^'"]+)['"]''',
            r'''(?i)@(Get|Post|Put|Delete|Patch)\s*\(\s*['"]?([^'"]*?)['"]?\s*\)''',
            r'''(?i)@(app|router)\.(get|post|put|delete|patch)\s*\(\s*['"]([^'"]+)['"]'''
        ]
        for rp in route_patterns:
            matches = re.findall(rp, content)
            self.stats['routes_found'] += len(matches)

        # Evaluate rules
        for rule in ARCH_RULES:
            if rule['languages'] and lang not in rule['languages']:
                continue

            # Multi-line match or per-line match
            pattern: re.Pattern = rule['pattern']
            if '\n' in pattern.pattern or 'async' in pattern.pattern:
                for match in pattern.finditer(content):
                    line_num = content[:match.start()].count('\n') + 1
                    snippet = match.group(0).strip().replace('\r', '')
                    if len(snippet) > 120:
                        snippet = snippet[:120] + '...'
                    self._record_finding(rule, file_path, line_num, snippet)
            else:
                for idx, line in enumerate(lines, 1):
                    if pattern.search(line):
                        # If rule requires checking context
                        if rule.get('check_context'):
                            has_guard = False
                            for ctx_pat in rule.get('context_missing', []):
                                if re.search(ctx_pat, content):
                                    has_guard = True
                                    break
                            if has_guard:
                                continue

                        self._record_finding(rule, file_path, idx, line.strip())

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
    md.append("# 🛡️ Antigravity Backend Architecture Audit Report\n")
    md.append(f"**Target:** `{results['target']}`  ")
    fw_str = ", ".join(results['frameworks']) if results['frameworks'] else "Generic / Native"
    md.append(f"**Detected Stacks:** `{fw_str}`  ")
    md.append(f"**Files Scanned:** {results['files_scanned']} | **Discovered Endpoints:** {results['routes_found']}  \n")

    summary = results['severity_summary']
    md.append("### 📊 Findings Severity Overview")
    md.append(f"- 🔴 **CRITICAL:** {summary.get('CRITICAL', 0)}")
    md.append(f"- 🟠 **HIGH:** {summary.get('HIGH', 0)}")
    md.append(f"- 🟡 **MEDIUM:** {summary.get('MEDIUM', 0)}")
    md.append(f"- ⚪ **LOW:** {summary.get('LOW', 0)}\n")

    if not results['findings']:
        md.append("> [!TIP]\n> **Excellent architecture health!** No architectural violations, dangerous bypasses, or unprotected endpoints detected.\n")
        return "\n".join(md)

    md.append("### 🔍 Detailed Audit Findings\n")
    for f in results['findings']:
        sev = f['severity']
        icon = "🔴" if sev == "CRITICAL" else ("🟠" if sev == "HIGH" else "🟡")
        file_path_unix = f['file'].replace('\\', '/')
        link = f"[{Path(f['file']).name}:{f['line']}](file:///{file_path_unix}#L{f['line']})"
        md.append(f"#### {icon} `[{f['id']}]` {f['title']}")
        md.append(f"- **Location:** {link}")
        md.append(f"- **Category:** `{f['category']}` | **Severity:** `{sev}`")
        md.append(f"- **Advice:** {f['message']}")
        md.append(f"```text\n{f['snippet']}\n```\n")

    return "\n".join(md)

def main():
    parser = argparse.ArgumentParser(description="Antigravity Senior Backend Architecture Analyzer")
    parser.add_argument('target', nargs='?', default='.', help="Target directory to analyze")
    parser.add_argument('--format', choices=['cli', 'markdown', 'json'], default='cli', help="Output format")
    parser.add_argument('--output', '-o', help="Output file path")
    parser.add_argument('--verbose', '-v', action='store_true', help="Verbose logging")

    args = parser.parse_args()
    analyzer = BackendArchitectureAnalyzer(args.target, verbose=args.verbose)
    results = analyzer.run()

    if args.format == 'json':
        output = json.dumps(results, indent=2)
    elif args.format == 'markdown':
        output = format_markdown(results)
    else:
        # CLI pretty print
        output_lines = [
            f"=== 🛡️ Backend Architecture Audit: {results['target']} ===",
            f"Frameworks: {', '.join(results['frameworks']) if results['frameworks'] else 'Not detected'}",
            f"Files Scanned: {results['files_scanned']} | Routes Found: {results['routes_found']}",
            f"Violations: Critical={results['severity_summary']['CRITICAL']}, High={results['severity_summary']['HIGH']}, Med={results['severity_summary']['MEDIUM']}, Low={results['severity_summary']['LOW']}",
            "=" * 55
        ]
        for f in results['findings']:
            output_lines.append(f"[{f['severity']}] {f['id']} - {f['title']}")
            output_lines.append(f"  {f['file']}:{f['line']}")
            output_lines.append(f"  Snippet: {f['snippet']}")
            output_lines.append(f"  Advice: {f['message']}\n")
        output = "\n".join(output_lines)

    if args.output:
        Path(args.output).write_text(output, encoding='utf-8')
        print(f"Audit report written to {args.output}")
    else:
        print(output)

if __name__ == '__main__':
    main()
