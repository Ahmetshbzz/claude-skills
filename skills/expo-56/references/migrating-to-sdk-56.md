# Migrating to SDK 56

## Contents
- Upgrade order
- Codemods
- Breaking changes & behavior changes
- Removed / deprecated APIs
- Post-upgrade checklist

## Upgrade order

Upgrade **one SDK at a time** (e.g. 54 → 55 → 56). From a clean git state:

1. **Bump the SDK:** `bunx expo install expo@^56.0.0 --fix`.
2. **Align all deps:** `bunx expo install --fix`.
3. **Diagnose:** `bunx expo-doctor` and resolve everything it flags.
4. **Classify native ownership:** for CNG, review the generated diff from prebuild; for manually managed native projects, preserve and migrate native files in place. Never delete native directories without clean version control, backup/recovery proof, and confirmed CNG ownership.
5. **Run codemods** (below).
6. **Read the SDK 56 release notes** and apply behavior-change fixes.
7. **Toolchain:** Xcode 26.4+, Expo SDK Node baseline 22.13.x (RN 0.85 minimum is ≥20.19.4), iOS deployment target ≥16.4, Android compile/target 36.

## Codemods

```bash
# expo-router forked from react-navigation — fix imports
bunx expo-codemod sdk-56-expo-router-react-navigation-replace [your-source-dir]

# vector icons moved to scoped packages
bunx @react-native-vector-icons/codemod
```

## Breaking changes & behavior changes

- **New Architecture only.** Remove `newArchEnabled`; it is inert. Any legacy-arch-only dependency must be replaced.
- **`expo/fetch` is the default `globalThis.fetch`.** Behavior differs (decompression, AbortSignal). If a dependency breaks, opt out: `EXPO_PUBLIC_USE_RN_FETCH=1` in `.env`.
- **`expo-file-system` `copy()` / `move()` are now async.** Add `await`, or switch to `copySync()` / `moveSync()`.
- **expo-router no longer depends on react-navigation.** Replace direct `@react-navigation/*` imports (codemod). Types `Router`→`ImperativeRouter`, `Route`→`RoutePath`.
- **`expo-build-properties` iOS `deploymentTarget` deprecated** → use built-in `ios.deploymentTarget`.
- **Hermes v1 default.** Usually transparent; opt out via `useHermesV1` only if a dependency requires it.
- **DOM components use `@expo/dom-webview` by default.** `react-native-webview` is no longer required for `'use dom'` components. If you relied on react-native-webview features, opt that component back in with `dom={{ useExpoDOMWebView: false }}` and keep the dependency installed.

## Removed / deprecated APIs

| Removed / deprecated | Replacement |
|---|---|
| `expo-av` | `expo-audio` + `expo-video` |
| `@expo/vector-icons` (Expo no longer depends on it; explicit dependency can bridge migration) | `@react-native-vector-icons/*` |
| `expo-video-thumbnails` | `expo-video` `generateThumbnailsAsync` |
| Function-based `expo-calendar` / `expo-contacts` / `expo-media-library` | Class-based APIs (or `…/legacy` to bridge) |
| Sync `File.copy()` / `File.move()` | async, or `*Sync()` |
| Direct `@react-navigation/*` imports | expo-router (+ `js-*` subpaths) |
| `newArchEnabled` flag | removed — New Arch always on |
| managed/bare/"eject" terms | CNG |

(From the 55→56 jump, also note small JS-constant removals in `expo-clipboard`, `expo-brightness`, `expo-cellular`, and Android legacy-arch removal that landed in 55.)

## Post-upgrade checklist

Copy and work through this:
```
SDK 56 upgrade:
- [ ] expo@^56 installed; `expo install --fix` clean
- [ ] `expo-doctor` passes
- [ ] android/ + ios/ regenerated (or pod-install for bare)
- [ ] expo-router codemod run; no @react-navigation/* imports remain
- [ ] vector-icons codemod run (if used)
- [ ] file-system copy()/move() awaited or *Sync()
- [ ] expo-av replaced with expo-audio/expo-video
- [ ] newArchEnabled removed from app config
- [ ] fetch behavior verified (EXPO_PUBLIC_USE_RN_FETCH only if needed)
- [ ] iOS deploymentTarget ≥16.4; Xcode 26.4; Expo SDK Node baseline 22.13.x
- [ ] dev build boots; typecheck + lint + tests run
```
Report the actual results of the last line — do not mark it done without running it.
