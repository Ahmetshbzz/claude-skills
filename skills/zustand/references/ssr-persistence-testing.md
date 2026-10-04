# SSR, persistence, and testing

## Contents

- Next.js and SSR
- Persist scope
- Migration and validation
- Hydration
- Test and reset

## Next.js and SSR

A module-level singleton can leak state between server requests. Produce a vanilla store factory and create it once inside a client provider:

```ts
import { createStore } from "zustand/vanilla";

type CounterState = {
  count: number;
};

type CounterActions = {
  increment: () => void;
};

type CounterStore = CounterState & CounterActions;

export function createCounterStore(initialState: CounterState) {
  return createStore<CounterStore>()((set) => ({
    ...initialState,
    increment: () => set((state) => ({ count: state.count + 1 })),
  }));
}
```

The provider becomes a Client Component. The first snapshot must match the server HTML; an RSC passes only serialisable initial data as a prop and neither reads from nor writes to the store. The lifecycle of the component that provides the store defines the store's reset boundary.

The React binding:

```tsx
"use client";

import { createContext, useContext, useRef, type ReactNode } from "react";
import { useStore } from "zustand";

import { createCounterStore } from "./counter-store";

type CounterStoreApi = ReturnType<typeof createCounterStore>;

const CounterStoreContext = createContext<CounterStoreApi | null>(null);

export function CounterStoreProvider({
  children,
  initialCount,
}: {
  children: ReactNode;
  initialCount: number;
}) {
  const storeRef = useRef<CounterStoreApi | null>(null);
  if (storeRef.current === null) {
    storeRef.current = createCounterStore({ count: initialCount });
  }

  return (
    <CounterStoreContext.Provider value={storeRef.current}>
      {children}
    </CounterStoreContext.Provider>
  );
}

export function useCounterStore<T>(selector: (state: ReturnType<CounterStoreApi["getState"]>) => T): T {
  const store = useContext(CounterStoreContext);
  if (store === null) {
    throw new Error("useCounterStore must be used within CounterStoreProvider");
  }
  return useStore(store, selector);
}
```

## Persist scope

Persist applies only to client preferences that genuinely must survive a reload. `partialize` is the allowlist:

- Low-risk UI preferences such as theme, density, or a dismissed onboarding prompt are suitable.
- Access and refresh tokens, session secrets, and authorization decisions are not.
- Server cache, user lists, loading and error state, and action functions are not.
- Filters or sorting that should be shareable through a URL stay in search params, not local storage.

## Migration and validation

`createJSONStorage` serialises but does not validate at runtime. Treat the storage value as an `unknown` boundary:

1. Define a runtime validator for the smallest persisted schema.
2. When `version` is incremented, validate and transform older versions inside `migrate`.
3. On corrupt, unexpected, or future data, fall back to a safe default; do not attempt to rescue the sensitive value.
4. If you use nested state, verify the default shallow merge behaviour and apply an explicit `merge` where needed.
5. Test migration and corrupt-storage fixtures.

## Hydration

Synchronous storage can change the client's initial state; asynchronous storage hydrates later. If the SSR HTML and the first client render differ, you get a hydration error. `skipHydration: true` is used only when a controlled manual rehydrate flow exists. Verify these three moments in a real browser:

1. The server HTML.
2. The first client render, before hydration.
3. The view and interaction after rehydration.

## Test and reset

For pure store behaviour, producing a new factory per test is more isolated than a global mock:

```ts
import { expect, test } from "bun:test";

import { createCounterStore } from "./counter-store";

test("increments from the provided snapshot", () => {
  const store = createCounterStore({ count: 4 });

  store.getState().increment();

  expect(store.getState().count).toBe(5);
});
```

If a shared store is unavoidable, capture the initial snapshot after the store is created:

```ts
const initialState = store.getInitialState();

afterEach(() => {
  store.setState(initialState, true);
});
```

`replace: true` is safe only when the snapshot also contains the actions; replacing with data fields alone deletes the actions. In persist tests, use isolated memory storage, a migration fixture, and a rehydration-complete signal.
