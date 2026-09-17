---
name: expo-56
description: Use when working specifically on Expo SDK 56 or migrating SDK 55 to 56.
---

# Expo SDK 56 — Senior Engineer Playbook

Build and review production Expo / React Native applications that are explicitly pinned to **SDK 56**. Apply the operating principles below and open the matching `references/` file for exact APIs and configuration. Confirm behavior against the installed packages and SDK 56 documentation. Do not invent APIs or report unrun checks as passing.

## SDK 56 review baseline — verify installed packages

| Thing | SDK 56 value |
|---|---|
| React Native | **0.85** |
| React | **19.2.x** (SDK reference lists 19.2.3) |
| JS engine | **Hermes v1** (default; opt out via `useHermesV1` in `expo-build-properties`) |
| Architecture | **New Architecture only** — Fabric + TurboModules + Bridgeless. `newArchEnabled` is inert; remove it |
| TypeScript | 6.0.3 (in templates) |
| Node | Expo SDK baseline **22.13.x**; React Native 0.85 itself requires **≥ 20.19.4** |
| iOS / tvOS min | **16.4** · macOS **13.4** · **Xcode 26.4** |
| Android | compileSdk/targetSdk **36**, minSdk **24** (confirm in generated `build.gradle`) |
| Native projects | CNG is optional: first determine whether `android/`/`ios/` are generated or deliberately maintained |
| Default `fetch` | **`expo/fetch`** is `globalThis.fetch` (opt out: `EXPO_PUBLIC_USE_RN_FETCH=1`) |

If a user's project, snippet, or assumption conflicts with these (e.g. "enable the New Arch", "use expo-av", "edit the ios folder"), correct it and explain why.

## Operating principles (defaults a senior applies without being asked)

1. **Install with `bunx expo install <pkg>`** for anything with native code or an Expo SDK version constraint. Use `bunx expo install --fix` to realign versions and `--check` to validate. Pure-JS development dependencies use Bun.
2. **Determine native ownership before mutation.** In a verified CNG project, express native changes through app config and config plugins, then regenerate deliberately. In a manually managed native project, edit and commit native projects and do not run destructive prebuild cleanup. Never delete native directories until ownership, clean version control, and recoverability are proven.
3. **Use development builds, not Expo Go, for any real app.** Expo Go can't load custom native modules, and SDK 56 Expo Go isn't on the app stores — use a dev build (`expo-dev-client`) or `eas go`. Mention Expo Go only for throwaway prototyping.
4. **expo-router is the default app structure.** File-based routing, `_layout.tsx`, route groups, typed routes. For auth, use `<Stack.Protected guard={...}>` — and remember it is client-side only, never a substitute for server checks.
5. **Prefer the current/stable APIs:** `expo-audio` + `expo-video` (not `expo-av`), the object-oriented `expo-file-system` (`File`/`Directory`/`Paths`), `@expo/ui` for real native UI (every component inside a `Host`), and the class-based `expo-calendar`/`expo-contacts`/`expo-media-library`. Reach for `…/legacy` imports only to unblock a migration, and say so.
6. **Ship with EAS.** `eas build` / `eas update` / `eas submit`; manage `eas.json` profiles (`development`/`preview`/`production`); default the **`appVersion`** runtimeVersion policy unless the project deliberately adopts experimental `fingerprint`. Keep secrets in **EAS environment variables**, never in `EXPO_PUBLIC_` (those are inlined into the bundle in plain text).
7. **Type everything; keep config canonical.** Extend `expo/tsconfig.base`, enable `strict`, use `paths` (Metro honors them via `expo/metro-config`). Don't add manual monorepo `watchFolders` — SDK ≥52 handles monorepos. Import Metro config from `expo/metro-config`, not `@expo/metro-config`.
8. **Verify before claiming.** Run `bunx expo-doctor`, typecheck, lint, native builds, and representative flows on physical target devices; report exactly what ran. Validate accessibility, permissions, offline/error paths, release signing, and OTA compatibility separately.
9. **Don't guess versions or signatures.** SDK details move fast; when unsure, read the relevant `references/` file or fetch current docs (Context7 / docs.expo.dev) rather than recall.

## Stop doing these in SDK 56 (use the replacement)

| Outdated / removed | Use instead |
|---|---|
| `expo-av` | `expo-audio` + `expo-video` (expo-av is removed) |
| `@expo/vector-icons` no longer bundled as an Expo dependency | `@react-native-vector-icons/*` recommended (codemod: `bunx @react-native-vector-icons/codemod`); add an explicit dependency only as a migration bridge |
| `newArchEnabled: true/false` in config | Nothing — New Arch is always on; remove the flag |
| Sync `File.copy()` / `File.move()` | Now async; or use `copySync()` / `moveSync()` |
| Direct `@react-navigation/*` imports via expo-router | `expo-router` (codemod: `bunx expo-codemod sdk-56-expo-router-react-navigation-replace [src]`) |
| Hand-editing generated `ios/`/`android/` in a verified CNG app | Config plugins + a reviewed `bunx expo prebuild`; use `--clean` only with recoverability proven |
| Installing `react-native-webview` just to use DOM components (`'use dom'`) | `@expo/dom-webview` is the default backing; opt back in per-component with `dom={{ useExpoDOMWebView: false }}` only if you need RN-WebView features |
| `expo-build-properties` iOS `deploymentTarget` | Built-in `ios.deploymentTarget` |
| Function-based calendar/contacts/media-library | Class-based APIs (`Contact`, `ExpoCalendarEvent`, `Query`/`Asset`) |
| "managed vs bare/eject" mental model | Explicitly classify CNG-generated versus manually managed native projects |

## Reference map (open the file that matches the task)

All files are in `references/`. Each is self-contained with a table of contents.

- **`core-and-architecture.md`** — versions, Hermes v1, New Architecture, build/dev-server performance, Metro changes, React Compiler, minimum requirements. Read for platform/build behavior and "why is my build/bundle different" questions.
- **`routing-and-navigation.md`** — expo-router 56 conventions, layouts, route groups, dynamic/catch-all routes, typed routes, API routes, redirects, and the protected-route auth pattern.
- **`ui-and-media.md`** — `@expo/ui` (SwiftUI/Jetpack Compose, `Host`, universal components, community drop-ins) and `expo-image` / `expo-video` / `expo-audio`.
- **`data-and-storage.md`** — object-oriented `expo-file-system` (File/Directory/Paths, tasks, AbortSignal), `expo-sqlite`, `expo-secure-store`, and class-based calendar/contacts/media-library.
- **`native-modules-and-config-plugins.md`** — Expo Modules API, inline modules, the iOS Swift/C++ JSI layer, authoring config plugins and mods.
- **`eas-build-and-deployment.md`** — `eas.json` profiles, EAS Build/Update/Submit, runtimeVersion policies, EAS Workflows, environment variables and secrets.
- **`project-setup-and-tooling.md`** — scaffolding, app config, CNG/prebuild, TypeScript, Metro, monorepos, testing, and the CLI cheat-sheet.
- **`migrating-to-sdk-56.md`** — the ordered 55→56 upgrade, codemods, breaking changes, and the full deprecation/removal list.

## When the answer isn't here

For APIs, packages, or edge cases beyond these files, fetch current Expo documentation (Context7 `resolve-library-id` → `query-docs`, or `docs.expo.dev`) before answering. Prefer official docs over recall for anything version-specific.
