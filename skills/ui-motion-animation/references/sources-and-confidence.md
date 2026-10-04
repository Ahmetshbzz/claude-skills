# Sources and confidence

Last primary-source review: 2026-09-19. Animation library APIs change between majors; read the installed versions from the lockfile.

## Primary sources

- [GSAP documentation](https://gsap.com/docs/v3/) — timelines, ScrollTrigger, and the licensing terms for each plugin.
- [Motion documentation](https://motion.dev/docs) — React enter and exit, layout animation, and gestures.
- [MDN — prefers-reduced-motion](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion) — the user preference every animation must respect.
- [MDN — CSS transforms](https://developer.mozilla.org/en-US/docs/Web/CSS/transform) — which properties animate on the compositor.

## Confidence

- **High** — measured in a browser: frame timing recorded and the reduced-motion path exercised.
- **Medium** — visually correct on one device; not profiled, and the reduced-motion path untested.
- **Low** — a performance claim made because a property is "GPU accelerated" without a trace to confirm it.

## Reverification triggers

An animation library upgrade, a change in the animating properties, and any new long list or Timeline. Check the plugin licence before shipping — some GSAP plugins have their own terms.
