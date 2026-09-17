# HeroUI Web Setup

## Install

Use Bun by default:

```bash
bun add @heroui/react@latest @heroui/styles@latest
```

For exact reproducible work, pin the verified target version requested by the user, for example:

```bash
bun add @heroui/react@3.2.4 @heroui/styles@3.2.4
```

## Vite + React

Use Tailwind CSS v4 and the Tailwind Vite plugin:

```bash
bun add tailwindcss @tailwindcss/vite
```

```ts
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
});
```

CSS entry:

```css
@import "tailwindcss";
@import "@heroui/styles";
```

## Next.js

- Use App Router conventions.
- Import global CSS from the root layout entry.
- Keep components that use browser-only state/events as Client Components.
- Do not add obsolete v2 provider boilerplate unless current official docs or installed package types require it.

## Theming

- Prefer `data-theme` on `<html>` and HeroUI theme variables.
- For Vite/plain React theme switching, inspect `useTheme` from `@heroui/react`; v3.0.3 introduced it for Vite/CRA style apps.
- Do not invent custom CSS token systems before checking existing HeroUI variables and project tokens.

## Host Issues With Vite

If a tunnel such as ngrok shows `Blocked request`, add a narrow host:

```ts
server: {
  allowedHosts: ["example.ngrok-free.dev"],
}
```

If local `localhost` resolves to another process on IPv6, start the tunnel against IPv4 explicitly:

```bash
ngrok http 127.0.0.1:5173
```

Use `allowedHosts: true` only for trusted local development, not as a production default.
