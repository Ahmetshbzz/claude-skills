# Project Setup & Tooling (SDK 56)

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

## Scaffolding

```bash
bunx create-expo-app@latest my-app --template default@sdk-56
cd my-app
bunx expo start --dev-client                 # or --go for a quick Expo Go preview (limited)
```
SDK 56 init may prompt whether to target the store Expo Go version or the latest SDK. For real apps, build a dev client.

## App config

`app.json` (static) or `app.config.js` / `app.config.ts` (dynamic — use TS to import typed plugins and read env). Native settings flow from here through CNG. Inspect the resolved config:
```bash
bunx expo config --type public        # what ships
bunx expo config --type introspect    # resolved native config (after plugins)
```

## CNG & prebuild

Native dirs are generated, not authored. They're git-ignored by default (`/android`, `/ios`).
```bash
bunx expo prebuild --clean             # only after generated ownership and recoverability are proven
bunx expo prebuild --platform ios
```
First classify the project. Generated CNG files should be changed through config and plugins. Manually managed native projects own and commit their native files. `prebuild --clean` replaces native directories; use it only after confirming CNG ownership, reviewing version-control state, and proving recovery.

## Installing dependencies

```bash
bunx expo install <pkg>                # version-aligned to the SDK — use for ALL native/SDK packages
bunx expo install --check              # report mismatches
bunx expo install --fix                # auto-correct to SDK-compatible versions
```
Only use the raw package manager for pure-JS dev dependencies. Mismatched native versions are a top cause of build failures — `expo install --fix` first when debugging those.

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
`bunx expo customize tsconfig.json` scaffolds it. With typed routes enabled, `expo-env.d.ts` is generated and git-ignored.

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

## CLI cheat-sheet

```bash
# Dev
bunx expo start [--dev-client|--go] [--clear] [--tunnel] [--port <p>]
bunx expo run:ios     [--device [name]] [--configuration Release]
bunx expo run:android [--variant debug|release] [--device [name]]

# Native generation
bunx expo prebuild [--clean] [--platform ios|android]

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
Run `bunx expo-doctor` early when something is off — it validates package versions against the RN directory and checks app-config/native-dir sync.
