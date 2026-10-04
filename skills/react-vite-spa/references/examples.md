# React Vite SPA — Code Examples

## Virtual list — @tanstack/react-virtual

```tsx
import { useVirtualizer } from "@tanstack/react-virtual";
import { useRef } from "react";

function OrdersList({ orders }: { orders: Order[] }) {
  const parentRef = useRef<HTMLDivElement>(null);
  const virtual = useVirtualizer({
    count: orders.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 80,
    overscan: 5,
  });

  return (
    <div ref={parentRef} className="h-[600px] overflow-auto">
      <div style={{ height: virtual.getTotalSize(), position: "relative" }}>
        {virtual.getVirtualItems().map((row) => (
          <div
            key={row.key}
            ref={virtual.measureElement}
            data-index={row.index}
            style={{
              position: "absolute",
              top: 0,
              transform: `translateY(${row.start}px)`,
              width: "100%",
            }}
          >
            <OrderRow order={orders[row.index]} />
          </div>
        ))}
      </div>
    </div>
  );
}
```

Positioning with `transform` rather than `top` keeps the scroll on the compositor, which is what makes the list feel smooth at thousands of rows.

## Drag and drop — @dnd-kit

```tsx
import { DndContext, closestCenter } from "@dnd-kit/core";
import { SortableContext, arrayMove, verticalListSortingStrategy, useSortable } from "@dnd-kit/sortable";

function SortableItem({ id, children }: { id: string; children: React.ReactNode }) {
  const { attributes, listeners, setNodeRef, transform, transition } = useSortable({ id });
  return (
    <div
      ref={setNodeRef}
      style={{
        transform: transform ? `translate3d(${transform.x}px, ${transform.y}px, 0)` : undefined,
        transition,
      }}
      {...attributes}
      {...listeners}
    >
      {children}
    </div>
  );
}

function SortableList({ items, onChange }: Props) {
  return (
    <DndContext
      collisionDetection={closestCenter}
      onDragEnd={({ active, over }) => {
        if (over && active.id !== over.id) {
          const oldIdx = items.findIndex((i) => i.id === active.id);
          const newIdx = items.findIndex((i) => i.id === over.id);
          onChange(arrayMove(items, oldIdx, newIdx));
        }
      }}
    >
      <SortableContext items={items} strategy={verticalListSortingStrategy}>
        {items.map((item) => (
          <SortableItem key={item.id} id={item.id}>
            <ItemCard item={item} />
          </SortableItem>
        ))}
      </SortableContext>
    </DndContext>
  );
}
```

Spreading `attributes` and `listeners` is what supplies the ARIA roles and keyboard handling — dropping them to "clean up" the markup silently breaks accessibility.

## React Compiler

```ts
// vite.config.ts
import babel from "@rolldown/plugin-babel";

plugins: [
  babel({
    babelConfig: {
      plugins: [["babel-plugin-react-compiler", { target: "19" }]],
    },
  }),
  react(),
],
```

The compiler inserts memoisation automatically, which makes most manual `useMemo` and `useCallback` calls redundant. Keep them where they express intent rather than for performance.

## QueryClient root setup

```tsx
// src/routes/__root.tsx — full example
import { createRootRoute, Outlet } from "@tanstack/react-router";
import { TanStackRouterDevtools } from "@tanstack/router-devtools";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "sonner";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      retry: (failureCount, error) => {
        if (error instanceof HTTPError && error.status === 401) return false;
        return failureCount < 3;
      },
    },
    mutations: {
      onError: (error) => {
        console.error("mutation error:", error);
      },
    },
  },
});

export const RootRoute = createRootRoute({
  component: () => (
    <QueryClientProvider client={queryClient}>
      <div className="min-h-dvh bg-background text-foreground">
        <Header />
        <main>
          <Outlet />
        </main>
        <Footer />
      </div>
      <Toaster richColors position="top-right" />
      {import.meta.env.DEV && <TanStackRouterDevtools />}
    </QueryClientProvider>
  ),
});
```

Retrying a 401 is pointless and delays the redirect to sign-in — that is why the retry predicate branches on status before counting attempts.
