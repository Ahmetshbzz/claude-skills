# Sources and confidence

Last primary-source review: 2026-08-31. Verify the installed Zustand, React, TypeScript, framework, and middleware versions from the lockfile.

## Primary sources

- [Zustand package metadata](https://github.com/pmndrs/zustand/blob/main/package.json) — the reviewed package version is 5.0.14; React 18+ and TypeScript 4.5+ baseline.
- [Advanced TypeScript guide](https://github.com/pmndrs/zustand/blob/main/docs/learn/guides/advanced-typescript.md) — curried typing, middleware, and `devtools` ordering.
- [Next.js guide](https://github.com/pmndrs/zustand/blob/main/docs/learn/guides/nextjs.md) — per-request store, hydration, and the RSC boundary.
- [v5 migration guide](https://github.com/pmndrs/zustand/blob/main/docs/reference/migrations/migrating-to-v5.md) — stable selector outputs, `useShallow`, and the v5 breaking changes.
- [Persist middleware](https://github.com/pmndrs/zustand/blob/main/docs/reference/middlewares/persist.md) — `partialize`, `version`, `migrate`, `merge`, `skipHydration`, and the storage validation warning.
- [Slices pattern](https://github.com/pmndrs/zustand/blob/main/docs/learn/guides/slices-pattern.md) — applying middleware to the combined store.
- [Testing guide](https://github.com/pmndrs/zustand/blob/main/docs/learn/guides/testing.md) — `getInitialState()` and the reset approach.
- [useShallow guide](https://github.com/pmndrs/zustand/blob/main/docs/learn/guides/prevent-rerenders-with-use-shallow.md) — keeping selector outputs stable with shallow equality.

## Secondary discovery source

- [Prowler Zustand 5 skill](https://github.com/prowler-cloud/prowler/blob/master/skills/zustand-5/SKILL.md) — an external catalog candidate. General topic coverage was compared; its missing types, whole-store selection, and unvalidated external-data examples were not carried into this package.

## Confidence

- High: official API matching the lockfile, a TypeScript compile, and isolated store tests.
- Medium: SSR or persist behaviour described in the official guide but not exercised on the target framework.
- Low: a render, hydration, storage migration, or performance claim inferred only from a successful build.
- On patch and minor upgrades, re-review persistence, selector stability, React peer dependencies, and the SSR guide.
