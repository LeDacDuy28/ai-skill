# Senior Fullstack: End-to-End Type Safety & Contract Integrity

Best practices for building unified, type-safe fullstack web applications.

---

## 1. End-to-End Type Safety Strategies

### 1.1 Shared Zod Schemas (Monorepo / Next.js)
Define data contracts once in a shared package or directory:

```typescript
// @shared/contracts/user.ts
import { z } from 'zod';

export const UpdateUserSchema = z.object({
  name: z.string().min(2).max(100),
  email: z.string().email(),
  bio: z.string().max(300).optional()
});

export type UpdateUserInput = z.infer<typeof UpdateUserSchema>;
```

- **In Server Action / API Route:**
  ```typescript
  export async function updateUserAction(rawData: unknown) {
    const data = UpdateUserSchema.parse(rawData); // Throws 422 if invalid
    return await db.user.update({ where: { id: session.user.id }, data });
  }
  ```
- **In Frontend React Form (React Hook Form):**
  ```tsx
  import { useForm } from 'react-hook-form';
  import { zodResolver } from '@hookform/resolvers/zod';
  import { UpdateUserSchema, UpdateUserInput } from '@shared/contracts/user';

  const form = useForm<UpdateUserInput>({ resolver: zodResolver(UpdateUserSchema) });
  ```

---

## 2. Server Actions Security & Hydration Safety

Next.js Server Actions are public HTTP `POST` endpoints behind the scenes.

> [!CAUTION]
> Never assume Server Actions are private or protected just because they live inside a server component file.
> - Always authenticate the session inside the Server Action: `const session = await auth(); if (!session) throw new UnauthorizedError();`
> - Always validate input payloads with Zod.
> - Never return raw database entities containing sensitive fields (passwords, internal IDs, Stripe customer keys). Project only public fields to the client.
