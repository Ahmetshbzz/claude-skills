# shadcn/ui Design System — Patterns

## The cn() utility

```ts
// lib/utils.ts
import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}
```

`cn("px-2", "px-4")` resolves to `"px-4"`. This is conflict resolution plus conditional classes in one call.

## The cva variant pattern

```tsx
// components/ui/button.tsx
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-md text-sm font-medium transition-all disabled:pointer-events-none disabled:opacity-50 outline-none focus-visible:border-ring focus-visible:ring-ring/50 focus-visible:ring-[3px]",
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground shadow-xs hover:bg-primary/90",
        destructive: "bg-destructive text-white shadow-xs hover:bg-destructive/90",
        outline: "border bg-background shadow-xs hover:bg-accent hover:text-accent-foreground",
        secondary: "bg-secondary text-secondary-foreground shadow-xs hover:bg-secondary/80",
        ghost: "hover:bg-accent hover:text-accent-foreground",
        link: "text-primary underline-offset-4 hover:underline",
      },
      size: {
        default: "h-9 px-4 py-2",
        sm: "h-8 rounded-md px-3",
        lg: "h-10 rounded-md px-6",
        icon: "size-9",
      },
    },
    defaultVariants: { variant: "default", size: "default" },
  }
);

function Button({
  className,
  variant,
  size,
  asChild = false,
  ...props
}: React.ComponentProps<"button"> & VariantProps<typeof buttonVariants> & { asChild?: boolean }) {
  const Comp = asChild ? Slot : "button";
  return (
    <Comp
      data-slot="button"
      className={cn(buttonVariants({ variant, size, className }))}
      {...props}
    />
  );
}
```

**The asChild pattern:** `<Button asChild><Link to="/">Home</Link></Button>` renders a single `<a>` element. Without it you get `<button>` wrapping `<a>`, which is invalid and breaks keyboard behaviour.

## Theme tokens — CSS variables (Tailwind 4)

```css
:root {
  --radius: 0.625rem;
  --background: oklch(1 0 0);
  --foreground: oklch(0.145 0 0);
  --primary: oklch(0.205 0 0);
  --primary-foreground: oklch(0.985 0 0);
  --secondary: oklch(0.97 0 0);
  --muted: oklch(0.97 0 0);
  --muted-foreground: oklch(0.556 0 0);
  --accent: oklch(0.97 0 0);
  --destructive: oklch(0.577 0.245 27.325);
  --border: oklch(0.922 0 0);
  --input: oklch(0.922 0 0);
  --ring: oklch(0.708 0 0);
}

.dark {
  --background: oklch(0.145 0 0);
  --foreground: oklch(0.985 0 0);
}

@theme inline {
  --color-background: var(--background);
  --color-foreground: var(--foreground);
  --color-primary: var(--primary);
  --color-border: var(--border);
  --radius-sm: calc(var(--radius) - 4px);
  --radius-md: calc(var(--radius) - 2px);
  --radius-lg: var(--radius);
}
```

**OKLCH:** perceptual uniformity means a brightness change reads consistently to the eye. It is the current standard over HSL for theme tokens.

## Form integration

```tsx
<Form {...form}>
  <form onSubmit={form.handleSubmit(onSubmit)}>
    <FormField
      control={form.control}
      name="email"
      render={({ field }) => (
        <FormItem>
          <FormLabel>Email</FormLabel>
          <FormControl>
            <Input placeholder="user@example.com" {...field} />
          </FormControl>
          <FormDescription>Used to confirm your account.</FormDescription>
          <FormMessage />
        </FormItem>
      )}
    />
    <Button type="submit">Save</Button>
  </form>
</Form>
```

## Theme switching

### Next.js

```tsx
import { ThemeProvider } from "next-themes";

<ThemeProvider attribute="class" defaultTheme="system" enableSystem>
  {children}
</ThemeProvider>
```

### Vanilla SPA

```tsx
export function useTheme() {
  const [theme, setTheme] = useState<"light" | "dark" | "system">(() =>
    (localStorage.getItem("theme") as "light" | "dark" | "system") ?? "system"
  );

  useEffect(() => {
    const root = document.documentElement;
    const systemDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    const isDark = theme === "dark" || (theme === "system" && systemDark);
    root.classList.toggle("dark", isDark);
    localStorage.setItem("theme", theme);
  }, [theme]);

  return { theme, setTheme };
}
```

## Accessibility checklist

- **Focus ring:** `focus-visible:ring-2 focus-visible:ring-ring` for keyboard navigation
- **ARIA labels:** an icon-only button needs `<span className="sr-only">Description</span>`
- **Keyboard navigation:** logical tab order, Escape closes a modal, Enter submits
- **Contrast:** WCAG AA minimum 4.5:1 for body text
- **Motion preferences:** `motion-safe:animate-in motion-reduce:transition-none`
- **Form errors:** bind with `aria-invalid` plus `aria-describedby`
- **Focus management:** focus moves into a modal when it opens — Radix does this for you, which is one reason not to hand-roll modals

## Responsive patterns

```tsx
{/* Container query (built into Tailwind 4) */}
<div className="@container">
  <div className="grid gap-4 @md:grid-cols-2 @xl:grid-cols-3">
    {items.map(...)}
  </div>
</div>

{/* Mobile-first, always */}
<div className="px-4 sm:px-6 lg:px-8">
```

Container queries respond to the component's own width rather than the viewport, which is what makes a component genuinely reusable across layouts.

## Common traps

1. **Wrapping generated components** — edit `components/ui/*` directly instead of layering a wrapper over it.
2. **Arbitrary values** — `bg-[#ff0000]` is out; use a theme token.
3. **Inline styles** — `style={{ marginTop: 10 }}` is out; use `mt-2.5`.
4. **Styling a Radix primitive directly** — put styles on your wrapper.
5. **Forgetting `defaultVariants`** — update it whenever you add a variant.
6. **Forgetting `asChild`** — `<Button asChild><Link>` avoids `<a><button>`, which is an accessibility error.
7. **z-index chaos** — define modal at 50, dropdown at 40, toast at 60 as CSS variables rather than scattering literals.
8. **Manual focus management** — hand-rolled modals need it; that is a reason to prefer the primitive.
