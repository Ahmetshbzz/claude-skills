# Sources and confidence

Last primary-source review: 2026-08-27. Next.js, React, RSC security patches, caching semantics, and hosting behavior are volatile. Verify the installed lockfile and deployed topology.

## Primary sources

- [Next.js August 2026 security release](https://nextjs.org/blog/august-2026-security-release) — patched Active LTS line at review time.
- [Next.js 16.3](https://nextjs.org/blog/next-16-3) — current 16.x feature baseline at review time.
- [React versions](https://react.dev/versions) and [RSC security advisory](https://react.dev/blog/2025/12/11/denial-of-service-and-source-code-exposure-in-react-server-components) — React patch and RSC security status.
- [Next.js upgrade guide](https://nextjs.org/docs/app/guides/upgrading/version-16) — migration and deprecation semantics.
- [Cache Components](https://nextjs.org/docs/app/getting-started/partial-prerendering) and [`cacheLife`](https://nextjs.org/docs/app/api-reference/functions/cacheLife) — current caching contract.
- [Server Actions configuration](https://nextjs.org/docs/app/api-reference/config/next-config-js/serverActions) — origin and body limits.
- [Self-hosting](https://nextjs.org/docs/app/guides/self-hosting) — multi-instance cache, deployment, and server requirements.
- [Vitest guide](https://nextjs.org/docs/app/guides/testing/vitest) and [Playwright guide](https://nextjs.org/docs/app/guides/testing/playwright) — testing boundaries.

## Confidence

- High: installed patch versions, production build, and real-browser behavior on the target deployment.
- Medium: official docs not yet exercised with the selected proxy/CDN/cache topology.
- Low: cache, bundle, performance, or accessibility claims without runtime measurement.
- Reverify on every Next/React patch, hosting topology, cache provider, proxy, CDN, and browser-matrix change.
