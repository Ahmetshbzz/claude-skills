# Sources and confidence

Last primary-source review: 2026-08-27. HeroUI React 3.2.4 was current at review time. Verify installed packages and peer dependencies from the Bun lockfile.

## Primary sources

- [HeroUI React releases](https://heroui.com/en/docs/react/releases) — patch behavior and migration changes.
- [HeroUI quick start](https://heroui.com/en/docs/react/getting-started/quick-start) — supported installation and providers.
- [HeroUI theming](https://heroui.com/en/docs/react/getting-started/theming) — token and framework integration.
- [HeroUI styling](https://heroui.com/en/docs/react/getting-started/styling) — Tailwind and component style contract.
- [React Spectrum testing](https://react-spectrum.adobe.com/testing) — semantic React Aria behavior testing.
- [WAI-ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/) — widget behavior reference; component conformance still requires testing.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) — accessibility requirements.

## Confidence

- High: installed component behavior verified in target browsers with keyboard and assistive technology.
- Medium: official HeroUI/React Aria docs not yet tested with the project's SSR, theme, and form stack.
- Low: accessibility, bundle, or hydration claims based only on types/build success.
- Reverify on HeroUI, React Aria, React, Tailwind, framework, and browser changes.
