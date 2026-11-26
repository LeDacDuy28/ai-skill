# Comprehensive Code Review Checklist

This checklist is the standard reference used by Antigravity to conduct thorough, rigorous, and constructive code reviews across pull requests, diffs, and codebase audits.

---

## 1. Architecture & System Design
- **Single Responsibility Principle (SRP):** Does each module, class, and function have one clear reason to change?
- **Separation of Concerns:** Are business logic, persistence/database access, transport/API controllers, and presentation layers strictly isolated?
- **Over-engineering vs. YAGNI:** Does the implementation solve the immediate problem without premature generalizations or unnecessary abstraction layers?
- **Dependency Inversion:** Are high-level business policies decoupled from low-level infrastructure details via interfaces or dependency injection?
- **Boundary Leaks:** Are domain entities leaking into API responses or external database schemas without DTO translation?

---

## 2. Security & OWASP Defense
- **Injection Attacks:**
  - SQL: Are queries parameterized? Are ORM methods safe from raw string formatting?
  - Command: Are shell commands parameterized without `shell=True` or direct string concatenation?
  - XSS: Are dynamic HTML inputs sanitized, escaped, or rendered safely using text bindings instead of `innerHTML`?
- **Authentication & Authorization:**
  - Is access control enforced on every endpoint, not just on the client UI?
  - Are user tokens and session identifiers validated cryptographically?
  - Does the endpoint verify object ownership (preventing Insecure Direct Object References - IDOR)?
- **Data Protection & Secrets:**
  - Are API keys, passwords, private keys, or tokens hardcoded in code or committed in configs?
  - Are sensitive values (passwords, PII, payment info) redacted from application logs?
  - Is data encrypted at rest and in transit (TLS enforced)?
- **Input Validation & Sanitization:**
  - Are inputs validated at the boundary against strict schemas (e.g. Zod, Pydantic, class-validator)?
  - Are file uploads restricted by MIME type, extension, and maximum size?

---

## 3. Performance & Resource Management
- **Database Access:**
  - Does the code trigger the N+1 query antipattern? (Use eager loading, joins, or batching).
  - Are database queries covered by appropriate indexes?
  - Are transactions kept short and free of outbound network calls?
- **Memory & Resource Hygiene:**
  - Are database connections, file handles, streams, and sockets properly closed (using `with`, `try-finally`, or `using`)?
  - Are event listeners, interval timers, and reactive subscriptions cleaned up upon component unmount?
  - Does any caching mechanism have a bounded size (e.g. LRU) or TTL to prevent memory leaks?
- **Network & I/O:**
  - Do all external HTTP requests and remote calls specify explicit connect and read timeouts?
  - Are payload sizes optimized (pagination, compression, selective fields)?

---

## 4. Concurrency & State Management
- **Race Conditions:**
  - Is shared mutable state protected by locks, mutexes, or atomic primitives?
  - In web applications, are concurrent updates to the same resource handled via optimistic locking (`version` field) or database constraints?
- **Idempotency:**
  - Are critical operations (payments, webhooks, order creation) idempotent using unique idempotency keys?
- **Async Execution:**
  - Are promises awaited properly? Are unhandled promise rejections prevented?
  - Are background tasks scheduled without blocking main event loops or HTTP worker threads?

---

## 5. Error Handling & Resilience
- **Explicit Exceptions:**
  - Are catch blocks catching specific error classes rather than swallowing all exceptions (`except Exception: pass` or `.catch(() => {})`)?
- **Graceful Degradation:**
  - If a non-critical third-party service fails, does the core application still function?
- **User-Facing Errors:**
  - Are internal stack traces and server details masked from user-facing error messages?
  - Are HTTP status codes used correctly (400, 401, 403, 404, 409, 422, 500)?
- **Retry Logic:**
  - Do network retries incorporate exponential backoff with jitter to avoid thundering herd issues?

---

## 6. Testing & Quality Assurance
- **TDD / Test Coverage:**
  - Do new features and bug fixes include automated tests?
  - For bug fixes, does a regression test prove the bug was reproduced and resolved?
- **Test Quality:**
  - Are edge cases (null, empty strings, maximum bounds, negative values) explicitly tested?
  - Are unit tests fast, isolated, and deterministic (no dependence on external live networks)?
  - Do tests test *behavior* rather than private implementation details?

---

## 7. API Design & Backward Compatibility
- **Contract Integrity:**
  - Does this change introduce breaking changes to public APIs, JSON response schemas, or database fields?
  - If fields are deprecated, are they marked with appropriate deprecation notices before removal?
- **Consistency:**
  - Are naming conventions consistent across endpoints (`camelCase` vs `snake_case`, plural nouns for resources)?
  - Are pagination patterns standard throughout the service?

---

## 8. Maintainability & Clean Code
- **The Boy Scout Rule:** Is the modified file left in a cleaner state than before?
- **Descriptive Naming:** Do variables, functions, and classes reveal intent without requiring explanatory comments?
- **Function Size & Complexity:** Are functions under ~40-50 lines, focused on a single task, and free of deeply nested branches (> 3-4 levels)?
- **Dead Code:** Is commented-out code, unused imports, or leftover debug statements removed?

---

## 9. Reviewer Comment Guidelines
When leaving comments in an Antigravity review:
1. **Categorize by Severity:**
   - `🚨 BLOCKER`: Prevents merge (security flaw, data corruption, broken build, critical bug).
   - `⚠️ WARNING`: High-priority issue (performance problem, missing test, unhandled edge case).
   - `🟡 IMPROVEMENT`: Maintainability or architecture suggestion.
   - `💡 NIT`: Minor styling, naming tweak, or optional cleanup.
2. **Be Constructive & Specific:** Explain *why* something is an issue and provide concrete code examples or diff snippets.
3. **Use Clickable Links:** Always reference affected code via clickable markdown links: `[filename](file:///path/to/file#L10-L20)`.
