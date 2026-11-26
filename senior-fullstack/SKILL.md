---
name: senior-fullstack
description: >-
  Senior fullstack architecture and development skill unifying React/Next.js frontends, Node/TypeScript/Python backends, and datastores. Enforces end-to-end type safety (tRPC, shared Zod contracts), Server Actions security, hydration safety, fullstack auth and session propagation, and monorepo orchestration (Turborepo, pnpm). Activate when designing fullstack features, connecting UI to backend APIs, validating contract parity, hardening Next.js Server Actions, or configuring monorepos.
---

# Senior Fullstack Engineering Skill for Antigravity IDE

A unified, end-to-end fullstack development toolkit designed for Google Antigravity IDE. Bridges frontend UI, server-side data fetching, authentication, and database schemas with seamless type safety.

---

## 1. Automated Contract Parity Validator

Audit your fullstack codebase for broken links between client fetchers and server endpoints:

```bash
# Validate client fetch calls against declared server API routes
python ~/.gemini/config/skills/senior-fullstack/scripts/fullstack_contract_validator.py .
```

---

## 2. In-Depth Reference Documentation

- [Typesafe Fullstack Patterns & Security](./references/typesafe_fullstack_patterns.md): Shared Zod schemas, Server Actions authentication boundaries, mass assignment defense, and hydration mismatch prevention.

---

## 3. Core Fullstack Engineering Principles

1. **Single Source of Truth for Types:** Share DTO schemas across client and server (via shared packages or Zod inference). Never maintain separate manual TypeScript interfaces on the frontend that drift from the backend models.
2. **Treat Server Actions as Public APIs:** Server Actions can be invoked directly by HTTP clients (e.g. cURL) bypassing UI controls. Always authenticate, authorize, and validate payloads with strict Zod schemas inside the action.
3. **Prevent Hydration Mismatches:**
   - Avoid rendering non-deterministic data on initial render (`Date.now()`, `Math.random()`, `window.innerWidth`).
   - Use `suppressHydrationWarning` only as a last resort on specific text nodes (e.g. formatted timestamps).
4. **Optimistic UI Updates with Rollback:** For instant perceived performance, apply optimistic updates in client state, reverting gracefully if the server returns an error.
