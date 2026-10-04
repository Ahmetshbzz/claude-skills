# React Native Expo — Code Examples

## FlashList — large lists

```tsx
import { FlashList } from "@shopify/flash-list";

<FlashList
  data={orders}
  renderItem={({ item }) => <OrderCard order={item} />}
  estimatedItemSize={120}
  keyExtractor={(item) => item.id}
/>
```

`estimatedItemSize` is not optional in practice: without it the list cannot size its scroll container and recycling degrades badly on long lists.

## Reanimated — animation on the UI thread

```tsx
import Animated, { useSharedValue, useAnimatedStyle, withSpring } from "react-native-reanimated";

function PressableButton({ onPress, children }: Props) {
  const scale = useSharedValue(1);
  const animated = useAnimatedStyle(() => ({
    transform: [{ scale: scale.value }],
  }));

  return (
    <Animated.View style={animated}>
      <Pressable
        onPressIn={() => (scale.value = withSpring(0.95))}
        onPressOut={() => (scale.value = withSpring(1))}
        onPress={onPress}
      >
        {children}
      </Pressable>
    </Animated.View>
  );
}
```

Worklets run on the UI thread, so the animation keeps its frame rate even while JavaScript is busy. That is the whole reason to use `useSharedValue` instead of `useState` here.

## NativeWind styling

```tsx
import { View, Text } from "react-native";

export function OrderCard({ order }: { order: Order }) {
  return (
    <View className="bg-white rounded-xl p-4 shadow-sm dark:bg-gray-800">
      <Text className="text-lg font-semibold text-gray-900 dark:text-white">
        Order #{order.number}
      </Text>
      <Text className="text-sm text-gray-500 mt-1">
        {order.total.toLocaleString("tr-TR", { style: "currency", currency: "TRY" })}
      </Text>
    </View>
  );
}
```

## Testing with @testing-library/react-native

```ts
import { render, screen } from "@testing-library/react-native";
import { OrderCard } from "@/components/OrderCard";

describe("OrderCard", () => {
  it("renders the order details", () => {
    const order = { id: "1", number: "1001", total: 250, currency: "TRY" };
    render(<OrderCard order={order} />);
    expect(screen.getByText("Order #1001")).toBeTruthy();
  });
});
```

Query by the text a user would see rather than by test IDs where you can — it survives refactors that rename internal props.

## End to end with Maestro

```yaml
# maestro/login.yaml
appId: com.example.myapp
---
- launchApp
- tapOn: "Sign in"
- inputText: "test@example.com"
- inputText: "password123"
- tapOn: "Continue"
- assertVisible: "Home"
```

## Sentry integration

```tsx
// app/_layout.tsx
import * as Sentry from "@sentry/react-native";

Sentry.init({
  dsn: env.sentryDsn,
  enableNative: true,
  tracesSampleRate: 0.1,
});

export default Sentry.wrap(function RootLayout() {
  return <Stack />;
});
```

`Sentry.wrap` is what makes native crashes, not just JS exceptions, reach the same place.

## TanStack Query — data fetching

```ts
export function useOrders() {
  return useQuery({
    queryKey: ["orders"],
    queryFn: () => api.getOrders(),
    staleTime: 30_000,
  });
}

export function useCreateOrder() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (input: CreateOrderInput) => api.createOrder(input),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["orders"] }),
  });
}
```

On mobile, `staleTime` matters more than on the web: refetching on every screen focus burns battery and mobile data, so the cache window should reflect how fresh the data actually needs to be.
