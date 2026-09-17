# Swift language and concurrency (6.0 → 6.4)

## Contents
- Version timeline
- The approachable-concurrency model
- Build settings: Xcode and SwiftPM
- Choosing isolation: decision guide
- Sendable, regions, isolated conformances
- Tasks, groups, AsyncSequence, Observations
- Synchronization without actors
- Typed throws, noncopyable types, InlineArray/Span
- Interop and platforms
- Migration order

## Version timeline

| Version | Ships with | Highlights |
|---|---|---|
| 6.0 (2024-09) | Xcode 16 | Swift 6 language mode (strict data-race safety), typed throws (SE-0413), `Synchronization` (`Mutex`, atomics), noncopyable generics, region-based isolation (SE-0414), 128-bit ints |
| 6.1 (2025-03) | Xcode 16.3 | Trailing commas everywhere, `nonisolated` on types and extensions to suppress global-actor inference, package traits |
| 6.2 (2025-09) | Xcode 26 | **Approachable concurrency**: default actor isolation (SE-0466), `nonisolated(nonsending)` by default (SE-0461), `@concurrent`; `InlineArray` (SE-0453), `Span` (SE-0447), opt-in strict memory safety, `Observations` (SE-0475), task naming (SE-0469), `weak let`, raw identifiers, `Subprocess`, typed NotificationCenter messages, Swift Testing exit tests and attachments, WebAssembly, Embedded Swift strings |
| 6.3 (2026-03) | Xcode 26.4 | Better concurrency diagnostics (fewer false positives), `@c` attribute to export Swift functions and enums to C, module-name disambiguation (`ModuleA::name`), performance attributes (`@specialize`, `@inline(always)`), Swift Build engine preview in SwiftPM, prebuilt swift-syntax for macros, `swift package show-traits`, Swift Testing warning issues and test cancellation, first official Swift SDK for Android |
| 6.4 | Xcode 27 | Installed on the reference machine alongside Xcode 27.0. Verify the specific language changes against swift.org for the exact release; do not assume 6.3's list still describes it. |

SE numbers beyond those listed: verify on swift.org/swift-evolution before
citing. The version-to-Xcode mapping for the newest release must be read from the
installed toolchain, not from this table.

## The approachable-concurrency model

Progressive disclosure: code is single-threaded (MainActor) until you deliberately
introduce parallelism.

- **Default actor isolation = MainActor** (per-module setting): unannotated code
  in that module is implicitly `@MainActor`. Right for app targets, UI frameworks,
  and scripts. Removes most `@MainActor` annotation noise and most main-thread-only
  crashes.
- **`nonisolated(nonsending)` by default** (upcoming feature
  `NonisolatedNonsendingByDefault`): a `nonisolated async func` runs on the
  **caller's** actor instead of hopping to the global executor. Calling it from
  MainActor stays on MainActor, with no Sendable churn for the arguments.
- **`@concurrent`**: explicit opt-in to run an async function on the global
  concurrent executor, off the caller's actor. In a MainActor-default module, the
  only ways work leaves the main actor are `@concurrent`, an `actor`, or an
  explicit `Task.detached`.

```swift
@Observable
final class ImportModel {          // implicitly @MainActor in an app module
  var progress = 0.0

  func importFile(_ url: URL) async throws {
    let parsed = try await Self.parse(url)   // hops off main, awaits result
    apply(parsed)                             // back on main automatically
  }

  @concurrent
  private static func parse(_ url: URL) async throws -> ParsedFile {
    // runs on the concurrent executor; must not touch MainActor state
    try ParsedFile(contentsOf: url)
  }
}
```

Behavior change to watch: pre-6.2 `nonisolated async` always left the actor;
under the new default it does not. When migrating code that relied on off-actor
execution — CPU-heavy work in particular — add `@concurrent` to preserve the old
behavior.

## Build settings: Xcode and SwiftPM

Xcode app templates set both of these:

- `SWIFT_DEFAULT_ACTOR_ISOLATION = MainActor` ("Default Actor Isolation")
- `SWIFT_APPROACHABLE_CONCURRENCY = YES` ("Approachable Concurrency", which
  bundles `NonisolatedNonsendingByDefault`, `InferIsolatedConformances`,
  `DisableOutwardActorInference`, `GlobalActorIsolatedTypesUsability`, and
  `InferSendableFromCaptures`)

SwiftPM (`// swift-tools-version: 6.2` or later):

```swift
.target(
  name: "Feature",
  swiftSettings: [
    .defaultIsolation(MainActor.self),                       // omit for libraries
    .enableUpcomingFeature("NonisolatedNonsendingByDefault"),
    .enableUpcomingFeature("InferIsolatedConformances"),
  ]
)
```

Recommendation: **apps and UI feature modules → MainActor default; reusable
libraries → `nonisolated` default** with explicit `@MainActor` where required, so
clients on any isolation can consume them. Known wart: `CodingKeys` and
`Bundle.module` can warn under a MainActor default — mark the enum `nonisolated`
as a workaround.

## Choosing isolation: decision guide

| Situation | Tool |
|---|---|
| UI state, view models, most app logic | MainActor (the default — do nothing) |
| CPU-bound work (parse, encode, image ops) | `@concurrent` function with value-typed in/out |
| Mutable state shared across tasks | `actor` owning that state |
| Tiny critical section, sync API required | `Mutex<State>` from Synchronization |
| Fire-and-forget from a sync context | `Task { }` (inherits actor) — rare; prefer structured |
| Truly independent root work | `Task.detached` — rarer still; justify it |

Don't create an actor per class "for safety" — actor hops serialize and slow you
down. State touched only on MainActor needs no actor at all.

## Sendable, regions, isolated conformances

- Region-based isolation (SE-0414) lets non-Sendable values cross isolation when
  the compiler proves the region is disconnected; `sending` parameters and results
  express the transfer of ownership.
- With `InferSendableFromCaptures`, closures capturing only Sendable values are
  Sendable automatically.
- **Isolated conformances** (SE-0470): a MainActor type can conform to a protocol
  *on MainActor*; with `InferIsolatedConformances` this is inferred. The
  conformance is usable only from that actor — generic code needing it elsewhere
  will error, which is the point.
- Mark intentionally thread-safe classes `@unchecked Sendable` only with a written
  invariant (what lock protects what) next to it.

## Tasks, groups, AsyncSequence, Observations

- Structured first: `async let` for a fixed fan-out, `withThrowingTaskGroup` for
  dynamic fan-out; cancellation flows down automatically. Check
  `Task.isCancelled` / `try Task.checkCancellation()` in loops.
- Name tasks for debugging: `Task(name: "sync-feed") { … }` — names appear in
  Instruments and the debugger.
- `Observations` turns `@Observable` mutations into an `AsyncSequence` of
  transactional snapshots:

```swift
let stream = Observations { model.score }   // emits on each change
for await score in stream { render(score) }
```

- Prefer `AsyncStream` / `AsyncThrowingStream` to bridge callbacks; never wrap
  async work in semaphores.

## Synchronization without actors

```swift
import Synchronization

final class Counter: Sendable {
  private let value = Mutex(0)
  func increment() -> Int { value.withLock { $0 += 1; return $0 } }
}
```

`Mutex`, atomics, actors, `NSLock`, and platform primitives have different
deployment, isolation, contention, and interop contracts. Prefer actors for owned
asynchronous state and a suitable lock or atomic for proven short synchronous
critical sections; benchmark hot paths and keep lock ordering explicit.

## Typed throws, noncopyable types, InlineArray/Span

- Typed throws: `func load() throws(LoadError) -> Data` — use when callers
  exhaustively branch, in embedded contexts, or in generic code propagating errors
  (`throws(E)` replaces `rethrows`). Keep `any Error` for public API that will grow
  cases.
- Noncopyable (`~Copyable`) types model unique ownership (file handles, tokens);
  `consuming` and `borrowing` parameters control transfer. Generics support
  `~Copyable`.
- `InlineArray<N, T>` is fixed-size, stack-allocated storage; `Span`, `RawSpan`,
  and `MutableSpan` are safe, non-escaping views over contiguous memory that
  replace most `withUnsafeBufferPointer` dances. Both are for hot paths and
  embedded work, not everyday app code.
- Opt-in strict memory safety mode (`-strict-memory-safety`) flags every unsafe
  construct for audit-heavy codebases.

## Interop and platforms

- C and Objective-C: import via clang modules. The `@c` attribute exports Swift
  functions and enums into the generated header, replacing ad-hoc `@_cdecl`.
- C++ interop is mature for value types and containers; annotate C++ headers for
  safe `Span`-based views.
- Swift on server (Linux), WebAssembly, the official Android SDK, and Embedded
  Swift share the same language mode. Foundation availability varies — prefer
  swift-foundation-supported API.

## Migration order (existing app → current model)

1. Update to the current toolchain; build clean in Swift 5 mode.
2. Enable upcoming features one at a time (`NonisolatedNonsendingByDefault` last)
   and fix warnings per feature. Migration tooling can auto-apply mechanical
   fixes — review every change.
3. Flip Default Actor Isolation to MainActor for app targets and delete
   now-redundant `@MainActor` annotations.
4. Audit `nonisolated async` functions that needed off-actor behavior → add
   `@concurrent`.
5. Switch to Swift 6 language mode; treat remaining warnings as design feedback
   about shared mutable state rather than as annotation targets.

