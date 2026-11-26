# React & Next.js Performance Engineering Guidelines

This reference compiles prioritized React and Next.js performance rules maintained by Vercel Engineering alongside Next.js architectural doctrines, categorized by priority and impact.

---

## 🛑 DOCTRINE 1: STRICTLY RESTRICT CLIENT-SIDE RENDERING (CSR)

Client-Side Rendering adds JavaScript bundle weight, causes hydration mismatches, delays LCP, and introduces unnecessary loading spinners. In modern Next.js (App Router), **Server Components (RSC) are the mandatory default**.

### 1. The Leaf-Node Rule for `'use client'`

Never put `'use client'` at the page, layout, or data-fetching level. Push `'use client'` down to the furthest leaf components in the DOM tree.

```tsx
// ❌ CRITICAL ANTI-PATTERN: Whole page marked as client component
"use client";

export default function DashboardPage() {
  const [data, setData] = useState(null);
  useEffect(() => {
    fetch("/api/stats")
      .then((res) => res.json())
      .then(setData);
  }, []);

  return (
    <div>
      <Header />
      <StatsOverview data={data} />
      <InteractiveFilterButton />
    </div>
  );
}

// ✅ BEST PRACTICE: Server Component page, client boundary only at interactive leaf
// app/dashboard/page.tsx (Server Component by default)
export default async function DashboardPage() {
  const stats = await getStatsFromDatabase(); // Zero client JS! Direct DB query!

  return (
    <div>
      <Header />
      <StatsOverview data={stats} />
      {/* Only this tiny interactive button ships client JS */}
      <InteractiveFilterButton />
    </div>
  );
}
```

### 2. Passing Server Components as Children to Client Components

If a Client Component needs to wrap layout elements (e.g. an animated accordion or modal dialog), pass Server Components as `children` or props so the wrapped components remain rendered on the server with 0 client JS.

```tsx
// components/Modal.tsx
"use client";
export function Modal({ children }: { children: React.ReactNode }) {
  const [open, setOpen] = useState(false);
  return (
    <div>
      <button onClick={() => setOpen(true)}>Open</button>
      {open && <div className="dialog">{children}</div>}
    </div>
  );
}

// app/page.tsx (Server Component)
export default async function Page() {
  const data = await getHeavyData();
  return (
    <Modal>
      {/* HeavyServerList renders on server and sends 0 JS to client */}
      <HeavyServerList data={data} />
    </Modal>
  );
}
```

---

## 🛑 DOCTRINE 2: THE "GOODBYE useEffect" HANDBOOK

`useEffect` is an escape hatch for synchronizing with non-React systems. **95% of `useEffect` in legacy React codebases are bugs or anti-patterns** that harm performance by causing duplicate renders, layout thrashing, and uncoordinated waterfalls.

### Anti-Pattern 1: `useEffect` for Data Fetching

```tsx
// ❌ WRONG: Fetch-on-render waterfall, causes flash of empty state
function UserProfile({ id }: { id: string }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let ignore = false;
    fetch(`/api/user/${id}`)
      .then((res) => res.json())
      .then((data) => {
        if (!ignore) {
          setUser(data);
          setLoading(false);
        }
      });
    return () => {
      ignore = true;
    };
  }, [id]);

  if (loading) return <Spinner />;
  return <div>{user.name}</div>;
}

// ✅ RIGHT (Next.js Server Component): Instant HTML, zero waterfall, zero client JS
async function UserProfile({ id }: { id: string }) {
  const user = await getUser(id);
  return <div>{user.name}</div>;
}

// ✅ RIGHT (If strictly in a client leaf): Use SWR or TanStack Query
function UserProfileClient({ id }: { id: string }) {
  const { data: user, isLoading } = useSWR(`/api/user/${id}`, fetcher);
  if (isLoading) return <Spinner />;
  return <div>{user.name}</div>;
}
```

### Anti-Pattern 2: `useEffect` for Derived State

```tsx
// ❌ WRONG: Causes an unnecessary extra re-render cycle
function Cart({ items }: { items: CartItem[] }) {
  const [total, setTotal] = useState(0);

  useEffect(() => {
    setTotal(items.reduce((sum, item) => sum + item.price, 0));
  }, [items]);

  return <div>Total: ${total}</div>;
}

// ✅ RIGHT: Compute synchronously during render (or useMemo for heavy calculations)
function Cart({ items }: { items: CartItem[] }) {
  // Free, instantaneous, single-render computation
  const total = items.reduce((sum, item) => sum + item.price, 0);
  return <div>Total: ${total}</div>;
}
```

### Anti-Pattern 3: `useEffect` to Handle User Events

```tsx
// ❌ WRONG: Setting state just to trigger an effect
function BuyButton({ product }: { product: Product }) {
  const [submitted, setSubmitted] = useState(false);

  useEffect(() => {
    if (submitted) {
      postPurchase(product.id);
      showNotification("Purchased!");
    }
  }, [submitted]);

  return <button onClick={() => setSubmitted(true)}>Buy</button>;
}

// ✅ RIGHT: Execute actions directly in the event handler or Server Action
function BuyButton({ product }: { product: Product }) {
  const handleBuy = async () => {
    await buyProductAction(product.id); // Next.js Server Action
    showNotification("Purchased!");
  };

  return <button onClick={handleBuy}>Buy</button>;
}
```

### Anti-Pattern 4: `useEffect` to Reset State on Prop Change

```tsx
// ❌ WRONG: Flickers stale data from previous user before effect fires
function ProfileEditor({ userId }: { userId: string }) {
  const [comment, setComment] = useState("");

  useEffect(() => {
    setComment("");
  }, [userId]);

  return (
    <textarea value={comment} onChange={(e) => setComment(e.target.value)} />
  );
}

// ✅ RIGHT: Pass key to force React to reset component state cleanly
function ProfilePage({ userId }: { userId: string }) {
  return <ProfileEditor key={userId} userId={userId} />;
}
```

### The ONLY Valid Uses of `useEffect`:

1. Subscribing to an external, non-React DOM API (e.g. `window.matchMedia`, `ResizeObserver`, custom Canvas animation loops) with a cleanup return function.
2. Initializing a browser-only imperative 3rd party SDK (e.g. Mapbox, Video player) that lacks a declarative React wrapper.

---

## 🛑 DOCTRINE 4: SEPARATION OF CONCERNS — THIN COMPONENTS & DATA ABSTRACTION

**Never dump data queries, mathematical transformations, business validations, and JSX rendering into a single monolithic component or page file.**

Components and pages should be **thin view orchestrators**. Their only job is to request data, delegate mutations, and render markup.

### 1. Server Data Logic: Extract to Data Access Layer (`lib/services/` or `lib/dal/`)

```tsx
// ❌ CRITICAL ANTI-PATTERN: Fat page mixing Prisma, calculations, and UI
// app/orders/[id]/page.tsx
export default async function OrderPage({ params }: { params: { id: string } }) {
  // Raw database queries mixed directly in page
  const order = await prisma.order.findUnique({
    where: { id: params.id },
    include: { items: true, customer: true, discounts: true },
  });

  if (!order) notFound();

  // Heavy business calculations & data transformations mixed in page
  const subtotal = order.items.reduce((sum, item) => sum + item.price * item.quantity, 0);
  const tax = subtotal * 0.08;
  const discountTotal = order.discounts
    .filter(d => d.active && new Date(d.expiresAt) > new Date())
    .reduce((sum, d) => sum + (d.type === 'PERCENT' ? subtotal * (d.value / 100) : d.value), 0);
  const total = Math.max(0, subtotal + tax - discountTotal);

  return (
    <div className="order-container">
      <h1>Order #{order.id}</h1>
      <div>Customer: {order.customer.name}</div>
      <div>Subtotal: ${subtotal.toFixed(2)}</div>
      <div>Tax: ${tax.toFixed(2)}</div>
      <div>Discount: -${discountTotal.toFixed(2)}</div>
      <h2>Final Total: ${total.toFixed(2)}</h2>
      {/* 150 more lines of JSX... */}
    </div>
  );
}

// ✅ BEST PRACTICE: Abstract data query & domain logic into lib/services/order.service.ts
// lib/services/order.service.ts
export async function getOrderSummary(orderId: string) {
  const order = await prisma.order.findUnique({
    where: { id: orderId },
    include: { items: true, customer: true, discounts: true },
  });
  if (!order) return null;

  const subtotal = calculateSubtotal(order.items);
  const tax = calculateTax(subtotal);
  const discount = calculateActiveDiscounts(order.discounts, subtotal);
  const total = Math.max(0, subtotal + tax - discount);

  return { order, subtotal, tax, discount, total };
}

// app/orders/[id]/page.tsx (Clean, thin orchestrator: ~20 lines!)
import { getOrderSummary } from '@/lib/services/order.service';
import { OrderSummaryCard } from '@/components/orders/OrderSummaryCard';

export default async function OrderPage({ params }: { params: { id: string } }) {
  const summary = await getOrderSummary(params.id);
  if (!summary) notFound();

  return (
    <main className="max-w-4xl mx-auto p-6">
      <OrderSummaryCard summary={summary} />
    </main>
  );
}
```

### 2. Client Interactive Logic: Extract to Custom Hooks (`hooks/`)

When a Client Component requires stateful filtering, pagination, search debouncing, or form handling, **extract that state machine into a custom hook**. The component itself should only wire up the UI.

```tsx
// ❌ ANTI-PATTERN: Fat client component with 100 lines of state management
'use client';
export function ProductCatalog({ initialProducts }: { initialProducts: Product[] }) {
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('all');
  const [sortBy, setSortBy] = useState<'price-asc' | 'price-desc'>('price-asc');
  const [currentPage, setCurrentPage] = useState(1);
  // 50 lines of filtering, debouncing, sorting, and pagination logic inline...
  // Followed by 100 lines of table JSX...
}

// ✅ BEST PRACTICE: Extract logic to custom hook
// hooks/useProductFilters.ts
export function useProductFilters(products: Product[]) {
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('all');
  const [sortBy, setSortBy] = useState<'price-asc' | 'price-desc'>('price-asc');
  const [page, setPage] = useState(1);

  const filteredProducts = useMemo(() => {
    return filterAndSortProducts(products, { search, category, sortBy });
  }, [products, search, category, sortBy]);

  const paginatedItems = useMemo(() => {
    return paginate(filteredProducts, page, 20);
  }, [filteredProducts, page]);

  return {
    search, setSearch,
    category, setCategory,
    sortBy, setSortBy,
    page, setPage,
    items: paginatedItems,
    totalCount: filteredProducts.length,
  };
}

// components/ProductCatalog.tsx (Thin presentational component)
'use client';
import { useProductFilters } from '@/hooks/useProductFilters';

export function ProductCatalog({ initialProducts }: { initialProducts: Product[] }) {
  const { search, setSearch, items, page, setPage } = useProductFilters(initialProducts);

  return (
    <section>
      <SearchBar value={search} onChange={setSearch} />
      <ProductGrid items={items} />
      <Pagination current={page} onPageChange={setPage} />
    </section>
  );
}
```

---

## 🛑 DOCTRINE 5: CODE DOCUMENTATION INTEGRITY — NO MEANINGLESS COMMENTS, HIGH-SIGNAL & FRESH ONLY

**Comments must never state what the code already clearly says. If a comment exists, it must provide high-signal context and must be completely accurate and up-to-date.**

### 1. Banned: Meaningless, Obvious & Redundant Comments

Do not add noise that clutters the screen and wastes LLM token context.

```tsx
// ❌ CRITICAL ANTI-PATTERN: Obvious noise restating the code
// Define user state
const [user, setUser] = useState<User | null>(null);

// Effect to fetch user data on mount
useEffect(() => {
  getUser();
}, []);

// Handle button click
const handleClick = () => {
  submitForm();
};

// Render component
return (
  <div>
    {/* User name */}
    <h1>{user.name}</h1>
    {/* Submit button */}
    <button onClick={handleClick}>Submit</button>
  </div>
);

// ✅ BEST PRACTICE: Self-documenting code with zero noise
const [user, setUser] = useState<User | null>(null);
const handleSubmit = () => submitForm();

return (
  <div>
    <h1>{user.name}</h1>
    <button onClick={handleSubmit}>Submit</button>
  </div>
);
```

### 2. Banned: Commented-Out Dead Code

Never leave dead or superseded code blocks in the repository. Trust Git version control for history.

```tsx
// ❌ WRONG: Zombie code left behind
// const discountedTotal = calculateLegacyDiscount(items);
// if (isHoliday) {
//   return <HolidayPromo items={items} />;
// }
return <StandardCheckout items={items} />;

// ✅ RIGHT: Clean, active code only
return <StandardCheckout items={items} />;
```

### 3. Allowed & Encouraged: High-Value Comments Explaining the "WHY"

Use comments exclusively when the code itself cannot express the hidden rationale:

```tsx
// ✅ EXCELLENT: Explains a non-obvious browser quirk or performance trade-off
// Workaround for Safari 16.4 flexbox height calculation bug:
// Without min-height: 0, Safari collapses child overflow-y containers inside nested flex columns.
containerRef.current.style.minHeight = '0px';

// ✅ EXCELLENT: Explains an architectural decision or business rule
// Business Rule (Policy #3.4): Enterprise tenants require cryptographic audit hashing.
// We defer this non-blocking calculation via after() to keep TTFB below 80ms.
after(async () => {
  await recordAuditHash(payload);
});
```

### 4. Freshness Mandate: Stale Comments Are Bugs

An outdated comment is more dangerous than no comment because it misleads future maintainers and AI coding assistants.
- **Whenever you modify a function's behavior, parameters, or return shape, you MUST update or delete its existing comments.**
- If a comment contradicts the code, treat it as a **Severity 1 defect** and resolve it immediately.

---

## Priority 1: Eliminating Waterfalls (CRITICAL)

Unnecessary sequential `await` calls multiply latency across networks.

### `async-parallel` - Use Promise.all() for independent operations

```typescript
// ❌ Bad: Sequential waterfall (takes timeA + timeB)
const user = await fetchUser(id);
const posts = await fetchPosts(id);

// ✅ Good: Concurrent execution (takes max(timeA, timeB))
const [user, posts] = await Promise.all([fetchUser(id), fetchPosts(id)]);
```

### `async-api-routes` - Start independent promises immediately in Route Handlers & Server Actions

In API Route Handlers and Server Actions, kick off independent async calls immediately before awaiting the first dependency.

```typescript
// ❌ Bad: config waits for auth, data waits for both
export async function GET() {
  const session = await auth();
  const config = await fetchConfig();
  const data = await fetchData(session.user.id);
  return Response.json({ data, config });
}

// ✅ Good: auth and config start in parallel; data starts as soon as session resolves
export async function GET() {
  const sessionPromise = auth();
  const configPromise = fetchConfig();
  const session = await sessionPromise;
  const [config, data] = await Promise.all([
    configPromise,
    fetchData(session.user.id),
  ]);
  return Response.json({ data, config });
}
```

### `async-cheap-condition-before-await` - Check cheap condition first

```typescript
// ❌ Bad: Awaiting remote flag before checking local condition
const isFeatureEnabled = await checkFeatureFlag("new-ui");
if (!user.isPremium) return null;

// ✅ Good: Test cheap local memory/prop condition before awaiting remote service
if (!user.isPremium) return null;
const isFeatureEnabled = await checkFeatureFlag("new-ui");
```

### `async-defer-await` - Move await into the branch where needed

```typescript
// ❌ Bad: Awaits unconditionally even if cached in local memory
const session = await getSession();
if (memoryCache.has(key)) return memoryCache.get(key);

// ✅ Good: Only await when cache misses
if (memoryCache.has(key)) return memoryCache.get(key);
const session = await getSession();
```

### `async-suspense-boundaries` - Stream slow components

```tsx
// ❌ Bad: Blocking the entire page render while waiting for slow recommendations
export default async function Page() {
  const feed = await getFeed();
  const recommendations = await getSlowRecommendations(); // blocks entire HTML
  return (
    <div>
      <Feed data={feed} />
      <Recs data={recommendations} />
    </div>
  );
}

// ✅ Good: Stream the slow section inside Suspense
export default async function Page() {
  const feed = await getFeed();
  return (
    <div>
      <Feed data={feed} />
      <Suspense fallback={<RecsSkeleton />}>
        <SlowRecommendations />
      </Suspense>
    </div>
  );
}
```

**Sharing a single promise across siblings with React 19 `use()`:**

```tsx
import { Suspense, use } from "react";

export default function Page() {
  const dataPromise = fetchData(); // Start fetch without awaiting

  return (
    <Suspense fallback={<Skeleton />}>
      <DataDisplay dataPromise={dataPromise} />
      <DataSummary dataPromise={dataPromise} />
    </Suspense>
  );
}

function DataDisplay({ dataPromise }: { dataPromise: Promise<Data> }) {
  const data = use(dataPromise);
  return <div>{data.content}</div>;
}

function DataSummary({ dataPromise }: { dataPromise: Promise<Data> }) {
  const data = use(dataPromise); // Reuses the same in-flight promise
  return <div>{data.summary}</div>;
}
```

**When NOT to use Suspense:**
- Critical data needed for layout positioning decisions.
- SEO-critical above-the-fold content.
- Small, fast queries where Suspense streaming overhead exceeds the benefit.
- Views where a loading-to-content jump harms CLS more than waiting for the data.

---

## Priority 2: Bundle Size Optimization (CRITICAL)

### `bundle-barrel-imports` - Avoid barrel files

```typescript
// ❌ Bad: Pulls in hundreds of icon modules and bloats build/chunk size
import { Search, ChevronDown, Check } from "lucide-react";

// ✅ Good: Direct path imports allow precise tree-shaking
import Search from "lucide-react/dist/esm/icons/search";
import ChevronDown from "lucide-react/dist/esm/icons/chevron-down";
import Check from "lucide-react/dist/esm/icons/check";
```

**Alternative: configure `optimizePackageImports` in `next.config`:**

```ts
// next.config.ts - transforms named imports into direct subpath imports at build time
const nextConfig = {
  experimental: {
    optimizePackageImports: ["lucide-react", "@mui/material", "date-fns"],
  },
};

export default nextConfig;
```

Libraries commonly affected by barrel-import bloat: `lucide-react`, `@mui/material`, `@mui/icons-material`, `@tabler/icons-react`, `react-icons`, `@headlessui/react`, `@radix-ui/react-*`, `lodash`, `ramda`, `date-fns`, `rxjs`, `react-use`.

### `bundle-dynamic-imports` - Use next/dynamic for heavy client components

```tsx
import dynamic from "next/dynamic";

// ❌ Bad: Statically bundling 500KB heavy chart library into main page bundle
// import HeavyChart from '@/components/HeavyChart';

// ✅ Good: Lazy load only when rendered on client
const HeavyChart = dynamic(() => import("@/components/HeavyChart"), {
  ssr: false,
  loading: () => <ChartSkeleton />,
});
```

### `bundle-defer-third-party` - Defer non-critical scripts

Use `next/script` with appropriate strategy:

```tsx
import Script from "next/script";

<Script
  src="https://www.googletagmanager.com/gtag/js?id=GA_MEASUREMENT_ID"
  strategy="lazyOnload" // Loads during browser idle time
/>;
```

---

## Priority 3: Server-Side Performance (HIGH)

### `server-cache-react` - Per-request deduplication with React.cache()

```typescript
import { cache } from "react";

// Multiple components calling getCurrentUser() in the same request share 1 execution
export const getCurrentUser = cache(async (token: string) => {
  return await db.user.findUnique({ where: { token } });
});
```

### `server-cache-lru` - Cross-request caching with LRUCache

`React.cache()` deduplicates within a single request. For data shared across sequential user actions within seconds, use an in-process LRU cache:

```typescript
import { LRUCache } from "lru-cache";

const cache = new LRUCache<string, User>({
  max: 1000,
  ttl: 5 * 60 * 1000,
});

export async function getCachedUser(id: string) {
  const hit = cache.get(id);
  if (hit) return hit;

  const user = await db.user.findUnique({ where: { id } });
  if (user) cache.set(id, user);
  return user;
}
```

- **Vercel Fluid Compute:** Multiple concurrent and sequential requests can share the same function instance, so an in-memory LRU cache persists across requests without external storage.
- **Traditional isolated serverless:** Each invocation runs in isolation; use Redis or an external KV store for cross-process caching.

### `server-serialization` - Minimize payload passed to Client Components

```tsx
// ❌ Bad: Passing full 50-field database record across RSC boundary
export default async function ServerPage() {
  const user = await db.user.findUnique(...);
  return <ClientUserProfile user={user} />;
}

// ✅ Good: Select only the required fields
export default async function ServerPage() {
  const user = await db.user.findUnique({
    select: { id: true, name: true, avatarUrl: true },
  });
  return <ClientUserProfile id={user.id} name={user.name} avatarUrl={user.avatarUrl} />;
}
```

### `server-after-nonblocking` - Use after() for background tasks (Next.js 15+)

```typescript
import { after } from "next/server";

export async function POST(req: Request) {
  const result = await processOrder(req);

  // Non-blocking: logs and analytics run without delaying the response
  after(async () => {
    await sendAuditLog(result);
    await trackAnalyticsEvent("order_completed");
  });

  return Response.json(result);
}
```

### `server-parallel-fetching` - Parallelize RSC fetches via component composition

Async Server Components execute sequentially down a component tree. Restructure independent data requirements as sibling RSCs or pass them via `children` so React fetches them in parallel.

```tsx
// ❌ Bad: Sidebar cannot start fetching until Page finishes fetchHeader()
export default async function Page() {
  const header = await fetchHeader();
  return (
    <div>
      <HeaderBar data={header} />
      <Sidebar />
    </div>
  );
}

// ✅ Good: Sibling async Server Components fetch concurrently
async function Header() {
  const header = await fetchHeader();
  return <HeaderBar data={header} />;
}

async function Sidebar() {
  const items = await fetchSidebarItems();
  return <nav>{items.map(renderItem)}</nav>;
}

export default function Page() {
  return (
    <div>
      <Header />
      <Sidebar />
    </div>
  );
}

// ✅ Also Good: Layout awaits its data while children (<Sidebar />) execute independently
async function Layout({ children }: { children: React.ReactNode }) {
  const header = await fetchHeader();
  return (
    <div>
      <HeaderBar data={header} />
      {children}
    </div>
  );
}
```

---

## Priority 4: Re-render & Rendering Performance (MEDIUM)

### `rerender-derived-state-no-effect` - Compute state during render

```typescript
// ❌ Bad: Triggering a second render cycle via useEffect
const [items, setItems] = useState([]);
const [filteredItems, setFilteredItems] = useState([]);
useEffect(() => {
  setFilteredItems(items.filter((i) => i.active));
}, [items]);

// ✅ Good: Derive during render (optionally wrapped in useMemo if calculation is heavy)
const filteredItems = useMemo(() => items.filter((i) => i.active), [items]);
```

### `rerender-functional-setstate` - Stable callbacks

```typescript
// ❌ Bad: handler must change whenever count changes
const increment = useCallback(() => setCount(count + 1), [count]);

// ✅ Good: callback identity remains permanent
const increment = useCallback(() => setCount((c) => c + 1), []);
```

### `rerender-defer-reads` - Defer state reads to usage point

Do not subscribe to reactive hooks (`useSearchParams()`, storage listeners) when the value is only read inside an event handler.

```tsx
// ❌ Bad: re-renders component whenever any query param changes
function ShareButton({ chatId }: { chatId: string }) {
  const searchParams = useSearchParams();
  const handleShare = () => shareChat(chatId, { ref: searchParams.get("ref") });
  return <button onClick={handleShare}>Share</button>;
}

// ✅ Good: reads query params on demand inside the handler
function ShareButton({ chatId }: { chatId: string }) {
  const handleShare = () => {
    const ref = new URLSearchParams(window.location.search).get("ref");
    shareChat(chatId, { ref });
  };
  return <button onClick={handleShare}>Share</button>;
}
```

### `rerender-memo` - Extract expensive work into memoized components

Move heavy JSX calculations into a `memo()` child component so early returns (`if (loading) return <Skeleton />`) skip computing it altogether.

```tsx
const UserAvatar = memo(function UserAvatar({ user }: { user: User }) {
  const id = useMemo(() => computeAvatarId(user), [user]);
  return <Avatar id={id} />;
});

function Profile({ user, loading }: { user: User; loading: boolean }) {
  if (loading) return <Skeleton />;
  return <UserAvatar user={user} />;
}
```

*Note: When React Compiler is enabled, manual `memo()` and `useMemo()` wrappers are unnecessary because the compiler memoizes components and expressions automatically.*

### `rerender-derived-state` - Subscribe to derived boolean state

Subscribe to discrete boolean transitions instead of continuous values (such as pixel widths or scroll offsets) to avoid re-rendering on every frame.

```tsx
// ❌ Bad: re-renders on every pixel resize
const width = useWindowWidth();
const isMobile = width < 768;

// ✅ Good: re-renders only when the breakpoint boolean flips
const isMobile = useMediaQuery("(max-width: 767px)");
```

### `rerender-lazy-state-init` - Pass initializer functions to useState for expensive defaults

```tsx
// ❌ Bad: buildSearchIndex() and JSON.parse() run on every re-render
const [index] = useState(buildSearchIndex(items));
const [settings, setSettings] = useState(JSON.parse(localStorage.getItem("settings") || "{}"));

// ✅ Good: initializer function runs only on mount
const [index] = useState(() => buildSearchIndex(items));
const [settings, setSettings] = useState(() => {
  const raw = localStorage.getItem("settings");
  return raw ? JSON.parse(raw) : {};
});
```

### `client-leaf-state` - Scope client state before reaching for global stores

Keep server data in RSC, SWR, or TanStack Query, and keep local UI state inside the leaf component (`useState`). When decoupled client-only state must be shared across distant client leaves without triggering parent tree re-renders, use **Zustand** with atomic selector subscriptions (`useStore(s => s.activeTab)`).

### `rendering-content-visibility` - CSS content-visibility for long lists

```css
.list-item-card {
  content-visibility: auto;
  contain-intrinsic-size: 0 120px; /* Estimates height before rendering */
}
```

_Allows the browser to skip rendering calculations for items off-screen until scrolled near._

### `rendering-animate-svg-wrapper` - Animate a wrapper div around SVG elements

Many browsers do not GPU-accelerate CSS transforms or animations applied directly to `<svg>`. Wrap the `<svg>` in a `<div>` and animate the wrapper instead.

```tsx
// ✅ Good: wrapper div enables hardware-accelerated CSS transforms
<div className="animate-spin">
  <svg width="24" height="24" viewBox="0 0 24 24">
    <circle cx="12" cy="12" r="10" stroke="currentColor" />
  </svg>
</div>
```

### `rendering-hoist-jsx` - Hoist static JSX elements outside components

Extract static skeletons or large constant SVG nodes to module scope so renders reuse the same element reference. (*Note: React Compiler performs static JSX hoisting automatically.*)

```tsx
const loadingSkeleton = <div className="animate-pulse h-20 bg-gray-200" />;

function Container({ isLoading }: { isLoading: boolean }) {
  return <div>{isLoading ? loadingSkeleton : null}</div>;
}
```

### `rendering-svg-precision` - Reduce SVG coordinate precision

Strip excessive decimal digits in inline SVGs and icon assets to shrink HTML/JSX size:

```bash
npx svgo --precision=1 --multipass icon.svg
```

### `rendering-activity` - Preserve state and DOM with React 19.2 `<Activity>`

For expensive client panels that toggle visibility frequently (drawers, tabs, dropdown menus), use `<Activity>` instead of unmounting to preserve internal state and DOM without active effect work while hidden.

```tsx
import { Activity } from "react";

function Dropdown({ isOpen }: { isOpen: boolean }) {
  return (
    <Activity mode={isOpen ? "visible" : "hidden"}>
      <ExpensiveMenu />
    </Activity>
  );
}
```

### `rendering-conditional-render` - Use explicit ternary operators for numeric conditions

Avoid `&&` when the left operand can evaluate to `0` or `NaN`, because React renders `0` directly into the DOM.

```tsx
// ❌ Bad: renders "0" when count === 0
<div>{count && <span className="badge">{count}</span>}</div>

// ✅ Good: renders nothing when count === 0
<div>{count > 0 ? <span className="badge">{count}</span> : null}</div>
```

### `rendering-hydration-no-flicker` - Flash of Unstyled Theme prevention

```html
<head>
  <script
    dangerouslySetInnerHTML={{
      __html: `
        try {
          const theme = localStorage.getItem('theme') || 'system';
          if (theme === 'dark' || (theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
            document.documentElement.classList.add('dark');
          }
        } catch (_) {}
      `,
    }}
  />
</head>
```

---

## Priority 5: JavaScript Hot Paths & Subscription Patterns (LOW-MEDIUM)

### `js-tosorted-immutable` - Use immutable array methods in React state and props

`Array.prototype.sort()` mutates arrays in place, which breaks React immutability assumptions and triggers stale-state bugs. Prefer `.toSorted()`, `.toReversed()`, `.toSpliced()`, and `.with()` (Chrome 110+, Safari 16+, Firefox 115+, Node 20+), or copy with spread (`[...items].sort(...)`) for older targets.

```typescript
// ❌ Bad: mutates the users prop array in place
const sorted = useMemo(
  () => users.sort((a, b) => a.name.localeCompare(b.name)),
  [users]
);

// ✅ Good: returns a new sorted array
const sorted = useMemo(
  () => users.toSorted((a, b) => a.name.localeCompare(b.name)),
  [users]
);
```

### `js-set-map-lookups` - Use Set and Map for O(1) membership and index lookups

```typescript
// ❌ Bad: O(n * m) nested array scans
const enriched = orders.map((o) => ({
  ...o,
  user: users.find((u) => u.id === o.userId),
}));
const active = items.filter((item) => allowedIds.includes(item.id));

// ✅ Good: O(n + m) via Map index and Set membership
const userById = new Map(users.map((u) => [u.id, u]));
const allowedSet = new Set(allowedIds);
const enriched = orders.map((o) => ({ ...o, user: userById.get(o.userId) }));
const active = items.filter((item) => allowedSet.has(item.id));
```

### `js-combine-iterations` - Combine multiple array passes into one loop

```typescript
// ✅ Good: single pass instead of 3 separate .filter() iterations
const admins: User[] = [];
const testers: User[] = [];
const inactive: User[] = [];

for (const user of users) {
  if (user.isAdmin) admins.push(user);
  if (user.isTester) testers.push(user);
  if (!user.isActive) inactive.push(user);
}
```

### `js-hoist-regexp` - Hoist static RegExp and memoize dynamic patterns

Hoist constant regular expressions to module scope and wrap dynamic patterns in `useMemo()`. Avoid sharing global `/g` literals across calls because `lastIndex` mutates between `.test()` invocations.

### `js-cache-storage` - Cache synchronous Web Storage and cookie reads in memory

`localStorage`, `sessionStorage`, and `document.cookie` perform synchronous I/O. Cache reads in a module-level `Map` and invalidate on `storage` and `visibilitychange` events.

```typescript
const storageCache = new Map<string, string | null>();

export function getCachedStorage(key: string) {
  if (!storageCache.has(key)) {
    storageCache.set(key, localStorage.getItem(key));
  }
  return storageCache.get(key) ?? null;
}

export function setCachedStorage(key: string, value: string) {
  localStorage.setItem(key, value);
  storageCache.set(key, value);
}

if (typeof window !== "undefined") {
  window.addEventListener("storage", (e) => {
    if (e.key) storageCache.delete(e.key);
  });
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") storageCache.clear();
  });
}
```

### `js-hot-path-micro-opts` - Additional hot-path optimizations

- **Early length check:** Before sorting or deep-comparing two arrays, return early if `a.length !== b.length`.
- **Min/max via single loop:** Scan once (`O(n)`) instead of sorting (`O(n log n)`) to find the smallest or largest item.
- **Early return in validation loops:** Return immediately on the first validation failure instead of scanning remaining items.
- **Module-level function cache:** Cache repeated pure string/format computations (such as `slugify`) in a module-level `Map` so utilities and event handlers benefit alongside components.

### `advanced-event-handler-refs` - Stable DOM subscriptions with React 19.2 `useEffectEvent`

Applies **only** to Doctrine 2's valid `useEffect` escape hatch (subscribing to non-React DOM APIs with cleanup). Use `useEffectEvent` so event listeners do not tear down and re-subscribe when callback props change, avoiding manual `useEffect`-based ref syncing.

```tsx
import { useEffect, useEffectEvent } from "react";

function useWindowEvent(event: string, handler: () => void) {
  const onEvent = useEffectEvent(handler);

  useEffect(() => {
    window.addEventListener(event, onEvent);
    return () => window.removeEventListener(event, onEvent);
  }, [event]);
}
```
