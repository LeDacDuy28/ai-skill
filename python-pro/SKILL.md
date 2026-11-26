---
name: python-pro
description: >-
  Advanced modern Python 3.12-3.15 engineering and Clean Code skill focusing on production-grade standards, high-performance async workflows (asyncio TaskGroup, free-threaded 3.14t/3.15t, concurrent.interpreters), modern tooling (uv, ruff, ty, pyproject.toml), type safety (PEP 695/649/749, ty/mypy/pyright), FastAPI/Pydantic V2 architectures, Robert C. Martin Clean Code principles, the Boy Scout Rule, and robust pytest practices. Activate when writing, optimizing, refactoring, or reviewing Python codebases, migrating to uv/ruff/ty, designing async microservices, diagnosing async event-loop blocking, configuring modern packaging, or on "clean code", "boy scout", "refactor", "code quality", "quick wins", "split function", "too many arguments", "rename variable", "meaningful names", "obsolete comments", "magic numbers", "DRY", "unit test", "pytest", "boundary conditions", or anytime editing existing Python code.
---

# Python Pro: Modern Python (3.12–3.15) & Clean Code for Antigravity IDE

A rigorous, modern Python toolkit tailored for Google Antigravity IDE. Guides architecture, typing, tooling (`uv`, `ruff`, Astral `ty`), async/free-threaded concurrency, Clean Code discipline, and `pytest` engineering across Python 3.12–3.15.

---

## 1. Automated Quality & Tooling Checker

Run the zero-dependency Python doctor to audit project tooling, `requires-python`, Astral `ty` readiness, async blocking calls, wildcard imports, and legacy typing:

```bash
# Audit project configuration & codebase (pyproject.toml, ty.toml, uv, ruff, async hygiene)
python ~/.gemini/config/skills/python-pro/scripts/python_project_doctor.py .

# Audit standalone Python files/scripts only, or emit JSON for CI
python ~/.gemini/config/skills/python-pro/scripts/python_project_doctor.py . --code-only --json
```

---

## 2. In-Depth Reference Documentation

- [Modern Python Standards](./references/modern_python_patterns.md): Complete guide to `uv` (PEP 735 `[dependency-groups]`), `ruff` (`py314`/`py315`), Astral `ty` (`[tool.ty]`/`ty.toml` + `mypy`/`pyright` coordination), PEP 695 baseline typing, Python 3.14 (`t-strings`, `annotationlib`, `3.14t`, `concurrent.interpreters`, `compression.zstd`, PEP 758), and Python 3.15 (`lazy import`, `frozendict`, `sentinel`, `TypedDict extra_items`, `TypeForm`, `profiling.sampling` Tachyon).
- [Clean Code & Testing Standards](./references/clean_code_and_testing.md): Complete guide to the Boy Scout Rule, meaningful names (`N1–N7`), clean functions (`F1–F4`, `@dataclass(frozen=True, slots=True)`), comments (`C1–C5`), DRY/Demeter/`Protocol`/`match` (`G5–G36`), Python conventions (`P1–P3`), and F.I.R.S.T. `pytest` practices via `uv` (`E1–E2`, `T1–T9`).

---

## 3. Core Modern Python Engineering Rules

### Rule 1: Modern Packaging, Tooling & Profiling
- Always adopt `pyproject.toml` (PEP 517/621) and PEP 735 `[dependency-groups]` for dev tools. Avoid legacy `setup.py` or unstructured `requirements.txt`.
- Use `uv` for package and environment management: `uv add <dep>`, `uv add --dev <tool>`, `uv sync` (`--no-dev` for production), and `uv run pytest`.
- Use `ruff` (`target-version = "py314"` or `"py315"`) for all formatting and linting (replaces Black, Flake8, isort, and pyupgrade).
- Use Astral `ty` (`uvx ty check`, `uv run ty check`, `ty check --watch`, `ty server` LSP) as primary ultra-fast type checker; coordinate with `mypy` when framework AST plugins (e.g., legacy SQLAlchemy/Django mypy plugins) are required, or `pyright` when strict `reportUnknown*` presets are needed.
- **Python 3.15+**: Use module-level `lazy import` (PEP 810) to speed CLI/package startup, and `python -m profiling.sampling` (PEP 799 Tachyon) for low-overhead live statistical profiling.

### Rule 2: Strict Type System & Language Discipline
- Use native generics (`list[T]`, `dict[K, V]`, `tuple[int, ...]`, `X | None`) and PEP 695 syntax (`type UserID = str | int`, `def first[T](items: list[T]) -> T:`), avoiding legacy `typing.List` / `typing.Dict` / `Optional`.
- **Python 3.14+**: Rely on native deferred annotations (PEP 649/749); omit `from __future__ import annotations` in new 3.14+ modules (discouraged, planned for deprecation after 3.13 EOL), and use `annotationlib.get_annotations(..., format=Format.FORWARDREF)` for runtime introspection. Use `t"..."` template strings (`string.templatelib`, PEP 750) instead of f-strings for SQL/HTML/untrusted interpolation.
- **Python 3.15+**: Use built-in `sentinel("MISSING")` with direct unions (`int | MISSING`, PEP 661), `frozendict` for hashable immutable mappings (PEP 814), `TypedDict(..., extra_items=...)` / `closed=True` (PEP 728), and `typing.TypeForm[T]` (PEP 747).
- Always type parameters and return values on public interfaces and services; never use `Any` as a lazy escape hatch.

### Rule 3: Concurrency, Async Safety & Free-Threaded Python
- Never execute blocking I/O (`time.sleep`, `requests`, `open()`, `subprocess.run`, synchronous ORMs) inside `async def`.
- Prefer `asyncio.TaskGroup()` over loose `asyncio.gather()` to prevent orphaned background tasks on failure.
- For CPU-bound work: offload via `asyncio.to_thread()` (achieving true multi-core parallelism on officially supported free-threaded Python `3.14t`/`3.15t`, PEP 779/803) or use `concurrent.interpreters` (PEP 734, Python 3.14+) / `ProcessPoolExecutor` for GIL-bound or isolated execution.

### Rule 4: Clean Code & Boy Scout Discipline
- **Boy Scout Rule:** Complete the requested task first, then leave touched modules cleaner—rename cryptic symbols (`N1`), delete dead/commented code (`F4`, `C5`), replace magic numbers (`G25`), and extract cohesive helpers (`G30`).
- **Clean Functions & Design:** Cap parameters at 3 or group into `@dataclass(frozen=True, slots=True)` (`F1`), return new values rather than mutating inputs (`F2`), split boolean flag arguments (`F3`), enforce DRY (`G5`) and Law of Demeter (`G36`), and prefer `Protocol` or `match`/`case` over long `if`/`elif` chains (`G23`).
- **Pythonic Hygiene & Testing:** Avoid wildcard imports (`P1`, Ruff `F403`/`F405`), use `StrEnum`/`Enum` for discrete choices (`P2`), and write F.I.R.S.T. `pytest` suites covering boundary conditions (`T1–T9`) via `uv sync` / `uv run pytest` (`E1–E2`).
- **Rule-ID Reporting:** Flag violations and report every Boy Scout cleanup performed using standard Clean Code rule IDs (e.g., `N1`, `F1`, `G25`).

---

## 4. Antigravity Python Review Workflow

When pair-programming or reviewing Python code in Antigravity:
1. **Analyze Environment:** Check `requires-python` (3.12–3.15), `[dependency-groups]`, and tooling (`uv`, `ruff`, `ty`) in `pyproject.toml` / `ty.toml`.
2. **Scan, Type-Check & Test:** Run [`python_project_doctor.py`](./scripts/python_project_doctor.py), `uv run ruff check .`, `uvx ty check` (or `uv run ty check`, plus `mypy`/`pyright` when framework plugins or strict parity apply), and `uv run pytest`.
3. **Format, Refactor & Boy Scout Cleanup:** Propose clean diffs using modern Python idioms (`match`, comprehensions/generators, `TaskGroup`, `Protocol`, `t-strings`) and apply incremental Boy Scout cleanups (`N1–N7`, `F1–F4`, `C1–C5`, `G5–G36`).
4. **Cite & Report Cleanups:** Reference code locations with clickable links (`[main.py:42](file:///path/to/main.py#L42)`), cite Clean Code rule IDs (e.g., `G25`, `F1`), and explicitly report all Boy Scout cleanups made alongside the main task.
