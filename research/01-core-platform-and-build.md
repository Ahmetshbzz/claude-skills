# Expo SDK 56 — Core Platform & Build

Research notes. Released May 2026. Every claim is cited. Items not confirmed against an Expo-owned source are marked **UNVERIFIED**.

Primary sources: [expo.dev/changelog/sdk-56](https://expo.dev/changelog/sdk-56), [expo.dev/changelog/sdk-56-beta](https://expo.dev/changelog/sdk-56-beta), [docs.expo.dev](https://docs.expo.dev), [github.com/expo/expo](https://github.com/expo/expo).

## Contents
- 1. Versions (RN, React, TypeScript, Node)
- 2. Hermes v1 (default engine)
- 3. New Architecture (mandatory)
- 4. Build & dev-server performance
- 5. iOS native module layer (Obj-C++ removed)
- 6. Metro / bundler changes
- 7. React Compiler status
- 8. Minimum requirements
- 9. Deprecations & removed APIs
- 10. Upgrade path 55 → 56

---

## 1. Versions

| Item | Value | Source |
|---|---|---|
| React Native | **0.85** (beta pinned 0.85.2) | [sdk-56](https://expo.dev/changelog/sdk-56), [sdk-56-beta](https://expo.dev/changelog/sdk-56-beta) |
| React | **19.2** (beta pinned 19.2.3) | [sdk-56](https://expo.dev/changelog/sdk-56) |
| TypeScript | **6.0.3** (in templates) | [sdk-56-beta](https://expo.dev/changelog/sdk-56-beta) |
| Node.js floor | **≥ 20.19.4** (RN 0.85 drops older Node) | [sdk-56](https://expo.dev/changelog/sdk-56) |

Notable RN 0.85 items called out by Expo:
- **New animation backend** aligned with the New Architecture, improving animation consistency/performance across platforms. ([sdk-56](https://expo.dev/changelog/sdk-56))
- React 19.2 feature set (Activity, `useEffectEvent`, Performance Tracks) is upstream React, not Expo-specific. The changelog does not enumerate which 19.2 features Expo highlights — **UNVERIFIED** at that granularity. See [react.dev/blog/2025/10/01/react-19-2](https://react.dev/blog/2025/10/01/react-19-2).

## 2. Hermes v1 — default JS engine

- **Default:** "Hermes v1 is now the default JavaScript engine, bringing faster startup times, improved runtime performance, and reduced memory usage." ([sdk-56](https://expo.dev/changelog/sdk-56))
- **Opt-out:** `useHermesV1` in `expo-build-properties`. ([sdk-56](https://expo.dev/changelog/sdk-56))
- **Bundler impact:** fewer bundler transforms are enabled for Hermes, reducing bundling time. ([sdk-56-beta](https://expo.dev/changelog/sdk-56-beta))

> Doc-lag warning: the SDK 56 `expo-build-properties` page still describes `useHermesV1` as "experimental… Default: false… RN 0.83 requires building from source." That text is **stale** and contradicts the changelog. Trust the changelog: Hermes v1 is on by default; `useHermesV1` is the opt-out lever. Exact default boolean semantics on that page are **UNVERIFIED / doc-lag**.

## 3. New Architecture — mandatory

From [docs.expo.dev/guides/new-architecture](https://docs.expo.dev/guides/new-architecture/):
- "SDK 55 and later run entirely on the New Architecture. The New Architecture is always enabled and cannot be disabled."
- "setting `newArchEnabled` to `false` has no effect. If you need to use the legacy architecture, use SDK 54 or earlier."

So in SDK 56: Fabric + TurboModules + Bridgeless is the only mode. `newArchEnabled` is inert and should be removed from config. Android dropped legacy-architecture support already in SDK 55.

Related: SDK 56 adds the ability to register **custom TurboModules from a host app** with an embedded Expo RN runtime (via a `turboModuleClasses` dictionary passed into host initialization). Exact API signature **UNVERIFIED** (surfaced via GitHub search, not a single canonical doc page).

## 4. Build & dev-server performance

**iOS — precompiled XCFrameworks:** prebuilt XCFrameworks for the most complex Expo modules ship by default, locally and on EAS Build, no config. Effect: median clean iOS build times cut ~1 minute (~16%). ([sdk-56-beta](https://expo.dev/changelog/sdk-56-beta), [sdk-56](https://expo.dev/changelog/sdk-56))

**Android — startup:** new Kotlin compiler plugin replaces reflection with build-time codegen → ~40% faster cold starts, ~33% faster first render. Concretely: `Activity.onCreate` 1.7x faster (55ms vs 93ms), TTI 1.5x faster (531ms vs 797ms) vs SDK 55. ([sdk-56-beta](https://expo.dev/changelog/sdk-56-beta))

**Android — build (experimental):** precompiled headers drop CMake compile time 17m10s → 6m06s (2.81x). Opt in via `android.usePrecompiledHeaders` in `expo-build-properties`. ([sdk-56](https://expo.dev/changelog/sdk-56))

**CLI / Metro dev server** ([sdk-56](https://expo.dev/changelog/sdk-56)):
- `expo start` **5x faster**; Metro crawl **6x faster**; dev memory **−28%**; cold bundling **20–50% faster**; warm bundling **3–8x faster**.
- Enablers: native Node.js watcher/crawler (replaces Watchman by default), on-demand filesystem, fewer Hermes transforms.

## 5. iOS native module layer — Obj-C++ removed

- "removed the Objective-C++ middle layer entirely by adopting **Swift/C++ interop to talk to JSI directly**," eliminating language-boundary crossings and reducing call overhead. ([sdk-56-beta](https://expo.dev/changelog/sdk-56-beta))
- For module authors: Expo Modules API calls now go Swift → C++ → JSI without the Obj-C++ shim. The changelog frames this as an internal perf change, not a documented breaking migration. Exact breaking-change surface for third-party authors is **UNVERIFIED**; rebuild against Xcode 26.4.

## 6. Metro / bundler changes

([sdk-56](https://expo.dev/changelog/sdk-56) / [sdk-56-beta](https://expo.dev/changelog/sdk-56-beta))
- **Native Node.js watcher + crawler replace Watchman by default.**
- **On-demand filesystem** default-on; eliminates `watchFolders` as a load-bearing config. Disable via `experiments.onDemandFilesystem: false` in app config. (Source quoted singular `experiment`; verify the exact key against the schema — possible source typo.)
- **`import.meta` support** enabled automatically.
- **TypeScript 6 resolution support.**

## 7. React Compiler status

- **Opt-in, not default** in SDK 56. Enable via app config:
  ```json
  { "expo": { "experiments": { "reactCompiler": true } } }
  ```
  ([docs.expo.dev/guides/react-compiler](https://docs.expo.dev/guides/react-compiler/))
- Babel auto-config since SDK 54; React Compiler lint rules in `eslint-config-expo` since SDK 55.
- Upstream React Compiler v1.0 (stable) shipped Oct 2025 and supports RN, but **whether SDK 56 changes the Expo opt-in default is UNVERIFIED** — per Expo docs it remains an `experiments` flag.

## 8. Minimum requirements

| Requirement | SDK 56 value | Confidence / source |
|---|---|---|
| Node.js | **≥ 20.19.4** | High — [sdk-56](https://expo.dev/changelog/sdk-56) |
| iOS / tvOS | **16.4** (up from 15.1) | High — [sdk-56](https://expo.dev/changelog/sdk-56) |
| macOS | **13.4** | High — [sdk-56](https://expo.dev/changelog/sdk-56) |
| Xcode | **26.4** | High — [sdk-56](https://expo.dev/changelog/sdk-56) |
| Android compileSdk | **36** | Moderate — versions page + build-properties examples |
| Android targetSdk | **36** | Moderate — same |
| Android minSdk | **24** (Android 7) | Moderate — confirm in generated `build.gradle` |
| buildToolsVersion | **36.0.0** | **UNVERIFIED** on a canonical SDK 56 page |
| kotlinVersion | not pinned in sources | **UNVERIFIED** |

> Confirm Android SDK numbers in the generated `android/build.gradle` after prebuild. A stale `expo-updates` CHANGELOG snippet said "34" — that is an old entry, not SDK 56.

## 9. Deprecations & removed / changed APIs

From [sdk-56](https://expo.dev/changelog/sdk-56) / [sdk-56-beta](https://expo.dev/changelog/sdk-56-beta):

- **Vector icons:** `@expo/vector-icons` → scoped `@react-native-vector-icons/*`. The `expo` package no longer depends on `@expo/vector-icons`. Codemod: `npx @react-native-vector-icons/codemod`.
- **`expo/fetch` is now the default `globalThis.fetch`** (WinterTC-compliant; adds Brotli/gzip/zstd decompression on Android, `AbortSignal.timeout`/`AbortSignal.any`). Opt out: `EXPO_PUBLIC_USE_RN_FETCH=1`. **Behavioral breaking change.**
- **`expo-file-system`:** `copy()` / `move()` on `File`/`Directory` are now async (return Promise); use `copySync()` / `moveSync()`.
- **`expo-router` forked from React Navigation** — requires codemod: `npx expo-codemod sdk-56-expo-router-react-navigation-replace [src-dir]`.
- **`expo-build-properties` iOS `deploymentTarget` deprecated** → use built-in `ios.deploymentTarget`.
- **Redesigned (class-based) APIs supersede** `expo-calendar`, `expo-contacts`, `expo-media-library`; originals deprecated (`/legacy` import preserved).
- **`newArchEnabled: false`** is now ignored/inert.
- **`expo-av`** is not part of SDK 56 (removed from Expo Go in SDK 55; replaced by `expo-audio` + `expo-video`).
- **`@expo/dom-webview`** is now the default for DOM components (no longer requires `react-native-webview`).
- (SDK 55 context, relevant when jumping 55→56) Android legacy architecture dropped; various small JS constant removals in `expo-clipboard`/`expo-brightness`/`expo-cellular`.

## 10. Upgrade path 55 → 56

Official walkthrough: [docs.expo.dev/workflow/upgrading-expo-sdk-walkthrough](https://docs.expo.dev/workflow/upgrading-expo-sdk-walkthrough/). Upgrade one SDK at a time.

1. Install SDK 56: `npx expo install expo@^56.0.0 --fix` (beta: `expo@next --fix`).
2. Fix dependency versions: `npx expo install --fix`.
3. Diagnose: `npx expo-doctor`.
4. Regenerate native code (CNG): delete `android/` and `ios/`; they regenerate on next build/prebuild. Bare iOS: `npx pod-install`.
5. Run the expo-router codemod (if using expo-router).
6. Handle removals/behavior changes: vector-icons codemod, `expo-file-system` async `copy()`/`move()`, `EXPO_PUBLIC_USE_RN_FETCH=1` only if you need legacy fetch, remove dead `newArchEnabled`.
7. Toolchain: Xcode 26.4+, Node ≥20.19.4, iOS deployment target ≥16.4, Android compile/target 36.

## Open items / lowest confidence
- `useHermesV1` default semantics (doc-lag on build-properties page).
- Android `buildToolsVersion`/`kotlinVersion`; minSdk 24 (confirm in build.gradle).
- React Compiler — confirmed opt-in; no documented SDK 56 default change.
- iOS native-module breaking surface for third-party authors.
- `experiments.onDemandFilesystem` exact key spelling.
- `turboModuleClasses` host-app TurboModule API signature.
