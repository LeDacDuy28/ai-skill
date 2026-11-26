---
name: senior-backend
description: >-
  Senior backend engineering and architecture skill for designing and building production-grade backend systems across Node.js/TypeScript (Express, NestJS, Fastify), Python (FastAPI, Django), Go, and SQL/NoSQL databases. Covers Clean Architecture / Hexagonal, API contract design, database indexing, N+1 query optimization, zero-downtime schema migrations (expand/contract), OWASP API security (BOLA/IDOR, mass assignment), JWT with rotating refresh tokens, rate limiting, and Redis caching. Activate when asked to design backend architecture, build or scaffold REST/GraphQL APIs, audit or review backend code, optimize database queries, fix N+1 problems, design zero-downtime migrations, or implement authentication/authorization guards.
---

# Senior Backend Engineering Skill for Antigravity IDE

A comprehensive, production-grade backend engineering toolkit tailored for Google Antigravity IDE. Combines automated static analysis, database migration safety verification, Clean Architecture scaffolding, and architectural reference patterns to build scalable, resilient, and secure backend systems.

---

## 1. Automated Backend Engineering Scripts

This skill bundles three zero-dependency Python tools located in `scripts/`:

### 1.1 Backend Architecture & Route Analyzer (`scripts/backend_arch_analyzer.py`)
Performs static analysis on backend route declarations, detecting missing authorization guards, wildcard CORS configurations, mass assignment vulnerabilities, direct DB queries in controllers, and unhandled errors.

```bash
# Analyze current backend project with CLI summary
python ~/.gemini/config/skills/senior-backend/scripts/backend_arch_analyzer.py .

# Generate Markdown report for Antigravity review
python ~/.gemini/config/skills/senior-backend/scripts/backend_arch_analyzer.py ./server --format markdown --output backend_audit.md
```

### 1.2 Database Query & Migration Safety Analyzer (`scripts/db_query_analyzer.py`)
Audits database schemas (Prisma, SQL), queries, and migrations. Detects N+1 loops, unindexed foreign keys, unbounded queries lacking `LIMIT`, raw SQL interpolation, and destructive zero-downtime migration violations (`DROP COLUMN`, `RENAME COLUMN`, `NOT NULL` without default).

```bash
# Scan database schemas, queries, and migrations
python ~/.gemini/config/skills/senior-backend/scripts/db_query_analyzer.py .

# Output formatted markdown audit
python ~/.gemini/config/skills/senior-backend/scripts/db_query_analyzer.py ./prisma --format markdown
```

### 1.3 Clean Architecture API Scaffolder (`scripts/api_contract_scaffolder.py`)
Generates production-grade, layered backend modules (Controller, Service, Repository, DTO validation, RFC 7807 error envelopes) for Express/TypeScript or FastAPI.

```bash
# Scaffold an Order module for TypeScript Express
python ~/.gemini/config/skills/senior-backend/scripts/api_contract_scaffolder.py Order --framework express-ts --output-dir ./src/modules/orders

# Preview FastAPI resource generation (dry run)
python ~/.gemini/config/skills/senior-backend/scripts/api_contract_scaffolder.py Payment --framework fastapi --dry-run
```

---

## 2. In-Depth Architectural Reference Guides

Consult these reference documents in `references/` for deep technical guidance:

- [API Design Patterns](./references/api_design_patterns.md): RESTful URI conventions, HTTP status code matrix, distributed idempotency keys with Redis, Keyset/Cursor-based pagination vs Offset degradation, RFC 7807 Problem Details error envelopes, and Clean Architecture layering.
- [Database Optimization Guide](./references/database_optimization_guide.md): Indexing mastery (B-Tree, Leftmost Prefix Rule, Covering & Partial indexes), N+1 query elimination across ORMs (Prisma, TypeORM, SQLAlchemy, Dataloader), Zero-Downtime Schema Migrations (5-Phase Expand & Contract), and Concurrency Locking (Optimistic vs Pessimistic `SKIP LOCKED`).
- [Backend Security Practices](./references/backend_security_practices.md): OWASP API Top 10 hardening (BOLA/IDOR prevention, Mass Assignment blocking), Short-lived JWT + Refresh Token Rotation with replay revocation, Constant-time comparisons, PostgreSQL Row-Level Security (RLS) multi-tenancy, and rate limiting defense.

---

## 3. Antigravity Backend Engineering Workflow

When building, reviewing, or refactoring backend systems in Antigravity IDE, follow this systematic procedure:

### Phase 1: Context & Stack Discovery
1. Identify the backend stack, ORM, and database:
   - Check `package.json`, `pyproject.toml`, or `go.mod`.
   - Inspect database schemas (`schema.prisma`, `models/`, `migrations/`).
2. Map existing route endpoints, middleware chains, and authentication layers.

### Phase 2: Automated Health & Security Audit
1. Run `python ~/.gemini/config/skills/senior-backend/scripts/backend_arch_analyzer.py .` to detect architectural anti-patterns, unprotected sensitive endpoints, or leaky error responses.
2. Run `python ~/.gemini/config/skills/senior-backend/scripts/db_query_analyzer.py .` to pinpoint N+1 loops and unsafe database operations.

### Phase 3: Architectural Design & Implementation
1. Enforce strict **Clean Architecture Layering**:
   - **Controller:** Request parsing, DTO schema validation, HTTP response formatting.
   - **Service / Use Case:** Core business invariants, multi-step transaction orchestration.
   - **Repository:** Encapsulated ORM / SQL queries.
2. Ensure API consistency:
   - Use plural nouns for endpoints (`/orders`, `/users`).
   - Use `Idempotency-Key` headers for financial / non-idempotent mutations.
   - Return standard RFC 7807 Problem Details on errors with an opaque `traceId`.

### Phase 4: Database & Query Performance Tuning
1. **Index Optimization:**
   - Verify every foreign key and frequent filter column is indexed.
   - Use partial indexes (`WHERE status = 'ACTIVE'`) to minimize memory footprints.
2. **Prevent N+1 Queries:**
   - Replace loops executing queries with batch queries (`in: [...]`) or Dataloaders.
3. **Cursor Pagination:**
   - Enforce keyset pagination `(created_at, id) < (cursor_time, cursor_id)` on tables with $>10,000$ rows.

### Phase 5: Security Hardening (OWASP API Top 10)
1. **Prevent BOLA/IDOR:** Always filter database operations by authenticated tenant ID:
   ```typescript
   // Ensure queries are scoped to the authenticated caller
   where: { id: resourceId, tenantId: req.user.tenantId }
   ```
2. **Prevent Mass Assignment:** Always use `.strict()` schema parsers (Zod, Pydantic) to strip unauthorized fields (`role`, `is_admin`).
3. **Safe Secrets & Cookies:** Ensure refresh tokens use `HttpOnly, Secure, SameSite=Strict` cookies.

### Phase 6: Antigravity Code Delivery & Verification
When providing recommendations or editing code:
1. **Clickable Links:** Always format file and line references as clickable links:
   - `[order.service.ts:45](file:///path/to/order.service.ts#L45)`
2. **Alert Callouts:** Emphasize trade-offs and risks using Antigravity alerts:
   - `> [!CAUTION]` for security vulnerabilities (IDOR, SQL injection) or table locks.
   - `> [!WARNING]` for performance cliffs (N+1 queries, offset pagination).
   - `> [!TIP]` for indexing, caching, or cleaner architecture patterns.
3. **Actionable Diffs:** Provide ready-to-apply diff snippets showing the exact before-and-after fix.
