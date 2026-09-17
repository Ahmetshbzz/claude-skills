# HeroUI Native Migration Notes

## Platform Boundary

HeroUI Native is for React Native iOS/Android. It is currently not recommended for web use. For web applications, use HeroUI React through `heroui-web`.

Recommended architecture:

- Share domain logic, hooks, schemas, API clients, and state machines.
- Keep UI components platform-specific.
- Do not try to reuse HeroUI Web compound components in native screens.

## Existing Expo/RN Apps

When adding HeroUI Native:

1. Install `heroui-native` and mandatory peers.
2. Configure Uniwind/Tailwind CSS v4.
3. Add the documented `global.css` imports; on 1.0.8 do not add a manual package `@source` entry by default.
4. Wrap with `GestureHandlerRootView` and `HeroUINativeProvider`.
5. Add optional peers only for components that need them.
6. Validate overlays, gestures, keyboard, and safe areas on a simulator/device.
7. Validate accessibility, Dynamic Type, RTL, reduced motion, screen-reader focus, and release builds on physical iOS and Android targets.

## Import Strategy Migration

If moving to granular imports:

- Convert all imports in a touched feature consistently.
- Avoid mixing `import { Button } from "heroui-native"` with `import { Button } from "heroui-native/button"` in the same optimized bundle area.
- Rebuild and inspect bundle behavior if size was the motivation.

## Official Sources

- `https://www.heroui.com/docs/native/getting-started`
- `https://www.heroui.com/docs/native/getting-started/quick-start`
- `https://www.heroui.com/docs/native/components`
- `https://www.heroui.com/native/llms.txt`
