# Testing, Xcode tooling and distribution

## Contents
- Swift Testing
- Exit tests and attachments
- UI and performance testing
- Commands (CLI)
- Xcode intelligence
- Xcode tooling
- Instruments
- Security hardening
- App Store requirements and release ops

## Swift Testing

Prefer Swift Testing for suitable new unit and integration tests. XCTest remains
supported where its APIs, an existing suite, UI automation, a performance
harness, or compatibility needs fit better:

```swift
import Testing

@Suite("Checkout") struct CheckoutTests {
  @Test func totalsIncludeTax() throws {
    let cart = Cart(items: [.fixture(price: 100)])
    #expect(cart.total == 120)
  }

  @Test(arguments: [Locale("tr_TR"), Locale("en_US"), Locale("pl_PL")])
  func formatsTotal(locale: Locale) {
    #expect(Cart.fixture().formattedTotal(locale: locale).isEmpty == false)
  }

  @Test func loadsOrder() async throws {
    let order = try #require(await store.order(id: 42))   // unwraps or fails and stops
    #expect(order.state == .paid)
  }
}
```

- `#expect` continues on failure (many checks per test); `#require` stops. Both
  print expression breakdowns — no `assertEqual` zoo.
- Parameterized tests via `arguments:` replace copy-pasted test bodies.
- Traits: `.enabled(if:)`, `.disabled("reason")`, `.tags(.regression)`,
  `.bug("JIRA-123")`, `.timeLimit(.minutes(1))`, `.serialized` (only when tests
  truly share state — parallel is the default and should stay).
- `confirmation()` replaces `XCTestExpectation` for async event counting.
- Tests run under your module's isolation rules; annotate `@MainActor` suites when
  touching UI-bound models from a nonisolated test target.
- Migration: both frameworks coexist in one target. Never mix assertion styles
  within one test; move files opportunistically.

**Framework interoperability is on by default in Xcode 27.** A Swift Testing test
can call into XCTest APIs and vice versa. Modes range from limited (warning) to
complete (preserves failure) to strict (traps on cross-framework trouble). Know
which mode your plan uses before relying on mixed suites.

New projects in Xcode 27 default to Swift Testing.

## Exit tests and attachments

```swift
@Test func emptyCartCannotCheckout() async {
  await #expect(processExitsWith: .failure) {
    Cart(items: []).forceCheckout()      // hits precondition — runs in a child process
  }
}

@Test func exportProducesValidCSV() throws {
  let csv = try exporter.export(.fixture())
  Attachment.record(csv, named: "export.csv")   // surfaces in the Xcode report and CI artifacts
  #expect(csv.lineCount > 1)
}
```

Exit tests verify `precondition` and `fatalError` paths, which were previously
untestable. Attachments record inputs and outputs on failure-prone tests for CI
triage.

## UI and performance testing

- UI automation: XCTest `XCUIApplication`. Keep UI tests few and journey-shaped
  (launch, core flow, assertion), with accessibility identifiers on key elements.
- App Intents can be integration-tested through the system paths without UI
  automation via the `AppIntentsTesting` framework.
- Performance: XCTest `measure(metrics:)` (`XCTClockMetric`, `XCTMemoryMetric`)
  remains the harness; pair it with Instruments for diagnosis and MetricKit for
  field data.
- Previews and playground-driven development: `#Preview` for views; the
  `#Playground` macro (`import Playgrounds`) for inline value exploration with
  canvas results, no target required.
- Known issue: simulators may not appear in Device Hub during parallel test runs.
  Disable parallelization temporarily if you need to watch them.

## Commands (CLI)

```bash
xcodebuild -scheme MyApp -destination 'platform=iOS Simulator,name=iPhone 18 Pro' build
xcodebuild test -scheme MyApp -testPlan Unit -destination 'platform=iOS Simulator,name=iPhone 18 Pro'
swift build && swift test            # SPM packages
swift test --filter CheckoutTests
xcrun simctl list devices            # available simulators
xcodebuild -exportArchive …          # CI release lane (or fastlane / Xcode Cloud)
```

Always report which command ran and its result. "Should build" is not a result.

## Xcode intelligence

- Coding assistant: a built-in model plus connectable providers — Anthropic Claude
  via API key, and any OpenAI-compatible local endpoint (Ollama, LM Studio) for
  offline or private use. Agentic flows perform multi-file edits and command
  execution with approval.
- Coding Tools: inline explain, document, preview, and playground generation at
  the cursor.
- Treat all of it as junior output. Review diffs and run tests — the honesty rules
  apply to AI-suggested code exactly as to any other.

## Xcode tooling

| Tool | Note |
|---|---|
| String Catalogs | Generated type-safe symbols for strings, with translator comments |
| Icon Composer | Layered `.icon` source rendering all platform and appearance variants |
| `#Playground` macro | Inline exploration with canvas results |
| Explicit modules | Faster, more parallel builds and better diagnostics |
| Swift Build | Open-sourced build engine; SwiftPM integration maturing |
| Devices and simulators | `devicectl`; simulators do not render Liquid Glass faithfully — device-test the UI |
| Organizer and MetricKit | Hangs, launch, and disk-write regressions per release |

## Instruments

Use Instruments for diagnosis, not as a substitute for a test. The SwiftUI
instrument's Update Groups plus the Cause & Effect graph show which state change
invalidated which bodies. The Swift Concurrency instrument shows async task
scheduling, actor contention, and thread usage. `xctrace record` accepts
recording options from the command line for CI capture.

## Security hardening

**Enhanced Security capability** (Signing & Capabilities): pointer
authentication (arm64e), hardware memory tagging on capable hardware, zero-init
stack locals, and C bounds-safety annotations. Enable it for apps handling
sensitive data or embedding risky C and C++ — measure the performance impact and
ship it behind a release-candidate soak.

Pair it with: ATS on, sandbox and hardened runtime on macOS, App Attest for
abuse-prone endpoints, and current privacy manifests.

## App Store requirements and release ops

| Date | Requirement |
|---|---|
| 2026-01-31 | Updated age-rating questionnaire answered for every app |
| 2026-04-28 | Submissions built with the 26 SDK line (iOS, iPadOS, tvOS, watchOS, visionOS) |
| Ongoing | Privacy manifests and signature for listed third-party SDKs; accurate Privacy Nutrition Labels |
| Ongoing | Accessibility Nutrition Labels on product pages — audit before claiming support |

The date on which the 27 SDK becomes mandatory has not been announced. Verify it
on Apple's upcoming-requirements page rather than assuming a cadence.

Release discipline:

- TestFlight soak with MetricKit and crash triage before phased release; keep
  phased release on.
- Visual QA on every submission while the current design system settles — point
  releases have adjusted materials.
- macOS outside the App Store: Developer ID signing plus notarization
  (`notarytool`), staple the ticket, and test Gatekeeper on a clean machine.
- Raise deployment targets only with data. Gate newer API behind `if #available`
  and design real fallbacks, not feature holes.
- Xcode 27 supports running and debugging back to iOS 17, watchOS 10, tvOS 17,
  and visionOS 1 — but that is the tool's floor, not a reason to lower yours.
