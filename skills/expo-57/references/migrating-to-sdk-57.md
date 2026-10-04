# Migrating to SDK 57

## Contents
- Upgrade order
- Known regressions (read this first)
- iOS 27 builds
- Breaking changes & behavior changes
- Removed / deprecated APIs (carried from 56)
- Post-upgrade checklist

## Upgrade order

Expo's framing is that this is a small upgrade: React Native 0.86 is intended to be non-breaking, so the mechanical steps are short.

1. **Bump the SDK:** `bunx expo install expo@^57.0.0 --fix`.
2. **Align all deps:** `bunx expo install --fix`.
3. **Diagnose:** `bunx expo-doctor` and resolve everything it flags.
4. **Classify native ownership.** For CNG: the SDK 57 upgrade guidance is to delete `android/`/`ios/` if they were generated for a previous SDK version; they are regenerated on the next `run:ios` / `prebuild` / EAS Build. Note that `expo prebuild` now does this by itself — see the behavior change below. For manually managed native projects: run `pod-install` if you have an `ios` directory, then apply the [Native project upgrade helper](https://docs.expo.dev/bare/upgrade/?fromSdk=56&toSdk=57) changes.
5. **Xcode 27 / iOS 27:** decide and configure the scene lifecycle (below) before building for a device.
6. **Dev builds:** create a fresh development build after upgrading — an old dev client will not run the new native code.
7. **Expo Go:** if you still use it, note that SDK 57 Expo Go ships through `eas go` / the Expo CLI, not the app stores, and consider moving to a dev build.
8. **Read the SDK 57 release notes** and apply any behavior-change fixes.
9. **Verify:** typecheck, lint, tests, `expo-doctor`, a native build, and a representative flow on a physical device.

## Known regressions (read this first)

Early SDK 57 releases inherited Hermes v1 regressions from SDK 56:

- **Memory** — apps importing `react-native-worklets` or `react-native-reanimated` could see drastically increased memory usage. Fixed in `expo@57.0.9` (React Native 0.86.2). **Do not** use the experimental Worklets bundle mode as a workaround unless you are stuck on an earlier patch.
- **Development startup time** — a Hermes v1 regression increased startup time in development only (not production). Fixed in `expo@57.0.17` (React Native 0.86.3).

Practical consequence: **pin at least `expo@57.0.17`.** A project on `57.0.0`–`57.0.16` can show both symptoms.

## iOS 27 builds

An app built with the iOS 27 SDK must use the UIKit scene-based lifecycle or it does not launch correctly on iOS 27. SDK 58 turns this on by default; SDK 57 requires the opt-in:

```json
["expo-build-properties", { "ios": { "enableSceneSupport": true } }]
```

Added in `expo@57.0.23`, and a no-op on SDK 58+. Verify it landed with `bunx expo config --type introspect` (expect an Info.plist `UISceneConfigurations` entry and an `EXExpoAppSceneDelegate` class).

## Breaking changes & behavior changes

- **`expo prebuild` now clears and regenerates `android/` and `ios/` by default.** This is the significant behavior change in the SDK 57 tooling. A bare `expo prebuild` will discard hand edits in those directories; pass `--no-clean` to patch them in place instead.
- **React Native 0.86** — no intended breaking changes from 0.85. Upstream highlights are Android edge-to-edge fixes, DevTools light/dark emulation, and rendering/layout/animation fixes. Review the [RN 0.86 notes](https://reactnative.dev/blog/2026/06/11/react-native-0.86) for behavior details in code you own.
- **`expo-router`** — `Stack.Toolbar.Badge` now works in header left/right placements and on Android toolbar menu icons.
- **`expo-navigation-bar`** — `setStyle` / `setHidden` now apply to React Native `<Modal>` windows on Android.
- **Animation stack versions move:** `react-native-reanimated` 4.3 → 4.5, `react-native-worklets` 0.8 → 0.10, `react-native-gesture-handler` 2.31 → 2.32. Let `expo install --fix` align them; a hand-pinned reanimated/worklets pair is the usual cause of a "worklet not found" build error.
- **`expo-dev-client`** gained an iOS launcher setting to auto-launch the most recent project or show the launcher instead, overriding the config-plugin setting.

## Removed / deprecated APIs (carried from 56)

These were removed in the 55→56 step and remain removed. If you are coming from SDK 55 or earlier, apply them; a 56→57 upgrade should not encounter them.

| Removed / deprecated | Replacement |
|---|---|
| `expo-av` | `expo-audio` + `expo-video` |
| `@expo/vector-icons` as an assumed Expo dependency | `@react-native-vector-icons/*` |
| `expo-video-thumbnails` | `expo-video` `generateThumbnailsAsync` |
| Function-based `expo-calendar` / `expo-contacts` / `expo-media-library` | Class-based APIs (or `…/legacy` to bridge) |
| Sync `File.copy()` / `File.move()` | async, or `*Sync()` |
| Direct `@react-navigation/*` imports | expo-router (+ `js-*` subpaths) |
| `newArchEnabled` flag | removed — New Arch always on |
| `expo-build-properties` iOS `deploymentTarget` | built-in `ios.deploymentTarget` |
| managed/bare/"eject" terms | CNG |

Codemods (only needed if coming from ≤55):
```bash
bunx expo-codemod sdk-56-expo-router-react-navigation-replace [your-source-dir]
bunx @react-native-vector-icons/codemod
```

## Post-upgrade checklist

Copy and work through this:
```
SDK 57 upgrade:
- [ ] expo@^57.0.17 (not just ^57.0.0) installed; `expo install --fix` clean
- [ ] `expo-doctor` passes (read any "unknown"/npm-explain check failures as such, not as defects)
- [ ] no duplicate native module versions in the tree
- [ ] native dirs regenerated (CNG), or pod-install + native upgrade helper applied (manually managed)
- [ ] ios.enableSceneSupport set and confirmed via `expo config --type introspect` if building with the iOS 27 SDK
- [ ] ios/ and android/ builds boot on physical iOS and Android
- [ ] fresh development build created (old dev clients are stale)
- [ ] typecheck + lint + unit tests run
- [ ] release build signing and OTA runtimeVersion reviewed if shipping
```
Report the actual results of the last lines — do not mark them done without running them.
