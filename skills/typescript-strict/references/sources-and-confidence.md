# Sources and confidence

Last primary-source review: 2026-09-19. TypeScript's strictness flags and library APIs are versioned; read them from the project's own configuration.

## Primary sources

- [TSConfig reference](https://www.typescriptlang.org/tsconfig/) — the authoritative list of compiler options and their defaults, including `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes`.
- [TypeScript handbook](https://www.typescriptlang.org/docs/handbook/intro.html) — narrowing, generics, and declaration patterns.
- [Zod](https://zod.dev/) — runtime schema validation; the bridge between `unknown` and a typed value.
- [Bun documentation](https://bun.sh/docs) — runtime, test runner, and bundler behaviour.

## Confidence

- **High** — `tsc --noEmit` is clean under the project's strict settings, and a test exercises the runtime validation path with invalid input.
- **Medium** — type checks clean but the runtime boundary was not tested with malformed data.
- **Low** — a claim that a value is safe because it type checks; types are erased at runtime and prove nothing about the data.

## Reverification triggers

TypeScript major or minor upgrade, a change to `tsconfig.json` strictness flags, and a Zod major upgrade. A flag that was off when a pattern was written can make it wrong once enabled.
