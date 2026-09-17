# Sources and confidence

Last primary-source review: 2026-08-27. Verify the installed compiler, runtime, framework compatibility, and lockfile before using version-sensitive guidance.

## Primary sources

- [TypeScript 7.0 release](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/) — stable Go-based compiler status, performance context, and compatibility limits.
- [TypeScript 6.0 release notes](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-6-0.html) — compatibility compiler behavior where programmatic API consumers still require TS 6.
- [TypeScript handbook](https://www.typescriptlang.org/docs/handbook/intro.html) — language and type-system documentation.
- [Node.js TypeScript support](https://nodejs.org/dist/latest/docs/api/typescript.html) — native type stripping and runtime limits.
- [Bun package manager](https://bun.com/docs/pm) — project-required JS/TS package workflow.
- [typescript-eslint](https://typescript-eslint.io/) — parser/linter compatibility and typed linting.
- [Standard Schema](https://standardschema.dev/) — common runtime-schema interface; not performance evidence.

## Confidence

- High: behavior reproduced with the installed compiler/runtime and locked graph.
- Medium: official tool documentation not yet exercised with framework/compiler API consumers.
- Low: validator speed, bundle size, compiler speed, or runtime claims without the actual project benchmark.
- Reverify on every TS major, Bun/Node runtime change, framework compiler integration change, or public package release.
