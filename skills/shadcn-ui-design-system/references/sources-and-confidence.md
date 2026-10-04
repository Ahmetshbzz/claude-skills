# Sources and confidence

Last primary-source review: 2026-09-19. Tailwind and shadcn conventions change with their majors; read the versions from the project.

## Primary sources

- [shadcn/ui documentation](https://ui.shadcn.com/docs) — component generation, the CLI, and theming.
- [Tailwind CSS documentation](https://tailwindcss.com/docs) — utilities, theme configuration, and the colour space in use.
- [Radix Primitives](https://www.radix-ui.com/primitives) — accessibility behaviour of the underlying primitives.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) — the accessibility criteria the components must satisfy.

## Confidence

- **High** — keyboard navigation, focus management, and screen-reader behaviour were exercised, not just compiled.
- **Medium** — visually correct and type checking, but reviewed without assistive technology or keyboard-only navigation.
- **Low** — accessibility asserted because the underlying primitive is accessible; composition can still break it.

## Reverification triggers

A Tailwind or shadcn major upgrade, a primitive library change, and any new component built from scratch rather than generated. Re-run a keyboard-only pass after any theme or token change.
