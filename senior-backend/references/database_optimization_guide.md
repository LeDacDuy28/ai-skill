# Senior Backend: Database Optimization & Migration Engineering

High-performance database engineering guide for PostgreSQL, MySQL, Prisma, TypeORM, and SQLAlchemy.

---

## 1. Indexing Mastery & Query Execution

### 1.1 The Leftmost Prefix Rule
When creating composite indexes like `CREATE INDEX idx_orders ON orders (tenant_id, status, created_at);`:

- ✅ Uses Index: `WHERE tenant_id = 't1'`
- ✅ Uses Index: `WHERE tenant_id = 't1' AND status = 'PAID'`
- ✅ Uses Index: `WHERE tenant_id = 't1' AND status = 'PAID' ORDER BY created_at DESC`
- ❌ **Cannot Use Index Efficiently:** `WHERE status = 'PAID'` (skips `tenant_id`)
- ⚠️ Partial Index Use: `WHERE tenant_id = 't1' AND created_at > NOW()` (uses index for `tenant_id` only, then filters)

> [!IMPORTANT]
> Always place columns evaluated by **equality (`=`) first**, followed by range operators (`<`, `>`, `BETWEEN`) or `ORDER BY`.

### 1.2 Partial Indexes
Save up to 90% index storage and write overhead by indexing only relevant subsets:

```sql
-- Index only active subscriptions (ignore millions of cancelled/expired rows)
CREATE INDEX idx_active_subscriptions 
ON subscriptions (user_id) 
WHERE status = 'ACTIVE';

-- Index only unsoft-deleted records
CREATE INDEX idx_users_active_email 
ON users (email) 
WHERE deleted_at IS NULL;
```

### 1.3 Covering Indexes (Index-Only Scans)
Eliminate random heap fetches completely by including non-key payload columns:

```sql
-- PostgreSQL:
CREATE INDEX idx_user_lookup 
ON users (tenant_id, email) 
INCLUDE (id, password_hash, status);

-- This query is resolved 100% in RAM via Index-Only Scan:
SELECT id, password_hash, status 
FROM users 
WHERE tenant_id = 't_1' AND email = 'duy@example.com';
```

---

## 2. Eliminating the N+1 Query Problem

### 2.1 The Symptom
Fetching 100 orders and looping to fetch the customer for each order triggers $1 + 100 = 101$ database roundtrips:

```typescript
// ❌ N+1 ANTI-PATTERN:
const orders = await prisma.order.findMany({ where: { status: 'PENDING' } });
for (const order of orders) {
  order.customer = await prisma.customer.findUnique({ where: { id: order.customerId } });
}
```

### 2.2 The Remediation (Eager Loading & Batching)

**Prisma Eager Fetch:**
```typescript
// ✅ Solved: Executes 2 parallel queries joined in memory
const orders = await prisma.order.findMany({
  where: { status: 'PENDING' },
  include: { customer: true }
});
```

**Dataloader Pattern (Microservices / GraphQL / Node):**
```typescript
import DataLoader from 'dataloader';

const customerLoader = new DataLoader<string, Customer>(async (customerIds) => {
  const customers = await prisma.customer.findMany({
    where: { id: { in: [...customerIds] } }
  });
  const customerMap = new Map(customers.map(c => [c.id, c]));
  return customerIds.map(id => customerMap.get(id) || null);
});

// Inside resolvers/services:
const customer = await customerLoader.load(order.customerId);
```

---

## 3. Zero-Downtime Schema Migrations (Expand & Contract)

Never execute breaking DDL (`DROP COLUMN`, `RENAME COLUMN`, `ALTER TABLE ... NOT NULL`) directly in production during rolling deployments!

### The 5-Phase Zero-Downtime Blueprint

```mermaid
graph LR
    P1[Phase 1: Expand<br/>Add new nullable column] --> P2[Phase 2: Dual-Write<br/>App writes to both columns]
    P2 --> P3[Phase 3: Backfill<br/>Batch script updates old rows]
    P3 --> P4[Phase 4: Switch Reads<br/>App reads only new column]
    P4 --> P5[Phase 5: Contract<br/>Drop old column & lock release]
```

### Example: Renaming `phone` to `phone_number`

1. **Phase 1 (Expand):**
   ```sql
   ALTER TABLE users ADD COLUMN phone_number VARCHAR(32);
   ```
2. **Phase 2 (Dual-Write):**
   Deploy application code that writes to **both** `phone` and `phone_number`, but still reads from `phone`.
3. **Phase 3 (Backfill):**
   Run background chunked updater without locking the entire table:
   ```sql
   -- Backfill in batches of 5,000 rows
   UPDATE users 
   SET phone_number = phone 
   WHERE phone_number IS NULL AND phone IS NOT NULL 
     AND id BETWEEN :start_id AND :end_id;
   ```
4. **Phase 4 (Read Switch):**
   Deploy app update to read from `phone_number` and write to `phone_number`.
5. **Phase 5 (Contract):**
   Drop the old unused column after verifying no queries target it:
   ```sql
   ALTER TABLE users DROP COLUMN phone;
   ```

---

## 4. Concurrency & Locking Strategies

### 4.1 Optimistic Locking (Recommended for High Read, Low Conflict)
Add a `version` column to the entity:

```typescript
// Update with version check:
const updated = await prisma.wallet.updateMany({
  where: {
    id: walletId,
    version: currentVersion
  },
  data: {
    balance: { decrement: amount },
    version: { increment: 1 }
  }
});

if (updated.count === 0) {
  throw new ConflictError('Concurrent modification detected. Please retry.');
}
```

### 4.2 Pessimistic Locking with SKIP LOCKED (Job Queues / Booking)
Avoid thread lock contention in multi-worker consumers:

```sql
-- Worker retrieves 1 pending job without blocking other workers:
SELECT * FROM background_jobs 
WHERE status = 'QUEUED' 
ORDER BY priority DESC, id ASC 
LIMIT 1 
FOR UPDATE SKIP LOCKED;
```

> [!CAUTION]
> Never hold a database transaction open while calling external third-party HTTP APIs (e.g. Stripe, AWS). An API timeout will exhaust your entire DB connection pool.
