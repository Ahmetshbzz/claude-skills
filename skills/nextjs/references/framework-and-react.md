# Framework & React (Next 16, React 19.2)

## Contents
- Next.js 16 versions & requirements
- Turbopack
- Cache Components flag
- React 19 core APIs
- React 19.2 additions
- React Compiler
- Removed / deprecated APIs

## Next.js 16 versions & requirements

- **16.0** introduced the Next 16 model; **16.3.3** is the primary-source review baseline. Patch releases can contain security fixes, so inspect the Bun lockfile and Next/React advisories before implementation. Sources: [Next 16.3](https://nextjs.org/blog/next-16-3), [upgrade](https://nextjs.org/docs/app/guides/upgrading/version-16).
- Requirements: **Node ≥ 20.9**, TypeScript ≥ 5.1, modern browsers (Chrome/Edge/FF 111+, Safari 16.4+).

## Turbopack

Default for both `next dev` and `next build` — no flags. Opt out with `next build --webpack`. A project with custom `webpack` configuration must explicitly select webpack for builds. Treat published performance numbers as release-context evidence only; benchmark the target repository, machine, cache state, and workload. Turbopack configuration is top-level:
```ts
// next.config.ts
const config: NextConfig = { turbopack: { resolveAlias: { /* ... */ } } };
```

## Cache Components flag

```ts
const config: NextConfig = { cacheComponents: true };
```
Replaces the removed `experimental.dynamicIO`/`experimental.useCache`/`experimental.ppr`. With it on, code is **dynamic by default**; opt into caching with `"use cache"`. `cacheLife`/`cacheTag` are stable (no `unstable_` prefix): `import { cacheLife, cacheTag } from 'next/cache'`. During client navigation, Next can preserve previous route state using React `<Activity>`. See `caching-and-data.md`.

## React 19 core APIs

```tsx
// use(): read a promise (suspends) or context (works after early return)
const comments = use(commentsPromise);
const theme = use(ThemeContext);

// useActionState: action + pending + state
const [state, formAction, isPending] = useActionState(action, initialState);

// useOptimistic: optimistic UI
const [optimistic, addOptimistic] = useOptimistic(items, (s, next) => [...s, next]);

// useFormStatus (react-dom): parent <form> pending — must be inside the form
const { pending } = useFormStatus();

// ref as a prop — no forwardRef for function components
function Input({ ref }: { ref: React.Ref<HTMLInputElement> }) { return <input ref={ref} />; }

// Context as provider — no .Provider
<ThemeContext value="dark">{children}</ThemeContext>

// Document metadata hoists to <head> (prefer Next's generateMetadata in App Router)
```

## React 19.2 additions ([react.dev 19.2](https://react.dev/blog/2025/10/01/react-19-2))

- **`<Activity mode="visible"|"hidden">`** — render with deferred priority and preserve state when hidden (pre-render background tabs, fast back-nav). Replaces `{visible && <X/>}` when state must persist.
- **`useEffectEvent(fn)`** — extract non-reactive logic from Effects; always sees latest props/state; **not** in the dependency array.
- **`cacheSignal()`** (Server Components) — abort signal tied to `cache()` lifetime.
- **View Transitions** — `<ViewTransition>` + `addTransitionType()`; Next exposes `<Link transitionTypes={[...]}>`.

## React Compiler

1.0 stable (Oct 2025); reduces the need for manual `useMemo`/`useCallback`/`memo`. Do not add memoization blindly, but keep semantic or measured memoization when it earns its place. Opt-in in Next 16:
```ts
const config: NextConfig = { reactCompiler: true };
```
`bun add -d babel-plugin-react-compiler`. Caveats: higher compile time (Babel), needs good test coverage (changes memoization → effects may fire differently), pin the exact version without strong tests, opt a file out with `"use no memo"`.

## Removed / deprecated APIs

**Removed in 16:** AMP; `next lint` (run eslint/biome directly); `serverRuntimeConfig`/`publicRuntimeConfig` (use `.env` + `NEXT_PUBLIC_`); `experimental.ppr`/`dynamicIO`/`useCache` flags (→ `cacheComponents`); sync `cookies/headers/draftMode/params/searchParams` (now async); `unstable_rootParams()`.

**Deprecated or legacy:** `middleware.ts` (→ `proxy.ts`); `images.domains` (→ `images.remotePatterns`); `next/legacy/image` (migrate to `next/image`); single-argument `revalidateTag(tag)` carries legacy semantics and should not be the default for new code. Also unneeded now: `forwardRef` for function components, `<Context.Provider>`.
