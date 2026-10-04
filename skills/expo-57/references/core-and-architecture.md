# Core Platform & Architecture (SDK 57)

## Contents
- What changed in SDK 57
- Versions and minimums
- Hermes v1
- New Architecture (mandatory)
- iOS 27 & the UIKit scene lifecycle
- Build performance
- Dev server & Metro
- React Compiler
- `expo/fetch`
- Common questions

## What changed in SDK 57

SDK 57 is a small release whose stated purpose is the **React Native 0.85 → 0.86** bump. Expo describes RN 0.86 as having no breaking changes, and the rest of this file (and its siblings) is SDK 56 guidance that carried over unchanged unless noted here.

Changes that did land alongside the RN bump:

- **Xcode 27 / iOS 27 SDK.** Apps built with the iOS 27 SDK must adopt the UIKit scene lifecycle or they do not launch correctly on iOS 27. See the section below.
- **`expo prebuild` now clears and regenerates** `android/` and `ios/` by default; `--no-clean` patches the existing folders instead. This is a behavior change to a destructive command, and it is documented in `project-setup-and-tooling.md`.
- **`expo-image`** gained `writeToCacheAsync` / `readFromCacheAsync` for seeding and reading the image cache by cache key.
- **`expo-router`**: `Stack.Toolbar.Badge` now works in header left/right placements and on toolbar menu icons on Android.
- **`expo-navigation-bar`**: `setStyle` and `setHidden` now apply to React Native `<Modal>` windows on Android.
- **Animation/gesture libraries bumped:** `react-native-reanimated` 4.3 → 4.5, `react-native-worklets` 0.8 → 0.10, `react-native-gesture-handler` 2.31 → 2.32.
- **Release cadence is under review.** Expo is experimenting with shipping React Native non-breaking releases as optional SDK upgrades; the ~1-year SDK maintenance window is unchanged (SDK 54 receives critical fixes until the next SDK release).

## Versions and minimums

- React Native **0.86** — the SDK 57 template pins **0.86.3**, which arrived with `expo@57.0.17`; React **19.2.x** (template pins 19.2.3, unchanged from SDK 56); TypeScript **6.0.3** in templates.
- **Xcode 27** with the iOS 27 SDK. This is the toolchain SDK 57 is built against; the iOS 27 scene-lifecycle requirement below is not optional on that toolchain.
- **Not re-verified for SDK 57:** Expo SDK Node baseline, iOS/tvOS deployment target, macOS target, and Android compileSdk/targetSdk/minSdk. The SDK 56 values (Node 22.13.x, iOS/tvOS 16.4, macOS 13.4, compile/target 36, minSdk 24) are carried over — confirm them from the installed toolchain and the generated `android/build.gradle` before asserting them.

RN 0.86 highlights are fixes rather than new surface: Android edge-to-edge improvements, light/dark emulation in React Native DevTools, and rendering/layout/animation fixes.

## Hermes v1

Default JS engine in SDK 57 (carried from 56) — faster startup, better runtime perf, lower memory. Fewer bundler transforms run for Hermes, which also speeds bundling.

**Patch-level trap:** early SDK 57 releases inherited Hermes v1 regressions from SDK 56 that could drastically increase memory in apps importing `react-native-worklets` or `react-native-reanimated` (fixed in `expo@57.0.9`), and could increase development startup time (fixed in `expo@57.0.17`). On SDK 57, stay on `expo@57.0.17` or later; do not reach for the experimental Worklets bundle mode as a workaround.

To opt out of Hermes v1 (rarely needed): set `useHermesV1` in `expo-build-properties`.
```json
["expo-build-properties", { "android": { "useHermesV1": false }, "ios": { "useHermesV1": false } }]
```
Note: the build-properties doc page text for this key is stale; trust the changelog (v1 is the default). Confirm the exact key shape against current docs before relying on it.

## New Architecture (mandatory)

SDK ≥55 runs entirely on the New Architecture; it **cannot be disabled**. `newArchEnabled` has no effect — remove it from `app.json`. There is no bridge/legacy fallback. If a library only supports the legacy architecture, it will not work; find a New-Arch-compatible alternative or pin to SDK 54.

Hosts embedding an Expo React Native runtime can register custom TurboModules. The host API is version-sensitive; use the current native integration documentation and compile the target host instead of copying an unverified signature.

## iOS 27 & the UIKit scene lifecycle

Built with the iOS 27 SDK, an app that does not use the UIKit scene-based lifecycle **does not launch correctly on iOS 27**. SDK 58 adopts the scene lifecycle by default; on SDK 57 it is an explicit opt-in:

```json
["expo-build-properties", { "ios": { "enableSceneSupport": true } }]
```

Requirements and caveats:

- Added in `expo@57.0.23`; the property is a **no-op on SDK 58 and newer**. Remove it when you move to 58.
- Verify the resolved config rather than trusting the flag: `bunx expo config --type introspect` should show `enableSceneSupport: true` and an Info.plist `UISceneConfigurations` entry pointing at `EXExpoAppSceneDelegate`.
- The plugin can adopt the scene lifecycle even when another config plugin (for example `@react-native-firebase/app`) has inserted lines into the startup block.
- This applies to builds made with the iOS 27 SDK. If you deliberately stay on an older Xcode/iOS SDK, the requirement does not bite — but neither does the flag help.

## Build performance

- **iOS precompiled XCFrameworks** for supported Expo modules ship by default. Confirm which dependencies are precompiled in the actual local/EAS build and measure clean and incremental builds.
- **Android startup:** build-time code generation for supported paths. Measure cold start and first render on representative release devices; release-post figures are not an application guarantee.
- **Android build (experimental)**: precompiled headers via `expo-build-properties`:
  ```json
  ["expo-build-properties", { "android": { "usePrecompiledHeaders": true } }]
  ```
- **EAS Update payloads**: Hermes bytecode diffing is on by default; opt out with `enableBsdiffPatchSupport: false` if it causes issues.

## Dev server & Metro

Dev-server, Metro crawl, bundling, and memory improvements landed in SDK 56; SDK 57 does not change them. Establish cold/warm cache definitions and measure the target repository before making performance claims. Enablers include:

- **Native Node.js watcher + crawler replace Watchman** by default — Watchman is not a prerequisite on this SDK line.
- **On-demand filesystem** is default-on and removes `watchFolders` as load-bearing config. Disable (rare) via app config:
  ```json
  { "expo": { "experiments": { "onDemandFilesystem": false } } }
  ```
  (Confirm the exact key spelling against current docs — the source quoted it inconsistently.)
- `import.meta` enabled automatically; TypeScript 6 module resolution supported.

If the dev server behaves oddly after an upgrade, `bunx expo start --clear` to reset the Metro cache.

## React Compiler

Still **opt-in** in SDK 57 (not on by default). Enable:
```json
{ "expo": { "experiments": { "reactCompiler": true } } }
```
Babel auto-config exists since SDK 54; `eslint-config-expo` ships React Compiler lint rules since SDK 55. Upstream React Compiler hit v1.0 (stable) in late 2025. Recommend enabling it for new apps that want automatic memoization, but verify third-party libs behave.

## `expo/fetch`

`globalThis.fetch` is the WinterTC-compliant `expo/fetch`: adds Brotli/gzip/zstd decompression (Android), `AbortSignal.timeout`, `AbortSignal.any`. If a dependency relies on RN's old fetch behavior, opt out per-app:
```
# .env
EXPO_PUBLIC_USE_RN_FETCH=1
```

## Common questions

- "Why is my iOS build faster / different?" → precompiled XCFrameworks.
- "Can I turn off the New Architecture?" → No in SDK 57; stay on SDK 54 if you truly need legacy.
- "Why did bundling change?" → native crawler + on-demand FS + Hermes transforms.
- "Is Hermes optional?" → It's the default; opting out is discouraged and rarely necessary.
- "My SDK 57 app won't launch on an iOS 27 device." → the scene lifecycle is not opted in; see above.
- "Did `expo prebuild` just delete my native changes?" → yes, that is the new default; see `project-setup-and-tooling.md`.
