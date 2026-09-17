# HeroUI Web Migration Notes

## Verify Before Editing

Check installed versions:

```bash
bun pm ls @heroui/react @heroui/styles
bun pm view @heroui/react version
```

Open official release notes when the user asks for current/latest behavior.

## v2 to v3

- Replace old provider assumptions with v3 CSS/theme setup.
- Move from older prop-heavy APIs to compound components where v3 exposes them.
- Update Tailwind setup to v4.
- Replace stale package names/imports with `@heroui/react` and `@heroui/styles`.
- Run type-check after each component family migration.

## v3.0.5+

- `Text` was renamed to `Typography`; do not use stale `Text` examples.

## v3.2.0

- Calendar added week/day views and improved year picker behavior.
- React Aria Components moved to the 1.18 line.
- `Radio`, `Checkbox`, and `Switch` use explicit `*.Content` composition. `*.Control` nests inside `*.Content`; label text is plain text; help/error text is a sibling.
- Tooltip has theme variables for global show/hide delay.
- Patch fixes include virtualized lists, grouped-field autofill, toast/fieldset behavior, scroll, and RTL styles.

## v3.2 patch line

- Review every patch migration and changelog entry between the installed and target versions; the 2026-08-27 baseline is 3.2.4.
- Do not infer runtime, hydration, or accessibility compatibility from TypeScript success. Run focused semantic tests, production build, browser hydration checks, and assistive-technology smoke tests.

## AI/Docs

Useful official sources:

- `https://www.heroui.com/docs/react/getting-started`
- `https://www.heroui.com/docs/react/releases`
- `https://www.heroui.com/docs/react/releases/v3-2-0`
- `https://www.heroui.com/react/llms.txt`
