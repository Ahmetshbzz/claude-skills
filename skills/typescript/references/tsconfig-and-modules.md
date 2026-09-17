# tsconfig & Modules

## Contents
- Production tsconfig baseline
- Strict family
- Module resolution: nodenext vs bundler
- ESM & package.json exports
- Dual packages
- Native Node TS scripts

## Production tsconfig baseline

```jsonc
{
  "compilerOptions": {
    // Module system (Node app, ESM-first)
    "module": "nodenext",
    "moduleResolution": "nodenext",
    "target": "es2023",

    // Strict family (all on via strict) + the two extras that aren't
    "strict": true,                       // default in TS 6.0; keep explicit
    "noUncheckedIndexedAccess": true,     // arr[i] is T | undefined
    "exactOptionalPropertyTypes": true,   // { x?: T } rejects explicit undefined
    "noImplicitOverride": true,

    // Module hygiene
    "verbatimModuleSyntax": true,         // explicit import type; no surprise elision
    "isolatedModules": true,              // safe for single-file transpilers
    "isolatedDeclarations": true,         // (libraries) parallel .d.ts generation

    // Emit
    "declaration": true,
    "declarationMap": true,
    "sourceMap": true,
    "outDir": "dist",
    "rootDir": "src",                     // TS 6.0 default is the tsconfig dir — set explicitly

    // Quality
    "noFallthroughCasesInSwitch": true,
    "noUncheckedSideEffectImports": true,
    "forceConsistentCasingInFileNames": true,
    "skipLibCheck": true,

    "types": ["node"]                     // TS 6.0 default is [] — list what you need
  },
  "include": ["src"]
}
```

When a bundler handles emit, add `"noEmit": true` and let `tsc` only type-check.

## Native Node TS scripts

Only use this for scripts/dev tooling that intentionally run as `.ts` with Node's native type stripping. Keep it separate from the production app/library baseline:

```jsonc
{
  "compilerOptions": {
    "module": "nodenext",
    "target": "esnext",
    "verbatimModuleSyntax": true,
    "erasableSyntaxOnly": true,
    "rewriteRelativeImportExtensions": true,
    "noEmit": true
  }
}
```

Node ignores `tsconfig` at runtime; these flags make `tsc --noEmit` catch syntax/imports Node cannot strip before the script is run.

## Strict family

`strict: true` enables: `noImplicitAny`, `strictNullChecks`, `strictFunctionTypes`, `strictBindCallApply`, `strictPropertyInitialization`, `noImplicitThis`, `alwaysStrict`, `useUnknownInCatchVariables`, `strictBuiltinIteratorReturn`. **`noUncheckedIndexedAccess` and `exactOptionalPropertyTypes` are intentionally NOT in `strict`** (too breaking for some codebases) — add them; they catch real bugs.

## Module resolution: nodenext vs bundler

- **`nodenext`** — for Node apps/libraries running native ESM. Requires `.js` extensions on relative imports even from `.ts` source (`import { x } from "./util.js"`). Understands `package.json` `exports`/`type`.
- **`bundler`** — when a bundler (Vite/esbuild/webpack) resolves modules. No file extensions required on relative imports. Pair with `module: "preserve"` or `esnext`. Do not use with `module: nodenext`.

Pick `nodenext` for backend/library; `bundler` for app code behind a bundler.

## ESM & package.json exports

```json
{
  "type": "module",
  "exports": {
    ".":        { "types": "./dist/index.d.ts", "import": "./dist/index.js" },
    "./client": { "types": "./dist/client.d.ts", "import": "./dist/client.js" }
  },
  "types": "./dist/index.d.ts"
}
```
- `"type": "module"` makes `.js` ESM; use `.cjs` for explicit CommonJS.
- `exports` gates the public surface — consumers can't import unlisted subpaths. Put `types` first in each condition.
- Type-only imports: `import type { Foo } from "./foo.js"` (required clarity under `verbatimModuleSyntax`).

## Dual packages

Only if consumers still use CJS bundlers. Emit both with `tsdown`:
```bash
tsdown src/index.ts --format esm,cjs --dts
```
```json
{
  "exports": {
    ".": {
      "import": { "types": "./dist/index.d.ts", "default": "./dist/index.js" },
      "require": { "types": "./dist/index.d.cts", "default": "./dist/index.cjs" }
    }
  }
}
```
Prefer ESM-only when you control consumers; dual packaging adds maintenance and the "dual package hazard" (two copies of state). Default to ESM-only unless a real CJS consumer requires otherwise.
