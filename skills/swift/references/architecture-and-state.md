# App architecture and state (Swift 6 era, current toolchain)

## Contents
- Module layout
- Architecture: MV(VM) under a MainActor default
- Dependency injection
- Navigation routing
- Error handling
- Logging and observability
- Networking layer
- Secrets and security hygiene
- i18n and accessibility

## Module layout

Thin app target plus local SPM packages. This scales to multiplatform (iOS, macOS,
and widgets sharing features) and keeps compile times sane.

```
MyApp/
  MyApp.xcodeproj            # app shell: entry point, scenes, composition root
  Packages/
    AppFeatures/             # one package, one target per feature
      Sources/HomeFeature/
      Sources/SettingsFeature/
    AppCore/
      Sources/Models/        # domain types, pure Swift
      Sources/Networking/
      Sources/Persistence/
      Sources/DesignSystem/  # components, tokens, glass wrappers
  Widgets/                   # widget + intents extension targets
```

- Feature targets depend on Core targets; never sideways feature→feature (extract shared bits down).
- App/feature/UI targets: `defaultIsolation(MainActor.self)`. `Models`/`Networking` style libraries: nonisolated default, explicit annotations.
- Entry point composes everything: create services once, inject via Environment.

## Architecture: MV(VM) under a MainActor default

Default: **SwiftUI-native MV** — `@Observable` models owned by views (`@State`) or the environment; views bind directly. Add a view-model layer only where logic is complex enough to test in isolation (forms, multi-step flows); it's the same `@Observable` mechanics:

```swift
@Observable
final class CheckoutModel {
  enum State { case editing, submitting, failed(CheckoutError), done(Order) }
  private(set) var state: State = .editing
  private let api: any CheckoutAPI        // protocol — injectable, fakeable

  init(api: any CheckoutAPI) { self.api = api }

  func submit(_ draft: CartDraft) async {
    state = .submitting
    do { state = .done(try await api.submit(draft)) }
    catch let error as CheckoutError { state = .failed(error) }
    catch { state = .failed(.unknown(error)) }
  }
}
```

- Models are MainActor by default — no data races, no `DispatchQueue.main.async`. Heavy work goes through `@concurrent` helpers or actor-based services that return values.
- Models don't import SwiftUI (Foundation + Observation only). Views stay declarative: no business logic in `body`.
- State as a single enum per flow beats six booleans; make impossible states unrepresentable.
- TCA/other unidirectional frameworks: adopt only when the team already owns them — vanilla Observation covers most apps with less ceremony.

## Dependency injection

`@Environment` + `@Entry` is the system DI container:

```swift
extension EnvironmentValues {
  @Entry var checkoutAPI: any CheckoutAPI = LiveCheckoutAPI()
}

// composition root
ContentView().environment(\.checkoutAPI, LiveCheckoutAPI(session: .shared))
// tests / previews
ContentView().environment(\.checkoutAPI, FakeCheckoutAPI())
```

Services are protocols; live implementations are final classes/actors. No singletons reached from deep inside views (`Foo.shared` sprinkled around is untestable); `static let shared` is acceptable only at the composition root.

## Navigation routing

Typed routes; navigation state lives in one observable router per stack/scene:

```swift
enum Route: Hashable { case order(Order.ID), settings, profile(User.ID) }

@Observable final class Router {
  var path: [Route] = []
  var sheet: Sheet?
  enum Sheet: Identifiable { case paywall, editor(Draft); var id: String { … } }
}

NavigationStack(path: $router.path) {
  HomeView()
    .navigationDestination(for: Route.self) { route in … }
    .sheet(item: $router.sheet) { sheet in … }
}
```

Deep links (`onOpenURL`) and App Intents both translate into `Route` values — one navigation source of truth. Persist `path` for restoration where it matters.

## Error handling

- Domain errors are `enum … : Error` (typed throws where callers branch); attach underlying causes, don't swallow them.
- User-facing surfaces get `LocalizedError` with actionable messages; log the technical detail, show the human one.
- No empty `catch {}`; no `try?` that discards an error the user or log needs. `fatalError`/`precondition` only for programmer errors (broken invariants), never for I/O.
- One error-presentation pathway (e.g. `.alert(error:)`-style modifier on the flow root), not ad-hoc alerts per call site.

## Logging and observability

```swift
import os
let log = Logger(subsystem: "com.acme.myapp", category: "checkout")
log.info("submit started order=\(orderID, privacy: .public)")
log.error("submit failed: \(error)")          // values private by default
```

- Subsystem = bundle id; category = feature. Privacy: default redacts interpolations — mark `.public` only for non-PII.
- `os_signpost`/`OSSignposter` around spans you'll profile (launch phases, sync, image pipeline) — Instruments picks them up.
- Crash/analytics SDKs are wrapped behind your own protocol; MetricKit (`MXMetricPayload`) for hangs/launch/battery regression telemetry in the field.

## Networking layer

- `URLSession` async/await; one injected `APIClient` protocol; endpoints as data (method, path, query, body), not stringly URLs at call sites.
- Decode with `Codable` into DTOs, then **validate/map into domain types** — DTOs never leak past the networking module. External data is untrusted: range-check, non-empty-check, date-sanity-check at this boundary.
- Retries: only operations proven idempotent, including suitable GET/PUT/DELETE or an idempotency-key-protected POST; use a retry budget, exponential backoff with jitter, `Retry-After`, and explicit deadlines.
- Auth: token provider actor serializes refresh (single in-flight refresh; waiters await it). Certificate pinning only with an ops story for rotation.
- Uploads/downloads that must survive the app: background `URLSession` configuration; everything else stays in-process.

## Secrets and security hygiene

- Keychain for credentials/tokens (`kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly` default; tighten as needed); never UserDefaults, never source code.
- No secret API keys shipped in the binary — broker privileged calls through your backend; App Attest/DeviceCheck to gate abuse-prone endpoints.
- ATS stays on; URL allowlist exceptions documented. Sensitive screens: `privacySensitive()` + redaction in app switcher where warranted.
- Enhanced Security capability (pointer auth, memory tagging) for high-risk apps — see `testing-tooling-and-distribution.md`.

## i18n and accessibility

- All user-visible strings live in **String Catalogs** (`.xcstrings`). Xcode generates type-safe symbols — use them rather than pasting literal keys. Format with `String(localized:)` or `LocalizedStringResource`; never concatenate translated fragments.
- Plurals/device variants in the catalog, not `if` chains. Dates/numbers via `FormatStyle` (`.formatted(...)`), never hand-built.
- Accessibility is part of done: every interactive element has a label; custom controls get traits/actions; layouts survive largest Dynamic Type (`ViewThatFits`, no fixed heights on text); test VoiceOver on the main flows.
