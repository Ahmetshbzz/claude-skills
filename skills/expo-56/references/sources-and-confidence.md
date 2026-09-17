# Sources and confidence

Last primary-source review: 2026-08-27. This skill is intentionally version-pinned to Expo SDK 56. SDK 57 was already released; do not use this skill for an unverified newer project.

## Primary sources

- [Expo SDK 56 release](https://expo.dev/changelog/sdk-56) — pinned SDK baseline.
- [Expo SDK 57 release](https://expo.dev/changelog/sdk-57) — evidence that SDK 56 is no longer current latest.
- [Expo SDK 56 reference](https://docs.expo.dev/versions/v56.0.0/) — version-pinned APIs.
- [Continuous Native Generation](https://docs.expo.dev/workflow/continuous-native-generation/) — optional CNG/prebuild model and manually managed native boundary.
- [Runtime versions](https://docs.expo.dev/eas-update/runtime-versions/) — EAS Update compatibility.
- [Expo Router protected routes](https://docs.expo.dev/router/advanced/protected/) — client navigation behavior, not server authorization.
- [Expo unit testing](https://docs.expo.dev/develop/unit-testing/) and [Maestro E2E workflow](https://docs.expo.dev/eas/workflows/examples/e2e-tests/) — mock/device test boundaries.

## Confidence

- High: SDK 56 behavior built and run on both target platforms and physical devices.
- Medium: version-pinned docs not yet exercised with selected native modules and EAS profiles.
- Low: native permission, performance, update, or accessibility behavior inferred from JavaScript tests or one simulator.
- Reverify on Expo/RN patch, native dependency, platform SDK, EAS runtime, device OS, and store requirement changes.
