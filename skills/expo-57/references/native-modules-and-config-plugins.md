# Native Modules & Config Plugins (SDK 57)

SDK 57 did not change the module or config-plugin APIs; the guidance below is carried over from SDK 56. One tooling note that does affect this area: `expo prebuild` now regenerates native directories by default, so `--no-clean` is required when you intend to patch `ios/`/`android/` in place.

## Contents
- Expo Modules API
- The iOS Swift/C++ JSI layer
- Inline modules (define modules inside your app)
- create-expo-module
- Config plugins (authoring)
- Mods reference
- Decision guide

## Expo Modules API

Write native modules in Swift (iOS) and Kotlin (Android) with a declarative DSL. A module subclasses `Module` and returns a `ModuleDefinition`:
```kotlin
class MyModule : Module() {
  override fun definition() = ModuleDefinition {
    Name("MyModule")
    Function("hello") { -> "Hello from Kotlin" }
    AsyncFunction("compute") { input: Int -> input * 2 }
  }
}
```
Access from JS via `requireNativeModule('MyModule')`. On iOS, SDK 56 removed the Objective-C++ middle layer — Swift talks to JSI through Swift/C++ interop directly, cutting call overhead. Rebuild against Xcode 26.4; treat the breaking surface for third-party authors as unverified and test after upgrade.

## Inline modules (SDK 56+, experimental)

Define Expo modules **inside your project**, next to JS/TS — no separate package. Enable watched dirs in app config:
```json
{ "expo": { "experiments": { "inlineModules": { "watchedDirectories": ["app"] } } } }
```
Rules:
- Native files (`.kt` / `.swift`) live inside a watched directory (nested subdirs OK).
- **The file name must match the unique module name** (`SimpleModule.kt` → `class SimpleModule`).
- The watched dir must contain a `package.json`; it cannot be the project root or an ancestor; you cannot nest two watched dirs; no spaces/parentheses/`$` in names.
- In a verified CNG project, after editing config or adding a module: `bunx expo prebuild`, then `bunx expo run:android` / `bunx expo run:ios`.

```kotlin
// app/FirstInlineModule.kt
class FirstInlineModule : Module() {
  override fun definition() = ModuleDefinition {
    Constant("Hello") { -> "Hello Android inline modules!" }
  }
}
```
```tsx
import { requireNativeModule } from 'expo';
const FirstInlineModule = requireNativeModule('FirstInlineModule');
```
Use inline modules for app-specific native glue; use a real module package when you want to publish/reuse across apps.

## create-expo-module

`bunx create-expo-module@latest` scaffolds a publishable module. SDK 56 revamp: `addPlatformSupport` subcommand, modular template, non-interactive mode, no barrel file by default (`--barrel` to opt in), Windows support. Type generation via `expo-type-information`. Use `create-expo-module --local` to add a local module to an existing app.

## Config plugins (authoring)

Plugins are synchronous `config => config` functions, prefixed `with`. Import from `expo/config-plugins`:
```ts
import { ConfigPlugin, withInfoPlist, withAndroidManifest, createRunOncePlugin } from 'expo/config-plugins';

const withMyFeature: ConfigPlugin<{ apiKey: string }> = (config, { apiKey }) => {
  config = withInfoPlist(config, (c) => {
    c.modResults.MY_API_KEY = apiKey;
    return c;
  });
  return config;
};

export default createRunOncePlugin(withMyFeature, 'with-my-feature', '1.0.0');
```
Register in app config:
```json
"plugins": [
  "expo-camera",
  ["expo-camera", { "cameraPermission": "We use the camera to scan codes" }],
  ["./plugins/with-my-feature", { "apiKey": "..." }]
]
```
Chain multiple with `withPlugins(config, [[withA, optsA], [withB, optsB]])`. SDK 56: Expo packages' plugins ship full TS types — import from `expo-<name>/plugin` in `app.config.ts` for typed options.

## Mods reference

Mods are async functions that transform native files during prebuild, grouped under `mods.ios` / `mods.android`.

- **Android:** `withAndroidManifest`, `withStringsXml`, `withAndroidColors`, `withAndroidColorsNight`, `withAndroidStyles`, `withGradleProperties`, `withMainActivity`, `withMainApplication`, `withAppBuildGradle`, `withProjectBuildGradle`, `withSettingsGradle`.
- **iOS:** `withInfoPlist`, `withEntitlementsPlist`, `withExpoPlist`, `withXcodeProject`, `withPodfile`, `withPodfileProperties`, `withAppDelegate`.
- **Escape hatch:** `withDangerousMod` for arbitrary file edits — last resort; it runs raw file ops and bypasses the structured mod system.

## Decision guide

- Need a native permission string / manifest entry / plist key? → a typed config plugin (or the library's built-in plugin), not hand-editing native files.
- Need app-specific native code? → inline module.
- Need reusable/publishable native code? → `create-expo-module`.
- Library only ships a plugin for the old key? → wrap it, or open an issue; don't fork native dirs.
- Truly can't express it as a plugin? → `withDangerousMod`, documented and minimal.
