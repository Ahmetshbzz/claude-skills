# Server Actions & Forms

## Contents
- What a Server Action is
- The security model (mandatory)
- Data Access Layer pattern
- Forms: react-hook-form + Zod + useActionState
- Multi-server / proxy config

## What a Server Action is

A `"use server"` async function for mutations, invoked via POST. It can be passed to `<form action={...}>` (progressive enhancement — works without JS) or called from a client component. Return a **typed discriminated-union result** for `useActionState`.

## The security model (mandatory)

A Server Action is a **public POST endpoint**. Never assume your UI is the only caller. Every action does, in order:
```ts
'use server';
import { z } from 'zod';
import { auth } from '@/lib/auth';

const Input = z.object({ title: z.string().min(1).max(200), body: z.string().min(1) });
type Result = { ok: true; id: string } | { ok: false; errors: Record<string, string[]> };

export async function createPost(_prev: Result | null, fd: FormData): Promise<Result> {
  const session = await auth();                               // 1. authenticate (re-check here)
  if (!session?.user) throw new Error('unauthorized');
  const parsed = Input.safeParse(Object.fromEntries(fd));     // 2. validate (never trust client)
  if (!parsed.success) return { ok: false, errors: parsed.error.flatten().fieldErrors };
  // 3. authorize the specific resource (ownership/role) — critical for update/delete
  const post = await db.post.create({ data: { ...parsed.data, authorId: session.user.id } }); // 4. mutate
  updateTag('posts');                                          // 5. invalidate cache
  return { ok: true, id: post.id };
}
```

| Threat | Mitigation |
|---|---|
| unauthenticated call | `await auth()` first; throw on no session |
| IDOR / cross-tenant | check ownership/tenant before mutating; scope queries by `tenant_id` |
| input injection | Zod on every input |
| CSRF | Next performs Origin/Host checks for Server Actions and actions are POST-only, but proxy trust, allowed origins, cookie policy, and any non-Action mutation endpoints still require explicit review and tests |
| over-exposure | return only what the UI needs, never raw DB rows |
| rate abuse | rate-limit in the action (or at proxy) |

**`proxy.ts` is not an auth boundary** — CVE-2025-29927 let attackers bypass middleware. Always re-verify inside the action/page/route.

## Data Access Layer pattern

Put auth/authz/DB behind a `server-only` DAL; actions are thin wrappers:
```ts
// data/posts.ts
import 'server-only';
export async function deletePost(id: string) {
  const s = await auth(); if (!s?.user) throw new Error('unauthorized');
  const post = await db.post.find(id);
  if (post.authorId !== s.user.id) throw new Error('forbidden');   // object-level authz
  await db.post.delete(id);
}
```
```ts
// app/actions.ts
'use server';
import { deletePost } from '@/data/posts';
export async function deletePostAction(id: string) { await deletePost(id); revalidatePath('/posts'); }
```

## Forms: react-hook-form + Zod + useActionState

Share one Zod schema; client validation for UX, server validation is authoritative.
```tsx
'use client';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useActionState } from 'react';
import { createPost } from '@/app/actions';
import { PostSchema, type PostInput } from '@/lib/schemas';

export function PostForm() {
  const [server, formAction, isPending] = useActionState(createPost, null);
  const { register, formState: { errors } } = useForm<PostInput>({ resolver: zodResolver(PostSchema) });
  return (
    <form action={formAction}>
      <input {...register('title')} />
      {errors.title && <p>{errors.title.message}</p>}                 {/* client */}
      {server?.ok === false && server.errors.title && <p>{server.errors.title[0]}</p>}  {/* server */}
      <button disabled={isPending}>{isPending ? 'Saving…' : 'Save'}</button>
    </form>
  );
}
```
For simple forms, `useActionState` + the action alone is enough. (Use Zod v4 — see the `typescript` skill.)

## Multi-server / proxy config

- Set and rotate `NEXT_SERVER_ACTIONS_ENCRYPTION_KEY` through the deployment secret manager so encrypted action closures decrypt across instances; verify key format and rollout overlap against the pinned Next release.
- Behind a reverse proxy, set `experimental.serverActions.allowedOrigins` in `next.config` (current docs still show this key under `experimental`).
- Keep build IDs, deployment IDs, cache handlers, invalidation transport, and rollout compatibility coordinated across replicas; a shared action key alone does not make multi-instance caching or mixed-version deploys safe.
