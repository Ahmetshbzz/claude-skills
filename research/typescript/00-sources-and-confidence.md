# TypeScript Research — Sources & Confidence

Evidence base for `../../skills/typescript/`. Researched May 2026 against official sources only.

## Method

Verified against typescriptlang.org, devblogs.microsoft.com/typescript, github.com/microsoft/TypeScript and /typescript-go, nodejs.org, and each library's official docs. TypeScript 6.0 and the native port are past the assistant's training cutoff, so all version facts were confirmed on official sources.

## Confidence summary

**High confidence (verified):**
- TypeScript **6.0.3** current stable; 6.0 (March 2026) is the last release on the JS codebase.
- **TypeScript 7.0** = native Go port (`tsgo`, "Corsa"), ~10x faster; **beta April 2026, not stable/default** as of May 2026; preview via `@typescript/native-preview`. TS 7 beta limits: ES2021+ emit, no downlevel decorators, compiler API not yet ported (~7.1).
- Feature→version map (`satisfies` 4.9, `const` params + TC39 decorators + `verbatimModuleSyntax` 5.0, `using`/Disposable 5.2, `NoInfer` 5.4, inferred predicates + `isolatedDeclarations` 5.5, `erasableSyntaxOnly` 5.8, Temporal types 6.0).
- `strict` is default in TS 6.0; `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes` are not in `strict`.
- Node native type stripping **stable** (Node 24.12 / 25.2); enums/namespaces/decorators not stripped; no stripping inside `node_modules`.
- Zod **v4** stable (Standard Schema v1); Valibot and ArkType also implement Standard Schema v1 (v1.0, Jan 2026).
- typescript-eslint **v8** (flat config default on ESLint 9+); Biome **v2** (type-aware lint without tsc); Vitest is the default TS runner; `tsup` unmaintained → `tsdown`.

**Opinion (grounded):**
- Default to Zod v4; switch to Valibot only when bundle size forces it.
- Prefer `Result<T,E>` for expected failures over throwing; ESM-only over dual packaging unless a CJS consumer requires it.
- typescript-eslint over Biome when full type-aware coverage matters.

**Unverified / watch:**
- Exact TS 7.0 stable release date (beta said "within ~2 months" of April 2026 — confirm before relying).
- Exact current minor versions of third-party tools (typescript-eslint, Biome, Vitest, tsdown, Zod) — verify before pinning.

## Key sources

- [TS 6.0 announcement](https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/) · [TS 7.0 beta](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0-beta/) · [native port](https://devblogs.microsoft.com/typescript/typescript-native-port/) · [typescript-go](https://github.com/microsoft/typescript-go)
- [tsconfig reference](https://www.typescriptlang.org/tsconfig/) · release notes 5.0–6.0
- [Node type stripping](https://nodejs.org/api/typescript.html)
- [Zod v4](https://zod.dev/v4) · [Valibot](https://valibot.dev/) · [ArkType](https://arktype.io/) · [Standard Schema](https://github.com/standard-schema/standard-schema)
- [typescript-eslint](https://typescript-eslint.io/) · [Biome](https://biomejs.dev/) · [Vitest](https://vitest.dev/) · [tsdown](https://tsdown.dev/)

## Honesty note

No code was compiled or run during research. The skill instructs the agent to run `tsc --noEmit` + lint + tests and report actual output before claiming type-correctness, and to verify the TS 7 status against official docs.
