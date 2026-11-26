# Modern Python (3.12–3.15) Engineering Standards

Guidelines for writing idiomatic, type-safe, and high-performance Python across Python 3.12–3.15 with `uv`, `ruff`, and Astral `ty`.

---

## 1. Modern Tooling Ecosystem (`uv` + `ruff` + `ty`)

### 1.1 Package & Group Management with `uv` (PEP 735)
`uv` (written in Rust by Astral) replaces `pip`, `pip-tools`, `poetry`, and `virtualenv` with unified lockfiles and PEP 735 `[dependency-groups]`.

```bash
# Initialize project with modern pyproject.toml
uv init my-project
cd my-project

# Add runtime & dev dependencies (writes [dependency-groups] dev = [...])
uv add fastapi pydantic uvicorn httpx
uv add --dev pytest pytest-asyncio ruff ty

# Sync environments reproducibly
uv sync             # installs core + dev dependency-group
uv sync --no-dev    # production install without dev tools

# Run commands inside managed environment without manual activation
uv run pytest
uvx ty check        # run ty transiently without installing
```

Recommended `pyproject.toml` baseline:
```toml
[project]
name = "my-project"
version = "0.1.0"
requires-python = ">=3.14"
dependencies = ["httpx>=0.28"]

[dependency-groups]
dev = [
    "pytest>=9.0",
    "pytest-asyncio>=1.0",
    "ruff>=0.9",
    "ty",
]
```

### 1.2 Unified Linting & Formatting with `ruff`
Add to `pyproject.toml` (or `ruff.toml`):
```toml
[tool.ruff]
target-version = "py314"   # or "py315" for Python 3.15+
line-length = 100

[tool.ruff.lint]
select = [
    "E",     # pycodestyle errors
    "W",     # pycodestyle warnings
    "F",     # pyflakes (includes F403/F405 wildcard import checks)
    "I",     # isort
    "B",     # flake8-bugbear
    "UP",    # pyupgrade (enforces modern Python idioms)
    "ASYNC", # flake8-async (catches blocking calls in coroutines)
]
ignore = ["E501"] # Handled by formatter
```

### 1.3 Ultra-Fast Type Checking & LSP with Astral `ty`
`ty` (`0.0.x` beta) is Astral's Rust-based Python type checker and language server (`ty server`), offering 10x–60x faster checking than `mypy`/`pyright`, fine-grained incremental LSP feedback, checking of unannotated function bodies by default, and built-in understanding of Pydantic, Django, and `pytest`.

Configure in `pyproject.toml` (or in a standalone `ty.toml` using top-level `[environment]`, `[src]`, `[rules]` tables; `ty.toml` takes precedence over `pyproject.toml` in the same directory):
```toml
[tool.ty.environment]
python-version = "3.14"    # or "3.15"

[tool.ty.src]
include = ["src/**/*.py", "tests/**/*.py"]
exclude = ["src/generated/**"]

[tool.ty.rules]
invalid-assignment = "error"
possibly-unresolved-reference = "error"
unresolved-import = "error"
division-by-zero = "warn"
```

Common CLI & suppression commands:
```bash
uvx ty check
uv run ty check --watch
ty check --python-version 3.15 --error invalid-assignment
ty explain rule invalid-assignment
ty server
```
- Targeted inline suppression: `# ty: ignore[unsupported-operator]` or `# type: ignore[ty:invalid-argument-type]`.
- **Coordinating `ty` with `mypy` / `pyright`:** Because `ty` is currently in `0.0.x` beta, it **does not support custom third-party AST plugins** and **has no monolithic `--strict` flag** (strictness is configured per rule in `[tool.ty.rules]`, e.g., `all = "warn"`). Use `ty` as the primary local/CI checker and IDE LSP; retain `mypy` in CI only when relying on mypy-specific plugins (such as legacy SQLAlchemy/Django mypy plugins), or `pyright` when strict `reportUnknown*` parity is required.

---

## 2. Python 3.12–3.13 Baseline Typing

### 2.1 PEP 695: Native Type Parameter Syntax
```python
type StringList = list[str]

class Repository[T]:
    def __init__(self) -> None:
        self._items: list[T] = []

    def add(self, item: T) -> None:
        self._items.append(item)

    def get_all(self) -> list[T]:
        return self._items

def first_or_default[T](items: list[T], default: T) -> T:
    return items[0] if items else default
```

### 2.2 Built-in Generics & Unions (PEP 604 & PEP 585)
```python
# ❌ Legacy (Python 3.8):
from typing import Dict, List, Optional, Union
def process(data: Optional[Dict[str, List[int]]]) -> Union[int, None]: ...

# ✅ Modern (Python 3.10+):
def process(data: dict[str, list[int]] | None) -> int | None: ...
```

---

## 3. Python 3.14 Language & Stdlib Upgrades (Released Oct 7, 2025)

### 3.1 PEP 750 — Template String Literals (`t-strings`)
`t"..."` produces an immutable `string.templatelib.Template` rather than an eagerly concatenated `str`, enabling safe SQL parameterization, HTML escaping, and structured logging:

```python
from string.templatelib import Interpolation, Template

def render_safe_sql(template: Template) -> tuple[str, list[object]]:
    parts: list[str] = []
    params: list[object] = []
    for item in template:
        match item:
            case str() as literal:
                parts.append(literal)
            case Interpolation(value=val):
                parts.append("?")
                params.append(val)
    return "".join(parts), params

user_id = 42
sql, params = render_safe_sql(t"SELECT * FROM users WHERE id = {user_id}")
```
- `Template` exposes `.strings`, `.interpolations`, and `.values`.
- `Interpolation(value, expression='', conversion=None, format_spec='')` captures the evaluated value and formatting metadata for downstream processors.

### 3.2 PEP 649 & PEP 749 — Deferred Annotations & `annotationlib`
Annotations on functions, classes, and modules are lazily evaluated via `__annotate__` descriptors, resolving forward references natively without string quotes.
- Omit `from __future__ import annotations` (PEP 563) in new Python 3.14+ codebases — it is discouraged for new code and scheduled for deprecation after Python 3.13 reaches EOL.
- Use `annotationlib.get_annotations()` when introspecting annotations at runtime:

```python
import annotationlib
from annotationlib import Format

def build_user(profile: UserProfile) -> UserProfile: ...

refs = annotationlib.get_annotations(build_user, format=Format.FORWARDREF)
raw_strings = annotationlib.get_annotations(build_user, format=Format.STRING)
values = annotationlib.get_annotations(build_user, format=Format.VALUE)
```

### 3.3 PEP 758 — Unparenthesized Multi-Exception `except` / `except*`
Parentheses may be omitted when catching multiple exception types **without** an `as` clause:

```python
try:
    fetch_remote_config()
except TimeoutError, ConnectionRefusedError:  # Valid in 3.14+ (no 'as' clause)
    use_cached_config()

# Note: 'except (TimeoutError, ConnectionRefusedError) as exc:' still requires parentheses.
```

### 3.4 PEP 784 — Native Zstandard (`compression.zstd`)
```python
from compression import zstd

payload = zstd.compress(b"structured log payload")
with zstd.open("archive.zst", "rb") as fh:
    data = fh.read()
```

---

## 4. Python 3.15 Language, Typing & Tooling Upgrades (Released Oct 9, 2026)

### 4.1 PEP 810 — Explicit Lazy Imports (`lazy import`)
Defer module loading and execution until first attribute/symbol reference using the `lazy` soft keyword:

```python
lazy import json
lazy from pathlib import Path
```
**Strict `SyntaxError` rules:**
1. Allowed at **module/global scope only** (forbidden inside `def`, `async def`, or `class` bodies).
2. Forbidden inside `try` / `except` / `finally` blocks.
3. Forbidden with wildcard imports (`lazy from mod import *`).
4. Forbidden with `__future__` imports (`lazy from __future__ import ...`).

### 4.2 PEP 814 — Built-in `frozendict` & PEP 661 — Built-in `sentinel`
- `frozendict` (`builtins.frozendict`) implements `collections.abc.Mapping` (immutable and hashable when keys/values are hashable).
- `sentinel` (`builtins.sentinel`) creates identity-preserving, picklable sentinels whose type expression uses direct union syntax (`T | MISSING`):

```python
from functools import lru_cache

MISSING = sentinel("MISSING")  # Variable name must match argument for type checkers
DEFAULTS = frozendict(timeout=5.0, retries=3)

@lru_cache(maxsize=128)
def fetch(
    url: str,
    headers: frozendict[str, str] = frozendict(),
    timeout: float | MISSING = MISSING,
) -> bytes:
    effective_timeout = DEFAULTS["timeout"] if timeout is MISSING else timeout
    ...
```

### 4.3 PEP 728 (`TypedDict` Extra Items) & PEP 747 (`TypeForm`)
```python
from typing import Any, TypedDict, TypeForm

class EventPayload(TypedDict, extra_items=str | int):
    event_id: str

class StrictConfig(TypedDict, closed=True):
    host: str
    port: int

# Note: extra_items=... and closed=True cannot be combined on the same TypedDict.

def parse_as[T](target_type: TypeForm[T], raw: Any) -> T: ...
```

### 4.4 PEP 686 (Default UTF-8) & PEP 799 (`profiling.sampling` / Tachyon)
- **PEP 686:** UTF-8 is the default text encoding across files, stdio, and pipes on all platforms (including Windows) when `encoding=` is omitted.
- **PEP 799:** The stdlib `profiling` package organizes `profiling.sampling` (**Tachyon** high-frequency statistical sampling profiler) and `profiling.tracing` (relocated deterministic profiler; `cProfile` stays as alias):
  ```bash
  python -m profiling.sampling run app.py
  python -m profiling.sampling attach <PID>
  python -m profiling.sampling dump <PID>
  python -m profiling.sampling replay trace.bin
  ```

---

## 5. High-Performance Asyncio, Free-Threading & Subinterpreters

### 5.1 Structured Concurrency with `asyncio.TaskGroup` (Python 3.11+)
Replaces `asyncio.gather()` with scoped task lifetime guarantees. If any task fails, sibling tasks are immediately cancelled and reaped:

```python
import asyncio
import httpx

async def fetch_metrics(url: str) -> dict[str, object]:
    async with httpx.AsyncClient() as client:
        res = await client.get(url, timeout=5.0)
        res.raise_for_status()
        return res.json()

async def aggregate_dashboard() -> dict[str, dict[str, object]]:
    async with asyncio.TaskGroup() as tg:
        billing_task = tg.create_task(fetch_metrics("https://api.internal/billing"))
        usage_task = tg.create_task(fetch_metrics("https://api.internal/usage"))

    return {"billing": billing_task.result(), "usage": usage_task.result()}
```

> [!CAUTION]
> Never call synchronous blocking functions (`time.sleep()`, `open()`, `subprocess.run()`, synchronous database drivers, or `requests.get()`) inside an `async def` coroutine. Doing so stalls the event loop for every concurrent connection.

### 5.2 Free-Threaded Python (`3.14t` / `3.15t` — PEP 779 & PEP 803)
- Python 3.14 (PEP 779) gives official support to free-threaded no-GIL builds (`3.14t`), and Python 3.15 (PEP 803) adds the `abi3t` stable ABI for C extensions targeting free-threaded builds.
- On `3.14t`/`3.15t`, `asyncio.to_thread()` and `concurrent.futures.ThreadPoolExecutor` achieve true multi-core CPU parallelism without spawning OS processes.

### 5.3 Isolated Subinterpreters (`concurrent.interpreters` — PEP 734, Python 3.14+)
Use `concurrent.interpreters` for isolated multi-core parallelism inside a single process on GIL-enabled builds or when per-task interpreter state isolation is required:

```python
from concurrent import interpreters

interp = interpreters.create()
queue = interpreters.create_queue()
```
