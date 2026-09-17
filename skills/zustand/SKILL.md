---
name: zustand
description: Use when building or reviewing Zustand 5 stores, selectors, slices, middleware, persistence, SSR hydration, or store tests in React or vanilla TypeScript.
---

# Zustand 5

Zustand'ı yalnız istemciye ait, birden fazla tüketici arasında paylaşılması gereken durum için kullan. Önce kurulu sürümü ve uygulamanın React, vanilla, SPA veya SSR/RSC mimarisini doğrula; ardından en küçük doğru store sınırını kur.

## Karar sınırı

| Durum | Sahibi |
|---|---|
| Tek bileşenli geçici UI | `useState` veya `useReducer` |
| URL ile paylaşılabilen filtre/sıralama | Router search params |
| Uzak veri, cache, yeniden deneme, invalidation | TanStack Query veya mevcut server-state katmanı |
| Form doğrulama ve submit yaşam döngüsü | Form kütüphanesi veya framework action state |
| Paylaşılan istemci UI/workflow durumu | Zustand |

Sunucu verisini ikinci bir kaynak olarak Zustand'a kopyalama. Yetkiyi, oturumu veya feature flag'i store değerine güvenerek uygulama; sunucu her kullanım noktasında yeniden doğrular.

## Uygulama akışı

1. Lockfile ve kaynak koddan sürümü doğrula; v4 kodunu v5 varsayma.
2. State sahibini ve store ömrünü belirle. SSR'de istek/provider başına vanilla store fabrikası kullan.
3. State ve action tiplerini açıkça yaz; dar selector'lar kullan.
4. Middleware'i yalnız ihtiyaç varsa birleşik store'a uygula. Persist alanlarını allowlist et, sürümle ve doğrula.
5. Store fabrikasını ve UI bağlantısını ayrı test et; SSR/persist hydration'ını gerçek framework akışında doğrula.

## Değişmezler

- TypeScript store tanımı için curried biçimi koru: `create<State>()(...)`.
- İlk state oluşturulurken senkron `get()` çağırma; store henüz kurulmamış olabilir.
- Bileşende `useStore()` ile tüm store'u seçme. Her tüketici yalnız kullandığı alanlara abone olur.
- Zustand v5 selector çıktıları kararlı olmalıdır. Yeni referans üreten tuple/object selector için `useShallow` kullan; tek primitive selector'a ek sarmalayıcı ekleme.
- Persist'e access/refresh token, session secret, kişisel hassas veri, server cache, loading/error veya action yazma.
- Persist storage güvenilmez dış girdidir. `JSON.parse` sonucunu tipe çevrilmiş kabul etme; schema ile doğrula ve fail-closed varsayılana dön.
- Next.js/SSR'de RSC store okumaz veya yazmaz. Server ve ilk client render aynı başlangıç snapshot'ını kullanır.

## Örnek ve ayrıntılar

- Tipli React store, selector, slice ve middleware bileşimi için [store-patterns.md](references/store-patterns.md) dosyasını oku.
- Next.js/SSR, güvenli persist, migration ve test/reset için [ssr-persistence-testing.md](references/ssr-persistence-testing.md) dosyasını oku.
- Sürüm ve güven iddiaları için [sources-and-confidence.md](references/sources-and-confidence.md) dosyasını oku.

## Sık hatalar

| Hata | Düzeltme |
|---|---|
| `const { a, b } = useStore()` | Ayrı selector veya `useShallow` ile gereken alanları seç |
| `create(appStore)` ile vanilla store'u React'e bağlamak | `useStore(appStore, selector)` kullan |
| Her projeye tek global store dayatmak | Domain ve yaşam döngüsüne göre bir veya birkaç bounded store seç |
| Middleware sırasını evrensel ezber yapmak | İhtiyaca göre bileştir; slice'larda middleware kullanma, `devtools`'u dışta tut |
| `localStorage` içeriğini tipli sanmak | Runtime schema, `version`, `migrate`, `partialize` uygula |
| Build geçtiği için hydration doğru demek | SSR HTML, ilk client render ve reload davranışını gerçek tarayıcıda doğrula |
