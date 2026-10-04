# EAS Build & Deployment (SDK 57)

SDK 57 did not change EAS profiles or the runtimeVersion model; the guidance below is carried over from SDK 56. The SDK 57 build-specific item is device-side: an iOS 27 build needs `ios.enableSceneSupport` (see `core-and-architecture.md`) or it will not launch on iOS 27.

## Contents
- eas.json profiles
- EAS Build
- EAS Update & runtimeVersion
- EAS Submit
- EAS Workflows (CI/CD)
- Environment variables & secrets
- Build performance notes

## eas.json profiles

Top-level keys: `cli`, `build`, `submit`. Default build profiles: `development`, `preview`, `production` (each may hold `android`/`ios` sub-objects).
```json
{
  "cli": { "version": ">= 12.0.0", "appVersionSource": "remote" },
  "build": {
    "development": { "developmentClient": true, "distribution": "internal" },
    "preview": { "distribution": "internal", "android": { "buildType": "apk" } },
    "production": { "autoIncrement": true }
  },
  "submit": { "production": {} }
}
```
Common keys: `developmentClient`, `distribution: "internal"`, `extends`, `env`, `environment` (links to an EAS environment), `node`, `image`, `resourceClass`, `android.buildType` (`apk`/`aab`), `android.gradleCommand`, `ios.simulator`, `ios.buildConfiguration`.

## EAS Build

```bash
eas build --profile development --platform ios      # or android / all
```
- `development` → a dev client build for daily work (install on device/simulator).
- `preview` → internal distribution (APK / ad-hoc) for testers.
- `production` → store-ready (`.aab` / App Store).

iOS clean builds are faster with precompiled XCFrameworks; EAS also precompiles common community libs. Credentials are managed by EAS unless you opt into local credentials.

## EAS Update & runtimeVersion

OTA JS/asset updates. An update only runs on a build whose **`runtimeVersion` matches**. Increment runtimeVersion whenever native code changes.

Policies:
- `"appVersion"` — derives from app `version`; EAS Update's recommended default policy.
- `"nativeVersion"` — `version` + buildNumber/versionCode.
- `"fingerprint"` — computed via `@expo/fingerprint`; experimental option that can reduce native-compatibility mistakes for projects with frequent native changes. Verify current EAS docs before adopting it.
```json
{ "expo": { "runtimeVersion": { "policy": "appVersion" }, "updates": { "url": "https://u.expo.dev/<project-id>" } } }
```
Publish:
```bash
eas update --branch production --message "fix: ..."  [--environment production]
```
Branches map to channels; a build is tied to a channel. Mismatched runtimeVersion → the update is silently skipped, so verify the build's runtimeVersion when an update "doesn't show up."

## EAS Submit

```bash
eas submit --platform ios       # uploads the latest/〈--id〉 build to the store
```
Configure store credentials in the `submit` profile or interactively.

## EAS Workflows (CI/CD)

YAML in `.eas/workflows/*.yml`. Composable jobs: `build`, `submit`, `update`, `maestro` (E2E), `slack`, `fingerprint`, `get-build`. Use for "build → test → submit" pipelines triggered on push/PR.

## Environment variables & secrets

Two distinct systems — don't conflate them:

1. **Client vars (`EXPO_PUBLIC_…`)** — read from `.env`, **inlined into the JS bundle** by Metro. Access with dot notation: `process.env.EXPO_PUBLIC_API_URL` (bracket access / destructuring is not inlined). **Never put secrets here** — they ship in plain text. Disable inlining with `EXPO_NO_CLIENT_ENV_VARS=1`.

2. **EAS environment variables** (server-managed; the modern replacement for "EAS Secrets"):
   - Visibility: `plain text` / `sensitive` / `secret` (client values must be plain/sensitive, not secret).
   - Environments: `development` / `preview` / `production`, mapped to build profiles via `environment` in `eas.json`.
   - CLI: `eas env:create | env:list | env:update | env:delete | env:pull | env:exec --environment <env>`.
   - `eas update`/`eas deploy` accept `--environment <env>`.

Put API keys, signing material, and backend secrets in EAS env vars (secret/sensitive). Use `EXPO_PUBLIC_` only for non-sensitive client config (public base URLs, feature flags).

## Build performance notes

- iOS precompiled XCFrameworks are available for supported modules; verify the actual dependency path and measure clean and incremental builds.
- EAS precompiles common community libs (reanimated, screens).
- Android: `android.usePrecompiledHeaders` (experimental) in `expo-build-properties`.
- EAS Update payloads: Hermes bytecode diffing on by default; opt out via `enableBsdiffPatchSupport: false`.

## Verify, don't assume

After a release flow, state exactly what ran: `eas build` profile/platform, the resulting build's runtimeVersion, the `eas update` branch/message. If you couldn't run a step, say so. "Submitted/updated" is only true with the EAS output to back it.
