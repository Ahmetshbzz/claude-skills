# Enterprise Skill Programı Tasarımı

## Amaç

Bu çalışma, mevcut skill kataloğunu tek biçimli ve doğrulanabilir bir üretim standardına taşır; FFmpeg skill'ini güncel medya mühendisliği bilgisiyle yeniden kurar ve yeni bir Rust skill'i ekler. Son durum yalnız içerik zenginliğiyle değil, metadata doğrulaması, kaynak izlenebilirliği, senaryo değerlendirmesi ve çalıştırılmış kalite kapılarıyla kanıtlanır.

## Mevcut durum

- Katalogda 17 skill bulunur; Rust skill'i yoktur.
- `human-like-ai` YAML frontmatter doğrulamasından geçmez.
- README katalog ve kurulum yolları güncel çalışma alanıyla uyuşmaz.
- Araştırma dosyaları bazı skill'lerde vardır, bazı skill'lerde yoktur.
- Skill açıklamaları tetikleme amacıyla gerekenden uzundur ve ortak bir biçime sahip değildir.
- FFmpeg skill'i 8.1 sürümünü temel alır; güncel komut ve özelliklerle çelişen örnekler içerir.
- Katalog için tek komutla çalışan bütünleşik bir doğrulayıcı ve kayıtlı değerlendirme senaryosu yoktur.
- Çalışma alanı Git deposu değildir. Bu program commit veya push üretmez.

## Hedefler

1. Bütün skill paketleri için ortak, otomatik denetlenebilir bir sözleşme kurmak.
2. Her skill'in ne zaman tetikleneceğini kısa ve ayırt edici biçimde tanımlamak.
3. Sürüme bağlı ve yüksek riskli iddiaları birincil kaynaklara bağlamak.
4. Ana `SKILL.md` dosyalarını karar ve yönlendirme merkezi olarak tutmak; ayrıntıyı konu bazlı referanslara taşımak.
5. Her skill için tetikleme, doğru uygulama ve sınır/boşluk davranışını ölçen senaryolar oluşturmak.
6. FFmpeg'i komut ezberi yerine ölçüm, güvenlik, taşınabilirlik ve üretim operasyonu ekseninde yeniden kurmak.
7. Rust için dil, servis, async, veri, unsafe/FFI, test, tedarik zinciri ve operasyon katmanlarını kapsayan yeni bir enterprise skill oluşturmak.
8. Kalan skill'leri birincil kaynak, içerik doğruluğu ve kullanım senaryosu bakımından tek tek yenilemek.

## Hedef dışı konular

- Her projeye tek bir mimari veya kütüphane dayatmak.
- Sürüme bağlı ayrıntıları doğrulamadan kalıcı gerçek olarak yazmak.
- Vendor fiyatlarını veya benchmark sonuçlarını evrensel sabit gibi saklamak.
- Skill içeriğini genel ders kitabına dönüştürmek.
- Model veya araç davranışını yalnız statik dosya kontrolüyle kanıtlanmış saymak.

## Paket sözleşmesi

Her skill aşağıdaki sözleşmeye uyar:

```text
<skill>/
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    ├── ... konu bazlı rehberler
    └── sources-and-confidence.md
```

Araştırma sırasında tutulan ham veya ayrıntılı kaynak notları `research/<skill>/` altında kalabilir. Kullanım sırasında gerekli güven düzeyi ve güncellik bilgisi skill paketinin `references/sources-and-confidence.md` dosyasından erişilebilir olur.

### `SKILL.md`

- YAML frontmatter yalnız `name` ve `description` alanlarını içerir.
- `description` `Use when` ile başlar; yalnız tetikleme koşullarını ve ayırt edici kapsamı anlatır.
- Gövde, görev akışı, değişmezler, seçim kapıları, referans yönlendirmesi ve durma koşullarını içerir.
- Uzun API katalogları, sürüm tabloları ve komut koleksiyonları referanslara taşınır.
- Sürüme bağlı bilgi için çalışma anında doğrulama talimatı bulunur.

### `agents/openai.yaml`

- Görünür ad, kısa açıklama ve varsayılan çağrı metni skill'in gerçek kapsamıyla uyuşur.
- Pazarlama iddiası veya doğrulanmamış yeterlilik ifadesi içermez.

### Kaynak güveni

Kaynaklar şu sırayla değerlendirilir:

1. Standart, RFC, resmî dil veya proje dokümantasyonu ve kaynak kodu.
2. Resmî vendor dokümantasyonu ve sürüm notu.
3. Hakemli yayın veya tanınmış teknik kuruluş.
4. İkincil açıklama; yalnız birincil kaynak bulunamadığında ve açık sınırlamayla.

Her sürüme bağlı iddia için erişim tarihi, geçerli sürüm aralığı ve yeniden doğrulama koşulu yazılır. Canlı fiyat, servis limiti, güvenlik duyurusu ve taslak standart kalıcı gerçek olarak dondurulmaz.

## Doğrulama mimarisi

### Statik kalite kapısı

`scripts/validate_skills.py`, `uv run` ile tek komutta çalışır ve şunları denetler:

- YAML frontmatter sözdizimi ve zorunlu alanlar.
- Dizin adı ile skill adının uyumu.
- Açıklama biçimi ve uzunluk sınırı.
- Referans verilen yerel dosyaların varlığı.
- Yetim veya erişilemeyen referanslar.
- Kaynak güven dosyasının varlığı.
- `agents/openai.yaml` metadata alanları.
- README kataloğunun gerçek envanterle eşleşmesi.
- Yasak yer tutucular, konuşma izi ve bariz teslim edilmemiş bölümler.

### Senaryo değerlendirmesi

Her skill için en az şu senaryo sınıfları saklanır:

- Tetiklenmesi gereken açık görev.
- Yakın ama başka bir skill'e ait görev.
- Birden fazla skill'in birlikte kullanılacağı görev.
- Sürüme bağlı doğrulama gerektiren görev.
- Güvenlik veya üretim riski nedeniyle durma/kanıt isteme gereken görev.
- Skill'in kapsamadığı ve araştırma gerektiren görev.

Değerlendirme, yalnız doğru cevabı değil şu davranışları ölçer:

- Doğru referansın açılması.
- Uydurma sürüm veya özellik üretilmemesi.
- Proje kurallarının korunması.
- Kanıt olmadan başarı iddiası yapılmaması.
- Gereksiz dosya veya bağlam yüklenmemesi.

### RED-GREEN-REFACTOR

Her skill bağımsız döngüyle geliştirilir:

1. RED: mevcut skill ile başarısız veya eksik davranışı kaydet.
2. GREEN: en küçük doğru içerik ve yönlendirme değişikliğini yap.
3. REFACTOR: tekrarları azalt, referans sınırlarını düzelt ve yeniden değerlendir.

Toplu değişiklik, tek bir genel doğrulamanın bütün domain davranışlarını kanıtladığı şeklinde yorumlanmaz.

## FFmpeg yeniden tasarımı

FFmpeg paketi aşağıdaki referans sınırlarına ayrılır:

1. `toolchain-build-and-licensing.md`
   - Sürüm keşfi, build yapılandırması, codec/filtre/muxer yetenek sorgusu.
   - LGPL/GPL/nonfree etkileri ve dağıtım kontrolü.
   - Paket kaynağı, patch politikası ve SBOM.
2. `media-analysis-and-invariants.md`
   - `ffprobe` tabanlı akış, zaman tabanı, frame, kanal, renk ve metadata incelemesi.
   - Girdi/çıktı invariant'ları ve makinece denetlenebilir raporlar.
3. `encoding-and-quality.md`
   - H.264/HEVC/AV1/VP9 ve ses codec seçimleri.
   - CRF, bitrate, VBV, GOP, scene cut, iki geçiş ve içerik sınıfına göre benchmark.
   - VMAF/PSNR/SSIM sınırları ve görsel inceleme.
4. `color-hdr-and-filters.md`
   - Pixel format, matrix/transfer/primaries, range, chroma ve tone mapping.
   - HDR10, HLG ve Dolby Vision metadata sınırları.
5. `hardware-acceleration.md`
   - NVENC/NVDEC, QSV, VAAPI, VideoToolbox, AMF, Vulkan ve platform keşfi.
   - Zero-copy koşulları, upload/download maliyeti ve gerçek hedefte benchmark.
6. `audio-captions-and-timed-metadata.md`
   - Loudness, kanal düzeni, örnekleme, altyazı ve caption dönüşümleri.
   - SCTE-35 ve zamanlı metadata korunumu.
7. `packaging-and-streaming.md`
   - HLS/LL-HLS, DASH/LL-DASH, CMAF, segment/GOP hizası ve manifest doğrulama.
   - Şifreleme primitive'leri ile tam DRM/license sisteminin ayrımı.
8. `live-contribution-and-realtime.md`
   - RTMP/RTMPS, SRT, RIST, WHIP/WHEP ve gecikme bütçesi.
   - SRT bonding ile SMPTE 2022-7 gibi farklı yedeklilik modellerinin ayrımı.
9. `security-and-hostile-input.md`
   - Protokol allowlist'i, ağ çıkışı, süre/boyut/kaynak limitleri, sandbox ve subprocess güvenliği.
   - Güvenlik güncellemesi, fuzzing ve olay müdahalesi.
10. `operations-and-capacity.md`
    - Kuyruk, backpressure, iptal, retry, idempotency, gözlemlenebilirlik ve maliyet ölçümü.
    - Donanım başına ölçülmüş kapasite matrisi; evrensel yüzde yoktur.
11. `libav-and-language-bindings.md`
    - send/receive API, zaman tabanı, buffer ownership, cleanup ve thread sınırları.
    - C, Rust, Go ve Python binding'lerinde sürüm/ABI doğrulaması.
12. `verification-runbooks.md`
    - Dosya, VOD, canlı yayın, paketleme, failover ve oynatıcı doğrulama kapıları.

Komutlar çalıştırılabilir bağlam, örnek girdi varsayımı ve doğrulama komutuyla birlikte verilir. Destek, yalnız sürüm numarasından çıkarılmaz; yerel binary'nin `-encoders`, `-filters`, `-protocols`, `-buildconf` ve bileşen yardım çıktılarıyla keşfedilir.

## Rust skill tasarımı

Yeni `rust` paketi aşağıdaki referanslara ayrılır:

1. `language-toolchain-and-workspaces.md`
   - Stable toolchain, edition, MSRV, Cargo workspace, resolver, feature ve lock politikası.
2. `architecture-and-api-design.md`
   - Ownership, borrowing, newtype, state machine, trait/generic/dyn seçimi ve semver.
3. `errors-validation-and-configuration.md`
   - Typed library errors, application context, boundary validation ve fail-closed config.
4. `async-concurrency-and-networking.md`
   - Tokio görev sahipliği, cancellation, graceful shutdown, blocking işler ve backpressure.
   - Axum/Tower, tonic ve HTTP istemci sınırları.
5. `persistence-and-messaging.md`
   - SQLx/Diesel seçimleri, transaction, migration, pool, idempotency, inbox/outbox.
6. `unsafe-ffi-and-performance.md`
   - Unsafe contract, küçük sound boundary, FFI ownership/layout/panic kuralları.
   - Miri, sanitizer, profiler ve benchmark sınırları.
7. `testing-and-correctness.md`
   - Unit/integration/property/fuzz/concurrency testleri ve deterministik zaman.
8. `supply-chain-and-security.md`
   - RustSec, `cargo audit`, `cargo deny`, `cargo vet`, kaynak ve lisans politikası.
9. `observability-operations-and-delivery.md`
   - `tracing`, telemetry, health, shutdown, cross compilation, container ve SBOM.
10. `verification-runbooks.md`
    - Kütüphane, CLI, servis, async ve FFI teslim kapıları.

Skill, unsafe kullanımını varsayılan çözüm yapmaz; performans iddiasını benchmark olmadan kabul etmez; nightly-only araçları stable özellik gibi sunmaz.

## Kalan katalogun geliştirilmesi

Kalan 16 skill domain yakınlığına göre işlenir:

1. Dil ve runtime: TypeScript, Python, Go, Swift, Bun/Elysia.
2. Web ve mobil: Next.js, React/Vite, Expo, HeroUI Web, HeroUI Native.
3. Veri ve iş sistemleri: PostgreSQL, Auth, E-commerce.
4. AI ve güvenlik: AI System Prompts, Human-like AI, Security.

Her skill için:

- Güncel sürüm ve standart iddiaları birincil kaynakla denetlenir.
- Çelişkili veya fazla kesin iddialar kaldırılır ya da koşula bağlanır.
- Güvenlik, hata, operasyon ve doğrulama sınırları eklenir.
- Referans haritası görev odaklı hale getirilir.
- Senaryo değerlendirmesi çalıştırılır.

## README ve keşfedilebilirlik

README:

- Gerçek katalogdan üretilen veya doğrulanan tam listeyi gösterir.
- Kaynak dizini için taşınabilir kurulum komutları verir; eski mutlak yol içermez.
- Claude ve Codex bağlantılarını ayrı doğrulama komutlarıyla açıklar.
- Yeni Rust skill'ini ve bütün mevcut skill'leri listeler.
- Doğrulama ve katkı akışını belgeler.

## Tamamlanma ölçütleri

Program ancak aşağıdaki kanıtların tamamı mevcutsa bitmiş sayılır:

- Bütün skill paketleri statik doğrulamadan geçer.
- FFmpeg örnekleri kurulu sürümde veya açıkça belirtilen hedef ortamda doğrulanır.
- Rust örnekleri stable Rust üzerinde build/test edilir; nightly gerektiren kontroller ayrıdır.
- Her skill için kayıtlı değerlendirme senaryoları ve sonuçları vardır.
- Bütün yerel referanslar ve metadata dosyaları geçerlidir.
- README envanteri gerçek dizinlerle birebir eşleşir.
- Claude ve Codex skill bağlantılarında kırık hedef yoktur.
- Geçici dosya ve başlatılmış süreç kalmaz.
- Yapılmayan runtime veya vendor doğrulaması açıkça raporlanır.

## Riskler ve kontroller

- Bilgi eskimesi: sürüm keşfi ve erişim tarihi zorunludur.
- Aşırı bağlam: ana dosya kısa, ayrıntı referanslarda tutulur.
- Yanlış genelleme: platform ve içerik bağımlı değerler benchmark kapısına bağlanır.
- Toplu regresyon: skill'ler ayrı döngülerde değerlendirilir.
- Kaynak kalitesi: birincil kaynak yoksa güven seviyesi açıkça düşürülür.
- Araç farklılığı: Claude ve Codex metadata/bağlantıları ayrı doğrulanır.
