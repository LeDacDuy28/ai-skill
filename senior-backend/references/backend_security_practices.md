# Senior Backend: Security Engineering & OWASP API Hardening

Production security guidelines for protecting backend APIs, microservices, and databases against vulnerabilities and data leaks.

---

## 1. OWASP API Security Top 10 (2023) Defense

### 1.1 API1: Broken Object Level Authorization (BOLA / IDOR)
**The Vulnerability:** An authenticated user modifies `/api/v1/documents/9921` belonging to another tenant because the backend only checks if user is logged in, not if they own resource 9921.

**Enforce Tenant Scoping on Every Query:**
```typescript
// ❌ VULNERABLE:
const doc = await prisma.document.findUnique({ where: { id: req.params.id } });

// ✅ HARDENED: Always filter by authenticated tenantId & userId
const doc = await prisma.document.findFirst({
  where: {
    id: req.params.id,
    tenantId: req.user.tenantId // Cryptographically derived from JWT
  }
});
if (!doc) throw new NotFoundError('Document not found');
```

---

### 1.2 API3: Broken Object Property Level Authorization (Mass Assignment)
**The Vulnerability:** An attacker injects `{"role": "ADMIN", "isSuperuser": true}` into a profile update request.

**Use Whitelist DTO Schemas (Zod):**
```typescript
// Enforce strict schema stripping unknown or sensitive fields:
const UpdateProfileDto = z.object({
  displayName: z.string().min(2).max(50),
  bio: z.string().max(250).optional(),
  avatarUrl: z.string().url().optional()
}).strict(); // Rejects any extra keys like role or permissions
```

---

## 2. Authentication: Short-Lived JWT + Refresh Token Rotation

Never store long-lived JWTs in `localStorage` (vulnerable to XSS). Use Short-lived JWTs paired with Rotating Refresh Tokens stored in secure cookies:

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant Server
    participant Redis

    Client->>Server: POST /auth/login (credentials)
    Server->>Server: Verify bcrypt hash + MFA
    Server->>Redis: Store RefreshToken Family [Family_ID, Token_V1]
    Server-->>Client: 200 OK + Set-Cookie: refreshToken (HttpOnly, SameSite=Strict) + { accessToken (15m) }

    Note over Client,Server: Access token expires after 15 minutes

    Client->>Server: POST /auth/refresh (Cookie: refreshToken)
    alt Token is Valid Token_V1
        Server->>Redis: Invalidate Token_V1, Issue Token_V2 in Family
        Server-->>Client: New accessToken + Set-Cookie: Token_V2
    else Token was already used (Stolen Token Replay!)
        Server->>Redis: REVOKE ENTIRE FAMILY [Family_ID]
        Server-->>Client: 401 Unauthorized (Force re-login)
    end
```

### Secure Cookie Configuration:
```typescript
res.cookie('refreshToken', token, {
  httpOnly: true,              // Inaccessible to document.cookie (XSS immune)
  secure: true,                // HTTPS only
  sameSite: 'strict',          // Protects against CSRF
  path: '/api/v1/auth/refresh', // Restricted scope
  maxAge: 7 * 24 * 3600 * 1000  // 7 days
});
```

---

## 3. Timing Attack Mitigation

When verifying API keys, webhooks signatures, or reset tokens, standard string comparison (`===`) leaks timing information based on character-by-character mismatch location.

```typescript
import crypto from 'crypto';

export function timingSafeCompare(known: string, received: string): boolean {
  const bufA = Buffer.from(known, 'utf8');
  const bufB = Buffer.from(received, 'utf8');

  // If buffer lengths differ, still execute timingSafeEqual against dummy to prevent length leakage
  if (bufA.length !== bufB.length) {
    crypto.timingSafeEqual(bufA, bufA);
    return false;
  }
  return crypto.timingSafeEqual(bufA, bufB);
}
```

---

## 4. Multi-Tenancy Isolation with PostgreSQL RLS (Row-Level Security)

Defense-in-depth: Even if a developer forgets a `tenant_id` filter in application code, the database engine enforces tenant boundaries.

```sql
-- 1. Enable RLS on table
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;

-- 2. Define Tenant Isolation Policy
CREATE POLICY tenant_isolation_policy ON documents
  USING (tenant_id = current_setting('app.current_tenant_id', true));

-- 3. Set tenant context in each connection transaction:
BEGIN;
SET LOCAL app.current_tenant_id = 'tenant_xyz123';
SELECT * FROM documents; -- Automatically filters to tenant_xyz123 only!
COMMIT;
```

---

## 5. Security Headers & Defense in Depth

```typescript
import helmet from 'helmet';
import rateLimit from 'express-rate-limit';

// 1. HTTP Security Headers
app.use(helmet({
  contentSecurityPolicy: true,
  hidePoweredBy: true,
  hsts: { maxAge: 31536000, includeSubDomains: true, preload: true }
}));

// 2. Rate Limiting on Authentication Endpoints
const authLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 10,                   // 10 requests per IP
  standardHeaders: true,
  legacyHeaders: false,
  message: {
    type: 'https://api.example.com/errors/too-many-requests',
    title: 'Too Many Requests',
    status: 429,
    detail: 'Too many authentication attempts. Please try again in 15 minutes.'
  }
});
app.use('/api/v1/auth', authLimiter);
```

> [!CAUTION]
> Always sanitize structured JSON logs before writing to disk or aggregators. Mask authorization headers, passwords, credit card numbers, and PII keys.
