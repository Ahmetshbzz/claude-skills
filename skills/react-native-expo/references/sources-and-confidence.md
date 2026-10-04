# Sources and confidence

Last primary-source review: 2026-09-19. Expo SDK versions are released on a fixed cadence with breaking changes; read the installed SDK from the project, not from this document.

## Primary sources

- [Expo documentation](https://docs.expo.dev/) — Expo Router, EAS Build and Update, the Modules API, and configuration.
- [Expo SDK changelog](https://expo.dev/changelog) — breaking changes per SDK version.
- [FlashList](https://shopify.github.io/flash-list/) — virtualised list behaviour and recycling.
- [Reanimated](https://docs.swmansion.com/react-native-reanimated/) — worklets and animation on the UI thread.
- [Maestro](https://maestro.dev/) — end-to-end flow syntax and selectors.
- [React Native documentation](https://reactnative.dev/docs/getting-started) — the New Architecture and native module surface.

## Confidence

- **High** — verified on a real device or simulator, including the release build profile.
- **Medium** — verified in development only; release-mode behaviour (build profile, minification, Hermes) was not exercised.
- **Low** — a performance claim made without a profile, or native-module behaviour described but never built.

## Reverification triggers

An Expo SDK upgrade, React Native or New Architecture changes, an EAS build profile change, and any new native dependency. Development-mode performance is not release performance.
