# Senior Backend: API Design Patterns & Architecture

A rigorous engineering guide to designing scalable, maintainable, and resilient APIs for production systems.

---

## 1. RESTful API Design Standards

### 1.1 URI Hierarchy & Resource Modeling
- **Use plural nouns for resource collections:**
  - Good: `/api/v1/orders`, `/api/v1/users/42/subscriptions`
  - Bad: `/api/v1/getOrder`, `/api/v1/user_subscription`
- **Sub-resources for relationships:**
  - Keep nesting depth $\le 2$. Deep paths (`/orgs/:id/teams/:id/members/:id/roles`) should be flattened into top-level resources with query filters:
  - Better: `/api/v1/team-memberships?team_id=123`
- **Actions that don't map to CRUD:**
  - Use controller actions with sub-paths: `POST /api/v1/orders/123/cancel` or `POST /api/v1/invoices/456/reissue`.

### 1.2 HTTP Verbs & Status Code Matrix

| Verb | Semantics | Idempotent | Success Code | Error Codes |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | Read resource | Yes | `200 OK` | `404 Not Found`, `400 Bad Request` |
| `POST` | Create resource or execute RPC action | No | `201 Created` / `202 Accepted` | `400 Bad Request`, `409 Conflict`, `422 Unprocessable` |
| `PUT` | Complete replacement of resource | Yes | `200 OK` / `204 No Content` | `400 Bad Request`, `404 Not Found` |
| `PATCH` | Partial update of resource | No (can be) | `200 OK` | `400 Bad Request`, `422 Unprocessable` |
| `DELETE` | Remove resource | Yes | `204 No Content` / `200 OK` | `404 Not Found` |

> [!TIP]
> Always return `201 Created` with a `Location: /api/v1/resources/:id` response header when a new resource is persisted.

---

## 2. Idempotency Architecture

For payment operations, checkout mutations, and non-idempotent `POST` requests, implement distributed idempotency with Redis:

```typescript
import { Request, Response, NextFunction } from 'express';
import { redis } from '../lib/redis';

export async function idempotencyMiddleware(req: Request, res: Response, next: NextFunction) {
  const key = req.headers['idempotency-key'] as string;
  if (!key) return next();

  const cacheKey = `idempotency:${req.user?.tenantId}:${key}`;
  
  // Try acquiring lock with NX (Not Exists) and 60s TTL
  const acquired = await redis.set(`${cacheKey}:lock`, '1', 'PX', 10000, 'NX');
  if (!acquired) {
    return res.status(409).json({
      type: 'https://api.example.com/errors/conflict',
      title: 'Conflict',
      status: 409,
      detail: 'A request with this idempotency key is currently being processed.'
    });
  }

  // Check if previously executed and cached
  const cachedResponse = await redis.get(cacheKey);
  if (cachedResponse) {
    const { status, body, headers } = JSON.parse(cachedResponse);
    return res.status(status).set(headers).json(body);
  }

  // Intercept response write to cache the output
  const originalJson = res.json.bind(res);
  res.json = (body: any) => {
    if (res.statusCode >= 200 && res.statusCode < 300) {
      redis.set(cacheKey, JSON.stringify({ status: res.statusCode, body }), 'EX', 86400); // 24h
    }
    redis.del(`${cacheKey}:lock`);
    return originalJson(body);
  };

  next();
}
```

---

## 3. Pagination: Keyset (Cursor) vs Offset

### 3.1 Why Offset-Limit Degrades (`OFFSET 100000`)
`SELECT * FROM orders ORDER BY created_at DESC LIMIT 20 OFFSET 100000;`  
Postgres must scan 100,020 rows from disk, sort them, discard 100,000, and return 20. As the table grows, query time spikes from 2ms to 2000ms.

### 3.2 Production Keyset Cursor Pagination
Use a composite tuple cursor `(created_at, id)`:

```sql
-- Fetch page 1:
SELECT id, title, created_at 
FROM orders 
WHERE tenant_id = 't_123'
ORDER BY created_at DESC, id DESC 
LIMIT 21; -- Fetch limit + 1 to know if hasNextPage is true

-- Fetch page 2 using cursor from last item:
SELECT id, title, created_at 
FROM orders 
WHERE tenant_id = 't_123'
  AND (created_at, id) < ('2026-10-19T20:00:00Z', 'ord_abc999')
ORDER BY created_at DESC, id DESC 
LIMIT 21;
```

**Cursor Encoding Format:**
Encode `Buffer.from(JSON.stringify({ createdAt, id })).toString('base64url')` to return an opaque `next_cursor` to clients.

---

## 4. Standardized Error Handling (RFC 7807)

Never expose raw `Error: syntax error at or near` or stack traces. Use standard Problem Details envelopes:

```json
{
  "type": "https://api.example.com/errors/validation-failed",
  "title": "Validation Failed",
  "status": 422,
  "detail": "The request payload failed schema validation.",
  "instance": "/api/v1/orders",
  "invalid_params": [
    {
      "name": "amount",
      "reason": "Amount must be a positive integer in cents."
    }
  ]
}
```

### Centralized Exception Handler (TypeScript)
```typescript
export function errorHandler(err: any, req: Request, res: Response, next: NextFunction) {
  const isDev = process.env.NODE_ENV === 'development';
  const status = err.statusCode || 500;
  
  const problemDetails = {
    type: err.type || 'https://api.example.com/errors/internal-server-error',
    title: err.title || (status === 500 ? 'Internal Server Error' : 'Request Error'),
    status: status,
    detail: status === 500 && !isDev ? 'An unexpected error occurred. Please contact support.' : err.message,
    instance: req.originalUrl,
    traceId: req.headers['x-request-id'] || req.id,
    ...(err.invalidParams && { invalid_params: err.invalidParams })
  };

  // Structured log for observability
  logger.error({ err, problemDetails, req: { method: req.method, url: req.url } });

  res.status(status).contentType('application/problem+json').json(problemDetails);
}
```

---

## 5. Clean Architecture Layering

Enforce strict unidirectional dependency flow:

```mermaid
graph TD
    A[Presentation Layer: Controllers / HTTP / WebSockets] --> B[Application Layer: Use Cases / Services]
    B --> C[Domain Layer: Entities / Business Invariants]
    B --> D[Infrastructure Layer: Database / Repositories / External APIs]
    D -.-> B
```

### Rules of Engagement:
1. **Controllers** only deserialize HTTP input, validate with DTOs (Zod/Pydantic), pass data to Services, and format HTTP responses. No SQL or ORM logic allowed!
2. **Services / Use Cases** contain core business logic, orchestrate transactions, and depend only on repository abstractions (`IRepository`), never concrete DB drivers.
3. **Repositories** encapsulate raw ORM queries (`prisma`, `typeorm`, `sql`).
4. **Domain Entities** are clean and framework-agnostic.
