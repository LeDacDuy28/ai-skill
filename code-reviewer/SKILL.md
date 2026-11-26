---
name: code-reviewer
description: >-
  Comprehensive code review skill for pull requests, git diffs, commits, and full codebases across TypeScript, JavaScript, Python, Go, Rust, Java, and C#. Performs automated code quality audits, security scanning (secrets, SQLi, XSS, OWASP), risk assessment, PR churn analysis, and review report generation with Antigravity-native clickable links and diff remediations. Use when reviewing pull requests, auditing code quality, analyzing git diffs, checking security vulnerabilities, or conducting pre-merge reviews.
---

# Code Reviewer Skill for Antigravity IDE

A rigorous, production-grade code review toolkit tailored for the Antigravity IDE. Combines automated static scanning, git diff churn analysis, and architectural review frameworks to deliver actionable, empathetic, and security-hardened code reviews.

---

## 1. Automated Review Tools & Scripts

This skill bundles three zero-dependency Python tools located in `scripts/`:

### 1.1 PR & Diff Analyzer (`scripts/pr_analyzer.py`)
Analyzes git working tree, branch diffs, or patch files. Calculates risk score, churn metrics, and identifies touched sensitive modules (auth, migrations, configs, CI/CD).
```bash
# Analyze current uncommitted/staged working tree changes
python ~/.gemini/config/skills/code-reviewer/scripts/pr_analyzer.py .

# Compare current branch against main/master
python ~/.gemini/config/skills/code-reviewer/scripts/pr_analyzer.py . --base origin/main

# Output as markdown
python ~/.gemini/config/skills/code-reviewer/scripts/pr_analyzer.py . --format markdown
```

### 1.2 Code Quality & Security Checker (`scripts/code_quality_checker.py`)
Scans target files/directories for hardcoded secrets, injection vectors, unsafe `eval()`, unhandled promise rejections, silent exception swallowing (`except: pass`), and code hygiene issues.
```bash
# Scan entire project
python ~/.gemini/config/skills/code-reviewer/scripts/code_quality_checker.py .

# Scan specific directory or file with markdown output
python ~/.gemini/config/skills/code-reviewer/scripts/code_quality_checker.py ./src --format markdown
```

### 1.3 Integrated Review Report Generator (`scripts/review_report_generator.py`)
Merges static analysis findings and diff intelligence into a complete, publication-ready Antigravity Markdown report.
```bash
python ~/.gemini/config/skills/code-reviewer/scripts/review_report_generator.py . --output review_report.md
```

---

## 2. In-Depth Reference Guides

Consult these reference documents in `references/` for domain-specific checks:

- [Code Review Checklist](./references/code_review_checklist.md): 10-dimension review framework covering Architecture, Security (OWASP), Performance, Concurrency, Error Handling, Testing, and Backward Compatibility.
- [Coding Standards](./references/coding_standards.md): Idiomatic standards for TypeScript/JavaScript, Python, Go, and RESTful APIs.
- [Common Anti-Patterns](./references/common_antipatterns.md): Real-world anti-patterns (N+1 queries, race conditions, silent error swallowing, memory leaks, boolean traps) with before-and-after remediations.

---

## 3. Antigravity Review Workflow

When asked to review code, PRs, or diffs in Antigravity, follow this systematic procedure:

### Phase 1: Context & Diff Gathering
1. Determine the scope of changes:
   - For working tree changes: run `git status` and `git diff HEAD`.
   - For branch/PR reviews: run `git diff <base_branch>...HEAD` or inspect modified files.
2. Note modified file paths and check if sensitive components are touched (auth, database schemas, configs, CI/CD).

### Phase 2: Automated Scans
1. Run `python <skill_path>/scripts/pr_analyzer.py .` to gauge size, test-to-code ratio, and risk tier.
2. Run `python <skill_path>/scripts/code_quality_checker.py <target>` to catch low-hanging security risks, leftover debuggers, and error swallowing.

### Phase 3: Deep Architectural & Logic Review
1. Use `read_file` to inspect the full context of modified files, not just isolated diff hunks.
2. Cross-reference against [Code Review Checklist](./references/code_review_checklist.md):
   - **Correctness:** Does the code solve the actual requirements and handle edge cases (null, empty, negative, timeouts)?
   - **Security:** Are inputs validated at the boundaries? Are queries parameterized?
   - **Performance:** Are there unnecessary re-renders, N+1 queries, or unbounded caches?
   - **Tests:** Are new branches accompanied by unit or integration tests?

### Phase 4: Constructing the Antigravity Review Report
Structure the review using Antigravity conventions:
1. **Clear Verdict:**
   - 🟢 `APPROVED (LGTM)`: Clean changeset, well-tested.
   - 🟡 `APPROVED WITH COMMENTS`: Minor nits or maintainability suggestions.
   - 🟠 `CONDITIONAL APPROVAL`: Needs resolution on specific high-priority concerns.
   - 🔴 `CHANGES REQUESTED`: Blocker issues detected (security flaw, data corruption, broken tests).
2. **Clickable File Links:** Every reference to code MUST use clickable markdown links with line numbers:
   - Format: `[filename.ts:42](file:///absolute/path/to/filename.ts#L42)`
3. **Antigravity Callouts:** Highlight risks using GitHub-style alerts:
   - `> [!CAUTION]` for security blockers or data loss risks.
   - `> [!WARNING]` for performance or architectural regressions.
   - `> [!TIP]` for optimization or cleaner patterns.
4. **Concrete Diff Snippets:** Provide ready-to-use diffs showing exactly how to fix the issue:
   ```diff
   - const result = db.query(`SELECT * FROM users WHERE id = '${id}'`);
   + const result = db.query('SELECT * FROM users WHERE id = $1', [id]);
   ```

### Phase 5: Actionable Remediation
Offer to autonomously fix verified issues using `edit_file` upon user confirmation.
