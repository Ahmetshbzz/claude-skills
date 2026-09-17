# Store patterns

## İçindekiler

- Kurulum
- Tipli store
- Selector kullanımı
- Slice ve middleware
- Vanilla erişim

## Kurulum

Önce mevcut lockfile'ı kontrol et. Paket yoksa Bun ile ekle:

```bash
bun add zustand
```

Immer gerçekten gerekiyorsa ayrıca ekle:

```bash
bun add immer
```

## Tipli store

State ve action'ı ayır; dışarı tek birleşik tip aç:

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

Action'ları store içinde tutmak, güncelleme invariant'larını tek yerde toplar. Store dışından `setState` çağırmak yalnız bootstrap, test veya kontrollü entegrasyon sınırında kabul edilir.

## Selector kullanımı

Primitive ve action'ları ayrı seçmek en açık varsayılandır:

```tsx
const density = usePreferencesStore((state) => state.density);
const setDensity = usePreferencesStore((state) => state.setDensity);
```

Birlikte tüketilen birkaç alan için kararlı sığ seçim kullan:

```tsx
import { useShallow } from "zustand/react/shallow";

const { density, setDensity } = usePreferencesStore(
  useShallow((state) => ({
    density: state.density,
    setDensity: state.setDensity,
  })),
);
```

Selector içinde pahalı türetim varsa önce ölç. Sonucu store'a kopyalamak yerine selector veya ayrı memoization katmanı kullan.

## Slice ve middleware

Slice'lar bağımsız store değildir; birleşik store'un tipli parçalarıdır. Middleware her slice'a değil birleşim noktasına uygulanır. `StateCreator` mutator tuple'ları gerçek middleware zinciriyle aynı olmalıdır; zinciri değiştirince tipleri de derleyerek doğrula.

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

`persist`, `immer` veya `subscribeWithSelector` eklenirse zincir yalnız kullanılan davranış kadar büyür. `devtools` mümkün olduğunca dışta kalır; sabit bir “her projede doğru” middleware sırası yoktur.

## Vanilla erişim

React dışı tüketici veya SSR fabrikası için `createStore` kullan. React bileşenini vanilla store'a `useStore(store, selector)` ile bağla; `create(store)` geçerli adaptör değildir.
