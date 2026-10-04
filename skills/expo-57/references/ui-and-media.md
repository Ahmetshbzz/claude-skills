# UI & Media (SDK 57)

## Contents
- Expo UI (`@expo/ui`)
- The `Host` rule
- Universal components
- Community drop-ins
- Advanced Expo UI APIs
- expo-image
- expo-video
- expo-audio (expo-av is gone)
- DOM components (`'use dom'`)

SDK 57's only change in this file is the `expo-image` cache API addition; everything else is SDK 56 guidance that carried over.

## Expo UI (`@expo/ui`)

Stable in SDK 56 for iOS (SwiftUI) and Android (Jetpack Compose); web APIs are experimental. Included in the default `create-expo-app` template. These render **real native views**, not JS reimplementations.

Install: `bunx expo install @expo/ui`. Import paths:
- `@expo/ui/swift-ui` — iOS SwiftUI primitives
- `@expo/ui/jetpack-compose` — Android Compose primitives
- `@expo/ui` / `@expo/ui/universal` — cross-platform components (backed by the platform primitives)
- `@expo/ui/swift-ui/modifiers` — SwiftUI modifiers (`glassEffect`, `padding`, …)
- `@expo/ui/community/[component]` — drop-in replacements for community libs

## The `Host` rule

Every `@expo/ui` native component must live inside a `Host`. Inside a `Host`, lay out with SwiftUI/Compose stacks (`HStack`/`VStack`/`Row`/`Column`) and the `modifiers` prop — not flexbox.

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
Use `<Host matchContents>` to size the host to its content rather than filling space.

## Universal components

From `@expo/ui`: `Host`, `Row`, `Column`, `Spacer`, `ScrollView`, `Text`, `Icon`, `Button`, `Switch`, `Checkbox`, `Slider`, `TextInput`, `Picker`, `BottomSheet`, `Collapsible`, `List` (+ `ListItem`), `FieldGroup`.

```tsx
import { Host, Column, Text, Button } from '@expo/ui';
<Host matchContents>
  <Column>
    <Text>Settings</Text>
    <Button label="Sign out" />
  </Column>
</Host>
```

## Community drop-ins

`@expo/ui/community/[component]` provides native-backed replacements for: segmented-control, picker, datetimepicker, masked-view, bottom-sheet, menu, pager-view, slider. Prefer these over the standalone community packages when you only need the component.

## Advanced Expo UI APIs

- `useNativeState` — drive native state primitives (`ObservableObject` on SwiftUI, `MutableState` on Compose) from JS; good for native-driven animation and controlled inputs.
- `WorkletCallback` — pass a synchronous worklet callback as a prop (integrates `react-native-worklets`) for flicker-free controlled `TextField`/`TextInput`.
- `useMaterialColors` — Material 3 dynamic colors (Android).
- `Icon` with `@expo/material-symbols`.
- You can extend Expo UI with your own SwiftUI/Compose views and modifiers; Expo UI manages layout sync, props, and events.

## expo-image

`import { Image } from 'expo-image'`. Use it instead of RN `<Image>` for caching, transitions, and modern formats.
```tsx
<Image
  source={uri}
  style={{ width: 200, height: 200 }}
  contentFit="cover"
  cachePolicy="memory-disk"
  placeholder={{ blurhash }}
  transition={200}
/>
```
Helpers: `useImage()`, `Image.prefetch()`, `Image.clearMemoryCache()`. Supports BlurHash/ThumbHash placeholders. `cachePolicy`: `none | disk | memory | memory-disk`.

**New in SDK 57:** `writeToCacheAsync` and `readFromCacheAsync` seed and read the image cache by cache key — useful to pre-warm the cache or to fetch a cached asset by key without knowing its URL. Verify the exact signatures against the installed `expo-image` typings before relying on them.

## expo-video

`import { useVideoPlayer, VideoView } from 'expo-video'`.
```tsx
const player = useVideoPlayer(videoSource, (p) => { p.loop = true; p.play(); });
return <VideoView style={styles.video} player={player} allowsFullscreen allowsPictureInPicture />;
```
`VideoPlayer` exposes imperative controls; a config plugin enables background playback / PiP; caching via `useCaching`; `generateThumbnailsAsync()` for thumbnails.

## expo-audio (expo-av is gone)

`expo-av` is removed in SDK 56. Use `expo-audio` for audio (and `expo-video` for video).
`import { useAudioPlayer, useAudioRecorder, AudioModule } from 'expo-audio'`.
```tsx
const player = useAudioPlayer(audioSource);
player.play();
```
SDK 56 additions (unchanged in 57): `useAudioStream` (real-time PCM mic capture — `stream.start()` / `stream.stop()`); `AudioStatus` gains `isLive`, `currentOffsetFromLive`, `error`; `AudioMode` gains `playsInSilentMode`, `allowsBackgroundRecording`; iOS lock-screen `isLiveStream` option. Request permissions via `AudioModule` before recording.

## DOM components (`'use dom'`)

Render a React DOM (web) component inside a native app by adding the `'use dom'` directive at the top of a `.tsx` file. Expo bundles it and runs it in a WebView, so web-only libraries (charts, rich text, mapping libs) work in a native app.

In **SDK 56 the WebView backing DOM components is `@expo/dom-webview` by default** — no separate `react-native-webview` install is required (it used to be a peer dependency). `@expo/dom-webview` bridges native ⇄ WebView and lets you call Expo modules from inside the DOM component.

```tsx
'use dom';
export default function Chart({ data }: { data: number[] }) {
  return <svg>{/* web-only rendering */}</svg>;
}
```

Opt back into `react-native-webview` per component via the `dom` prop when you need its broader feature set (`@expo/dom-webview` does not yet have full parity):
```tsx
<Chart data={data} dom={{ useExpoDOMWebView: false }} />  // requires react-native-webview installed
```
Pass props across the boundary as serializable values; expose native actions to the DOM side with marshalled function props.
