---
name: heroui-web
description: Use when working with HeroUI React v3 web interfaces and migrations.
---

# HeroUI Web

Use this skill for HeroUI v3 web work only. For mobile React Native work use `heroui-native`.

## Baseline

- Treat current review baseline as HeroUI React `@heroui/react` `3.2.4`, matching `@heroui/styles`, React `19+`, Tailwind CSS `4`, and the peer ranges in the installed manifest.
- Verify exact current versions from the package registry, installed lockfile, and official docs before version-sensitive changes.
- Use Bun for package operations.
- Prefer source-of-truth docs in this order: local project rules, installed package types, official HeroUI docs, official React Aria/Tailwind docs.

## First Steps

1. Inspect the repo stack: Vite vs Next.js, Tailwind version, React version, package manager, existing HeroUI usage, i18n rules, and component conventions.
2. If HeroUI is not installed, follow [references/setup.md](references/setup.md).
3. If changing component code, inspect the installed package's public exports and resolved declaration files rather than depending on an undocumented internal `dist/` layout.
4. If migrating or updating, read [references/migration.md](references/migration.md).
5. Build or type-check before claiming success.

## Core Rules

- Import CSS in this order: `@import "tailwindcss";` then `@import "@heroui/styles";`.
- Do not add `HeroUIProvider` for v3 web. v3 works through CSS/theme and component APIs; provider patterns from v2 are stale unless package docs explicitly require one.
- Use compound components intentionally: `Card.Header`, `Modal.Trigger`, `Table.Cell`, `Checkbox.Content`, etc.
- Do not nest interactive elements. For trigger components, avoid `<Button>` inside `Dropdown.Trigger`, `Popover.Trigger`, `Modal.Trigger`, or similar trigger components unless the package type/docs explicitly make it safe.
- Keep `Radio`, `Checkbox`, and `Switch` on the v3.2 composition: `*.Content` wraps `*.Control`; label text is plain text inside `*.Content`; descriptions/errors are siblings.
- Wrap `Radio` in `RadioGroup`; do not render standalone radio fields outside group context.
- Prefer HeroUI components over recreating equivalent controls with raw divs, but do not force a component into the UI if it creates invalid HTML or poor UX.
- Preserve accessibility props: `aria-label` for icon-only/label-less controls, `textValue` for collection items with non-plain children, heading/body structure for overlays.
- Keep visible text in the repo’s i18n system when one exists.
- Avoid `any`, unsafe casts, and hardcoded external data shapes.

## Design Defaults

- Build real app surfaces, not component dumps, unless the user explicitly asks for a catalog.
- Use cards only for actual repeated items, tools, dialogs, or framed examples. Avoid card-inside-card nesting.
- Use HeroUI variants and Tailwind utilities together; do not fight the library’s slots with brittle descendant CSS.
- Use icons inside buttons when a common icon exists.
- Respect `prefers-reduced-motion`; animate transform/opacity only.

## Verification

Run the strongest feasible checks for the repo:

- `bun run build` or project equivalent.
- `tsc --noEmit` if build does not type-check.
- Browser verification for visible UI changes across desktop and mobile.
- Runtime console check for React warnings such as nested buttons, controlled/uncontrolled inputs, collection `textValue` warnings, and missing aria labels.
- Automated semantic tests for keyboard, focus, roles, names, states, overlays, and reduced motion; then verify representative flows with a real browser and screen reader.

Report any remaining warning honestly. Large chunk warnings are expected for all-components showcase pages, but real apps should code-split heavy demos/routes.

## References

- Setup and integration: [references/setup.md](references/setup.md)
- Component patterns and pitfalls: [references/components.md](references/components.md)
- Migration and release-sensitive notes: [references/migration.md](references/migration.md)
