#!/usr/bin/env python3
"""
Antigravity Code Quality & Security Checker
Performs comprehensive static analysis on codebases, identifying security vulnerabilities,
lingering debug code, anti-patterns, error swallowing, and maintainability issues.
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

# Directories to ignore
IGNORED_DIRS = {
    '.git', '.svn', '.hg', 'node_modules', 'dist', 'build', 'out',
    '__pycache__', '.pytest_cache', '.mypy_cache', '.venv', 'venv',
    'env', '.next', '.nuxt', '.turbo', 'coverage', '.idea', '.vscode'
}

# File extensions to scan
SCANNABLE_EXTENSIONS = {
    '.py': 'python',
    '.js': 'javascript',
    '.jsx': 'javascript',
    '.ts': 'typescript',
    '.tsx': 'typescript',
    '.go': 'go',
    '.rs': 'rust',
    '.java': 'java',
    '.cs': 'csharp',
    '.php': 'php',
    '.rb': 'ruby',
    '.json': 'json',
    '.yaml': 'yaml',
    '.yml': 'yaml',
    '.env': 'config',
    '.sh': 'shell',
    '.bash': 'shell',
    '.ps1': 'powershell'
}

# Rule definitions
RULES = [
    # --- Security: Hardcoded Secrets & Credentials ---
    {
        'id': 'SEC-001',
        'title': 'Potential Hardcoded Secret / API Key',
        'severity': 'CRITICAL',
        'category': 'Security',
        'pattern': re.compile(
            r'''(?i)(api[_-]?key|secret[_-]?key|auth[_-]?token|access[_-]?token|private[_-]?key|password|passwd|db[_-]?password)\s*[:=]\s*['"][a-zA-Z0-9_\-\.]{12,}['"]'''
        ),
        'message': 'Potential hardcoded credential or secret detected. Store secrets in environment variables or a secret vault.',
        'languages': None  # all
    },
    {
        'id': 'SEC-002',
        'title': 'Private Key Header',
        'severity': 'CRITICAL',
        'category': 'Security',
        'pattern': re.compile(r'-----BEGIN (RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----'),
        'message': 'Private key block found in code. Never commit private keys to source control.',
        'languages': None
    },
    # --- Security: Dangerous Execution & Injection ---
    {
        'id': 'SEC-003',
        'title': 'Unsafe Dynamic Code Execution (eval / Function)',
        'severity': 'CRITICAL',
        'category': 'Security',
        'pattern': re.compile(r'\b(eval\s*\(|exec\s*\(|new\s+Function\s*\()'),
        'message': 'Unsafe dynamic evaluation can lead to arbitrary code execution / RCE. Avoid eval/exec or strictly sanitize input.',
        'languages': ['python', 'javascript', 'typescript', 'php']
    },
    {
        'id': 'SEC-004',
        'title': 'Potential SQL Injection via String Formatting',
        'severity': 'HIGH',
        'category': 'Security',
        'pattern': re.compile(
            r'''(?i)\.(execute|raw|query)\s*\(\s*(f['"]|['"].*?(%s|\{\}).*?['"]\s*%|['"].*?['"]\s*\+\s*[a-zA-Z_])'''
        ),
        'message': 'SQL query built with string interpolation or concatenation. Use parameterized queries or ORM binds.',
        'languages': ['python', 'javascript', 'typescript', 'go', 'java']
    },
    {
        'id': 'SEC-005',
        'title': 'Disabled TLS / SSL Certificate Verification',
        'severity': 'HIGH',
        'category': 'Security',
        'pattern': re.compile(r'(verify\s*=\s*False|rejectUnauthorized\s*:\s*false|InsecureSkipVerify\s*:\s*true)'),
        'message': 'TLS certificate verification is disabled, exposing network traffic to man-in-the-middle (MITM) attacks.',
        'languages': None
    },
    {
        'id': 'SEC-006',
        'title': 'Unsafe DOM InnerHTML / XSS Risk',
        'severity': 'HIGH',
        'category': 'Security',
        'pattern': re.compile(r'(\.innerHTML\s*=|dangerouslySetInnerHTML\s*=)'),
        'message': 'Direct assignment to innerHTML or dangerouslySetInnerHTML invites Cross-Site Scripting (XSS). Use textContent or sanitize with DOMPurify.',
        'languages': ['javascript', 'typescript']
    },
    {
        'id': 'SEC-007',
        'title': 'Unsafe Subprocess Execution with Shell=True',
        'severity': 'HIGH',
        'category': 'Security',
        'pattern': re.compile(r'subprocess\.(Popen|run|call|check_output)\s*\(.*shell\s*=\s*True'),
        'message': 'subprocess with shell=True is susceptible to command injection if arguments contain untrusted inputs.',
        'languages': ['python']
    },
    # --- Code Hygiene: Lingering Debug Code ---
    {
        'id': 'HYG-001',
        'title': 'Lingering Debugger Statement',
        'severity': 'MEDIUM',
        'category': 'Hygiene',
        'pattern': re.compile(r'\b(debugger;|breakpoint\(\)|pdb\.set_trace\(\))'),
        'message': 'Debugger statement left in source code. Remove before merging to production.',
        'languages': ['python', 'javascript', 'typescript']
    },
    {
        'id': 'HYG-002',
        'title': 'Lingering Console Logging / Print Debug',
        'severity': 'LOW',
        'category': 'Hygiene',
        'pattern': re.compile(r'^\s*(console\.(log|debug|dir)\(|print\s*\()'),
        'message': 'Console/print debug statements found. Use structured logging or remove verbose printouts.',
        'languages': ['python', 'javascript', 'typescript']
    },
    # --- Error Handling: Silent Swallowing ---
    {
        'id': 'ERR-001',
        'title': 'Silent Exception Swallowing',
        'severity': 'HIGH',
        'category': 'Reliability',
        'pattern': re.compile(r'(except(\s+Exception)?\s*:\s*(pass|return None|return)\b|\.catch\s*\(\s*(?:err|_)?\s*=>\s*\{\s*\}\s*\))'),
        'message': 'Catch block silently swallows exceptions without logging or handling. Can mask critical bugs.',
        'languages': ['python', 'javascript', 'typescript']
    },
    # --- Code Quality: Unresolved Markers ---
    {
        'id': 'QUAL-001',
        'title': 'Unresolved TODO / FIXME / HACK',
        'severity': 'LOW',
        'category': 'Quality',
        'pattern': re.compile(r'\b(TODO|FIXME|HACK|XXX)\b\s*[:\-]?(.*)', re.IGNORECASE),
        'message': 'Unresolved task marker found. Verify if technical debt should be addressed or tracked in an issue.',
        'languages': None
    }
]

class CodeQualityChecker:
    """Performs static checks across files and directories."""

    def __init__(self, target_path: str, max_file_lines: int = 500, max_nesting_depth: int = 4, verbose: bool = False):
        self.target_path = Path(target_path).resolve()
        self.max_file_lines = max_file_lines
        self.max_nesting_depth = max_nesting_depth
        self.verbose = verbose
        self.findings: List[Dict[str, Any]] = []
        self.stats = {
            'scanned_files': 0,
            'total_lines': 0,
            'findings_by_severity': {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
        }

    def run(self) -> Dict[str, Any]:
        """Execute checks on target path."""
        if not self.target_path.exists():
            raise FileNotFoundError(f"Target path not found: {self.target_path}")

        if self.target_path.is_file():
            self._scan_file(self.target_path)
        else:
            self._scan_directory(self.target_path)

        return self.get_summary()

    def _scan_directory(self, directory: Path):
        for root, dirs, files in os.walk(directory):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS and not d.startswith('.')]
            
            for file in files:
                file_path = Path(root) / file
                ext = file_path.suffix.lower()
                if ext in SCANNABLE_EXTENSIONS:
                    self._scan_file(file_path)

    def _scan_file(self, file_path: Path):
        ext = file_path.suffix.lower()
        lang = SCANNABLE_EXTENSIONS.get(ext)
        if not lang:
            return

        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        except Exception as e:
            if self.verbose:
                print(f"[WARN] Failed to read {file_path}: {e}", file=sys.stderr)
            return

        self.stats['scanned_files'] += 1
        num_lines = len(lines)
        self.stats['total_lines'] += num_lines

        # Metric Check: Oversized File
        if num_lines > self.max_file_lines:
            self._record_finding(
                rule_id='MET-001',
                title='File Exceeds Recommended Length',
                severity='MEDIUM',
                category='Maintainability',
                file_path=file_path,
                line_no=1,
                line_text=f"Total lines: {num_lines}",
                message=f"File has {num_lines} lines (exceeds {self.max_file_lines} line threshold). Consider decomposing into smaller modular units."
            )

        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith('#') or stripped.startswith('//') or stripped.startswith('/*'):
                if any(kw in stripped for kw in ['TODO', 'FIXME', 'HACK', 'XXX']):
                    for rule in RULES:
                        if rule['id'] == 'QUAL-001':
                            m = rule['pattern'].search(line)
                            if m:
                                self._record_finding(
                                    rule_id=rule['id'],
                                    title=rule['title'],
                                    severity=rule['severity'],
                                    category=rule['category'],
                                    file_path=file_path,
                                    line_no=idx,
                                    line_text=stripped,
                                    message=f"{rule['message']} Note: '{m.group(0).strip()}'"
                                )
                continue

            for rule in RULES:
                if rule['id'] == 'QUAL-001':
                    continue
                if rule['languages'] and lang not in rule['languages']:
                    continue

                if rule['pattern'].search(line):
                    self._record_finding(
                        rule_id=rule['id'],
                        title=rule['title'],
                        severity=rule['severity'],
                        category=rule['category'],
                        file_path=file_path,
                        line_no=idx,
                        line_text=stripped[:120],
                        message=rule['message']
                    )

            # Metric Check: Deep indentation / nesting
            leading_spaces = len(line) - len(line.lstrip(' '))
            leading_tabs = len(line) - len(line.lstrip('\t'))
            depth = (leading_spaces // 4) + leading_tabs
            if depth > self.max_nesting_depth and not stripped.startswith('}'):
                if idx % 10 == 0:
                    self._record_finding(
                        rule_id='MET-002',
                        title='Excessive Indentation / Deep Nesting',
                        severity='LOW',
                        category='Maintainability',
                        file_path=file_path,
                        line_no=idx,
                        line_text=stripped[:80],
                        message=f"Nesting level is {depth} (threshold: {self.max_nesting_depth}). Deeply nested logic increases cognitive load; consider guard clauses or helper extraction."
                    )

    def _record_finding(self, rule_id: str, title: str, severity: str, category: str,
                        file_path: Path, line_no: int, line_text: str, message: str):
        finding = {
            'id': rule_id,
            'title': title,
            'severity': severity,
            'category': category,
            'file': str(file_path).replace('\\', '/'),
            'line': line_no,
            'snippet': line_text,
            'message': message
        }
        self.findings.append(finding)
        if severity in self.stats['findings_by_severity']:
            self.stats['findings_by_severity'][severity] += 1

    def get_summary(self) -> Dict[str, Any]:
        return {
            'target': str(self.target_path).replace('\\', '/'),
            'stats': self.stats,
            'total_findings': len(self.findings),
            'findings': self.findings
        }

    def format_markdown(self) -> str:
        s = self.get_summary()
        stats = s['stats']
        lines = [
            "# 🛡️ Code Quality & Security Audit Report",
            "",
            f"**Target:** `{s['target']}`  ",
            f"**Scanned Files:** {stats['scanned_files']} | **Total Lines:** {stats['total_lines']}  ",
            f"**Issues Found:** {s['total_findings']}  ",
            f"- 🚨 **Critical:** {stats['findings_by_severity']['CRITICAL']}",
            f"- ⚠️ **High:** {stats['findings_by_severity']['HIGH']}",
            f"- 🟡 **Medium:** {stats['findings_by_severity']['MEDIUM']}",
            f"- ℹ️ **Low:** {stats['findings_by_severity']['LOW']}",
            "",
            "---",
            ""
        ]

        if not self.findings:
            lines.append("🎉 **No code quality or security issues detected! Outstanding job!**")
            return "\n".join(lines)

        lines.append("## Detailed Findings")
        lines.append("")

        for f in self.findings:
            sev_badge = {
                'CRITICAL': '🚨 `CRITICAL`',
                'HIGH': '⚠️ `HIGH`',
                'MEDIUM': '🟡 `MEDIUM`',
                'LOW': 'ℹ️ `LOW`'
            }.get(f['severity'], f['severity'])

            file_link = f"[{Path(f['file']).name}:{f['line']}](file:///{f['file']}#L{f['line']})"
            lines.append(f"### {sev_badge} [{f['id']}] {f['title']}")
            lines.append(f"- **Location:** {file_link}")
            lines.append(f"- **Category:** `{f['category']}`")
            lines.append(f"- **Description:** {f['message']}")
            lines.append(f"```text\n{f['snippet']}\n```")
            lines.append("")

        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Antigravity Code Quality & Security Checker")
    parser.add_argument('target', nargs='?', default='.', help='Target file or directory (default: current directory)')
    parser.add_argument('--max-lines', type=int, default=500, help='Max lines per file before triggering warning')
    parser.add_argument('--max-nesting', type=int, default=4, help='Max indentation depth before triggering warning')
    parser.add_argument('--format', choices=['text', 'json', 'markdown'], default='text', help='Output format')
    parser.add_argument('--output', '-o', help='Output destination file')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose logging')

    args = parser.parse_args()

    checker = CodeQualityChecker(
        target_path=args.target,
        max_file_lines=args.max_lines,
        max_nesting_depth=args.max_nesting,
        verbose=args.verbose
    )

    try:
        results = checker.run()
    except Exception as e:
        print(f"Error executing scan: {e}", file=sys.stderr)
        sys.exit(1)

    if args.format == 'json':
        output_str = json.dumps(results, indent=2)
    elif args.format == 'markdown':
        output_str = checker.format_markdown()
    else:
        output_str = f"\n=== Code Quality & Security Scan: {results['target']} ===\n"
        output_str += f"Files Scanned: {results['stats']['scanned_files']} | Total Lines: {results['stats']['total_lines']}\n"
        output_str += f"Critical: {results['stats']['findings_by_severity']['CRITICAL']} | High: {results['stats']['findings_by_severity']['HIGH']} | Medium: {results['stats']['findings_by_severity']['MEDIUM']} | Low: {results['stats']['findings_by_severity']['LOW']}\n"
        output_str += "=" * 55 + "\n"

        for f in results['findings']:
            output_str += f"\n[{f['severity']}] {f['id']} - {f['title']}\n"
            output_str += f"  File: {f['file']}:{f['line']}\n"
            output_str += f"  Snippet: {f['snippet']}\n"
            output_str += f"  Guidance: {f['message']}\n"

    if args.output:
        Path(args.output).write_text(output_str, encoding='utf-8')
        print(f"Report written to {args.output}")
    else:
        print(output_str)


if __name__ == '__main__':
    main()
