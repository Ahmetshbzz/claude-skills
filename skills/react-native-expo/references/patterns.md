# React Native Expo — Patterns

## Expo Router: root layout

```tsx
// app/_layout.tsx
import { Stack } from "expo-router";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { GestureHandlerRootView } from "react-native-gesture-handler";

const queryClient = new QueryClient();

export default function RootLayout() {
  return (
    <GestureHandlerRootView style={{ flex: 1 }}>
      <QueryClientProvider client={queryClient}>
        <Stack screenOptions={{ headerShown: false }}>
          <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
          <Stack.Screen name="order/[id]" options={{ title: "Order Detail" }} />
          <Stack.Screen name="modal" options={{ presentation: "modal" }} />
        </Stack>
      </QueryClientProvider>
    </GestureHandlerRootView>
  );
}
```

## Expo Router: native tabs

```tsx
// app/(tabs)/_layout.tsx
import { NativeTabs } from "expo-router/unstable-native-tabs";

export default function TabLayout() {
  return (
    <NativeTabs>
      <NativeTabs.Trigger name="index">
        <NativeTabs.Label>Home</NativeTabs.Label>
        <NativeTabs.Icon sf="house.fill" drawable="home" />
      </NativeTabs.Trigger>
      <NativeTabs.Trigger name="orders">
        <NativeTabs.Label>Orders</NativeTabs.Label>
        <NativeTabs.Icon sf="list.bullet" drawable="list" />
      </NativeTabs.Trigger>
    </NativeTabs>
  );
}
```

## Expo Router: dynamic route

```tsx
// app/order/[id].tsx
import { useLocalSearchParams } from "expo-router";
import { useQuery } from "@tanstack/react-query";

export default function OrderDetail() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { data: order, isLoading } = useQuery({
    queryKey: ["order", id],
    queryFn: () => api.getOrder(id),
  });

  if (isLoading) return <LoadingView />;
  if (!order) return <NotFoundView />;
  return <OrderView order={order} />;
}
```

## State — Zustand with AsyncStorage persistence

```ts
import { create } from "zustand";
import { persist, createJSONStorage } from "zustand/middleware";
import AsyncStorage from "@react-native-async-storage/async-storage";

type CartStore = {
  items: CartItem[];
  add: (item: CartItem) => void;
  remove: (id: string) => void;
  clear: () => void;
  total: () => number;
};

export const useCart = create<CartStore>()(
  persist(
    (set, get) => ({
      items: [],
      add: (item) => set((s) => ({ items: [...s.items, item] })),
      remove: (id) => set((s) => ({ items: s.items.filter((i) => i.id !== id) })),
      clear: () => set({ items: [] }),
      total: () => get().items.reduce((acc, i) => acc + i.price * i.qty, 0),
    }),
    { name: "cart", storage: createJSONStorage(() => AsyncStorage) }
  )
);

const items = useCart((s) => s.items);  // selector keeps re-renders minimal
```

## Secure storage

```ts
import * as SecureStore from "expo-secure-store";

// iOS: Keychain. Android: Keystore with EncryptedSharedPreferences.
await SecureStore.setItemAsync("auth_token", token);
const token = await SecureStore.getItemAsync("auth_token");
await SecureStore.deleteItemAsync("auth_token");
```

AsyncStorage is plaintext and belongs to session data and preferences only. Tokens and PII require SecureStore.

## Native modules — the Expo Modules API

```kotlin
// android/src/main/java/.../MyModule.kt
class MyModule : Module() {
  override fun definition() = ModuleDefinition {
    Name("MyModule")

    Function("getDeviceInfo") {
      return@Function mapOf(
        "model" to Build.MODEL,
        "manufacturer" to Build.MANUFACTURER,
      )
    }

    AsyncFunction("readFile") { path: String ->
      File(path).readText()
    }
  }
}
```

```swift
// ios/MyModule.swift
public class MyModule: Module {
  public func definition() -> ModuleDefinition {
    Name("MyModule")

    Function("getDeviceInfo") {
      return ["model": UIDevice.current.model, "system": UIDevice.current.systemVersion]
    }
  }
}
```

## Typed environment variables

```ts
// app.config.ts
export default ({ config }: ConfigContext): ExpoConfig => ({
  ...config,
  name: "MyApp",
  extra: {
    apiUrl: process.env.EXPO_PUBLIC_API_URL,
    sentryDsn: process.env.SENTRY_DSN,
  },
});

// lib/env.ts
import Constants from "expo-constants";
import { z } from "zod";

const EnvSchema = z.object({
  apiUrl: z.string().url(),
  sentryDsn: z.string().optional(),
});

export const env = EnvSchema.parse(Constants.expoConfig?.extra);
```

Note the prefix rule: only `EXPO_PUBLIC_`-prefixed values reach the client. Everything else stays in the build.

## Deep links and Universal Links

```ts
// app.config.ts
export default {
  scheme: "myapp",
  ios: { associatedDomains: ["applinks:example.com"] },
  android: {
    intentFilters: [{
      action: "VIEW",
      autoVerify: true,
      data: [{ scheme: "https", host: "example.com" }],
      category: ["BROWSABLE", "DEFAULT"],
    }],
  },
};
```

Expo Router maps `/order/[id]` to a deep link automatically, so the route file is the handler. `autoVerify: true` is what makes this an Android App Link rather than a hijackable custom scheme.
