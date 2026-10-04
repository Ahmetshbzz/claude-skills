---
name: expo-57
description: Use when working specifically on Expo SDK 57 or migrating Expo SDK 56 to 57.
---

# Expo SDK 57 — Senior Engineer Playbook

Build and review production Expo / React Native applications that are explicitly pinned to **SDK 57**. Apply the operating principles below and open the matching `references/` file for exact APIs and configuration. Confirm behavior against the installed packages and SDK 57 documentation. Do not invent APIs or report unrun checks as passing.

## What SDK 57 actually is

SDK 57 is a deliberately small release: it moves **React Native 0.85 → 0.86** and states that RN 0.86 has **no breaking changes**. Expo's own upgrade guidance is `npx expo install expo@^57.0.0 --fix` plus `expo-doctor`. Treat the SDK 56 guidance in `references/` as still current except where this file and `migrating-to-sdk-57.md` record a change — that carry-over is explicit, not assumed.

## SDK 57 review baseline — verify installed packages

| Thing | SDK 57 value |
|---|---|
| React Native | **0.86** (0.86.3 from `expo@57.0.17+`; the SDK 57 template pins 0.86.3) |
| React | **19.2.x** (template pins 19.2.3; unchanged from SDK 56) |
| JS engine | **Hermes v1** (default) |
| Architecture | **New Architecture only** — `newArchEnabled` is inert; do not add it |
| TypeScript | 6.0.3 (in templates) |
| iOS toolchain | **Xcode 27** with the **iOS 27 SDK** — see the scene-lifecycle rule below |
| iOS scene lifecycle | **required on iOS 27**: opt in with `expo-build-properties` → `ios.enableSceneSupport: true` (SDK 58 makes it the default; the property is a no-op there) |
| `expo prebuild` | now **clears and regenerates** `android/` and `ios/` by default; pass `--no-clean` to patch the existing folders |
| Default `fetch` | **`expo/fetch`** is `globalThis.fetch` (opt out: `EXPO_PUBLIC_USE_RN_FETCH=1`) |
| Animation stack | `react-native-reanimated` 4.5.x, `react-native-worklets` 0.10.x, `react-native-gesture-handler` 2.32.x |
| Node / Android SDK levels / iOS deployment target | **not re-verified for SDK 57** — the SDK 56 baselines (Node 22.13.x, compile/target 36, minSdk 24, iOS/tvOS 16.4) are carried over; confirm from your installed toolchain before asserting them |

If a user's project, snippet, or assumption conflicts with these (e.g. "enable the New Arch", "use expo-av", "edit the ios folder"), correct it and explain why.

## Operating principles (defaults a senior applies without being asked)

1. **Install with `bunx expo install <pkg>`** for anything with native code or an Expo SDK version constraint. Use `bunx expo install --fix` to realign versions and `--check` to validate. Pure-JS development dependencies use Bun.
2. **Determine native ownership before mutation.** In a verified CNG project, express native changes through app config and config plugins, then regenerate deliberately. In a manually managed native project, edit and commit native projects and do not run destructive prebuild cleanup. **SDK 57 changed the default: `expo prebuild` now wipes and regenerates native directories unless you pass `--no-clean`** — a bare `expo prebuild` is now a destructive operation.
3. **Use development builds, not Expo Go, for any real app.** Expo Go for SDK 57 is distributed through `eas go` and the Expo CLI rather than the app stores, and it cannot load custom native modules. A library such as `react-native-keyboard-controller` needs a dev client.
4. **expo-router is the default app structure.** File-based routing, `_layout.tsx`, route groups, typed routes. For auth, use `<Stack.Protected guard={...}>` — and remember it is client-side only, never a substitute for server checks.
5. **Prefer the current/stable APIs:** `expo-audio` + `expo-video` (not `expo-av`), the object-oriented `expo-file-system` (`File`/`Directory`/`Paths`), `@expo/ui` for real native UI (every component inside a `Host`), and the class-based `expo-calendar`/`expo-contacts`/`expo-media-library`. Prefer `expo-image` over RN `Image`; SDK 57 adds `writeToCacheAsync` / `readFromCacheAsync`.
6. **Ship with EAS.** `eas build` / `eas update` / `eas submit`; manage `eas.json` profiles (`development`/`preview`/`production`); default the **`appVersion`** runtimeVersion policy unless the project deliberately adopts experimental `fingerprint`. Keep secrets in **EAS environment variables**, never in `EXPO_PUBLIC_` (those are inlined into the bundle in plain text).
7. **Type everything; keep config canonical.** Extend `expo/tsconfig.base`, enable `strict`, use `paths` (Metro honors them via `expo/metro-config`). Don't add manual monorepo `watchFolders` — SDK ≥52 handles monorepos. Import Metro config from `expo/metro-config`, not `@expo/metro-config`.
8. **Verify before claiming.** Run `bunx expo-doctor`, typecheck, lint, native builds, and representative flows on physical target devices; report exactly what ran. Validate accessibility, permissions, offline/error paths, release signing, and OTA compatibility separately.
9. **Don't guess versions or signatures.** SDK details move fast; when unsure, read the relevant `references/` file or fetch current docs (docs.expo.dev) rather than recall.

## Stop doing these in SDK 57 (use the replacement)

| Outdated / removed | Use instead |
|---|---|
| Bare `expo prebuild` expecting an in-place patch | `expo prebuild --no-clean` when you must patch, otherwise accept regeneration |
| Building for iOS 27 without scene support | `expo-build-properties` → `ios.enableSceneSupport: true` (SDK 57 opt-in; SDK 58 default) |
| `expo-av` | `expo-audio` + `expo-video` (expo-av is removed) |
| `@expo/vector-icons` as an assumed Expo dependency | `@react-native-vector-icons/*` (codemod: `bunx @react-native-vector-icons/codemod`) |
| `newArchEnabled: true/false` in config | Nothing — New Arch is always on; remove the flag |
| Sync `File.copy()` / `File.move()` | Now async; or use `copySync()` / `moveSync()` |
| Direct `@react-navigation/*` imports via expo-router | `expo-router` (codemod: `bunx expo-codemod sdk-56-expo-router-react-navigation-replace [src]`) |
| Hand-editing generated `ios/`/`android/` in a verified CNG app | Config plugins + a reviewed `bunx expo prebuild` |
| Function-based calendar/contacts/media-library | Class-based APIs |
| "managed vs bare/eject" mental model | Explicitly classify CNG-generated versus manually managed native projects |

## Reference map (open the file that matches the task)

All files are in `references/`. Each is self-contained with a table of contents. Unless a file says otherwise, its guidance is SDK 56 material that SDK 57 did not change.

- **`core-and-architecture.md`** — versions, Hermes v1, New Architecture, Xcode 27 / iOS 27 scene lifecycle, build/dev-server performance, React Compiler, minimum requirements.
- **`routing-and-navigation.md`** — expo-router conventions, layouts, route groups, dynamic/catch-all routes, typed routes, API routes, redirects, protected routes, and the SDK 57 toolbar-badge additions.
- **`ui-and-media.md`** — `@expo/ui` (SwiftUI/Jetpack Compose, `Host`, universal components, community drop-ins) and `expo-image` / `expo-video` / `expo-audio`.
- **`data-and-storage.md`** — object-oriented `expo-file-system` (File/Directory/Paths, tasks, AbortSignal), `expo-sqlite`, `expo-secure-store`, and class-based calendar/contacts/media-library.
- **`native-modules-and-config-plugins.md`** — Expo Modules API, inline modules, the iOS Swift/C++ JSI layer, authoring config plugins and mods.
- **`eas-build-and-deployment.md`** — `eas.json` profiles, EAS Build/Update/Submit, runtimeVersion policies, EAS Workflows, environment variables and secrets.
- **`project-setup-and-tooling.md`** — scaffolding, app config, CNG/prebuild, TypeScript, Metro, monorepos, testing, and the CLI cheat-sheet.
- **`migrating-to-sdk-57.md`** — the ordered 56→57 upgrade, known regressions, and the post-upgrade checklist.

## When the answer isn't here

For APIs, packages, or edge cases beyond these files, fetch current Expo documentation (`docs.expo.dev`, `expo.dev/changelog/sdk-57`) before answering. Prefer official docs over recall for anything version-specific.
