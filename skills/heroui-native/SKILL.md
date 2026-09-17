---
name: heroui-native
description: Use when working with HeroUI Native in Expo or React Native applications.
---

# HeroUI Native

Use this skill for React Native/iOS/Android HeroUI Native work. For web React apps use `heroui-web`; HeroUI Native is not recommended for web surfaces.

## Baseline

- Treat current review baseline as `heroui-native` `1.0.8`; verify scaffold and peer versions from the package manifest and official compatibility table.
- Verify latest versions from the package registry, installed lockfile, and official docs before version-sensitive changes.
- Prefer Expo unless the existing project is bare React Native.
- Use Bun for package commands.
- Pair with `expo-56` only when the repository is proven to use SDK 56; otherwise use the project's installed Expo/RN versions and their current primary documentation.

## First Steps

1. Inspect the app stack: Expo vs bare RN, SDK/RN version, Uniwind config, global CSS location, provider setup, navigation, and existing HeroUI Native imports.
2. If creating a new app, prefer `bun create heroui-native-app@latest`.
3. If adding to an existing app, follow [references/setup.md](references/setup.md).
4. For component work, read [references/components.md](references/components.md).
5. Run the strongest feasible mobile validation: type-check, Expo start/prebuild checks, simulator/device smoke test, and screenshot review when UI changed.

## Core Rules

- Wrap the app with `GestureHandlerRootView` outside `HeroUINativeProvider`.
- Configure `global.css` with Tailwind, Uniwind, and HeroUI Native styles. Do not add a manual HeroUI `@source` entry on the 1.0.8 baseline unless the installed package documentation requires it.
- Install mandatory peer dependencies exactly or compatibly; mismatches can break gestures, animation, safe areas, SVG, or styles.
- Keep UI layer platform-specific. Share business logic/hooks/state between web and native, not HeroUI Web components.
- Use granular imports consistently when optimizing bundle size. Do not mix broad `heroui-native` imports with granular imports in the same optimization pass.
- Use mobile accessibility labels/hints for icon-only controls and touch targets.
- Do not leave `console.log` in production code.
- Keep visible copy in the project’s i18n system if one exists.

## Design Defaults

- Build native mobile layouts, not web-like dashboards squeezed into a phone.
- Respect safe areas, keyboard behavior, platform gestures, haptics, and bottom-sheet conventions.
- Prefer HeroUI Native interaction primitives such as `PressableFeedback`, bottom sheets, dialogs, menu/popover/select, and built-in animation props.
- Use tokens/classes through Uniwind and HeroUI Native styles; avoid one-off StyleSheet overrides unless necessary.

## Verification

Use the repo’s existing commands. Typical checks:

- `bun run typecheck` or `tsc --noEmit`.
- `bunx expo start` smoke test or project equivalent.
- `bunx expo prebuild --no-install` only when native config changes and the repo is confirmed to use CNG.
- Simulator/device check for touch behavior, keyboard, overlays, and safe area.
- Physical iOS and Android checks for accessibility labels/actions, Dynamic Type/font scaling, RTL, reduced motion, screen-reader focus, and release-build behavior.

Report what ran and what was not tested.

## References

- Setup and dependencies: [references/setup.md](references/setup.md)
- Component and mobile UX patterns: [references/components.md](references/components.md)
- Migration and platform boundaries: [references/migration.md](references/migration.md)
