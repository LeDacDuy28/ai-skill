# Python Clean Code & Testing Standards

Clean Code principles from Robert C. Martin's *Clean Code*, modernized for Python 3.12–3.15, Ruff, `uv`, `ty`, `@dataclass(frozen=True, slots=True)`, `Protocol` / structural `match`, and `pytest`.

---

## 1. The Boy Scout Rule (Orchestrator Mindset)

> "Always check a module in cleaner than when you checked it out." — Robert C. Martin  
> "Always leave the campground cleaner than you found it." — Robert Baden-Powell

### The Philosophy
You don't need to rewrite an entire codebase in one pass. You simply leave every touched module **a little bit cleaner** than you found it.

### Action Plan When Touching Code
1. **Complete the requested task first** without breaking existing behavior or expanding PR scope unnecessarily.
2. **Quick Wins (Do Immediately):**
   - Rename cryptic symbols (`d` → `seconds_per_day`, `proc` → `process_positive_values`).
   - Delete obsolete comments, commented-out code blocks, and redundant comments (`C2`, `C3`, `C5`).
   - Replace magic numbers with named constants or `StrEnum` / `HTTPStatus` (`G25`, `P2`).
   - Extract deeply nested blocks or one-off logic into cohesive helper functions (`G30`).
   - Add native Python 3.12+ type annotations to public functions (`P3`).
3. **Deeper Improvements (When Time Permits):**
   - Split functions exceeding 3 arguments or handling multiple concerns into `@dataclass(frozen=True, slots=True)` inputs and focused helpers (`F1`, `G30`).
   - Eliminate duplicated logic (`G5` — DRY).
   - Add boundary and edge-case unit tests via `uv run pytest` (`T1–T9`, `E2`).
4. **Report Cleanups:** Explicitly note every Boy Scout cleanup performed alongside the main task using standard rule IDs (e.g., *"Also cleaned up: replaced magic number `0.0825` with `TAX_RATE` (G25)"*).

#### Example: Before & After Boy Scout Refactoring
```python
# Before: cryptic names, mutable output arg, magic number, redundant comment
def proc(d, x, flag=False):
    # process data
    for i in d:
        if i > 0:
            if flag:
                x.append(i * 1.0825)  # tax
            else:
                x.append(i)
    return x

# After: clean, typed, pure return value, explicit intent
from typing import Final

TAX_RATE: Final[float] = 0.0825


def process_positive_values(
    values: list[float],
    apply_tax: bool = False,
) -> list[float]:
    """Filter positive values, optionally applying sales tax."""
    multiplier = 1.0 + TAX_RATE if apply_tax else 1.0
    return [value * multiplier for value in values if value > 0]
```

---

## 2. Meaningful Names (N1–N7)

Names should reveal intent. If a name requires a comment to explain what it represents, it failed to reveal intent.

- **N1: Choose Descriptive Names**
  ```python
  # Bad
  d = 86400
  def proc(lst): return [x for x in lst if x > 0]

  # Good
  SECONDS_PER_DAY = 86400

  def filter_positive_numbers(numbers: list[int]) -> list[int]:
      return [n for n in numbers if n > 0]
  ```

- **N2: Choose Names at the Appropriate Level of Abstraction**
  ```python
  # Bad — leaks storage/implementation detail
  def get_dict_of_user_ids_to_names() -> dict[int, str]: ...

  # Good — communicates domain intent
  def get_user_directory() -> UserDirectory: ...
  ```

- **N3: Use Standard Nomenclature & Domain Terms**
  ```python
  # Good — pattern and domain terms
  class UserFactory: ...

  def calculate_amortization(principal: float, rate: float, term: int) -> list[Payment]: ...
  ```

- **N4: Unambiguous Names**
  ```python
  # Bad
  def rename(old, new): ...

  # Good
  from pathlib import Path

  def rename_file(old_path: Path, new_path: Path) -> None: ...
  ```

- **N5: Name Length Matches Scope**
  - Short names (`i`, `n`, `x`) are acceptable only inside tiny local scopes (1–2 line comprehensions or loop indices).
  - Module-level constants, public functions, and classes require descriptive names (`MAX_RETRY_ATTEMPTS_BEFORE_FAILURE`).

- **N6: Avoid Encodings & Hungarian Notation**
  ```python
  # Bad
  str_name = "Alice"
  lst_users = []
  i_count = 0
  class IUserRepository: ...

  # Good
  name = "Alice"
  users: list[User] = []
  count = 0
  class UserRepository: ...
  ```

- **N7: Names Should Describe Side Effects**
  ```python
  from pathlib import Path
  from typing import Any
  import json

  # Bad — hides file creation side effect
  def get_config(config_path: Path) -> dict[str, Any]:
      if not config_path.exists():
          config_path.write_text("{}", encoding="utf-8")
      return json.loads(config_path.read_text(encoding="utf-8"))

  # Good — transparent name
  def get_or_create_config(config_path: Path) -> dict[str, Any]:
      if not config_path.exists():
          config_path.write_text("{}", encoding="utf-8")
      return json.loads(config_path.read_text(encoding="utf-8"))
  ```

---

## 3. Clean Functions (F1–F4)

Functions should be small, focused, and do one thing well.

- **F1: Maximum 3 Arguments (Use `@dataclass(frozen=True, slots=True)` for More)**
  ```python
  from dataclasses import dataclass

  # Bad — parameter sprawl
  def create_user(name, email, age, country, timezone, language, newsletter): ...

  # Good — immutable, memory-efficient parameter object
  @dataclass(frozen=True, slots=True)
  class UserProfile:
      name: str
      email: str
      age: int
      country: str
      timezone: str
      language: str
      newsletter: bool

  def create_user(profile: UserProfile) -> User: ...
  ```

- **F2: No Output Arguments (Return Values, Don't Mutate Inputs)**
  ```python
  # Bad — mutates caller's argument
  def append_footer(report: Report) -> None:
      report.append("\n---\nGenerated by System")

  # Good — returns a new or transformed value
  def with_footer(report: Report) -> Report:
      return report + "\n---\nGenerated by System"
  ```

- **F3: No Flag Arguments (Split into Distinct Functions)**
  ```python
  # Bad — boolean flag proves the function does two distinct things
  def render(is_test: bool) -> str:
      if is_test:
          return render_test_page()
      return render_production_page()

  # Good — separate, explicit functions
  def render_test_page() -> str: ...
  def render_production_page() -> str: ...
  ```

- **F4: Delete Dead Functions**
  - If a function or helper is no longer called, delete it immediately. Do not keep unused code "just in case" — Git history preserves it cleanly.

---

## 4. Clean Comments & Docstrings (C1–C5)

The best comment is expressive code. Refactor first; comment only when necessary to explain **WHY**, never **WHAT**.

- **C1: No Inappropriate Information / Metadata**
  - Do not put author names, dates, git commit hashes, or ticket numbers in code comments. Git handles history.
- **C2: Delete Obsolete Comments**
  - Outdated comments actively mislead readers; delete or update them immediately whenever surrounding code changes.
- **C3: No Redundant Comments**
  ```python
  # Bad — restates the code
  i += 1  # increment i
  user.save()  # save the user

  # Good — explains WHY (non-obvious domain constraint)
  i += 1  # compensate for zero-indexing in 1-based display grid
  ```
- **C4: Write Comments Well**
  - Keep comments concise, accurate, and grammatically clear. Use PEP 257 docstrings for public modules, classes, and functions.
- **C5: Never Commit Commented-Out Code**
  - Delete commented-out code blocks immediately before committing.

---

## 5. General Architecture, Design (G5–G36) & Python Conventions (P1–P3)

- **G5: DRY (Don't Repeat Yourself)**
  - Every piece of domain knowledge must have a single authoritative representation.
  ```python
  from typing import Final

  # Bad — duplicated magic numbers and tax formula
  ca_total = subtotal * 1.0825
  ny_total = subtotal * 1.07

  # Good — single source of truth
  STATE_TAX_RATES: Final[dict[str, float]] = {"CA": 0.0825, "NY": 0.07}

  def calculate_total(subtotal: float, state: str) -> float:
      return subtotal * (1.0 + STATE_TAX_RATES[state])
  ```

- **G16: No Obscured Intent**
  - Prefer clarity over "clever" one-liners or opaque bitwise tricks.
  ```python
  # Bad
  return (x & 0x0F) << 4 | (y & 0x0F)

  # Good
  return pack_coordinates(x, y)
  ```

- **G23: Prefer `Protocol` Polymorphism or `match`/`case` over Long `if`/`elif` Chains**
  ```python
  from dataclasses import dataclass
  from typing import Protocol, assert_never

  # Open extension via structural Protocol
  class Payable(Protocol):
      def calculate_pay(self) -> float: ...

  @dataclass(frozen=True, slots=True)
  class SalariedEmployee:
      salary: float

      def calculate_pay(self) -> float:
          return self.salary

  @dataclass(frozen=True, slots=True)
  class HourlyEmployee:
      hours: float
      rate: float

      def calculate_pay(self) -> float:
          return self.hours * self.rate

  # Closed algebraic variants via Python 3.12+ type alias + exhaustive match/case
  type Employee = SalariedEmployee | HourlyEmployee

  def summarize_pay(employee: Employee) -> str:
      match employee:
          case SalariedEmployee(salary=s):
              return f"Salaried: {s:.2f}"
          case HourlyEmployee(hours=h, rate=r):
              return f"Hourly: {h * r:.2f}"
          case _:
              assert_never(employee)
  ```

- **G25: Replace Magic Numbers with Named Constants**
  ```python
  from typing import Final

  # Bad
  if elapsed > 86400: ...

  # Good
  SECONDS_PER_DAY: Final[int] = 86400
  if elapsed > SECONDS_PER_DAY: ...
  ```

- **G30: Functions Should Do One Thing (Single Responsibility)**
  - If a function mixes abstraction levels or performs multiple distinct jobs (e.g., parsing, validation, persistence), decompose it into cohesive steps.

- **G36: Law of Demeter (Avoid Train Wrecks)**
  ```python
  # Bad — reaching deep through object hierarchy
  output_dir = context.options.scratch_dir.absolute_path

  # Good — delegate to an explicit method
  output_dir = context.get_scratch_dir()
  ```

- **Python Conventions (`P1–P3`):**
  - **P1 (Explicit Imports, Ruff `F403`/`F405`):** Never use wildcard imports (`from module import *`). Always import explicitly; enforced by Ruff rules `F403`/`F405` and audited by `python_project_doctor.py`.
  - **P2 (`StrEnum` / `Enum` for Discrete Choices):** Prefer `enum.StrEnum` for string-backed domain constants and `http.HTTPStatus` / `IntEnum` for numeric codes instead of raw magic strings or integers:
    ```python
    from enum import StrEnum

    class OrderStatus(StrEnum):
        PENDING = "pending"
        PAID = "paid"
        CANCELLED = "cancelled"
    ```
  - **P3 (Python 3.12+ Native Typing on Public Signatures):** Annotate all public parameters and return types using native generics (`list[T]`, `dict[K, V]`), PEP 604 unions (`X | None`), and PEP 695 `type` aliases / `[T]` generics — never legacy `typing.List`/`Dict`/`Optional`/`Union` (enforced by Ruff `UP` and `ty`).

---

## 6. Clean Tests (`F.I.R.S.T.` & `T1–T9` `pytest` Patterns)

Tests are safety nets that enable fear-free refactoring. Execute test suites reproducibly with **`uv run pytest`** (`E2`).

### F.I.R.S.T. Principles
- **Fast:** Unit tests must run in milliseconds (< 100ms each).
- **Independent:** Tests must not depend on execution order or shared mutable state.
- **Repeatable:** Deterministic; passes identically locally and in CI.
- **Self-Validating:** Clear boolean pass/fail without manual log inspection.
- **Timely:** Written alongside or before production code.

### `pytest` Guidelines (`T1–T9`)
- **T1 & T5: Test Boundary Conditions & Edge Cases**
  Use `@pytest.mark.parametrize` to cover boundary matrices cleanly without duplicating test functions (`G5` + `T1`):
  ```python
  import pytest

  @pytest.mark.parametrize(
      ("page", "expected"),
      [
          (1, list(range(0, 10))),   # First page
          (10, list(range(90, 100))),  # Last page
          (11, []),                  # Out of range
      ],
  )
  def test_pagination_boundaries(page: int, expected: list[int]) -> None:
      items = list(range(100))
      assert paginate(items, page=page, size=10) == expected

  def test_pagination_empty_input_returns_empty() -> None:
      assert paginate([], page=1, size=10) == []

  def test_pagination_invalid_page_raises() -> None:
      with pytest.raises(ValueError):
          paginate([1, 2, 3], page=0, size=10)
  ```
- **T4: An Ignored Test Is a Question About an Ambiguity**
  - Never leave `@pytest.mark.skip` without an explicit, tracked issue ID and concrete reason.
- **T6: Exhaustively Test Near Bugs**
  - Whenever fixing a defect, add regression tests covering all adjacent boundary values.
- **One Concept Per Test:**
  ```python
  # Bad — verifies unrelated behaviors in one test
  def test_user() -> None:
      user = User("Alice", "alice@example.com")
      assert user.name == "Alice"
      user.activate()
      assert user.is_active

  # Good — discrete, focused tests
  def test_user_initializes_with_correct_name() -> None:
      assert User("Alice", "alice@example.com").name == "Alice"

  def test_user_activation_sets_active_flag() -> None:
      user = User("Alice", "alice@example.com")
      user.activate()
      assert user.is_active
  ```

---

## 7. Master Rules Checklist

| Category | Rule ID | Principle | Action |
|----------|---------|-----------|--------|
| **Comments** | C1–C5 | No metadata, delete obsolete, no redundant, PEP 257 docstrings, no commented-out code | Clean comments, delete stale text |
| **Environment** | E1–E2 | One command to sync/build (`uv sync`), one to test (`uv run pytest`) | Keep tooling reproducible via `uv` |
| **Functions** | F1–F4 | Max 3 args (`@dataclass(frozen=True, slots=True)`), no output mutation, no boolean flags, delete dead functions | Group args, return new values |
| **General** | G1–G36 | DRY (`G5`), clarity (`G16`), `Protocol`/`match` (`G23`), no magic numbers (`G25`), single responsibility (`G30`), Demeter (`G36`) | Refactor structures |
| **Pythonic** | P1–P3 | Explicit imports (no `*`, Ruff `F403`/`F405`), `StrEnum`/`Enum` for choices, Python 3.12+ native typing on public signatures | Follow PEP 8, Ruff & `ty` |
| **Naming** | N1–N7 | Descriptive, proper abstraction, domain terms, unambiguous, scope-matched length, no Hungarian notation, clear side effects | Rename cryptics |
| **Tests** | T1–T9 | Boundary coverage, fast (<100ms), F.I.R.S.T., parametrized cases, one concept per test | Comprehensive `pytest` coverage |

---

## 8. Anti-Patterns Quick Reference

| ❌ Anti-Pattern | ✅ Clean Python Approach |
|-----------------|--------------------------|
| Commenting obvious code (`i += 1  # inc`) | Delete comment; write self-explanatory code (`C3`) |
| Commented-out dead code blocks | Delete completely; rely on Git (`C5`) |
| `def func(a, b, c, d, e, f):` | `@dataclass(frozen=True, slots=True) class Options:` (`F1`) |
| Mutating input `list`/`dict` in place | Return a new `list`/`dict` or transformed copy (`F2`) |
| Boolean flag `fetch(include_deleted=True)` | Two functions: `fetch_active()`, `fetch_all()` (`F3`) |
| Wildcard import `from os import *` | Explicit import: `from os import environ, path` — Ruff `F403`/`F405` (`P1`) |
| Magic numbers (`if code == 404:`) | `HTTPStatus.NOT_FOUND` / `StrEnum` / named constant (`G25`, `P2`) |
| Train wreck `user.company.address.city` | Method on user `user.get_company_city()` (`G36`) |
| Large functions (50+ lines doing 4 tasks) | Split by single responsibility (`G30`) |
| Legacy environment/test workflows | `uv sync` / `uv run pytest` (`E1–E2`) |
| Long `if`/`elif` type dispatch chains | `Protocol` strategy or `match`/`case` with `assert_never` (`G23`) |
