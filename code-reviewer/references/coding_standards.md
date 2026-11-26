# Modern Coding Standards & Conventions

Reference standards for multi-language codebase review in Antigravity IDE, covering TypeScript/JavaScript, Python, Go, and REST/API design.

---

## 1. TypeScript & JavaScript Standards

### 1.1 Type Safety & Discipline
- **No `any`:** Ban `any`. Use `unknown` when types are dynamic, and narrow with type guards or schema validators (Zod / Valibot).
- **Strict Mode:** Ensure `strict: true`, `noImplicitAny: true`, and `strictNullChecks: true` in `tsconfig.json`.
- **Prefer Interfaces & Type Aliases:**
  ```typescript
  // Good: Explicit, immutable contract
  export interface UserProfile {
    readonly id: string;
    readonly email: string;
    readonly displayName: string;
    readonly roles: readonly string[];
  }
  ```
- **Discriminated Unions for State:**
  ```typescript
  // Good: Impossible states become unrepresentable
  type AsyncState<T> =
    | { status: 'idle' }
    | { status: 'loading' }
    | { status: 'success'; data: T }
    | { status: 'error'; error: Error };
  ```

### 1.2 Asynchronous Patterns
- **Async/Await:** Always prefer `async/await` over raw promise chains (`.then().catch()`).
- **Parallel Execution:** Use `Promise.all` or `Promise.allSettled` for concurrent independent I/O operations:
  ```typescript
  // Good: Run independent fetches in parallel
  const [user, preferences] = await Promise.all([
    fetchUser(id),
    fetchUserPreferences(id)
  ]);
  ```
- **Error Handling:** Always handle or propagate rejection. Never leave floating promises without `.catch()` or `await`.

### 1.3 React & Modern Frontend
- **Hooks Rules:** Never invoke hooks inside loops, conditionals, or nested functions.
- **Dependencies Array:** Always list all referenced variables in `useEffect`, `useCallback`, and `useMemo` dependencies.
- **Immutability:** Never mutate state directly (`state.push(...)`). Always produce new copies (`[...state, newItem]`).

---

## 2. Python Standards (PEP 8 & Modern Pythonic Patterns)

### 2.1 Type Hints (PEP 484, PEP 585)
- Use standard collection types (`list[str]`, `dict[str, int]`, `tuple[int, ...]`) available since Python 3.9+.
- Annotate public function signatures, parameters, and return types explicitly:
  ```python
  from typing import Optional

  def find_user_by_email(email: str, active_only: bool = True) -> Optional[User]:
      ...
  ```

### 2.2 Data Modeling: Dataclasses & Pydantic
- Prefer `@dataclass(frozen=True)` or `pydantic.BaseModel` over raw untyped dictionaries:
  ```python
  from dataclasses import dataclass

  @dataclass(frozen=True)
  class PaymentRequest:
      amount_cents: int
      currency: str
      customer_id: str
  ```

### 2.3 Exception Handling
- Catch specific exceptions, never bare `except:`.
- Create a dedicated domain exception hierarchy for your service:
  ```python
  class ServiceError(Exception):
      """Base exception for service."""
      pass

  class UserNotFoundError(ServiceError):
      pass
  ```
- Use `raise ... from err` to preserve traceback context during exception wrapping.

### 2.4 Context Managers
- Always use `with` statements for managing files, database sessions, locks, and network connections:
  ```python
  with open("data.json", "r", encoding="utf-8") as f:
      data = json.load(f)
  ```

---

## 3. Go Standards & Idioms

### 3.1 Error Handling
- Never ignore errors (`_ = file.Close()`). Check errors immediately:
  ```go
  res, err := client.Do(req)
  if err != nil {
      return nil, fmt.Errorf("executing request: %w", err)
  }
  defer res.Body.Close()
  ```
- Use `%w` verb to wrap errors for `errors.Is` and `errors.As` inspection.

### 3.2 Concurrency & Goroutines
- Every goroutine must have a clean exit path (via `context.Context` cancellation or done channel).
- Never spawn unbounded goroutines inside request handlers without worker pools or semaphores.

### 3.3 Interface Design
- Accept interfaces, return concrete structs.
- Keep interfaces small (1-3 methods max), following the standard library pattern (`io.Reader`, `io.Closer`).

---

## 4. RESTful API & Serialization Standards

### 4.1 HTTP Verbs & Semantics
- `GET`: Safe, idempotent, cached. No server state modification.
- `POST`: Non-idempotent resource creation or action execution.
- `PUT`: Idempotent full replacement of a resource.
- `PATCH`: Partial update of a resource.
- `DELETE`: Idempotent removal.

### 4.2 Standard Error Response Payload
API errors should return a structured JSON response:
```json
{
  "error": {
    "code": "INVALID_INPUT",
    "message": "The email provided is not formatted correctly.",
    "details": [
      {
        "field": "email",
        "issue": "Invalid email syntax"
      }
    ],
    "traceId": "req_01h8q0129"
  }
}
```

### 4.3 Pagination
- Always enforce maximum limits on list endpoints (e.g. `limit=50`, `max_limit=100`).
- Prefer cursor-based pagination for high-volume or rapidly changing datasets.
