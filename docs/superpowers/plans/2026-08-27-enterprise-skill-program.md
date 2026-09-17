# Enterprise Skill Programı Uygulama Planı

> Tasarım: `docs/superpowers/specs/2026-08-27-enterprise-skill-program-design.md`

## Teslim 1: Katalog kalite kapısı

### Görev 1.1: Başlangıç arızalarını sabitle

Dosyalar:

- Oluştur: `scripts/validate_skills.py`
- Oluştur: `tests/fixtures/`
- Oluştur: `evals/catalog/`

Adımlar:

1. Mevcut 17 skill için skill-creator doğrulamasını çalıştır ve RED çıktısını kaydet.
2. Geçersiz YAML, eksik metadata, eksik kaynak haritası ve README envanter farklarını test beklentisine dönüştür.
3. `uv run scripts/validate_skills.py` komutunun hatalı katalogda başarısız olduğunu doğrula.

### Görev 1.2: Doğrulayıcıyı uygula

Doğrulayıcı:

- `skills/*` ile kökteki skill paketlerini keşfeder.
- Frontmatter'ı güvenli YAML parser ile okur.
- `name`, `description`, yerel bağlantı, kaynak haritası ve agent metadata sözleşmesini denetler.
- README katalog farkını bildirir.
- Makinece okunabilir özet ve başarısızlık exit code'u üretir.

Doğrulama:

```bash
uv run scripts/validate_skills.py
```

## Teslim 2: FFmpeg RED-GREEN-REFACTOR

### Görev 2.1: RED senaryoları

Oluştur:

- `evals/ffmpeg/scenarios.yaml`
- `evals/ffmpeg/baseline.md`

Senaryolar:

- Yüzdeyle seek isteyen poster üretimi.
- CENC desteği ile tam DRM sisteminin ayrımı.
- NVENC multipass ve classic two-pass ayrımı.
- Düşman girdisi alan SaaS transcode işi.
- HDR renk metadata korunumu.
- SRT bonding ve 2022-7 yedekliliği.
- GPU kapasite iddiasının benchmark gerektirmesi.
- LL-HLS/DASH manifest ve oynatıcı doğrulaması.

### Görev 2.2: Skill ve referansları yeniden kur

Değiştir:

- `skills/ffmpeg/SKILL.md`
- `skills/ffmpeg/references/*.md`
- `research/ffmpeg/00-sources-and-confidence.md`

Oluştur:

- Tasarımda tanımlanan yeni FFmpeg referansları.
- `skills/ffmpeg/agents/openai.yaml`

Eski referanslar yeni yapıya taşındıktan ve bağlantılar güncellendikten sonra kaldırılır.

### Görev 2.3: Gerçek binary doğrulaması

Çalıştır:

```bash
ffmpeg -version
ffmpeg -buildconf
ffmpeg -hide_banner -encoders
ffmpeg -hide_banner -filters
ffmpeg -hide_banner -protocols
ffmpeg -hide_banner -h muxer=mov
ffmpeg -hide_banner -h encoder=libsvtav1
```

Geçici test medyası repo dışında oluşturulur. Dosya, renk, ses, fragment ve manifest invariant'ları `ffprobe` ile ölçülür. Test sonunda geçici alan silinir.

## Teslim 3: Rust skill

### Görev 3.1: RED senaryoları

Oluştur:

- `evals/rust/scenarios.yaml`
- `evals/rust/baseline.md`

Senaryolar:

- Virtual workspace ve resolver 3.
- MSRV ile edition/toolchain ayrımı.
- Tokio task sahipliği ve shutdown.
- `spawn_blocking` ve backpressure.
- Library error ile application context ayrımı.
- SQLx offline doğrulama.
- Unsafe FFI ownership contract.
- Miri ve sanitizer kapsam sınırı.
- Cargo audit/deny/vet rolleri.
- Stable/nightly ayrımı.

### Görev 3.2: Paketi oluştur

Oluştur:

- `skills/rust/SKILL.md`
- `skills/rust/agents/openai.yaml`
- Tasarımda tanımlanan on Rust referansı.
- `skills/rust/references/sources-and-confidence.md`
- `research/rust/00-sources-and-confidence.md`

### Görev 3.3: Derleme tabanlı doğrulama

Repo dışındaki geçici workspace'te library, CLI, Tokio servis ve FFI sınırı örnekleri derlenip test edilir:

```bash
rustc --version --verbose
cargo --version --verbose
cargo fmt --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test --all-targets --all-features
cargo doc --no-deps
```

Miri, sanitizer ve supply-chain araçları kurulu değilse geçmiş sayılmaz; doğrulanmayan kapı açıkça kaydedilir.

## Teslim 4: Kalan skill'lerin derinleştirilmesi

Her skill için aynı alt görevler uygulanır:

1. Mevcut skill ile RED senaryolarını çalıştır.
2. Resmî dokümantasyon, standart ve release note araştırmasını güncelle.
3. `SKILL.md` açıklamasını ve referans yönlendirmesini düzelt.
4. Eksik güvenlik, hata, operasyon ve doğrulama sınırlarını tamamla.
5. `sources-and-confidence.md` ve `agents/openai.yaml` ekle.
6. Statik doğrulamayı ve domain senaryolarını çalıştır.
7. Sonucu ilgili `evals/<skill>/` kaydına yaz.

İşleme sırası:

1. `typescript`
2. `python`
3. `go-backend`
4. `swift`
5. `bun-elysia`
6. `nextjs`
7. `react-vite`
8. `expo-56`
9. `heroui-web`
10. `heroui-native`
11. `postgres`
12. `auth`
13. `ecommerce`
14. `ai-system-prompts`
15. `human-like-ai`
16. `security`

## Teslim 5: README ve bağlantılar

Değiştir:

- `README.md`

Adımlar:

1. Katalog listesini gerçek paketlerden üret veya birebir doğrula.
2. Mutlak eski kaynak yolunu kaldır.
3. Claude/Codex kurulum ve kırık bağlantı doğrulamasını ekle.
4. Katkı ve `uv run scripts/validate_skills.py` akışını belgele.
5. Yeni Rust skill'ini ekle.

## Teslim 6: Completion audit

Çalıştır:

```bash
uv run scripts/validate_skills.py
for skill_dir in skills/* heroui-web heroui-native; do
  uv run --with pyyaml /Users/ahmet/.codex/skills/.system/skill-creator/scripts/quick_validate.py "$skill_dir"
done
```

Ek kontroller:

- README ile gerçek envanteri karşılaştır.
- Bütün Markdown yerel bağlantılarını çöz.
- `~/.claude/skills` ve `~/.codex/skills` altında kırık hedef tara.
- FFmpeg ve Rust runtime kanıtlarını yeniden çalıştır.
- Senaryo sonuçlarında çözülmemiş kritik veya yüksek açık olmadığını doğrula.
- Repo kökünde geçici dosya ve çalışan test süreci kalmadığını doğrula.

Tamamlanma, yalnız bu kapıların gerçek çıktısıyla ilan edilir.
