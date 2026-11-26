# Common Software Anti-Patterns & Remediations

This guide details common architectural and code-level anti-patterns frequently identified during code reviews, along with concrete before-and-after code solutions.

---

## 1. Silent Error Swallowing (The "Black Hole")

### Problem
Catching an exception without logging, rethrowing, or handling it causes bugs to fail silently, making debugging impossible.

```python
# ❌ Anti-Pattern: Silent swallowing
try:
    process_payment(order)
except Exception:
    pass  # Failure is completely hidden!
```

### Remediation
Always log the exception with context or translate it into an application-level error:

```python
# ✅ Remediated: Explicit logging & propagation
import logging

logger = logging.getLogger(__name__)

try:
    process_payment(order)
except PaymentGatewayError as err:
    logger.error("Payment failed for order %s: %s", order.id, err, exc_info=True)
    raise OrderProcessingError(f"Payment declined for order {order.id}") from err
```

---

## 2. The N+1 Database Query Problem

### Problem
Fetching a collection and then executing a separate database query for each item inside a loop degrades performance linearly with dataset size.

```typescript
// ❌ Anti-Pattern: N+1 queries
const users = await db.user.findMany();
for (const user of users) {
  // Executes 1 query per user in the list!
  user.posts = await db.post.findMany({ where: { authorId: user.id } });
}
```

### Remediation
Use eager loading, joins, or a batch query (`IN (...)`):

```typescript
// ✅ Remediated: Single batch query with join/include
const users = await db.user.findMany({
  include: {
    posts: true
  }
});
```

---

## 3. Asynchronous State Race Condition

### Problem
Reading state directly inside an asynchronous closure or callback uses stale values when multiple events fire concurrently.

```typescript
// ❌ Anti-Pattern: Stale closure state
const handleIncrement = () => {
  setTimeout(() => {
    setCount(count + 1); // If called 3 times rapidly, count only increments by 1!
  }, 100);
};
```

### Remediation
Use the updater function form that receives the previous current state:

```typescript
// ✅ Remediated: Functional state update
const handleIncrement = () => {
  setTimeout(() => {
    setCount((prev) => prev + 1);
  }, 100);
};
```

---

## 4. Unbounded Memory Leaks (Missing Cleanup)

### Problem
Registering global event listeners, interval timers, or streams without unregistering them when components or requests complete.

```typescript
// ❌ Anti-Pattern: Leaking window listener
useEffect(() => {
  window.addEventListener('resize', handleResize);
  // Missing cleanup function! Every remount attaches a new dangling listener.
}, []);
```

### Remediation
Always return a cleanup teardown function:

```typescript
// ✅ Remediated: Clean unsubscription
useEffect(() => {
  window.addEventListener('resize', handleResize);
  return () => {
    window.removeEventListener('resize', handleResize);
  };
}, [handleResize]);
```

---

## 5. SQL Injection via String Interpolation

### Problem
Constructing queries using string formatting or template literals exposes the database to injection attacks.

```python
# ❌ Anti-Pattern: String formatting in SQL query
cursor.execute(f"SELECT * FROM users WHERE email = '{user_email}' AND status = 'active'")
```

### Remediation
Use parameterized query placeholders provided by the database driver:

```python
# ✅ Remediated: Parameterized query
cursor.execute(
    "SELECT * FROM users WHERE email = %s AND status = 'active'",
    (user_email,)
)
```

---

## 6. Missing Outbound I/O Timeouts

### Problem
Network requests without explicit timeouts can hang indefinitely if the remote server drops packets, exhausting connection pools and worker threads.

```python
# ❌ Anti-Pattern: Default infinite timeout
response = requests.get("https://api.external-service.com/data")
```

### Remediation
Always configure connect and read timeouts explicitly:

```python
# ✅ Remediated: Strict 5-second timeout
response = requests.get(
    "https://api.external-service.com/data",
    timeout=(2.0, 5.0)  # (connect timeout, read timeout)
)
```

---

## 7. The "Boolean Trap" in Function Signatures

### Problem
Functions that take boolean flags make call sites unreadable and violate Single Responsibility:

```typescript
// ❌ Anti-Pattern: What do true and false mean?
createUser("Jane Doe", "jane@example.com", true, false, true);
```

### Remediation
Use an options object with descriptive keys:

```typescript
// ✅ Remediated: Self-documenting options parameter
interface CreateUserOptions {
  isAdmin?: boolean;
  sendWelcomeEmail?: boolean;
  requirePasswordReset?: boolean;
}

createUser("Jane Doe", "jane@example.com", {
  isAdmin: true,
  sendWelcomeEmail: false,
  requirePasswordReset: true
});
```

---

## 8. Unbounded In-Memory Caches

### Problem
Storing cached items in a global dictionary/map without a maximum size or eviction policy causes runaway memory consumption.

```typescript
// ❌ Anti-Pattern: Unbounded cache grows indefinitely
const cache = new Map<string, any>();

function getCachedData(key: string) {
  if (!cache.has(key)) {
    cache.set(key, computeHeavyValue(key));
  }
  return cache.get(key);
}
```

### Remediation
Use an LRU (Least Recently Used) cache with bounded capacity and TTL:

```typescript
// ✅ Remediated: Bounded LRU cache
import { LRUCache } from 'lru-cache';

const cache = new LRUCache<string, any>({
  max: 500,           // Maximum 500 entries
  ttl: 1000 * 60 * 10 // 10 minutes TTL
});
```
