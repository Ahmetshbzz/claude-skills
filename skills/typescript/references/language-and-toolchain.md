# Language and toolchain (TypeScript 7 with TS 6 compatibility)

## Contents
- Current version & the native port
- Features by version
- Node.js execution & type stripping
- Build & bundling
- Deprecated / discouraged

## Current version & the native port

- **TypeScript 7.0** became stable on 2026-07-08 and the `typescript` package now provides the native Go-based compiler. Verify the installed patch. Official release measurements describe project-dependent gains, not a performance guarantee. Source: [TypeScript 7.0 release](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/).
- The TS 7 programmatic compiler API was not available at the source review. Tools that embed the compiler API may still require a tested TypeScript 6 compatibility graph. Do not force a migration across framework, template compiler, language service, or lint integrations without their current compatibility statement.
- Install through Bun and the repository lockfile: `bun add -d typescript`. Run the project script or installed binary through Bun; do not install the old native-preview package for a stable TS 7 project.

## Features by version

| Feature | Since | Note |
|---|---|---|
| Template literal types | 4.1 | string types at the type level |
| `infer X extends C` | 4.7 | constrain inferred type vars |
| `satisfies` | 4.9 | validate against a type without widening |
| `const` type parameters | 5.0 | literal inference without `as const` |
| TC39 decorators (stage 3) | 5.0 | no `--experimentalDecorators` needed |
| `verbatimModuleSyntax` | 5.0 | explicit `import type`; predictable elision |
| `using` / `await using` + Disposable | 5.2 | deterministic resource cleanup |
| `NoInfer<T>` | 5.4 | block a param from being an inference source |
| Inferred type predicates | 5.5 | `const isX = (v) => typeof v==='x'` infers `v is x` |
| `isolatedDeclarations` | 5.5 | parallel `.d.ts` generation by external tools |
| `erasableSyntaxOnly` | 5.8 | ban non-erasable syntax (enums/namespaces) for type-stripping |
| Temporal types | 6.0 | built-in `Temporal` typings |

```ts
const cfg = { mode: "prod", retries: 3 } satisfies Config; // cfg.mode stays "prod", not string
function pick<const T extends readonly string[]>(...k: T): T { return k; }
using file = openFile(path); // disposed at scope end, even on throw
```

## Node.js execution & type stripping

- **Native type stripping is stable** (Node 24.12 / 25.2): `node app.ts` runs directly, no flags, for erasable syntax only. It strips type annotations/interfaces/`import type`, does not type-check, ignores `tsconfig.json`, does not support `.tsx`, and relative TS imports need `.ts` specifiers. Source: [nodejs.org/api/typescript.html](https://nodejs.org/api/typescript.html).
- **Not supported by stripping** (will error): `enum`, runtime `namespace`, parameter properties (`constructor(private x)`), `import =`, decorators. Node refuses to strip `.ts` inside `node_modules` (libraries must publish `.js`). For direct Node TS scripts, use TS 5.8+ options like `erasableSyntaxOnly`, `rewriteRelativeImportExtensions`, `verbatimModuleSyntax`, and `module: "nodenext"`.
- For a runtime that does not execute the required TypeScript syntax, choose a pinned build step. Bun can execute TypeScript directly and current Node supports a documented type-stripping subset; verify the exact runtime contract.
- Public libraries normally publish JavaScript plus declarations for consumer compatibility. Applications may use emitted JavaScript or a supported TypeScript runtime; test production startup, source maps, diagnostics, and cold-start behavior.

Recommended workflow: dev `node --watch app.ts` (or `tsx --watch`), CI `tsc --noEmit`, build `tsc`/`tsdown`/`esbuild`, run `node dist/app.js`.

## Build & bundling

| Tool | Use |
|---|---|
| **tsc** | the type-check authority (`--noEmit`); `.d.ts` generation; small projects |
| **esbuild** | fast app transpilation/bundling — does NOT type-check |
| **swc** | fast Babel replacement — does NOT type-check |
| **tsdown** | library authoring (Rolldown-based; ESM+CJS, auto `.d.ts`) — succeeds `tsup` |
| **Vite** | app bundling (esbuild deps + Rollup prod); use `moduleResolution: bundler` |

Canonical scripts:
```jsonc
{ "scripts": {
  "typecheck": "tsc --noEmit",
  "build":     "tsdown src/index.ts",
  "ci":        "tsc --noEmit && vitest run && eslint ."
}}
```
The bundler emits; `tsc` decides type correctness. Don't conflate the two.

## Deprecated / discouraged

- `any` → `unknown` + narrowing.
- `enum` / `const enum` → `as const` object + union (banned by `erasableSyntaxOnly`/`isolatedModules`).
- `namespace`, `/// <reference>` → ESM modules, tsconfig `types`.
- `require`/`module.exports` → `import`/`export`.
- `moduleResolution: "node"|"node10"`, `"module": "classic"` → `nodenext`/`bundler` (legacy resolutions removed in TS 7).
- `importsNotUsedAsValues`/`preserveValueImports` → `verbatimModuleSyntax`.
- `--experimentalDecorators` legacy mode → TC39 decorators (no flag, since 5.0).
- `tsup` (unmaintained) → `tsdown`. `ts-node` → `tsx`/native.
