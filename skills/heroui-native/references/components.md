# HeroUI Native Component Patterns

## Button

Basic usage:

```tsx
import { Button } from "heroui-native";

<Button>Get Started</Button>
```

Compound usage:

```tsx
<Button>
  <Button.Label>Download</Button.Label>
</Button>
```

Common variants include `primary`, `secondary`, `tertiary`, `outline`, `ghost`, `danger`, and `danger-soft`. Feedback variants include `scale-highlight`, `scale-ripple`, `scale`, and `none`.

## Provider-Dependent Components

Dialogs, menus, popovers, selects, bottom sheets, and toasts need correct provider/portal setup. If these fail visually, inspect provider order before rewriting component code.

## Mobile Layout

- Use safe-area-aware containers for full-screen surfaces.
- Treat bottom sheets and dialogs as mobile interaction patterns, not web modals copied over.
- Keep touch targets large enough and avoid dense desktop tables.
- Handle keyboard overlap for forms.

## Styling

- Prefer `className` with Uniwind and HeroUI Native slots.
- Use theme colors/tokens before hardcoding raw hex values.
- Avoid mixing NativeWind-era assumptions into Uniwind projects without checking the migration guide.

## Animation

- HeroUI Native uses React Native animation primitives and component animation props.
- Do not use Framer Motion in native apps.
- Use Reanimated-compatible patterns; validate animations on device/simulator.

## Accessibility

- Provide accessibility labels for icon-only pressables.
- Preserve semantic field labels, descriptions, and errors.
- Test screen reader flow for dialogs, sheets, menus, and destructive actions where feasible.
