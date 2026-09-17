# SDK 56 Research — Sources & Confidence

This folder is the evidence base for the `expo-56` skill. It was compiled in May 2026 from authoritative Expo sources. The skill (`../skills/expo-56/`) is the distilled, prescriptive playbook built on top of these notes.

## Method

Three parallel research passes against Expo-owned sources only (`expo.dev/changelog`, `docs.expo.dev`, `github.com/expo/expo`), cross-checked against the official changelogs. Third-party blogs were used only to find leads, then verified against official docs. A fourth pass captured Anthropic's skill-authoring guidance.

Plain web-search summaries about "RN 0.85 / React 19.2 features" returned stale model knowledge (e.g. claiming RN 0.85 was unreleased). Those were disregarded; version facts come from the SDK 56 changelog pages directly.

## Files

| File | Topic |
|---|---|
| `01-core-platform-and-build.md` | RN 0.85, React 19.2, Hermes v1, New Arch, build/dev-server perf, iOS native layer, Metro, React Compiler, min requirements, deprecations, upgrade |
| `02-libraries-and-apis.md` | Expo Router 56, Expo UI, file-system OO API, class-based calendar/contacts/media-library, inline modules, image/video/audio, sqlite/secure-store/notifications |
| `03-tooling-and-workflow.md` | EAS Build/Update/Submit, dev builds vs Expo Go, CNG/prebuild, config plugins/mods, env vars, auth, Metro, TypeScript, testing, CLI, upgrading |
| `04-skill-authoring-best-practices.md` | Anthropic Agent Skills authoring rules and how this skill applies them |

## Confidence summary

**High confidence (verified against official changelogs/docs):**
- Versions: RN 0.85, React 19.2, TypeScript 6.0.3, Hermes v1 default, Node ≥20.19.4.
- New Architecture mandatory; `newArchEnabled` inert.
- iOS 16.4 / macOS 13.4 / Xcode 26.4 minimums.
- All `56.0.0` packages released 2026-05-05.
- expo-file-system OO/legacy split + async `copy()/move()` + task APIs.
- Expo UI stable, `Host` requirement, import subpaths.
- Class-based calendar/contacts/media-library + `/legacy` paths.
- expo-av removed; expo-audio + expo-video are the replacements.
- expo-router forked from react-navigation; codemod name.
- `@expo/vector-icons` → `@react-native-vector-icons/*`.
- `expo/fetch` default with `EXPO_PUBLIC_USE_RN_FETCH=1` opt-out.
- EAS env var model; runtimeVersion policies.
- Expo Go for SDK 56 not on app stores at launch.

**Moderate confidence (confirm before relying):**
- Android compileSdk/targetSdk 36, minSdk 24 — confirm in generated `android/build.gradle`.
- Individual method signatures in the class-based calendar/contacts/media-library APIs (class names + migration mappings are solid).
- `redirects`/`rewrites` app.json schema; `partialRouteTypes` semantics.

**Unverified (flagged in each file):**
- `useHermesV1` exact default (build-properties page is stale/doc-lagged).
- `buildToolsVersion` / `kotlinVersion` exact values.
- React Compiler — confirmed opt-in; no documented SDK 56 default change.
- iOS native-module breaking surface for third-party authors.
- `experiments.onDemandFilesystem` key spelling; `turboModuleClasses` signature.
- SVG transformer config (third-party source).
- `eas env:get|push|link|unlink`; `eas env:pull` output filename.

## Honesty note

No build, install, or code was run during this research — it is documentation analysis only. The skill instructs the agent to verify exact signatures against bundled references or current docs (context7 / official docs) rather than guess, and to never claim "tested/green" without concrete evidence.
