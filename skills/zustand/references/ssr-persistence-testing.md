# SSR, persistence, and testing

## İçindekiler

- Next.js ve SSR
- Persist kapsamı
- Migration ve doğrulama
- Hydration
- Test ve reset

## Next.js ve SSR

Modül seviyesindeki singleton server istekleri arasında state sızdırabilir. Vanilla store fabrikası üret ve client provider içinde bir kez oluştur:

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

Provider bir Client Component olur. İlk snapshot server HTML ile aynı olmalı; RSC yalnız serileştirilebilir başlangıç verisini prop olarak geçirir ve store'u doğrudan okumaz/yazmaz. Store'u sağlayan component'in yaşam döngüsü store'un reset sınırını belirler.

React bağlantısı:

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

## Persist kapsamı

Persist yalnız reload sonrası gerçekten korunması gereken istemci tercihlerine uygulanır. `partialize` allowlist'tir:

- Tema, yoğunluk, kapatılmış tanıtım gibi düşük riskli UI tercihleri uygundur.
- Access/refresh token, session secret ve yetki kararı uygun değildir.
- Server cache, kullanıcı listesi, loading/error ve action fonksiyonları uygun değildir.
- URL ile paylaşılması gereken filtre/sıralama local storage yerine search params'ta kalır.

## Migration ve doğrulama

`createJSONStorage` serileştirir fakat runtime doğrulama yapmaz. Storage değerini `unknown` sınırı olarak ele al:

1. Persist edilen en küçük şema için runtime validator tanımla.
2. `version` artırıldığında eski sürümleri `migrate` içinde doğrula ve dönüştür.
3. Bozuk, beklenmeyen veya gelecekteki veri için güvenli varsayılana dön; hassas değeri kurtarmaya çalışma.
4. İç içe state kullanıyorsan varsayılan shallow merge davranışını doğrula; gerektiğinde açık `merge` uygula.
5. Migration ve bozuk storage fixture'larını test et.

## Hydration

Sync storage istemci başlangıcını değiştirebilir; async storage daha sonra hydrate olur. SSR ilk HTML ile ilk client render aynı değilse hydration hatası doğar. `skipHydration: true` yalnız kontrollü manuel rehydrate akışı varsa kullanılır. Gerçek tarayıcıda şu üç anı doğrula:

1. Server HTML.
2. Hydration öncesi ilk client render.
3. Rehydrate sonrası görünüm ve etkileşim.

## Test ve reset

Saf store davranışında her test için yeni fabrika üretmek global mock'tan daha izoledir:

```ts
import { expect, test } from "bun:test";

import { createCounterStore } from "./counter-store";

test("increments from the provided snapshot", () => {
  const store = createCounterStore({ count: 4 });

  store.getState().increment();

  expect(store.getState().count).toBe(5);
});
```

Paylaşılan store zorunluysa başlangıç snapshot'ını store kurulduktan sonra al:

```ts
const initialState = store.getInitialState();

afterEach(() => {
  store.setState(initialState, true);
});
```

`replace: true` yalnız snapshot action'ları da içeriyorsa güvenlidir; sadece data alanlarıyla replacement yapmak action'ları siler. Persist testinde izole memory storage, migration fixture'ı ve rehydrate tamamlanma sinyali kullan.
