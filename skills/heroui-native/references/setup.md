# HeroUI Native Setup

## New Project

Use the official scaffold:

```bash
bun create heroui-native-app@latest
```

The scaffold creates an Expo TypeScript project with Uniwind/Tailwind CSS, global styles, required peer dependencies, `GestureHandlerRootView`, and `HeroUINativeProvider`.

## Existing Project

Install HeroUI Native:

```bash
bun add heroui-native
```

Install mandatory peers:

```bash
bun add react-native-reanimated@^4.1.1 react-native-gesture-handler@^2.28.0 react-native-worklets@^0.5.1 react-native-safe-area-context@^5.6.0 react-native-svg@^15.12.1 tailwind-variants@^3.2.2 tailwind-merge@^3.4.0
```

Optional peers for specific overlays:

```bash
bun add react-native-screens@^4.16.0 @gorhom/bottom-sheet@^5.2.9
```

Use optional peers for BottomSheet, Dialog, Menu, Popover, Select, Toast, or bottom-sheet presentations as required by the component docs.

## Uniwind and CSS

Configure Uniwind according to the official Uniwind docs. In `global.css`:

```css
@import 'tailwindcss';
@import 'uniwind';

@import 'heroui-native/styles';
```

HeroUI Native 1.0.8 does not require a manual package `@source` entry in the normal setup. If an older installed release or nonstandard workspace needs one, follow that exact release's official instructions and verify generated styles in a release build.

## Provider

Wrap the app:

```tsx
import { HeroUINativeProvider } from "heroui-native";
import { GestureHandlerRootView } from "react-native-gesture-handler";

export default function App() {
  return (
    <GestureHandlerRootView style={{ flex: 1 }}>
      <HeroUINativeProvider>{/* app */}</HeroUINativeProvider>
    </GestureHandlerRootView>
  );
}
```

Use `HeroUINativeProviderRaw` only when intentionally excluding default portal/toast behavior.

## Imports

General import:

```tsx
import { Button, Card } from "heroui-native";
```

Granular import:

```tsx
import { HeroUINativeProvider } from "heroui-native/provider";
import { Button } from "heroui-native/button";
```

When optimizing bundle size, use granular imports consistently. One broad import can pull the full library back in.
