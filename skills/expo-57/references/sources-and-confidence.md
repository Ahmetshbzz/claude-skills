# Sources and confidence

Last primary-source review: 2026-09-29. This skill is intentionally version-pinned to Expo SDK 57. SDK 58 exists only as a preview (`next`: `58.0.0-preview.x`) at review time; do not use this skill for an SDK 58 project.

## Primary sources

- [Expo SDK 57 release](https://expo.dev/changelog/sdk-57) — the pinned SDK baseline: React Native 0.86, Xcode 27 / iOS 27 scene lifecycle, `expo prebuild` regeneration default, `expo-image` cache APIs, `expo-router` toolbar badges, animation-library bumps, and the Hermes v1 regressions fixed in `expo@57.0.9` / `57.0.17`.
- [React Native 0.86 release notes](https://reactnative.dev/blog/2026/06/11/react-native-0.86) — upstream "no breaking changes" claim behind the small-upgrade guidance.
- npm registry `expo@57.0.25` `bundledNativeModules.json` — the version map used by `expo install` (React Native 0.86.3, React 19.2.3, `expo-router` ~57.0.23).
- [Expo SDK 56 reference](https://docs.expo.dev/versions/v56.0.0/) — still the source for the areas SDK 57 did not change (carried over deliberately, not re-verified).
- [Continuous Native Generation](https://docs.expo.dev/workflow/continuous-native-generation/) — CNG/prebuild ownership model.
- [Runtime versions](https://docs.expo.dev/eas-update/runtime-versions/) — EAS Update compatibility.
- [Expo Router protected routes](https://docs.expo.dev/router/advanced/protected/) — client navigation behavior, not server authorization.
- [Expo unit testing](https://docs.expo.dev/develop/unit-testing/) and [Maestro E2E workflow](https://docs.expo.dev/eas/workflows/examples/e2e-tests/) — mock/device test boundaries.

## Confidence

- High: the SDK 57 baseline table (React Native 0.86.3, React 19.2.3, TypeScript 6.0.3, `expo@57.0.25`, `expo-router@57.0.23`) and `ios.enableSceneSupport` — read from the installed packages and the resolved iOS config, which was confirmed to emit a scene delegate.
- Medium: the carry-over claim that SDK 56 guidance still applies. It rests on the SDK 57 changelog's own "small, focused release / no breaking changes" statement plus a successful scaffold, web export, typecheck, and unit-test run — not on a per-API re-audit of every reference file.
- Low: Node baseline, Android compileSdk/targetSdk/minSdk, and the iOS/tvOS deployment target for SDK 57 — carried from SDK 56 and **not** re-verified. Also low: permission, performance, accessibility, and OTA behavior inferred from static checks or a single simulator.
- Reverify on Expo/RN patch, native dependency, platform SDK, EAS runtime, device OS, and store requirement changes.
