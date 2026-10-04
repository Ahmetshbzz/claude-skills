---
name: zustand
description: Use when building or reviewing Zustand 5 stores, selectors, slices, middleware, persistence, SSR hydration, or store tests in React or vanilla TypeScript.
---

# Zustand 5

Use Zustand only for state that belongs to the client and must be shared across more than one consumer. Verify the installed version and the application's architecture — React, vanilla, SPA, or SSR/RSC — before establishing the smallest correct store boundary.

## Decision boundary

| State | Owner |
|---|---|
| Transient UI state for one component | `useState` or `useReducer` |
| Filters or sorting shareable through the URL | Router search params |
| Remote data, cache, retries, invalidation | TanStack Query or the existing server-state layer |
| Form validation and submit lifecycle | A form library or framework action state |
| Shared client UI and workflow state | Zustand |

Do not copy server data into Zustand as a second source of truth. Do not enforce authorization, session, or feature-flag decisions from a store value; the server re-verifies at every point of use.

## Implementation flow

1. Verify the version from the lockfile and source; never assume v5 from v4 code.
2. Determine the state owner and the store's lifetime. Under SSR, use a vanilla store factory per request or per provider.
3. Type state and actions explicitly; use narrow selectors.
4. Apply middleware to the combined store only where needed. Allowlist persisted fields, version them, and validate.
5. Test the store factory and the UI binding separately; verify SSR and persist hydration in the real framework flow.

## Invariants

- Keep the curried form for typed store definitions: `create<State>()(...)`.
- Do not call the synchronous `get()` while the initial state is being created; the store may not be set up yet.
- Do not select the whole store with `useStore()` in a component. Every consumer subscribes only to the fields it uses.
- Zustand v5 selector outputs must be stable. Use `useShallow` for tuple or object selectors that produce a new reference; do not wrap a single primitive selector in it.
- Never persist access or refresh tokens, session secrets, personal sensitive data, server cache, loading or error state, or actions.
- Persist storage is untrusted external input. Do not treat the result of `JSON.parse` as typed; validate against a schema and fall back to a fail-closed default.
- Under Next.js or SSR, an RSC neither reads from nor writes to the store. The server and the first client render use the same initial snapshot.

## Examples and detail

- For typed React stores, selectors, slices, and middleware composition, read [store-patterns.md](references/store-patterns.md).
- For Next.js/SSR, safe persistence, migration, and test/reset, read [ssr-persistence-testing.md](references/ssr-persistence-testing.md).
- For version and confidence claims, read [sources-and-confidence.md](references/sources-and-confidence.md).

## Common mistakes

| Mistake | Fix |
|---|---|
| `const { a, b } = useStore()` | Select the needed fields with separate selectors or `useShallow` |
| Binding a vanilla store to React with `create(appStore)` | Use `useStore(appStore, selector)` |
| Imposing one global store on every project | Choose one or a few bounded stores by domain and lifetime |
| Memorising middleware order as universal | Compose to need; do not put middleware in slices and keep `devtools` outermost |
| Assuming `localStorage` contents are typed | Apply a runtime schema, `version`, `migrate`, and `partialize` |
| Concluding hydration works because the build passed | Verify SSR HTML, first client render, and reload behaviour in a real browser |
