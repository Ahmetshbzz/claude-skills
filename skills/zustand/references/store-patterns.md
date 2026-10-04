# Store patterns

## Contents

- Setup
- Typed store
- Selector usage
- Slices and middleware
- Vanilla access

## Setup

Check the existing lockfile first. If the package is absent, add it with Bun:

```bash
bun add zustand
```

Add Immer separately only if you genuinely need it:

```bash
bun add immer
```

## Typed store

Separate state from actions; export a single combined type:

```ts
import { create } from "zustand";

type PreferencesState = {
  density: "comfortable" | "compact";
  sidebarOpen: boolean;
};

type PreferencesActions = {
  setDensity: (density: PreferencesState["density"]) => void;
  setSidebarOpen: (open: boolean) => void;
  reset: () => void;
};

type PreferencesStore = PreferencesState & PreferencesActions;

const initialState: PreferencesState = {
  density: "comfortable",
  sidebarOpen: true,
};

export const usePreferencesStore = create<PreferencesStore>()((set) => ({
  ...initialState,
  setDensity: (density) => set({ density }),
  setSidebarOpen: (sidebarOpen) => set({ sidebarOpen }),
  reset: () => set(initialState),
}));
```

Keeping actions inside the store collects update invariants in one place. Calling `setState` from outside the store is acceptable only at a bootstrap, test, or controlled integration boundary.

## Selector usage

Selecting primitives and actions separately is the clearest default:

```tsx
const density = usePreferencesStore((state) => state.density);
const setDensity = usePreferencesStore((state) => state.setDensity);
```

For a few fields consumed together, use a stable shallow selection:

```tsx
import { useShallow } from "zustand/react/shallow";

const { density, setDensity } = usePreferencesStore(
  useShallow((state) => ({
    density: state.density,
    setDensity: state.setDensity,
  })),
);
```

If a selector does expensive derivation, measure first. Rather than copying the result into the store, use a selector or a separate memoisation layer.

## Slices and middleware

Slices are not independent stores; they are typed parts of a combined store. Middleware applies at the composition point, not to each slice. `StateCreator` mutator tuples must match the actual middleware chain — after changing the chain, verify the types by compiling.

```ts
import { create, type StateCreator } from "zustand";
import { devtools } from "zustand/middleware";

type CounterSlice = {
  count: number;
  increment: () => void;
};

type SessionUiSlice = {
  menuOpen: boolean;
  setMenuOpen: (open: boolean) => void;
};

type AppStore = CounterSlice & SessionUiSlice;

const createCounterSlice: StateCreator<AppStore, [], [], CounterSlice> = (set) => ({
  count: 0,
  increment: () => set((state) => ({ count: state.count + 1 })),
});

const createSessionUiSlice: StateCreator<AppStore, [], [], SessionUiSlice> = (set) => ({
  menuOpen: false,
  setMenuOpen: (menuOpen) => set({ menuOpen }),
});

export const useAppStore = create<AppStore>()(
  devtools(
    (...args) => ({
      ...createCounterSlice(...args),
      ...createSessionUiSlice(...args),
    }),
    { name: "app-store" },
  ),
);
```

Adding `persist`, `immer`, or `subscribeWithSelector` grows the chain only by the behaviour actually used. Keep `devtools` outermost where possible; there is no fixed middleware order that is "correct in every project".

## Vanilla access

Use `createStore` for non-React consumers or for an SSR factory. Bind a React component to a vanilla store with `useStore(store, selector)`; `create(store)` is not a valid adapter.
