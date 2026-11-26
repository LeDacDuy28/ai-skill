#!/usr/bin/env python3
"""
Antigravity Python Project Doctor & Modernization Auditor
Scans Python projects for modern Python 3.12-3.15 idioms, async anti-patterns,
Clean Code hygiene, tooling readiness (uv, ruff, ty, pyproject.toml), and typing.
Standard library only for zero-dependency execution.
"""

import argparse
import ast
import json
import re
import sys
import tomllib
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

IGNORED_DIRS = {
    '.git',
    '.venv',
    'venv',
    'env',
    '__pycache__',
    '.pytest_cache',
    '.mypy_cache',
    '.ruff_cache',
    '.ty_cache',
    '.tox',
    '.nox',
    '.eggs',
    'node_modules',
    'dist',
    'build',
}

LEGACY_TYPING_NAMES = {
    'List',
    'Dict',
    'Set',
    'FrozenSet',
    'Tuple',
    'Type',
    'Optional',
    'Union',
}

REQUESTS_METHODS = {
    'get',
    'post',
    'put',
    'delete',
    'patch',
    'head',
    'options',
    'request',
}

URLLIB_FUNCS = {'urlopen', 'urlretrieve'}

SUBPROCESS_FUNCS = {'run', 'call', 'check_call', 'check_output', 'Popen'}

SEVERITY_RANK = {'LOW': 1, 'MEDIUM': 2, 'HIGH': 3}


class _CodeAuditor(ast.NodeVisitor):
    """AST visitor auditing a single Python file for typing, async, and Clean Code issues."""

    def __init__(self, file_path: Path) -> None:
        self.file_path = str(file_path)
        self.findings: list[dict[str, Any]] = []
        self.async_functions = 0
        self.in_async = False

        self.asyncio_aliases: set[str] = {'asyncio'}
        self.gather_names: set[str] = set()
        self.time_aliases: set[str] = {'time'}
        self.sleep_names: set[str] = set()
        self.requests_aliases: set[str] = {'requests'}
        self.subprocess_aliases: set[str] = {'subprocess'}
        self.subprocess_func_names: set[str] = set()
        self.urllib_aliases: set[str] = {'urllib'}
        self.urllib_request_aliases: set[str] = set()
        self.urllib_func_names: set[str] = set()

    def _add_finding(
        self,
        *,
        category: str,
        severity: str,
        title: str,
        message: str,
        line: int,
    ) -> None:
        self.findings.append({
            'category': category,
            'severity': severity,
            'title': title,
            'message': message,
            'file': self.file_path,
            'line': line,
        })

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            bound = alias.asname or alias.name.split('.')[0]
            if alias.name == 'asyncio':
                self.asyncio_aliases.add(bound)
            elif alias.name == 'time':
                self.time_aliases.add(bound)
            elif alias.name == 'requests':
                self.requests_aliases.add(bound)
            elif alias.name == 'subprocess':
                self.subprocess_aliases.add(bound)
            elif alias.name == 'urllib':
                self.urllib_aliases.add(bound)
            elif alias.name == 'urllib.request' and alias.asname:
                self.urllib_request_aliases.add(alias.asname)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if any(alias.name == '*' for alias in node.names):
            self._add_finding(
                category='CleanCode',
                severity='MEDIUM',
                title='Wildcard Import (Clean Code P1)',
                message=(
                    "Avoid wildcard imports ('from ... import *'). "
                    "Import explicit symbols instead (Ruff F403/F405)."
                ),
                line=node.lineno,
            )

        if node.module == 'typing' and any(
            alias.name in LEGACY_TYPING_NAMES for alias in node.names
        ):
            self._add_finding(
                category='Typing',
                severity='LOW',
                title='Legacy Typing Annotations',
                message=(
                    "Legacy 'typing' imports detected. In Python 3.10+, use built-in "
                    "generics (list[T], dict[K, V]) and union syntax (T | None)."
                ),
                line=node.lineno,
            )

        for alias in node.names:
            if alias.name == '*':
                continue
            bound = alias.asname or alias.name
            if node.module == 'asyncio' and alias.name == 'gather':
                self.gather_names.add(bound)
            elif node.module == 'time' and alias.name == 'sleep':
                self.sleep_names.add(bound)
            elif node.module == 'subprocess' and alias.name in SUBPROCESS_FUNCS:
                self.subprocess_func_names.add(bound)
            elif node.module == 'urllib' and alias.name == 'request':
                self.urllib_request_aliases.add(bound)
            elif node.module == 'urllib.request' and alias.name in URLLIB_FUNCS:
                self.urllib_func_names.add(bound)

        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> None:
        if (
            isinstance(node.value, ast.Name)
            and node.value.id == 'typing'
            and node.attr in LEGACY_TYPING_NAMES
        ):
            self._add_finding(
                category='Typing',
                severity='LOW',
                title='Legacy Typing Annotations',
                message=(
                    "Legacy 'typing' attribute detected. In Python 3.10+, use built-in "
                    "generics (list[T], dict[K, V]) and union syntax (T | None)."
                ),
                line=node.lineno,
            )
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self.async_functions += 1
        previous_in_async = self.in_async
        self.in_async = True
        self.generic_visit(node)
        self.in_async = previous_in_async

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        previous_in_async = self.in_async
        self.in_async = False
        self.generic_visit(node)
        self.in_async = previous_in_async

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        previous_in_async = self.in_async
        self.in_async = False
        self.generic_visit(node)
        self.in_async = previous_in_async

    def visit_Call(self, node: ast.Call) -> None:
        func = node.func

        if self._is_asyncio_gather_call(func):
            self._add_finding(
                category='Async',
                severity='MEDIUM',
                title='Unstructured Concurrency (asyncio.gather)',
                message=(
                    "Prefer 'asyncio.TaskGroup()' (Python 3.11+) over loose gather calls "
                    "for structured task lifecycle and automatic cancellation on failure."
                ),
                line=node.lineno,
            )

        if self.in_async:
            blocking_desc = self._describe_blocking_call(func)
            if blocking_desc is not None:
                self._add_finding(
                    category='Async',
                    severity='HIGH',
                    title='Blocking Call in Async Function',
                    message=(
                        f"Blocking synchronous call '{blocking_desc}' inside 'async def'. "
                        "Use async alternatives (e.g., asyncio.sleep, httpx.AsyncClient, "
                        "asyncio.create_subprocess_exec) or offload via asyncio.to_thread()."
                    ),
                    line=node.lineno,
                )

        self.generic_visit(node)

    def _is_asyncio_gather_call(self, func: ast.expr) -> bool:
        if (
            isinstance(func, ast.Attribute)
            and isinstance(func.value, ast.Name)
            and func.value.id in self.asyncio_aliases
            and func.attr == 'gather'
        ):
            return True
        if isinstance(func, ast.Name) and func.id in self.gather_names:
            return True
        return False

    def _describe_blocking_call(self, func: ast.expr) -> str | None:
        if isinstance(func, ast.Name):
            if func.id == 'open':
                return 'open()'
            if func.id in self.sleep_names:
                return f'{func.id}()'
            if func.id in self.subprocess_func_names:
                return f'{func.id}()'
            if func.id in self.urllib_func_names:
                return f'{func.id}()'
            return None

        if isinstance(func, ast.Attribute):
            if (
                isinstance(func.value, ast.Name)
                and func.value.id in self.time_aliases
                and func.attr == 'sleep'
            ):
                return 'time.sleep()'
            if (
                isinstance(func.value, ast.Name)
                and func.value.id in self.requests_aliases
                and func.attr in REQUESTS_METHODS
            ):
                return f'requests.{func.attr}()'
            if (
                isinstance(func.value, ast.Name)
                and func.value.id in self.subprocess_aliases
                and func.attr in SUBPROCESS_FUNCS
            ):
                return f'subprocess.{func.attr}()'
            if (
                isinstance(func.value, ast.Name)
                and func.value.id in self.urllib_request_aliases
                and func.attr in URLLIB_FUNCS
            ):
                return f'urllib.request.{func.attr}()'
            if (
                isinstance(func.value, ast.Attribute)
                and isinstance(func.value.value, ast.Name)
                and func.value.value.id in self.urllib_aliases
                and func.value.attr == 'request'
                and func.attr in URLLIB_FUNCS
            ):
                return f'urllib.request.{func.attr}()'

        return None


class PythonProjectDoctor:
    """Audits a Python project directory or single Python file."""

    def __init__(self, target: str, *, code_only: bool = False) -> None:
        self.target_path = Path(target).resolve()
        self.root_dir = self.target_path.parent if self.target_path.is_file() else self.target_path
        self.code_only = code_only
        self.findings: list[dict[str, Any]] = []
        self.stats: dict[str, Any] = {
            'python_files': 0,
            'has_pyproject': False,
            'uses_uv': False,
            'uses_ruff': False,
            'uses_poetry': False,
            'uses_mypy': False,
            'uses_ty': False,
            'uses_pyright': False,
            'uses_dependency_groups': False,
            'requires_python': None,
            'async_functions': 0,
        }

    def run(self) -> dict[str, Any]:
        if self.target_path.is_file():
            self._audit_python_file(self.target_path)
        else:
            if not self.code_only:
                self._audit_project_config()
            self._audit_codebase()
        return {
            'target': str(self.target_path),
            'stats': self.stats,
            'findings': self.findings,
        }

    def _audit_project_config(self) -> None:
        ty_toml = self.root_dir / 'ty.toml'
        if ty_toml.is_file():
            self.stats['uses_ty'] = True
            try:
                tomllib.loads(ty_toml.read_text(encoding='utf-8'))
            except (tomllib.TOMLDecodeError, OSError, UnicodeError) as exc:
                self.findings.append({
                    'category': 'Tooling',
                    'severity': 'MEDIUM',
                    'title': 'Invalid ty.toml',
                    'message': f'Failed to parse ty.toml: {exc}',
                    'file': str(ty_toml),
                    'line': 1,
                })

        if (self.root_dir / 'ruff.toml').is_file() or (self.root_dir / '.ruff.toml').is_file():
            self.stats['uses_ruff'] = True
        if (self.root_dir / 'uv.lock').is_file():
            self.stats['uses_uv'] = True
        if (self.root_dir / 'mypy.ini').is_file() or (self.root_dir / '.mypy.ini').is_file():
            self.stats['uses_mypy'] = True
        if (self.root_dir / 'pyrightconfig.json').is_file():
            self.stats['uses_pyright'] = True

        pyproject = self.root_dir / 'pyproject.toml'
        if pyproject.is_file():
            self.stats['has_pyproject'] = True
            self._parse_pyproject(pyproject)
        else:
            self.findings.append({
                'category': 'Tooling',
                'severity': 'MEDIUM',
                'title': 'Missing pyproject.toml',
                'message': (
                    'No pyproject.toml found. Modern Python standardizes on '
                    'PEP 517/PEP 621 pyproject.toml for packaging and tool configurations.'
                ),
                'file': str(self.root_dir),
                'line': 1,
            })

        if not self.stats['uses_ruff']:
            self.findings.append({
                'category': 'Tooling',
                'severity': 'LOW',
                'title': 'Ruff Not Configured',
                'message': (
                    "Consider adopting 'ruff' for linting and formatting. "
                    "It replaces flake8, black, and isort with 10-100x faster execution."
                ),
                'file': str(pyproject if pyproject.is_file() else self.root_dir),
                'line': 1,
            })

        if not self.stats['uses_ty']:
            extra_note = (
                ' It can run alongside existing mypy/pyright checks for ultra-fast LSP & CI feedback.'
                if (self.stats['uses_mypy'] or self.stats['uses_pyright'])
                else ''
            )
            self.findings.append({
                'category': 'Tooling',
                'severity': 'LOW',
                'title': 'Astral ty Not Configured',
                'message': (
                    "Consider configuring Astral 'ty' via [tool.ty] in pyproject.toml or ty.toml "
                    f"for ultra-fast static type checking.{extra_note}"
                ),
                'file': str(pyproject if pyproject.is_file() else self.root_dir),
                'line': 1,
            })

    def _parse_pyproject(self, pyproject: Path) -> None:
        try:
            raw_text = pyproject.read_text(encoding='utf-8')
            data = tomllib.loads(raw_text)
        except (tomllib.TOMLDecodeError, OSError, UnicodeError) as exc:
            self.findings.append({
                'category': 'Tooling',
                'severity': 'HIGH',
                'title': 'Invalid pyproject.toml',
                'message': f'Failed to parse pyproject.toml: {exc}',
                'file': str(pyproject),
                'line': 1,
            })
            return

        tool = data.get('tool')
        if isinstance(tool, dict):
            if 'ruff' in tool:
                self.stats['uses_ruff'] = True
            if 'uv' in tool:
                self.stats['uses_uv'] = True
            if 'poetry' in tool:
                self.stats['uses_poetry'] = True
            if 'mypy' in tool:
                self.stats['uses_mypy'] = True
            if 'pyright' in tool:
                self.stats['uses_pyright'] = True
            if 'ty' in tool:
                self.stats['uses_ty'] = True

        if 'dependency-groups' in data:
            self.stats['uses_dependency_groups'] = True

        project = data.get('project')
        req_py = project.get('requires-python') if isinstance(project, dict) else None
        if isinstance(req_py, str) and req_py.strip():
            req_clean = req_py.strip()
            self.stats['requires_python'] = req_clean
            self._check_requires_python(req_clean, pyproject)
        else:
            self.findings.append({
                'category': 'Tooling',
                'severity': 'LOW',
                'title': 'Missing requires-python',
                'message': (
                    "Set [project] requires-python (recommended '>=3.12' minimum or '>=3.14' "
                    "for modern projects) so Ruff, ty, and uv target the right Python version."
                ),
                'file': str(pyproject),
                'line': 1,
            })

    def _check_requires_python(self, req_py: str, pyproject: Path) -> None:
        match = re.search(r'(>=|==|~=|>)\s*(\d+)\.(\d+)', req_py)
        if not match:
            return
        op = match.group(1)
        major = int(match.group(2))
        minor = int(match.group(3))
        is_outdated = (
            (op in {'>=', '==', '~='} and (major, minor) < (3, 12))
            or (op == '>' and (major, minor) < (3, 11))
        )
        if is_outdated:
            self.findings.append({
                'category': 'Tooling',
                'severity': 'MEDIUM',
                'title': 'Outdated requires-python',
                'message': (
                    f"requires-python '{req_py}' targets an older Python floor. "
                    "Upgrade to '>=3.12' minimum (or '>=3.14' for modern features)."
                ),
                'file': str(pyproject),
                'line': 1,
            })

    def _audit_codebase(self) -> None:
        for path in sorted(self.root_dir.rglob('*.py')):
            rel_parts = path.relative_to(self.root_dir).parts
            if any(part in IGNORED_DIRS for part in rel_parts):
                continue
            self._audit_python_file(path)

    def _audit_python_file(self, path: Path) -> None:
        self.stats['python_files'] += 1
        try:
            content = path.read_text(encoding='utf-8', errors='replace')
        except (OSError, UnicodeError):
            return

        try:
            tree = ast.parse(content, filename=str(path))
        except SyntaxError as exc:
            self.findings.append({
                'category': 'Syntax',
                'severity': 'LOW',
                'title': 'Syntax / Parse Error',
                'message': (
                    f"Could not parse AST ({exc.msg}). If this file uses Python 3.14+ syntax "
                    "(such as PEP 750 t-strings, PEP 758 except, or PEP 810 lazy import), "
                    "run the doctor under a Python 3.14+ interpreter for full AST analysis."
                ),
                'file': str(path),
                'line': exc.lineno or 1,
            })
            return

        auditor = _CodeAuditor(path)
        auditor.visit(tree)
        self.stats['async_functions'] += auditor.async_functions
        self.findings.extend(auditor.findings)


def main() -> None:
    parser = argparse.ArgumentParser(description='Antigravity Python Project Doctor')
    parser.add_argument('target', nargs='?', default='.', help='Target project directory or .py file')
    parser.add_argument('--json', action='store_true', dest='as_json', help='Emit JSON output')
    parser.add_argument(
        '--code-only',
        action='store_true',
        help='Skip pyproject.toml / ty.toml / ruff.toml project config checks',
    )
    parser.add_argument(
        '--fail-on',
        choices=['HIGH', 'MEDIUM', 'LOW'],
        default=None,
        help='Exit non-zero if any finding meets or exceeds the given severity',
    )
    args = parser.parse_args()

    target_path = Path(args.target)
    if not target_path.exists():
        print(f"Error: target path does not exist: {args.target}", file=sys.stderr)
        sys.exit(2)
    if target_path.is_file() and target_path.suffix != '.py':
        print(f"Error: target file must be a .py file: {args.target}", file=sys.stderr)
        sys.exit(2)

    doctor = PythonProjectDoctor(args.target, code_only=args.code_only)
    results = doctor.run()

    if args.as_json:
        print(json.dumps(results, indent=2))
    else:
        stats = results['stats']
        print(f"=== 🐍 Python Project Doctor: {results['target']} ===")
        print(
            f"Files: {stats['python_files']} | Modern pyproject.toml: {stats['has_pyproject']} | "
            f"Ruff: {stats['uses_ruff']} | uv: {stats['uses_uv']} | "
            f"ty: {stats['uses_ty']} | requires-python: {stats['requires_python'] or 'unset'}"
        )
        print(f"Findings: {len(results['findings'])}")
        for finding in results['findings']:
            print(f"[{finding['severity']}] {finding['title']} in {Path(finding['file']).name}:{finding['line']}")
            print(f"  {finding['message']}")

    if args.fail_on:
        threshold = SEVERITY_RANK[args.fail_on]
        if any(SEVERITY_RANK.get(f['severity'], 0) >= threshold for f in results['findings']):
            sys.exit(1)


if __name__ == '__main__':
    main()
