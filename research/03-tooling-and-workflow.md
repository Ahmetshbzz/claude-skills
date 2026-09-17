# Expo SDK 56 — Tooling, Build/Deploy & Project Config

Research notes. Citations inline; **UNVERIFIED** marks anything not confirmed against an Expo-owned source.

## Contents
- 1. EAS Build / Update / Submit + `eas.json`
- 2. Development builds vs Expo Go
- 3. CNG & prebuild
- 4. Config plugins & mods
- 5. Environment variables
- 6. expo-router authentication
- 7. Metro config
- 8. TypeScript setup
- 9. Testing
- 10. CLI cheat-sheet
- 11. Upgrading

---

## 1. EAS Build / Update / Submit + `eas.json`

`eas.json` top-level keys: `cli`, `build`, `submit`. Default build profiles: `development`, `preview`, `production`, each optionally with `android`/`ios` sub-objects. ([build/eas-json](https://docs.expo.dev/build/eas-json/))

```json
{
  "build": {
    "development": { "developmentClient": true, "distribution": "internal" },
    "preview": { "distribution": "internal", "android": { "buildType": "apk" } },
    "production": {}
  }
}
```

Verified keys: `developmentClient`, `distribution: "internal"`, `extends`, `env`, `node`, `image`, `resourceClass`, `android.buildType` (`apk`/`aab`), `android.gradleCommand`, `ios.simulator`, `ios.buildConfiguration`, root `appVersionSource` + `requireCommit`, and `environment` (links a profile to an EAS environment).

**runtimeVersion ↔ EAS Update:** an update only runs on a build whose `runtimeVersion` matches. Increment whenever native code changes. Policies ([versions/latest/sdk/updates](https://docs.expo.dev/versions/latest/sdk/updates/)):
- `"appVersion"` — from app config `version`.
- `"nativeVersion"` — `version` + buildNumber/versionCode.
- `"fingerprint"` — computed via `@expo/fingerprint`; handles SDK upgrades + custom native changes; the most comprehensive option.

```json
{ "expo": { "runtimeVersion": { "policy": "fingerprint" } } }
```
Platform override supported (e.g. `expo.android.runtimeVersion`).

**EAS Workflows (CI/CD):** YAML in `.eas/workflows/*.yml`; jobs include `build`, `submit`, `update`, `maestro`, `slack`, `fingerprint`, `get-build`. ([eas/workflows](https://docs.expo.dev/eas/workflows/get-started/))

**SDK 56-era build perf:** iOS precompiled XCFrameworks (~16% faster clean builds); EAS precompiles common community libs (reanimated, screens); `android.usePrecompiledHeaders`; Hermes bytecode diffing on by default (opt out `enableBsdiffPatchSupport: false`).

## 2. Development builds vs Expo Go

A development build is a Debug build including `expo-dev-client` (launcher UI + network inspection). ([development-builds/introduction](https://docs.expo.dev/develop/development-builds/introduction/))

Expo Go can't do: custom native libraries, libraries with native code not bundled in Expo Go (e.g. `react-native-firebase`), native asset customization (icon/name/splash), remote push, App/Universal Links. Official line: Expo Go is "limited and not useful for building production-grade projects."

**SDK 56 Expo Go availability (May 2026):** Expo Go for SDK 56 is **not on the App Store / Play Store** at launch. Alternatives: iOS simulator build via Expo CLI / expo.dev/go; iOS device via TestFlight external beta or `eas go` (builds Expo Go to your own TestFlight; `--sdk-version`; supports SDK 55 & 56); Android via Expo CLI. ([changelog/expo-go-and-app-store-may-2026](https://expo.dev/changelog/expo-go-and-app-store-may-2026))

## 3. CNG & prebuild

CNG generates `android`/`ios` on demand from app config + template + plugins + autolinking + EAS credentials, like `node_modules` from `package.json`. `npx expo prebuild` creates the native dirs. ([continuous-native-generation](https://docs.expo.dev/workflow/continuous-native-generation/))

Prebuild flags: `--clean`, `--platform ios|android`, `--no-install`, `--template <tgz>`, `--npm|--yarn|--pnpm`, `--skip-dependency-update <pkgs>`.

CNG `.gitignore` (auto-added): `/android`, `/ios`.

The managed/bare/"eject" terminology is **deprecated** — "All Expo projects now use Continuous Native Generation." Commit native dirs only if you hand-manage native code (then do NOT run prebuild, which overwrites manual changes). App config: `app.json` (static) or `app.config.js`/`.ts` (dynamic).

## 4. Config plugins & mods

Plugins are synchronous functions prefixed `with`, signature `config => config`. Import from `'expo/config-plugins'` (e.g. `withPlugins`, `withAndroidManifest`, `withInfoPlist`, `createRunOncePlugin`). ([config-plugins/plugins](https://docs.expo.dev/config-plugins/plugins/))

Chaining: `withPlugins(config, [[withFoo, 'in1'], [withBar, 'in2']])`. `plugins` array forms:
```json
"plugins": [
  "expo-camera",
  ["expo-camera", { "cameraPermission": "msg" }],
  ["./plugins/withPlugin.ts", { "message": "Custom" }]
]
```

SDK 56: config plugins from Expo packages ship full TS types — import from `expo-<name>/plugin` in `app.config.ts`.

**Mods** (async functions modifying native files during prebuild), under `mods.ios`/`mods.android`:
- Android: `withAndroidManifest`, `withStringsXml`, `withAndroidColors(Night)`, `withAndroidStyles`, `withGradleProperties`, `withMainActivity`, `withMainApplication`, `withAppBuildGradle`, `withProjectBuildGradle`, `withSettingsGradle`.
- iOS: `withInfoPlist`, `withEntitlementsPlist`, `withExpoPlist`, `withXcodeProject`, `withPodfile`, `withPodfileProperties`, `withAppDelegate`.
- `withDangerousMod` for arbitrary file edits (last resort).

## 5. Environment variables

**Client (`EXPO_PUBLIC_`):** auto-loaded from `.env`, **inlined** into the bundle by Metro. Access via dot notation `process.env.EXPO_PUBLIC_API_URL` (bracket/destructure not inlined; `node_modules` excluded). Disable inlining: `EXPO_NO_CLIENT_ENV_VARS=1`. **Never put secrets here** — visible in plain text in the compiled app. ([guides/environment-variables](https://docs.expo.dev/guides/environment-variables/))

**EAS environment variables** (server-managed; replaces the old "EAS Secrets" model): visibility types `plain text` / `sensitive` / `secret`; environments `development` / `preview` / `production`, mapped to build profiles via `environment` in `eas.json`. CLI: `eas env:create | env:list | env:update | env:delete | env:pull | env:exec --environment <env>`. `eas update`/`eas deploy` accept `--environment <env>`. ([eas/environment-variables](https://docs.expo.dev/eas/environment-variables/))

**UNVERIFIED:** `eas env:get|push|link|unlink`; exact `eas env:pull` output filename.

## 6. expo-router authentication

Recommended: protected routes via `<Stack.Protected guard={boolean}>` (also `Tabs.Protected`, `Drawer.Protected`). ([router/advanced/protected](https://docs.expo.dev/router/advanced/protected/))

```tsx
import { Stack } from 'expo-router';
export function RootNavigator() {
  const { session } = useSession();
  return (
    <Stack>
      <Stack.Protected guard={!!session}>
        <Stack.Screen name="(app)" />
      </Stack.Protected>
      <Stack.Protected guard={!session}>
        <Stack.Screen name="sign-in" />
      </Stack.Protected>
    </Stack>
  );
}
```
When a guard becomes `false` the user is redirected to the anchor route and that route's history is removed; works for deep links. **Client-side only — not a replacement for server-side auth.** Older redirect / route-group `(app)`+`(auth)` patterns remain documented alternatives.

## 7. Metro config

Base: `const { getDefaultConfig } = require('expo/metro-config'); const config = getDefaultConfig(__dirname);` — import `expo/metro-config`, NOT `@expo/metro-config`. ([customizing-metro](https://docs.expo.dev/guides/customizing-metro/))

**Monorepo:** built-in support since SDK 52 — delete manual `watchFolders` / `resolver.nodeModulesPaths` / `extraNodeModules` / `disableHierarchicalLookup`, then `npx expo start --clear`. ([guides/monorepos](https://docs.expo.dev/guides/monorepos/))

**SVG transformer:** not in Expo's own docs; canonical config from the third-party `react-native-svg-transformer` README (`/expo` entry point). **UNVERIFIED against Expo docs.**

## 8. TypeScript setup

Extend `"expo/tsconfig.base"`. `tsconfigPaths` is enabled by default in `@expo/metro-config`, so `paths` in `tsconfig.json` is enough (no Metro alias config). `npx expo customize tsconfig.json` scaffolds it. ([guides/typescript](https://docs.expo.dev/guides/typescript/))
```json
{ "extends": "expo/tsconfig.base", "compilerOptions": { "strict": true, "paths": { "@/*": ["src/*"] } } }
```
Typed routes (`experiments.typedRoutes: true`) generate a git-ignored `expo-env.d.ts`; type `<Link href>` + router hooks via `Href<T>`; relative paths unsupported (use absolute). TS 6.0.3 ships in SDK 56 templates.

## 9. Testing

Install: `npx expo install jest-expo jest @types/jest --dev` + `@testing-library/react-native`. `jest-expo` is the preset that mocks native Expo SDK. ([develop/unit-testing](https://docs.expo.dev/develop/unit-testing/))
```json
{ "jest": { "preset": "jest-expo", "transformIgnorePatterns": ["node_modules/(?!((jest-)?react-native|@react-native(-community)?)|expo(nent)?|@expo(nent)?/.*|@expo-google-fonts/.*|react-navigation|@react-navigation/.*|@sentry/react-native|native-base|react-native-svg)"] } }
```
SDK 56 / React 19 note: `@testing-library/react-native` replaces the deprecated `react-test-renderer` (no React 19 support). Separate configs exist for expo-router and RSC testing.

## 10. CLI cheat-sheet

From [more/expo-cli](https://docs.expo.dev/more/expo-cli/) unless noted.
```bash
# Create
npx create-expo-app@latest                       # Expo UI in default template (SDK 56)

# Dev server
npx expo start [--dev-client|--go] [--tunnel] [--clear] [--port <p>]

# Native build & run (auto-prebuilds if android/ios missing)
npx expo run:ios     [--device [name]] [--configuration Release]
npx expo run:android [--variant debug|release] [--device [name]]

# CNG
npx expo prebuild [--clean] [--platform ios|android] [--no-install]

# Dependencies (ALWAYS for native-dependency packages)
npx expo install <pkg>
npx expo install --check        # validate
npx expo install --fix          # auto-correct versions

# Config / export / lint
npx expo config [--type public|prebuild|introspect]
npx expo customize [tsconfig.json|metro.config.js|babel.config.js]
npx expo export [--platform ios|android|all|web]
npx expo lint [--fix]

# Diagnostics
npx expo-doctor

# EAS
eas build --platform ios|android|all --profile <name>
eas update [--branch <b>] [--environment <env>]
eas submit --platform ios|android
eas env:create|list|update|delete|pull|exec
eas go [--sdk-version <v>]                          # build Expo Go to your TestFlight
```

## 11. Upgrading

Order ([upgrading-expo-sdk-walkthrough](https://docs.expo.dev/workflow/upgrading-expo-sdk-walkthrough/)):
1. `npm install expo@^56.0.0` (or bun/yarn/pnpm).
2. `npx expo install --fix`.
3. `npx expo-doctor`.
4. CNG: delete `android`/`ios` so they regenerate.
5. Read SDK 56 release notes for breaking changes; run the expo-router + vector-icons codemods; apply the `expo/fetch` opt-out only if needed.

`expo-doctor` validates packages against the React Native directory and checks app-config/native-dir sync.

## Lowest confidence
- SVG transformer snippet (third-party source).
- `eas env:get|push|link|unlink`; `eas env:pull` output filename.
- `--device generic` "build-only" semantics.
- No single page labels a default `runtimeVersion` policy (fingerprint described as most comprehensive).

Primary sources: [sdk-56](https://expo.dev/changelog/sdk-56) · [build/eas-json](https://docs.expo.dev/build/eas-json/) · [eas-update/runtime-versions](https://docs.expo.dev/eas-update/runtime-versions/) · [development-builds/introduction](https://docs.expo.dev/develop/development-builds/introduction/) · [continuous-native-generation](https://docs.expo.dev/workflow/continuous-native-generation/) · [config-plugins/mods](https://docs.expo.dev/config-plugins/mods/) · [guides/environment-variables](https://docs.expo.dev/guides/environment-variables/) · [router/advanced/protected](https://docs.expo.dev/router/advanced/protected/) · [guides/monorepos](https://docs.expo.dev/guides/monorepos/) · [guides/typescript](https://docs.expo.dev/guides/typescript/) · [develop/unit-testing](https://docs.expo.dev/develop/unit-testing/) · [more/expo-cli](https://docs.expo.dev/more/expo-cli/)
