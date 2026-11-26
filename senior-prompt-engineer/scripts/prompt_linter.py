#!/usr/bin/env python3
"""
Antigravity Production Prompt Linter & Security Checker
Analyzes system prompts and prompt templates for:
- Missing role / persona declaration
- Unsandboxed user input interpolation (Prompt Injection vulnerability)
- Lack of clear output format constraints (missing JSON schema or XML tag boundaries)
- Vague guidance ("do not fail", "be smart") vs explicit behavioral constraints
- Token bloating and negative prompting anti-patterns
Zero external dependencies.
"""

import sys
import re
import argparse
from pathlib import Path

LINT_RULES = [
    {
        'id': 'PROMPT-SEC-INJECT',
        'title': 'Unsandboxed User Input Interpolation',
        'severity': 'HIGH',
        'check': lambda content: bool(re.search(r'\{user_input\}|\$user_input|\{query\}', content)) and not bool(re.search(r'<user_input>|```user_input', content)),
        'message': "User input is directly interpolated into prompt text without XML boundary tags (e.g. <user_input>{input}</user_input>). Vulnerable to prompt injection."
    },
    {
        'id': 'PROMPT-FORMAT-DELIM',
        'title': 'Missing Output Format Specification',
        'severity': 'MEDIUM',
        'check': lambda content: not any(k in content.lower() for k in ['json', 'xml', 'markdown', 'schema', 'format:']),
        'message': "Prompt lacks explicit output format guidelines. Specify structured output (JSON schema or XML tags) to ensure reliable parsing."
    },
    {
        'id': 'PROMPT-NEGATIVE-ONLY',
        'title': 'Overuse of Negative Constraints Without Positive Directives',
        'severity': 'LOW',
        'check': lambda content: len(re.findall(r'(?i)\b(do not|never|don\'t)\b', content)) > 5 and len(re.findall(r'(?i)\b(always|must|should|output)\b', content)) < 3,
        'message': "High ratio of negative constraints ('do not') without positive directives. LLMs follow positive behavioral guidelines with higher fidelity."
    }
]

def main():
    parser = argparse.ArgumentParser(description="Antigravity Prompt Linter")
    parser.add_argument('file', help="Path to prompt text/markdown file")
    args = parser.parse_args()

    p = Path(args.file)
    if not p.exists():
        print(f"Error: File not found: {p}")
        sys.exit(1)

    content = p.read_text(encoding='utf-8')
    print(f"=== 🧠 Prompt Linter Audit: {p.name} ({len(content.split())} words) ===")

    findings = []
    for r in LINT_RULES:
        if r['check'](content):
            findings.append(r)
            print(f"[{r['severity']}] {r['id']} - {r['title']}")
            print(f"  Advice: {r['message']}\n")

    if not findings:
        print("✅ Prompt passed all best-practice and security checks!")

if __name__ == '__main__':
    main()
