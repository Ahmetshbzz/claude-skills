# Sources and confidence

Son birincil kaynak incelemesi: 2026-08-31. Kurulu Zustand, React, TypeScript, framework ve middleware sürümlerini lockfile'dan doğrula.

## Birincil kaynaklar

- [Zustand package metadata](https://github.com/pmndrs/zustand/blob/main/package.json) — incelenen güncel paket sürümü 5.0.14; React 18+ ve TypeScript 4.5+ tabanı.
- [Advanced TypeScript guide](https://github.com/pmndrs/zustand/blob/main/docs/learn/guides/advanced-typescript.md) — curried typing, middleware ve `devtools` sırası.
- [Next.js guide](https://github.com/pmndrs/zustand/blob/main/docs/learn/guides/nextjs.md) — istek başına store, hydration ve RSC sınırı.
- [v5 migration guide](https://github.com/pmndrs/zustand/blob/main/docs/reference/migrations/migrating-to-v5.md) — kararlı selector çıktıları, `useShallow` ve v5 kırılımları.
- [Persist middleware](https://github.com/pmndrs/zustand/blob/main/docs/reference/middlewares/persist.md) — `partialize`, `version`, `migrate`, `merge`, `skipHydration` ve storage doğrulama uyarısı.
- [Slices pattern](https://github.com/pmndrs/zustand/blob/main/docs/learn/guides/slices-pattern.md) — middleware'in birleşik store'a uygulanması.
- [Testing guide](https://github.com/pmndrs/zustand/blob/main/docs/learn/guides/testing.md) — `getInitialState()` ve reset yaklaşımı.
- [useShallow guide](https://github.com/pmndrs/zustand/blob/main/docs/learn/guides/prevent-rerenders-with-use-shallow.md) — selector çıktısının sığ eşitlikle kararlı tutulması.

## İkincil keşif kaynağı

- [Prowler Zustand 5 skill](https://github.com/prowler-cloud/prowler/blob/master/skills/zustand-5/SKILL.md) — dış katalog adayı. Genel konu kapsamı karşılaştırıldı; eksik tipler, tüm-store seçimi ve doğrulanmamış dış veri örnekleri bu pakete taşınmadı.

## Güven

- Yüksek: Lockfile ile eşleşen resmî API, TypeScript derlemesi ve izole store testleri.
- Orta: Resmî rehberde açıklanan fakat hedef framework üzerinde çalıştırılmamış SSR/persist davranışı.
- Düşük: Yalnız build sonucundan çıkarılan render, hydration, storage migration veya performans iddiası.
- Patch/minor yükseltmelerinde persist, selector kararlılığı, React peer dependency ve SSR rehberini yeniden incele.
