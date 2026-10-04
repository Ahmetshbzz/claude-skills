# Sources and confidence

Last primary-source review: 2026-09-19. Next.js ships breaking changes between majors; read the version from the lockfile and the migration guide rather than from memory.

## Primary sources

- [Next.js documentation](https://nextjs.org/docs) — App Router, Server Components, Server Actions, caching, and metadata.
- [Next.js upgrade guides](https://nextjs.org/docs/app/guides/upgrading) — the breaking changes per major version.
- [Drizzle ORM](https://orm.drizzle.team/) — schema, migrations, and query building.
- [next-intl](https://next-intl.dev/) — routing and message catalogues.
- [React documentation](https://react.dev/) — Server Component and Suspense semantics.

## Confidence

- **High** — the behaviour was observed in a running build, including the initial HTML and the first client render.
- **Medium** — implemented and type checking, but caching or streaming behaviour was not observed under real latency.
- **Low** — a caching or rendering claim inferred from documentation without a running build; Next.js caching behaviour has changed repeatedly between versions.

## Reverification triggers

A Next.js or React major upgrade, a change to route segment config or cache directives, and any change in where data fetching happens. Re-check every caching assumption after an upgrade.
