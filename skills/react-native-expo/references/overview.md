# React Native Expo — Setup and Stack

## New project

```bash
bunx create-expo-app@latest my-app --template default
cd my-app

bun add -D @types/react eslint-config-expo prettier
bun add -g eas-cli
eas login && eas init

bun expo start               # Metro bundler, Expo Go
bun expo start --dev-client  # custom dev client when native code is involved
```

## Project structure (Expo Router)

```
my-app/
├── app/
│   ├── _layout.tsx         # root layout (providers, global styles)
│   ├── index.tsx           # "/" route
│   ├── (tabs)/
│   │   ├── _layout.tsx    # tab bar layout
│   │   ├── index.tsx
│   │   ├── orders.tsx
│   │   └── profile.tsx
│   ├── order/
│   │   └── [id].tsx       # "/order/:id"
│   ├── +not-found.tsx
│   └── +html.tsx
├── components/
│   ├── ui/
│   └── features/
├── lib/
│   ├── api/
│   ├── stores/
│   └── utils/
├── constants/
├── hooks/
├── assets/
├── app.config.ts
├── eas.json
└── package.json
```

## EAS build config

```json
{
  "cli": { "version": ">= 12.0.0", "appVersionSource": "remote" },
  "build": {
    "development": {
      "developmentClient": true,
      "distribution": "internal",
      "channel": "development"
    },
    "preview": {
      "distribution": "internal",
      "channel": "preview",
      "ios": { "simulator": true }
    },
    "production": {
      "channel": "production",
      "autoIncrement": true
    }
  },
  "submit": {
    "production": {
      "ios": { "appleId": "...", "ascAppId": "..." },
      "android": { "serviceAccountKeyPath": "./google-services.json" }
    }
  }
}
```

```bash
eas build --profile preview --platform ios
eas build --profile production --platform all
eas submit --platform ios --latest
eas update --branch production --message "bug fix 1.2.3"
```

## Styling options

| Library | When to use it |
|---|---|
| **NativeWind** | You want Tailwind and share styling between web and native |
| **Unistyles** | Performance-critical styling on top of the JSI |
| **StyleSheet** | The standard library, for simple apps |
| **Tamagui** | A full design system with animation across universal apps |

## Recommended stack

| Area | Tool |
|---|---|
| Framework | Expo SDK 55+, Expo Router v5+ |
| State | TanStack Query with Zustand |
| Styling | NativeWind or Unistyles |
| Forms | react-hook-form with Zod |
| Lists | @shopify/flash-list |
| Animation | react-native-reanimated |
| Gestures | react-native-gesture-handler |
| End to end | Maestro |
| Monitoring | Sentry |
| Push | expo-notifications with EAS push |
| Auth | A hosted provider, or custom with SecureStore |

## Common traps

1. **Reanimated worklet dependencies** — normal React state does not synchronise with the UI thread; use `useSharedValue`.
2. **Secrets in AsyncStorage** — it is plaintext. Tokens and PII require SecureStore.
3. **Legacy React Navigation** — Expo Router is the standard now.
4. **Bundle size** — analyse it with `expo export --dump-assetmap`.
5. **Image memory** — use `expo-image` rather than React Native's core `Image`.
6. **Keyboard handling** — `react-native-keyboard-controller` handles it better than `KeyboardAvoidingView`.
7. **New Architecture migration** — mandatory from SDK 55 onward; check third-party compatibility.
8. **EAS credentials** — manage them with `eas credentials` rather than keeping them locally.
