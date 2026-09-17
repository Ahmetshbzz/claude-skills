# Tooling & Testing

## Contents
- Linting: typescript-eslint vs Biome
- Formatting
- Testing with Vitest
- The CI pipeline

## Linting: typescript-eslint vs Biome

**typescript-eslint v8** (flat config is the default on ESLint 9+). Use **type-aware** rules — they catch the bugs that matter. Source: [typescript-eslint.io](https://typescript-eslint.io/).
```js
// eslint.config.mjs
import js from "@eslint/js";
import tseslint from "typescript-eslint";

export default tseslint.config(
  js.configs.recommended,
  tseslint.configs.strictTypeChecked,
  tseslint.configs.stylisticTypeChecked,
  {
    languageOptions: {
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
  },
);
```
Rules to insist on: `no-explicit-any`, `no-unsafe-assignment`/`-call`/`-return`/`-argument`/`-member-access`, `no-floating-promises`, `await-thenable`, `consistent-type-imports`, `no-misused-promises`, `switch-exhaustiveness-check`. `projectService: true` is faster than manually listing `project`.

**Biome v2** — single fast tool for lint + format; does type-aware linting by reading `.d.ts` without invoking `tsc`. Fewer type-aware rules than typescript-eslint. Source: [biomejs.dev](https://biomejs.dev/). Choose Biome for zero-config speed; choose typescript-eslint when you need full type-aware coverage (recommended for production correctness).

## Formatting

Biome (if used for lint) also formats. Otherwise Prettier. Don't run both formatters. Keep formatting out of code review by enforcing it in CI / pre-commit.

## Testing with Vitest

Recommended default in this skill for new TS projects — native ESM + TS via esbuild, no ts-jest. Source: [vitest.dev](https://vitest.dev/).
```ts
import { describe, it, expect, expectTypeOf } from "vitest";

describe("parsePort", () => {
  it("rejects non-numeric", () => {
    const r = parsePort("abc");
    expect(r.ok).toBe(false);
  });
  it("has the right type", () => {
    expectTypeOf(parsePort).returns.toMatchTypeOf<{ ok: boolean }>();
  });
});
```
- `vitest run` in CI; `vitest` (watch) in dev. `--coverage` via v8.
- `vitest --typecheck` runs type-level assertions (`expectTypeOf`) alongside runtime tests.
- Test behavior and edge cases; for parsers/validators add property/fuzz-style cases. Jest is fine for legacy repos but pick Vitest for new TS work.

## The CI pipeline

```bash
bun install --frozen-lockfile
tsc --noEmit          # type-check authority
eslint .              # lint (type-aware)
vitest run --coverage # tests
tsdown src/index.ts   # build (or skip for apps bundled elsewhere)
```
Each step is a gate. `tsc --noEmit` is non-negotiable — a green bundler build does not mean the types are sound. Report the actual output of these commands; never assert "passes" without running them.
