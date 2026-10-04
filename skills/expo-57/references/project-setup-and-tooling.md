# Project Setup & Tooling (SDK 57)

## Contents
- Scaffolding
- App config
- CNG & prebuild
- Installing dependencies
- TypeScript
- Metro config
- Monorepos
- Testing
- CLI cheat-sheet

SDK 57 changed `expo prebuild`'s default behavior — read **CNG & prebuild** before running it.

## Scaffolding

```bash
bunx create-expo-app@latest my-app --template default
cd my-app
bunx expo start --dev-client                 # or --go for a throwaway Expo Go preview
```
The `default` template lands on the current SDK (57 at review time) with `expo-router`, TypeScript strict, `paths` (`@/*`), and `typedRoutes` + `reactCompiler` already enabled. Pin an older line with `--template default@sdk-56` only when the project must stay there.

Expo Go for SDK 57 ships through `eas go` and the Expo CLI rather than the app stores, and it cannot load custom native modules. For real apps, build a dev client.

## App config

`app.json` (static) or `app.config.js` / `app.config.ts` (dynamic — use TS to import typed plugins and read env). Native settings flow from here through CNG. Inspect the resolved config:
```bash
bunx expo config --type public        # what ships
bunx expo config --type introspect    # resolved native config (after plugins)
```
Use `--type introspect` to verify that a plugin actually changed the native output rather than trusting the flag — for example that `ios.enableSceneSupport` produced a `UISceneConfigurations` entry.

## CNG & prebuild

Native dirs are generated, not authored. They're git-ignored by default (`/android`, `/ios`).

**SDK 57 behavior change: `expo prebuild` now clears and regenerates `android/` and `ios/` by default.** A bare `expo prebuild` is a destructive operation — any hand edits in those folders are gone. To patch the existing folders instead, pass `--no-clean`.

```bash
bunx expo prebuild --no-clean         # patch existing native dirs (SDK 57 default is to wipe them)
bunx expo prebuild --platform ios     # regenerate iOS only
```
First classify the project. Generated CNG files should be changed through config and plugins. Manually managed native projects own and commit their native files — and for those, `expo prebuild` is nearly always the wrong tool. Only regenerate after confirming CNG ownership, reviewing version-control state, and proving recovery.

## Installing dependencies

```bash
bunx expo install <pkg>                # version-aligned to the SDK — use for ALL native/SDK packages
bunx expo install --check              # report mismatches
bunx expo install --fix                # auto-correct to SDK-compatible versions
```
Only use the raw package manager for pure-JS dev dependencies. Mismatched native versions are a top cause of build failures — `expo install --fix` first when debugging those.

**After adding native modules, deduplicate.** Two versions of the same native module in the tree (a root copy plus a nested transitive copy) can break the native build. `bunx expo-doctor` flags it; a lockfile-respecting package manager may keep the nested copy until you force re-resolution (an `overrides` entry plus a clean reinstall, or `expo install --fix`).

## TypeScript

Extend the Expo base and enable strict mode; Metro honors `paths` automatically.
```jsonc
// tsconfig.json
{
  "extends": "expo/tsconfig.base",
  "compilerOptions": { "strict": true, "paths": { "@/*": ["src/*"] } },
  "include": ["**/*.ts", "**/*.tsx", ".expo/types/**/*.ts", "expo-env.d.ts"]
}
```
Do **not** override `jsx` — the base sets `react-jsx` and the templates rely on the automatic runtime. Setting `"jsx": "react"` forces the classic runtime and produces `'React' refers to a UMD global` errors in components that don't import React.

`bunx expo customize tsconfig.json` scaffolds it. With typed routes enabled, `expo-env.d.ts` is generated and git-ignored — if it is missing, a side-effect import such as `import '@/global.css'` will not typecheck.

## Metro config

```js
// metro.config.js
const { getDefaultConfig } = require('expo/metro-config');   // NOT @expo/metro-config
const config = getDefaultConfig(__dirname);
module.exports = config;
```
Customize `config.resolver.sourceExts` / `assetExts` / `resolveRequest` and `config.transformer.babelTransformerPath` as needed. After config changes, `bunx expo start --clear`.

## Monorepos

SDK ≥52 auto-detects common workspace layouts. Remove inherited Metro overrides only after proving they are redundant for this repository, then run `bunx expo start --clear`.

## Testing

```bash
bunx expo install jest-expo jest @types/jest --dev
bunx expo install @testing-library/react-native --dev
```
```jsonc
// package.json
{
  "scripts": { "test": "jest" },
  "jest": {
    "preset": "jest-expo",
    "transformIgnorePatterns": [
      "node_modules/(?!((jest-)?react-native|@react-native(-community)?)|expo(nent)?|@expo(nent)?/.*|@expo-google-fonts/.*|react-navigation|@react-navigation/.*|@sentry/react-native|native-base|react-native-svg)"
    ]
  }
}
```
Use `@testing-library/react-native` (not `react-test-renderer`, which lacks React 19 support). Separate configs exist for expo-router and RSC testing. For E2E, Maestro integrates with EAS Workflows.

Keep pure logic (money arithmetic, reducers, validators, schema parsing) in modules that import no React Native code so the runner of your choice can test them without a native runtime; reserve the component-level runner for components.

## CLI cheat-sheet

```bash
# Dev
bunx expo start [--dev-client|--go] [--clear] [--tunnel] [--port <p>]
bunx expo run:ios     [--device <name|udid>] [--configuration Release]
bunx expo run:android [--variant debug|release] [--device <name|udid>]

# Native generation
bunx expo prebuild [--no-clean] [--platform ios|android]   # SDK 57: default is a full regenerate

# Dependencies
bunx expo install <pkg> | --check | --fix

# Config / export / lint
bunx expo config [--type public|prebuild|introspect]
bunx expo customize [tsconfig.json|metro.config.js|babel.config.js]
bunx expo export [--platform ios|android|all|web]
bunx expo lint [--fix]

# Health
bunx expo-doctor

# EAS
eas build|update|submit ...
eas env:create|list|update|delete|pull|exec
eas go [--sdk-version <v>]
```
Run `bunx expo-doctor` early when something is off — it validates package versions against the RN directory, checks app-config/native-dir sync, and flags duplicate native modules. Some of its checks shell out to `npm explain`; under a Bun-only toolchain those checks can error out as *unknown* rather than as real findings — read the failure text before treating it as a defect.
