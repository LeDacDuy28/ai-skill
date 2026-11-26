#!/usr/bin/env python3
"""
Antigravity PR & Diff Analyzer
Analyzes git diffs, pull request branches, and uncommitted changes.
Calculates churn metrics, test-to-code ratio, risk scoring, and detects high-impact file modifications.
Uses standard library only.
"""

import os
import sys
import re
import json
import argparse
import subprocess
from pathlib import Path
from typing import Dict, List, Any, Optional

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Classification patterns
CRITICAL_PATTERNS = [
    (re.compile(r'(?i)(auth|token|jwt|session|login|secret|credential|crypto|permission)'), 'Security / Auth'),
    (re.compile(r'(?i)(migration|schema|\.sql|alembic|prisma)'), 'Database / Migration'),
    (re.compile(r'(?i)(\.env|docker-compose|dockerfile|k8s|helm|terraform|\.tf)'), 'Infrastructure / Config'),
    (re.compile(r'(?i)(\.github/workflows|\.gitlab-ci|jenkinsfile|ci\.ya?ml)'), 'CI/CD Pipeline'),
    (re.compile(r'(?i)(package\.json|package-lock\.json|yarn\.lock|pnpm-lock\.yaml|requirements\.txt|poetry\.lock|go\.mod|cargo\.toml)'), 'Dependencies')
]

TEST_PATTERNS = [
    re.compile(r'(?i)(test|spec|__tests__|testing|\.test\.|\.spec\.)')
]

DOC_PATTERNS = [
    re.compile(r'(?i)(\.md|\.rst|\.txt|docs?/|license|readme)')
]


class PRAnalyzer:
    """Analyzes git diffs and branch changes."""

    def __init__(self, repo_path: str = '.', base_ref: Optional[str] = None, diff_file: Optional[str] = None):
        self.repo_path = Path(repo_path).resolve()
        self.base_ref = base_ref
        self.diff_file = Path(diff_file).resolve() if diff_file else None

        self.files_changed: List[Dict[str, Any]] = []
        self.metrics = {
            'total_files': 0,
            'additions': 0,
            'deletions': 0,
            'net_churn': 0,
            'test_additions': 0,
            'test_deletions': 0,
            'source_additions': 0,
            'source_deletions': 0,
            'test_to_code_ratio': 0.0,
            'risk_score': 0,
            'risk_level': 'LOW',
            'critical_files_touched': [],
            'warnings': []
        }

    def run(self) -> Dict[str, Any]:
        """Execute diff extraction and analysis."""
        diff_text = self._get_diff_content()
        self._parse_diff(diff_text)
        self._calculate_metrics()
        return self.get_summary()

    def _run_git(self, args: List[str]) -> str:
        try:
            res = subprocess.run(
                ['git'] + args,
                cwd=str(self.repo_path),
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='ignore',
                check=True
            )
            return res.stdout
        except subprocess.CalledProcessError as e:
            return ""

    def _get_diff_content(self) -> str:
        if self.diff_file and self.diff_file.exists():
            return self.diff_file.read_text(encoding='utf-8', errors='ignore')

        # Check if in a git repository
        if not (self.repo_path / '.git').exists():
            # Try to see if parent is git
            is_git = self._run_git(['rev-parse', '--is-inside-work-tree']).strip() == 'true'
            if not is_git:
                return ""

        if self.base_ref:
            # Diff against base branch or commit (e.g., origin/main...HEAD)
            diff = self._run_git(['diff', f'{self.base_ref}...HEAD'])
            if not diff:
                diff = self._run_git(['diff', self.base_ref])
            return diff
        else:
            # First check staged changes
            staged = self._run_git(['diff', '--cached'])
            # Then uncommitted working directory changes
            unstaged = self._run_git(['diff'])
            combined = staged + "\n" + unstaged
            if combined.strip():
                return combined
            # If nothing modified, check the last commit
            return self._run_git(['diff', 'HEAD~1...HEAD'])

    def _parse_diff(self, diff_text: str):
        if not diff_text.strip():
            return

        current_file = None
        current_additions = 0
        current_deletions = 0
        file_chunks = diff_text.split('diff --git ')

        for chunk in file_chunks:
            if not chunk.strip():
                continue

            lines = chunk.splitlines()
            first_line = lines[0]
            # Match "a/path b/path"
            match = re.match(r'a/(.*?)\s+b/(.*)', first_line)
            if match:
                file_path = match.group(2)
            else:
                continue

            adds = 0
            dels = 0
            for line in lines[1:]:
                if line.startswith('+++') or line.startswith('---'):
                    continue
                if line.startswith('+'):
                    adds += 1
                elif line.startswith('-'):
                    dels += 1

            # Classify file
            is_test = any(p.search(file_path) for p in TEST_PATTERNS)
            is_doc = any(p.search(file_path) for p in DOC_PATTERNS)
            
            critical_categories = []
            for pat, cat_name in CRITICAL_PATTERNS:
                if pat.search(file_path):
                    critical_categories.append(cat_name)

            file_info = {
                'file': file_path,
                'additions': adds,
                'deletions': dels,
                'total_churn': adds + dels,
                'is_test': is_test,
                'is_doc': is_doc,
                'categories': critical_categories
            }
            self.files_changed.append(file_info)

    def _calculate_metrics(self):
        m = self.metrics
        m['total_files'] = len(self.files_changed)

        for f in self.files_changed:
            m['additions'] += f['additions']
            m['deletions'] += f['deletions']
            
            if f['is_test']:
                m['test_additions'] += f['additions']
                m['test_deletions'] += f['deletions']
            elif not f['is_doc']:
                m['source_additions'] += f['additions']
                m['source_deletions'] += f['deletions']

            if f['categories']:
                for cat in f['categories']:
                    entry = {'file': f['file'], 'category': cat, 'churn': f['total_churn']}
                    if entry not in m['critical_files_touched']:
                        m['critical_files_touched'].append(entry)

        m['net_churn'] = m['additions'] + m['deletions']

        # Test ratio
        if m['source_additions'] > 0:
            m['test_to_code_ratio'] = round(m['test_additions'] / m['source_additions'], 2)
        elif m['test_additions'] > 0:
            m['test_to_code_ratio'] = 1.0
        else:
            m['test_to_code_ratio'] = 0.0

        # Calculate Risk Score (0 - 100)
        risk = 0

        # Volume risk
        if m['net_churn'] > 1200:
            risk += 35
            m['warnings'].append(f"Very large PR ({m['net_churn']} lines changed). Massive changes have 4x higher defect escape rate. Consider breaking into smaller PRs.")
        elif m['net_churn'] > 600:
            risk += 20
            m['warnings'].append(f"Substantial PR size ({m['net_churn']} lines changed). Allocate extra time for thorough review.")
        elif m['net_churn'] > 250:
            risk += 10

        # Critical components touched
        critical_count = len(m['critical_files_touched'])
        if critical_count > 0:
            risk += min(critical_count * 12, 35)
            categories = {c['category'] for c in m['critical_files_touched']}
            m['warnings'].append(f"Touches high-sensitivity domains: {', '.join(sorted(categories))}.")

        # Missing test coverage warning
        if m['source_additions'] > 60 and m['test_additions'] == 0:
            risk += 25
            m['warnings'].append(f"Zero tests added for {m['source_additions']} lines of new source code! High risk of regression.")
        elif m['source_additions'] > 100 and m['test_to_code_ratio'] < 0.2:
            risk += 15
            m['warnings'].append(f"Low test-to-code ratio ({m['test_to_code_ratio']}). Expected at least 0.4 test ratio for production services.")

        # File count risk
        if m['total_files'] > 20:
            risk += 15
            m['warnings'].append(f"Changes span {m['total_files']} files, increasing coupling and merge conflict risk.")

        m['risk_score'] = min(risk, 100)

        if m['risk_score'] >= 65:
            m['risk_level'] = 'CRITICAL'
        elif m['risk_score'] >= 45:
            m['risk_level'] = 'HIGH'
        elif m['risk_score'] >= 25:
            m['risk_level'] = 'MEDIUM'
        else:
            m['risk_level'] = 'LOW'

    def get_summary(self) -> Dict[str, Any]:
        return {
            'repo': str(self.repo_path).replace('\\', '/'),
            'metrics': self.metrics,
            'files': self.files_changed
        }

    def format_markdown(self) -> str:
        s = self.get_summary()
        m = s['metrics']

        badge = {
            'CRITICAL': '🔴 `CRITICAL RISK`',
            'HIGH': '🟠 `HIGH RISK`',
            'MEDIUM': '🟡 `MEDIUM RISK`',
            'LOW': '🟢 `LOW RISK`'
        }.get(m['risk_level'], m['risk_level'])

        lines = [
            "# 🔍 Pull Request & Diff Analysis",
            "",
            f"**Repository:** `{s['repo']}`  ",
            f"**Overall Assessment:** {badge} (Score: **{m['risk_score']}/100**)  ",
            "",
            "## 📊 Diff Overview",
            "",
            f"| Metric | Value |",
            f"| :--- | :--- |",
            f"| **Files Changed** | `{m['total_files']}` files |",
            f"| **Lines Added** | `+{m['additions']}` lines |",
            f"| **Lines Deleted** | `-{m['deletions']}` lines |",
            f"| **Net Churn** | `{m['net_churn']}` lines |",
            f"| **Source Code Added** | `+{m['source_additions']}` lines |",
            f"| **Tests Added** | `+{m['test_additions']}` lines |",
            f"| **Test-to-Code Ratio** | `{m['test_to_code_ratio']}` |",
            ""
        ]

        if m['warnings']:
            lines.append("## ⚠️ Key Reviewer Warnings")
            lines.append("")
            for w in m['warnings']:
                lines.append(f"> [!WARNING]\n> {w}\n")

        if m['critical_files_touched']:
            lines.append("## 🚨 Sensitive Areas Touched")
            lines.append("")
            lines.append("| File | Category | Churn |")
            lines.append("| :--- | :--- | :--- |")
            for c in m['critical_files_touched']:
                p = Path(s['repo']) / c['file']
                link = f"[{c['file']}](file:///{str(p).replace('\\', '/')})"
                lines.append(f"| {link} | `{c['category']}` | `±{c['churn']}` |")
            lines.append("")

        if self.files_changed:
            lines.append("## 📁 File Breakdown")
            lines.append("")
            lines.append("| Status | File | Changes | Nature |")
            lines.append("| :--- | :--- | :--- | :--- |")
            for f in self.files_changed:
                p = Path(s['repo']) / f['file']
                link = f"[{f['file']}](file:///{str(p).replace('\\', '/')})"
                nature = "Test" if f['is_test'] else ("Doc" if f['is_doc'] else "Source")
                lines.append(f"| 📝 | {link} | `+{f['additions']} / -{f['deletions']}` | `{nature}` |")
            lines.append("")

        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Antigravity PR & Diff Analyzer")
    parser.add_argument('repo', nargs='?', default='.', help='Repository directory path')
    parser.add_argument('--base', help='Base branch/commit to diff against (e.g. main, master, HEAD~1)')
    parser.add_argument('--diff-file', help='Path to an existing .diff or .patch file')
    parser.add_argument('--format', choices=['text', 'json', 'markdown'], default='text', help='Output format')
    parser.add_argument('--output', '-o', help='Destination output file')

    args = parser.parse_args()

    analyzer = PRAnalyzer(
        repo_path=args.repo,
        base_ref=args.base,
        diff_file=args.diff_file
    )

    results = analyzer.run()

    if args.format == 'json':
        output_str = json.dumps(results, indent=2)
    elif args.format == 'markdown':
        output_str = analyzer.format_markdown()
    else:
        m = results['metrics']
        output_str = f"\n=== PR & Diff Analysis: {results['repo']} ===\n"
        output_str += f"Risk Level: {m['risk_level']} (Score: {m['risk_score']}/100)\n"
        output_str += f"Files Changed: {m['total_files']} | Added: +{m['additions']} | Deleted: -{m['deletions']}\n"
        output_str += f"Source Added: +{m['source_additions']} | Tests Added: +{m['test_additions']} | Test Ratio: {m['test_to_code_ratio']}\n"
        output_str += "=" * 55 + "\n"

        if m['warnings']:
            output_str += "\nWarnings:\n"
            for w in m['warnings']:
                output_str += f"  - [!] {w}\n"

        if m['critical_files_touched']:
            output_str += "\nSensitive Areas:\n"
            for c in m['critical_files_touched']:
                output_str += f"  - [{c['category']}] {c['file']} (±{c['churn']})\n"

    if args.output:
        Path(args.output).write_text(output_str, encoding='utf-8')
        print(f"Report written to {args.output}")
    else:
        print(output_str)


if __name__ == '__main__':
    main()
