# Platform capabilities (App Intents, widgets, background, StoreKit)

## Contents
- App Intents — the system integration layer
- App Intents additions
- WidgetKit and Live Activities
- Background execution
- AlarmKit
- StoreKit 2 and monetization
- Frameworks worth knowing

## App Intents — the system integration layer

One intents surface can feed Siri, Spotlight, Shortcuts, widgets, controls, the
Action button, and Apple Intelligence when the OS and product support it. Expose
only privacy-reviewed actions, and reauthorize at execution — discoverability is
not permission.

```swift
struct StartWorkoutIntent: AppIntent {
  static let title: LocalizedStringResource = "Start Workout"

  @Parameter(title: "Type") var type: WorkoutType        // AppEnum
  @Dependency var workoutStore: WorkoutStore

  func perform() async throws -> some IntentResult & ProvidesDialog {
    try await workoutStore.start(type)
    return .result(dialog: "Started \(type.displayName)")
  }
}
```

- `AppEntity` + `EntityQuery` for your nouns (searchable, resolvable);
  `AppEnum` for closed sets; `AppShortcutsProvider` for zero-setup phrases.
- Intents stay thin: resolve parameters, call the same domain services the UI
  uses, return a dialog or result. Never fork business logic into an intent.
- Donate and index entities consistently — Spotlight (`IndexedEntity`), Focus
  filters, and Siri all key off them.
- Authorization is rechecked **when the intent executes**, not when it is
  defined or discovered. An intent that reads private data must verify the
  current authorization state inside `perform()`.

## App Intents additions

| Feature | What it does |
|---|---|
| Interactive snippets (`SnippetIntent`) | Live, button-bearing SwiftUI snippet UI rendered in Spotlight, Siri, and Shortcuts results; buttons trigger further intents |
| Visual Intelligence integration (`IntentValueQuery`) | Return your entities for camera and screenshot visual search; entities need good `DisplayRepresentation` images |
| `@DeferredProperty` | Entity properties computed asynchronously only when the system needs them |
| Entity view annotations | Control how entities render inline in system UI |
| `UndoableIntent` | Intent participates in system undo |
| Assistant schemas (`@AssistantIntent`) | Conform to Apple-defined schema shapes for deeper Siri integration |
| Spotlight on macOS | Mac users run your actions from the keyboard — parameterized and chainable |

Priority order for a typical app: core CRUD intents and entities, then App
Shortcuts, then interactive snippets for the top one or two actions, then Visual
Intelligence if the content is visual.

## WidgetKit and Live Activities

- Architecture is unchanged: `TimelineProvider` plus SwiftUI views in a widget
  extension; interactivity through `Button(intent:)` / `Toggle(intent:)` — App
  Intents again.
- Widgets render on the glass home screen, where the system derives accented and
  tinted variants. Audit with `widgetRenderingMode` and ship semantic colors
  rather than baked-in backgrounds. Widgets also run on visionOS and CarPlay;
  existing iPhone widgets carry over, but verify layout.
- Push-updated widgets let APNs invalidate and reload widget timelines through
  widget push tokens — use them for server-driven data instead of guessing at
  timelines.
- Live Activities surface on macOS and CarPlay as well as iPhone, with the same
  ActivityKit API: `Activity.request`, push updates via the `liveactivity` APNs
  type, `staleDate`, and Dynamic Island presentations. Keep payloads tiny and end
  activities server-side promptly.
- watchOS relevance-based Smart Stack uses `RelevanceKit` clues (location,
  routine, time) to decide when your widget appears.

## Background execution

| API | Use |
|---|---|
| `BGAppRefreshTask` | Periodic small refresh; system-scheduled, no guarantees |
| `BGProcessingTask` | Long deferrable maintenance (cleanup, ML indexing) — overnight and charging |
| `BGContinuedProcessingTask` | User-initiated work that must finish after backgrounding (export, upload, render); shows system progress UI the user can cancel |
| Background `URLSession` | Transfers that survive suspension and relaunch |
| `ActivityKit` | User-visible ongoing state, not computation |

The `BGContinuedProcessingTask` contract matters: submit it while foregrounded
with clear user intent, register a launch handler, and **report real progress**
through `progress.totalUnitCount` / `completedUnitCount`. Stalled progress invites
termination by the system or the user. Handle expiration by checkpointing.

GPU work needs the Background GPU Access entitlement, `requiredResources = .gpu`,
and a check of `BGTaskScheduler.supportedResources` first — iPhone generally lacks
it while iPad and Mac-class devices vary. Wildcard identifier support exists for
dynamic task names via `BGTaskSchedulerPermittedIdentifiers`.

## AlarmKit

Real alarms and timers that break through silent mode and Focus, like the Clock
app:

- `AlarmManager` authorization, then schedule fixed or countdown alarms with an
  `AlarmPresentation` (title, buttons mapping to App Intents).
- Alarm UI appears on the lock screen and Dynamic Island; snooze and open-app
  actions are customizable.
- Use it only for genuinely time-critical user commitments — alarms, timers,
  medication. Notifications remain correct for everything else.

## StoreKit 2 and monetization

- Core loop: `Product.products(for:)` → `product.purchase()` → verify the
  `VerificationResult` → unlock → `Transaction.finish()`. Listen to
  `Transaction.updates` from launch to catch Ask to Buy, renewals, and refunds.
  Derive entitlement state from `Transaction.currentEntitlements`.
- UI: `StoreView`, `ProductView`, `SubscriptionStoreView`, plus
  `SubscriptionOfferView` for upgrade, downgrade, and crossgrade merchandising
  with `SubscriptionOfferViewStyle`, `SubscriptionOfferViewButtonKind`, and
  `subscriptionOfferViewDetailAction`. Offer codes extend to consumables and
  non-consumables.
- Server: the App Store Server API and JWS notifications V2 are the source of
  truth for subscriptions. Sign promotional-offer requests with the App Store
  Server Library. Original StoreKit and `verifyReceipt` are deprecated — migrate.
- Advanced Commerce API covers large and creator-driven catalogs.
- Test with StoreKit configuration files, then StoreKitTest under XCTest or Swift
  Testing, then sandbox, then TestFlight — in that order.

## Frameworks worth knowing

| Framework | Purpose |
|---|---|
| FoundationModels | On-device model access (see the dedicated file) |
| AlarmKit | Alarms and timers with system presentation |
| PaperKit | Drawing and markup canvas atop PencilKit and PDFKit |
| EnergyKit | Grid cleanliness and price forecasts to schedule energy-heavy work |
| WiFiAware | Peer-to-peer Wi-Fi pairing and transfer with nearby devices |
| PermissionKit | Child-account communication permission flows |
| GameSave | iCloud Drive game-save sync |
| GeoToolbox | Place descriptors from coordinates |
| IdentityDocumentServices | Digital ID presentment |
| RelevanceKit | watchOS widget relevance clues |
| Declared Age Range API | Privacy-preserving age-band signal |
| Call Translation API | Live-translated calls |
| Metal 4 | Current-generation GPU API with MetalFX upscaling |

Several of these are recent surfaces. Fetch current documentation before writing
code against any of them.
