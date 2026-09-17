# Core Platform & Architecture (SDK 56)

## Contents
- Versions and minimums
- Hermes v1
- New Architecture (mandatory)
- Build performance
- Dev server & Metro
- React Compiler
- `expo/fetch`
- Common questions

## Versions and minimums

- React Native **0.85**, React **19.2.x** (SDK reference lists 19.2.3), TypeScript **6.0.3**, Expo SDK Node baseline **22.13.x**. React Native 0.85 itself requires Node **≥ 20.19.4**.
- iOS / tvOS **16.4**, macOS **13.4**, **Xcode 26.4**.
- Android compileSdk/targetSdk **36**, minSdk **24** (confirm in generated `android/build.gradle`; treat as moderate-confidence).

RN 0.85 ships a new animation backend aligned with the New Architecture. React 19.2 features (Activity, `useEffectEvent`, Performance Tracks) are upstream React.

## Hermes v1

Default JS engine in SDK 56 — faster startup, better runtime perf, lower memory. Fewer bundler transforms run for Hermes, which also speeds bundling.

To opt out (rarely needed): set `useHermesV1` in `expo-build-properties`.
```json
["expo-build-properties", { "android": { "useHermesV1": false }, "ios": { "useHermesV1": false } }]
```
Note: the build-properties doc page text for this key is stale; trust the changelog (v1 is the default). Confirm the exact key shape against current docs before relying on it.

## New Architecture (mandatory)

SDK ≥55 runs entirely on the New Architecture; it **cannot be disabled**. `newArchEnabled` has no effect — remove it from `app.json`. There is no bridge/legacy fallback. If a library only supports the legacy architecture, it will not work; find a New-Arch-compatible alternative or pin to SDK 54.

Hosts embedding an Expo React Native runtime can register custom TurboModules. The host API is version-sensitive; use the SDK 56 native integration documentation and compile the target host instead of copying an unverified signature.

## Build performance

- **iOS precompiled XCFrameworks** for supported Expo modules ship by default in the SDK 56 line. Confirm which dependencies are precompiled in the actual local/EAS build and measure clean and incremental builds.
- **Android startup:** SDK 56 introduced build-time code generation for supported paths. Measure cold start and first render on representative release devices; release-post figures are not an application guarantee.
- **Android build (experimental)**: precompiled headers via `expo-build-properties`:
  ```json
  ["expo-build-properties", { "android": { "usePrecompiledHeaders": true } }]
  ```
- **EAS Update payloads**: Hermes bytecode diffing is on by default; opt out with `enableBsdiffPatchSupport: false` if it causes issues.

## Dev server & Metro

SDK 56 reported dev-server, Metro crawl, bundling, and memory improvements. Establish cold/warm cache definitions and measure the target repository before making performance claims. Enablers include:

- **Native Node.js watcher + crawler replace Watchman** by default.
- **On-demand filesystem** is default-on and removes `watchFolders` as load-bearing config. Disable (rare) via app config:
  ```json
  { "expo": { "experiments": { "onDemandFilesystem": false } } }
  ```
  (Confirm the exact key spelling against current docs — the source quoted it inconsistently.)
- `import.meta` enabled automatically; TypeScript 6 module resolution supported.

If the dev server behaves oddly after an upgrade, `bunx expo start --clear` to reset the Metro cache.

## React Compiler

Still **opt-in** in SDK 56 (not on by default). Enable:
```json
{ "expo": { "experiments": { "reactCompiler": true } } }
```
Babel auto-config exists since SDK 54; `eslint-config-expo` ships React Compiler lint rules since SDK 55. Upstream React Compiler hit v1.0 (stable) in late 2025. Recommend enabling it for new apps that want automatic memoization, but verify third-party libs behave.

## `expo/fetch`

`globalThis.fetch` is now WinterTC-compliant `expo/fetch`: adds Brotli/gzip/zstd decompression (Android), `AbortSignal.timeout`, `AbortSignal.any`. If a dependency relies on RN's old fetch behavior, opt out per-app:
```
# .env
EXPO_PUBLIC_USE_RN_FETCH=1
```

## Common questions

- "Why is my iOS build faster / different?" → precompiled XCFrameworks.
- "Can I turn off the New Architecture?" → No in SDK 56; stay on SDK 54 if you truly need legacy.
- "Why did bundling change?" → native crawler + on-demand FS + Hermes transforms.
- "Is Hermes optional?" → It's the default; opting out is discouraged and rarely necessary.
