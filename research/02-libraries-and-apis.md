# Expo SDK 56 — Libraries & APIs

Research notes. All `56.0.0` packages released 2026-05-05. Citations inline; **UNVERIFIED** marks anything not confirmed against an Expo-owned source.

## Contents
- 1. Expo Router 56
- 2. Expo UI (`@expo/ui`) — now stable
- 3. expo-file-system — OO API (default) + `/legacy`
- 4. Class-based libraries: calendar, contacts, media-library
- 5. Inline modules
- 6. Media: expo-image / expo-video / expo-audio (expo-av removed)
- 7. expo-sqlite / expo-secure-store / expo-notifications
- 8. Newly stable vs deprecated/removed

---

## 1. Expo Router 56

Package: **`expo-router@56.0.0`** (versioning tracks the SDK number, not a "v6"). Source: [expo-router CHANGELOG (sdk-56)](https://raw.githubusercontent.com/expo/expo/sdk-56/packages/expo-router/CHANGELOG.md).

**Breaking changes:**
- **No longer depends on `react-navigation`.** Navigation code was forked into `expo-router`. Direct `@react-navigation/*` imports no longer resolve automatically. Codemod: `npx expo-codemod sdk-56-expo-router-react-navigation-replace [src-dir]`. JS navigators re-exported via subpaths: `expo-router/js-tabs`, `expo-router/js-stack`, `expo-router/js-top-tabs`.
- **Type renames:** `Router` → `ImperativeRouter`; `Route` → `RoutePath`.
- Minimum iOS/tvOS 16.4, macOS 13.4.

**File-based routing (unchanged core):** `_layout.tsx`; `<Stack>` / `<Tabs>` / `<Slot>`; route groups `(group)`; dynamic `[id].tsx`; catch-all `[...slug].tsx`; platform routes `index.ios.tsx`/`index.android.tsx` (with `platformRoutes: true`); API routes `+api.ts`. Source: [Router SDK reference](https://docs.expo.dev/versions/latest/sdk/router/).

**New in SDK 56:**
- `Stack.Toolbar` (Android toolbar buttons/menus).
- `ExperimentalStack` navigator (Stack v5; Material-style headers, predictive back).
- `NativeTabs` with Android customization props.
- Streaming SSR for web with metadata (`unstable_useServerRendering` flag).
- `generateMetadata()`; `createStaticLoader()` / `createServerLoader()` data loaders.
- Route-level `<Suspense>` fallback (`SuspenseFallback` in `_layout`).

**Typed routes:** opt-in via `experiments.typedRoutes: true` (still "beta / not on by default" per docs), but the default `create-expo-app` SDK 56 template ships with it enabled. Setup also needs `npx expo customize tsconfig.json`. Generated types are git-ignored. A `partialRouteTypes` plugin option exists; exact semantics **UNVERIFIED** (dedicated config page 404'd).

**Auth:** recommended pattern is `<Stack.Protected guard={...}>` (also `Tabs.Protected`, `Drawer.Protected`). See `03-tooling-and-workflow.md` §6.

**Redirects/rewrites:** app config supports `redirects` and `rewrites` arrays (`source`, `destination`, `permanent`, `methods`) plus a `<Redirect>` component. Exact app.json schema is **semi-UNVERIFIED** (paraphrased from SDK reference fetch).

## 2. Expo UI (`@expo/ui`) — now stable

SwiftUI (iOS) + Jetpack Compose (Android) APIs are **stable** in SDK 56; web APIs experimental. Added to the **default `create-expo-app` template**. Platforms: Android, iOS, tvOS, Expo Go. Sources: [Expo UI doc](https://docs.expo.dev/versions/latest/sdk/ui/), [sdk-56-beta](https://expo.dev/changelog/sdk-56-beta).

**Import paths:**
- `@expo/ui/swift-ui` — iOS SwiftUI primitives
- `@expo/ui/jetpack-compose` — Android Compose primitives
- `@expo/ui` (also `@expo/ui/universal`) — cross-platform components
- `@expo/ui/swift-ui/modifiers` — SwiftUI modifiers (`glassEffect`, `padding`, …)
- `@expo/ui/community/[component]` — drop-in replacements for community libs

**These render real native views** (SwiftUI on iOS, Compose on Android), not JS reimplementations. Universal components are backed by the platform primitives under the hood.

**`Host` requirement** — every `@expo/ui` native component must be wrapped in a `Host`:
```tsx
import { Host, Button } from '@expo/ui/swift-ui';
export function SaveButton() {
  return (
    <Host style={{ flex: 1 }}>
      <Button label="Save changes" />
    </Host>
  );
}
```
Inside `Host`, use SwiftUI stacks (`HStack`/`VStack`) and the `modifiers` prop (array) instead of flexbox; `<Host matchContents>` sizes to content.

**Universal components** (from `@expo/ui`): `Host`, `Row`, `Column`, `Spacer`, `ScrollView`, `Text`, `Icon`, `Button`, `Switch`, `Checkbox`, `Slider`, `TextInput`, `Picker`, `BottomSheet`, `Collapsible`, `List` (+ `ListItem`), `FieldGroup`.

**Advanced/stable APIs:** `useNativeState` (JS controls native `ObservableObject`/`MutableState`), `WorkletCallback` (synchronous worklet callbacks for flicker-free controlled inputs; integrates `react-native-worklets`), `useMaterialColors` (Material 3 dynamic colors), `Icon` with `@expo/material-symbols`. You can extend Expo UI with custom SwiftUI/Compose views and modifiers.

**Community drop-ins** via `@expo/ui/community/[component]` for: segmented-control, picker, datetimepicker, masked-view, bottom-sheet, menu, pager-view, slider.

## 3. expo-file-system — OO API (default) + `/legacy`

The modern (OO) API is now the **default** import; the legacy function API moved to `/legacy`.
```js
import { File, Directory, Paths } from 'expo-file-system';            // modern (default)
import * as FileSystem from 'expo-file-system/legacy';                // legacy
```
Sources: [FileSystem doc](https://docs.expo.dev/versions/latest/sdk/filesystem/), [legacy doc](https://docs.expo.dev/versions/latest/sdk/filesystem-legacy/), [CHANGELOG](https://github.com/expo/expo/blob/main/packages/expo-file-system/CHANGELOG.md).

**SDK 56 changes:**
- Breaking: `copy()` / `move()` async → use `copySync()` / `moveSync()`. (`File.write()` later also async → `writeSync()`; `FileHandle.readBytes()/writeBytes()` → `…BytesSync()`.)
- New: `File.createUploadTask()`, `File.createDownloadTask()`, `File.upload()` (progress + `AbortSignal`), `File.downloadFileAsync()` (`onProgress` + `AbortSignal`), `add` option on copy/move; `56.0.6`: `File.json()` and `File.formData()`.

**API shape (modern):**
- AbortSignal cancellation on downloads/uploads (pass `signal`).
- `File.downloadFileAsync(url, dest, { onProgress, signal, headers })` → `Promise<File>`; progress `{ bytesWritten, totalBytes }`.
- `copy(dest, { overwrite })`, `move(dest, { overwrite })` (+ sync variants).
- Multi-file picking: `File.pickFileAsync({ multipleFiles, mimeTypes, initialUri })`.
- Resumable transfers: `File.createDownloadTask(url, dest, opts?)` → `DownloadTask` (`downloadAsync()`, `pause()`, `resume()`, `cancel()`, states + `addListener('progress', cb)`); `file.createUploadTask(url, opts?)` → `UploadTask` (`uploadAsync()`, `cancel()`, no pause).
- Experimental `File.watch()` / `Directory.watch()`.
- `File` is Blob-compatible (`text()/bytes()/base64()/arrayBuffer()` + sync variants).

```ts
const dest = new File(Paths.document, 'video.mp4');
const task = File.createDownloadTask(url, dest, {
  onProgress: ({ bytesWritten, totalBytes }) => console.log(bytesWritten, totalBytes),
});
const file = await task.downloadAsync();
```

## 4. Class-based libraries (stable in 56)

All three promoted to stable; original function APIs deprecated under `…/legacy`.

**expo-media-library** — classes `Asset`, `Album`, `Query` (builder pattern):
```tsx
const assets = await new Query()
  .eq(AssetField.MEDIA_TYPE, MediaType.IMAGE)
  .lte(AssetField.HEIGHT, 1080)
  .orderBy(AssetField.CREATION_TIME)
  .limit(20)
  .exe();
```
`createAssetAsync` → `Asset.create`; `getAssetsAsync` → `new Query()…exe()`.

**expo-contacts** — classes `Contact`, `Container` (iOS), `Group` (iOS); legacy `expo-contacts/legacy`:
```tsx
const contact = await Contact.create({
  givenName: 'John', familyName: 'Doe',
  phones: [{ label: 'mobile', number: '+12123456789' }],
});
```
Statics: `Contact.create/getAll/getAllDetails/getCount/presentPicker/presentAccessPicker (iOS 18+)/presentCreateForm`. Instance: `getDetails/patch/update/delete/editWithForm` + add/update/delete phone/email/address.

**expo-calendar** — classes `ExpoCalendar`, `ExpoCalendarEvent`, `ExpoCalendarReminder`, `ExpoCalendarAttendee`; legacy `expo-calendar/legacy`. `createEventAsync` → `calendar.createEvent({...})`; `updateEventAsync` → `event.update(...)`; `deleteEventAsync` → `event.delete()`. Still-stable: `Calendar.getCalendars()`, `Calendar.listEvents()`, hooks `useCalendarPermissions()`/`useRemindersPermissions()`.

> Class names and `/legacy` paths are confirmed; some individual method names come from doc-fetch summaries — re-check exact signatures on live doc pages before relying on them.

## 5. Inline modules (experimental, SDK 56+)

Define native Kotlin/Swift modules inside your project, no separate package. Sources: [Inline modules reference](https://docs.expo.dev/modules/inline-modules-reference/), [tutorial](https://docs.expo.dev/modules/inline-modules-tutorial/).

Config: `expo.experiments.inlineModules.watchedDirectories` — e.g. `["app"]`. Native files (`.kt`/`.swift`) live in a watched dir; **file name must match the module name**. Restrictions: dir must contain a `package.json`, cannot be project root or an ancestor, no nesting two watched dirs, no spaces/parens/`$`. After config change: `npx expo prebuild` then `npx expo run:android|ios`.

```json
{ "expo": { "experiments": { "inlineModules": { "watchedDirectories": ["app"] } } } }
```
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

Related: `create-expo-module` revamped (`addPlatformSupport` subcommand, no barrel file by default — opt in with `--barrel`, Windows support); type generation via `expo-type-information`.

## 6. Media libraries

| Library | Status | Import | Notes |
|---|---|---|---|
| **expo-image** | Stable | `import { Image } from 'expo-image'` | `useImage()`, `Image.prefetch()`, `cachePolicy`, `contentFit`, BlurHash/ThumbHash |
| **expo-video** | Stable | `import { useVideoPlayer, VideoView } from 'expo-video'` | `VideoPlayer`, config plugin for background/PiP, caching (`useCaching`), `generateThumbnailsAsync()` |
| **expo-audio** | Stable; **replaces expo-av audio** | `import { useAudioPlayer, useAudioRecorder, AudioModule } from 'expo-audio'` | SDK 56 new: `useAudioStream` (real-time PCM mic), `AudioStatus.isLive/currentOffsetFromLive/error`, `AudioMode.playsInSilentMode/allowsBackgroundRecording` |

```jsx
import { useVideoPlayer, VideoView } from 'expo-video';
const player = useVideoPlayer(videoSource, p => { p.loop = true; p.play(); });
return <VideoView style={styles.video} player={player} />;
```

**expo-av removed:** deprecated since SDK 53/54, removed from Expo Go in SDK 55, the AV doc page 404s on the SDK 56 dropdown. For SDK 56 treat expo-av as unavailable — migrate to `expo-audio` + `expo-video`. Sources: [v54 audio-av doc](https://docs.expo.dev/versions/v54.0.0/sdk/audio-av/), [issue #37259](https://github.com/expo/expo/issues/37259).

## 7. expo-sqlite / expo-secure-store / expo-notifications (all 56.0.0)

- **expo-sqlite:** native `ArrayBuffer` for blob columns (session changesets, bind params, blob returns); sync signatures accept `AnyArrayBuffer` (removed `JavaScriptArrayBuffer`); typed config plugin; iOS/tvOS min 16.4. [CHANGELOG](https://raw.githubusercontent.com/expo/expo/sdk-56/packages/expo-sqlite/CHANGELOG.md)
- **expo-secure-store:** no notable API change beyond min-version bump + typed config plugin; `56.0.4` fixed an ESM import issue. [CHANGELOG](https://raw.githubusercontent.com/expo/expo/sdk-56/packages/expo-secure-store/CHANGELOG.md)
- **expo-notifications:** no notable new public API; min-version bump + typed config plugin + iOS xcframework compat fixes. [CHANGELOG](https://raw.githubusercontent.com/expo/expo/sdk-56/packages/expo-notifications/CHANGELOG.md)

## 8. Newly stable vs deprecated/removed

**Newly stable / added:** Expo UI (SwiftUI + Compose) + universal components; inline modules (experimental); class-based calendar/contacts/media-library; **iOS Widgets + Live Activities promoted to stable**; `<NavigationBar>` React component (matching declarative + imperative APIs with StatusBar); `expo/fetch` as default `globalThis.fetch`; `@expo/dom-webview` default for DOM components; expo-haptics web haptics (Safari); expo-asset GLB model assets; expo-dev-launcher plugin options (`defaultLaunchURL`, `skipOnboarding`, `showMenuAtLaunch`).

**Deprecated / removed:** `@expo/vector-icons` (expo no longer depends on it; codemod to `@react-native-vector-icons/*`); original function-based calendar/contacts/media-library APIs; `expo-file-system` `copy()`/`move()`/`write()` now async; direct `@react-navigation/*` imports through expo-router (codemod); **expo-av** (use expo-audio/expo-video).

Sources: [sdk-56](https://expo.dev/changelog/sdk-56), [sdk-56-beta](https://expo.dev/changelog/sdk-56-beta).
