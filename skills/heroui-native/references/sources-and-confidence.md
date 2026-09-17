# Sources and confidence

Last primary-source review: 2026-08-27. HeroUI Native 1.0.8 was current at review time. Detect the actual Expo, React Native, Uniwind, Reanimated, and peer versions first.

## Primary sources

- [HeroUI Native releases](https://heroui.com/en/docs/native/releases) — patch and migration history.
- [HeroUI Native quick start](https://heroui.com/en/docs/native/getting-started/quick-start) — installation and current source registration behavior.
- [HeroUI Native provider](https://heroui.com/en/docs/native/getting-started/provider) — provider and text configuration.
- [Animation and accessibility](https://heroui.com/en/docs/native/getting-started/animation) — reduced-motion behavior.
- [Theming](https://heroui.com/en/docs/native/getting-started/theming) — token and contrast inputs.
- [React Native accessibility](https://reactnative.dev/docs/accessibility) — platform accessibility contract.
- [Expo accessibility](https://docs.expo.dev/guides/accessibility/) — Expo device testing guidance.

## Confidence

- High: installed package and peers built in release mode and exercised on target iOS/Android devices.
- Medium: official docs not yet tested with the project's navigation, overlays, keyboard, and portal layout.
- Low: accessibility, memory, animation, or platform parity inferred from TypeScript/simulator-only checks.
- Reverify on HeroUI Native, Expo/RN, Uniwind, Reanimated, platform SDK, and device OS changes.
