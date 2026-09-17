---
name: typescript
description: Use when building or reviewing strict production TypeScript applications, services, or libraries.
---

# TypeScript — Senior Production Playbook

Build and review **production** TypeScript systems. Use the type system to model domain invariants and runtime validation to protect every external boundary. Open the matching `references/` file for exact patterns. Verify version-sensitive behavior against the installed compiler and primary documentation. Type-safety and test claims require actual command output.

## Review baseline — verify the installed compiler

| Thing | Value |
|---|---|
| Current stable at source review | **TypeScript 7.0**, the native Go-based compiler; verify the installed patch and framework/tool compatibility |
| Compatibility line | Keep **TypeScript 6** only where a compiler-API consumer has not migrated; test both graphs explicitly |
| Install and run | Use the repository's pinned Bun workflow, for example `bun add -d typescript` and the project scripts |
| `strict` | **on by default** in TS 6.0; always keep it on, plus the extra flags below |
| Node + TS | Native **type stripping is stable** (Node 24.12 / 25.2): `node app.ts` runs with no flags for erasable syntax only. Node ignores `tsconfig`, does not type-check, and requires `.ts` import specifiers for relative TS imports |
| Modules | **ESM-first** — `"type": "module"`, `exports` map, `module`/`moduleResolution: "nodenext"` (or `"bundler"` with a bundler) |
| Validation | Validate external data at runtime with **Zod v4** (default), Valibot (bundle-critical), or ArkType — all implement **Standard Schema v1** |

## Non-negotiable rules

1. **No `any`.** Use `unknown` for untyped input and narrow it; model real types; use generics, `object`, `satisfies`, or precise ambient declarations. Enable `@typescript-eslint/no-explicit-any` and the `no-unsafe-*` rules, including interop code.
2. **Validate all external data at runtime.** Anything from the network, env, files, `JSON.parse`, or user input enters as `unknown` and is parsed by a schema (Zod/Valibot/ArkType) before use. A TS type is a compile-time claim, not a runtime guarantee.
3. **`strict` plus `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes`.** These two aren't in `strict` and catch real bugs. Add `verbatimModuleSyntax` and `isolatedModules`.
4. **Make illegal states unrepresentable.** Discriminated unions over boolean flags; branded types for IDs/units; `readonly` by default; exhaustiveness-check unions with a `never` assertion.
5. **No narrowing-bypassing `as`.** Prefer `satisfies`, type guards, assertion functions, schema parsing, and constructors that return branded values after validation. Do not use assertions to manufacture trust.
6. **ESM, not CommonJS-isms.** No `require`/`module.exports` in source. Use `import type` for type-only imports (enforced by `verbatimModuleSyntax`).
7. **Type-check separately from build.** A bundler or runtime transpiler is not type-check evidence. Choose emitted JavaScript, Bun-native TypeScript, or Node type stripping from the deployment contract; verify startup, source exposure, stack traces, and runtime support instead of imposing one universal format.
8. **Comments: default none.** Only a one-line WHY, a non-obvious invariant, or a workaround. No comments restating types or names; no section banners. Types and good names are the documentation.
9. **Verify before claiming.** Run `tsc --noEmit`, the linter, and tests; report what you ran. If you didn't run it, say so.
10. **Package manager: Bun** — use `bun add`, `bun install`, `bunx`, and the committed `bun.lock`.

## Operating defaults

- **Errors:** preserve the established framework and transaction model. Use a discriminated result when callers must branch exhaustively; use typed exceptions where the framework boundary owns mapping. Type `catch` as `unknown` and narrow.
- **Async:** `await` everything; no floating promises (`@typescript-eslint/no-floating-promises`). Use `using`/`await using` + `Symbol.dispose`/`asyncDispose` (TS 5.2+) for deterministic resource cleanup.
- **Inference:** let TS infer locals; annotate function parameters, public return types, and module boundaries. Use `satisfies` to validate a literal against a type without widening it. Use `const` type parameters and `as const` for precise literals.
- **Modules/libraries:** ship ESM (+ CJS only if consumers need it) via `tsdown`; generate `.d.ts` (consider `isolatedDeclarations`). Gate the public surface with `package.json` `exports`.
- **Enums:** avoid `enum`/`const enum` — use `as const` object + `typeof[keyof]` union (enums block Node type-stripping and `erasableSyntaxOnly`).

## Avoid (anti-patterns)

| Anti-pattern | Do instead |
|---|---|
| `any` to silence the checker | `unknown` + narrowing, generics, or a schema parse |
| `as SomeType` to force a shape | `satisfies`, type guard, assertion function, or validate at runtime |
| Trusting `JSON.parse`/`fetch` result types | Parse with Zod/Valibot into a typed value |
| `enum` / `const enum` | `as const` object + union type |
| `namespace`, `///` triple-slash, `require()` | ESM modules, `import`, tsconfig `types` |
| Boolean-flag state (`isLoading`, `isError`, `data`) | One discriminated union (`{status: 'loading'} | {status:'error',error} | ...`) |
| Optional everything (`a?: T`) modeling distinct states | Separate union members; `exactOptionalPropertyTypes` |
| Transpiler (esbuild/swc) as the type-check | `tsc --noEmit` as the type-check authority |
| `ts-node` for new projects | `tsx`, or native `node app.ts` |
| `tsup` (unmaintained) | `tsdown` |

## Reference map (open the file that matches the task)

All files are in `references/`, each self-contained with a table of contents.

- **`language-and-toolchain.md`** — TS 7 stable and TS 6 compiler-API compatibility, features by version, Node/Bun execution, build tools, and deprecated patterns.
- **`tsconfig-and-modules.md`** — production tsconfig baseline and every flag's rationale, `moduleResolution` (`nodenext` vs `bundler`), ESM, `package.json` `exports`, dual packages.
- **`type-system-patterns.md`** — `unknown` over `any`, discriminated unions + exhaustiveness, branded/nominal types, generics, `satisfies`, narrowing, type guards & assertion functions, `Result` error pattern, `using`/Disposable.
- **`runtime-validation.md`** — Zod v4 / Valibot / ArkType / Standard Schema; validating external input at the boundary; inferring types from schemas.
- **`tooling-and-testing.md`** — typescript-eslint (flat config, type-aware rules) vs Biome, Vitest, the type-check/build/CI pipeline.

## When the answer isn't here

For exact library APIs or version-sensitive compatibility, fetch current primary docs and inspect the installed graph before answering. Prefer the standard library and a small, justified dependency set.
