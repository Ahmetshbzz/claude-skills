# SwiftUI (27 era)

## Contents
- State and data flow
- Navigation
- Modern API catalog
- Reorderable containers
- Documents
- Rich text editing
- WebView / WebPage
- Charts (incl. Chart3D)
- Animation
- Lists, scrolling, performance
- Common mistakes

## State and data flow

| Need | Tool |
|---|---|
| Local view state (value types) | `@State` |
| Owned reference model | `@State` holding an `@Observable` class |
| Model passed down | plain `let` property (observation is automatic) |
| Two-way binding into an `@Observable` | `@Bindable` |
| Dependency injection / app-wide services | `@Environment` + custom keys via `@Entry` |
| Cross-scene persisted scalar | `@AppStorage` / `@SceneStorage` |

```swift
@Observable
final class CartModel {
  var items: [CartItem] = []
  var total: Decimal { items.map(\.price).reduce(0, +) }
}

extension EnvironmentValues {
  @Entry var cart = CartModel()
}

struct CartBadge: View {
  @Environment(\.cart) private var cart
  var body: some View { Text("\(cart.items.count)") }   // re-renders only on items change
}
```

Observation tracks *accessed* properties — a body invalidates only for what it
reads. Don't memoize manually; keep views small instead. `ObservableObject` is
legacy: it invalidates on any `@Published` change and drags Combine along.

### `@State` is a macro now

`@State` became a Swift macro. It stops the wrapped value's initializer from
being evaluated repeatedly — a class stored in `@State` is now constructed once
for the view's lifetime rather than potentially on each re-evaluation.

Two source-breaking consequences to know about:

- A stored property declaring a default value **and** assigned in `init` no
  longer compiles. Remove the default from the declaration and assign only in
  `init`.
- The macro suppresses the compiler-synthesized `private init` that appears when
  all stored members are private. Code relying on that synthesized initializer
  will not compile.

Both are migrations, not runtime surprises — but they surface as build errors in
otherwise-unchanged code, so expect them when moving a project onto the 27 SDK.

## Navigation

- `NavigationStack(path:)` with a typed route enum is the default;
  `navigationDestination(for:)` maps routes to views. Serialize the path for
  state restoration.
- `NavigationSplitView` for iPad and Mac sidebar layouts. With iPadOS windowing,
  assume arbitrary window sizes.
- Present sheets and covers from optional state or an enum, not scattered
  booleans.
- `TabView` with `Tab` values; `Tab(role: .search)` gets the system search
  placement. `.tabBarMinimizeBehavior(.onScrollDown)` and
  `tabViewBottomAccessory { }` support the mini-player pattern.
- Deep links (`onOpenURL`) and App Intents both translate into route values — one
  navigation source of truth.

## Modern API catalog

Glass APIs are detailed in `liquid-glass-design.md`. The rest:

| API | Use |
|---|---|
| `toolbarOverflowMenu(content:)` | Overflow menu for toolbar items |
| `ToolbarItemVisibilityPriority` (`init(lowerThan:)`, `init(higherThan:)`) | Order toolbar item priority |
| `toolbarMinimizationBehavior(_:for:)`, `toolbarMinimizationRestoration(_:for:)` | Control how a toolbar minimizes and restores |
| `reorderContainer(for:…)` (4 overloads), `reorderable()`, `reorderable(collectionID:)` | Drag-to-reorder beyond `List` (below) |
| `swipeActionsContainer()` | Coordinate swipe-action dismissal across rows in a `ScrollView` or `LazyVStack` |
| `WritableDocument` / `ReadableDocument` | Document-based apps (below) |
| `NewDocumentButton`, `DocumentCreationSource` | Create-document affordances |
| `TextEditor(text: Binding<AttributedString>)` | Rich text editing (below) |
| `WebView` / `WebPage` (WebKit) | Native web content (below) |
| `Chart3D`, `SurfacePlot`, `chartZScale` | 3D charts (below) |
| `@Animatable` macro | Auto-synthesized `animatableData` (below) |
| `.backgroundExtensionEffect()` | Mirror and blur content into safe areas |
| `.scrollEdgeEffectStyle(.soft/.hard, for: .top)` | Glass edge treatment where content meets chrome |
| `ToolbarSpacer(.fixed/.flexible)` | Split toolbar items into separate glass groups |
| `.sharedBackgroundVisibility(.hidden)` on `ToolbarItem` | Detach an item from the shared glass background |
| `.navigationSubtitle("…")` | Subtitle under the navigation title |
| `.searchToolbarBehavior(.minimize)` | Collapse search into a toolbar button |
| `.listSectionIndexVisibility`, `.sectionIndexLabel("A")` | Section index control |
| `.asyncImageURLSession(_:)` | Supply a `URLSession` for `AsyncImage` |
| `Slider(value:in:neutralValue:)`, tick configuration | Sliders with ticks and a neutral point |

`ContentBuilder` is replacing the type-specific builders (`ViewBuilder`,
`ToolbarContentBuilder`, `CommandsBuilder`) as a unified content builder — visible
in signatures such as `Form/init(content:)`. Expect faster build times.

`AsyncImage` now uses HTTP caching protocols by default and respects server cache
headers. Combined with `.asyncImageURLSession(_:)`, this removes most hand-rolled
image-cache work for straightforward cases.

Anything from this table you have not used before: confirm the exact signature in
the local documentation before writing it into code.

## Reorderable containers

Reorder is no longer limited to `List`. Two halves work together: mark the
content reorderable, then define the container that scopes the gesture.

```swift
ScrollView {
  LazyVStack {
    ForEach(photos) { photo in
      PhotoView(photo: photo)
    }
    .reorderable()                                  // mark the content
  }
}
.reorderContainer(for: Photo.self) { difference in  // scope the container
  apply(difference: difference)
}
```

Verified signature for the single-collection case:

```swift
nonisolated func reorderContainer<Item>(
  for item: Item.Type,
  isEnabled: Bool = true,
  move: @escaping (ReorderDifference<Item.ID, ReorderableSingleCollectionIdentifier>) -> ()
) -> some View where Item: Identifiable, Item.ID: Sendable
```

Four overloads exist — pick by whether you have one collection or many, and
whether items carry a separate identifier:

| Overload | Use |
|---|---|
| `reorderContainer(for:isEnabled:move:)` | One collection |
| `reorderContainer(for:in:isEnabled:move:)` | Multiple collections, typed collection id |
| `reorderContainer(for:itemID:isEnabled:move:)` | One collection, explicit item key path |
| `reorderContainer(for:itemID:in:isEnabled:move:)` | Multiple collections plus item key path |

The documentation names `List`, stacks, grids, and custom layouts as the
containers. It does **not** claim watchOS support; verify before relying on it
there.

- `isEnabled:` disables the gesture — useful while a network sync is in flight.
- `reorderable(collectionID:)` instead of `reorderable()` when you move items
  *between* sections.
- `dropConfiguration(_:)` takes programmatic control of the drop indicator.
  Note that `DropConfiguration.init(operation:destination:)`, the initializer
  that targets a specific drop position, is **macOS-only** — so the snap-to-end
  technique is a macOS refinement even though the modifier itself is
  cross-platform.
- `View.swipeActionsContainer()` is unrelated to reorder but new in this cycle:
  it coordinates swipe-action dismissal and mutual exclusion across rows in a
  `ScrollView` or `LazyVStack`. Applying it to `List` is a no-op, since `List`
  already does this.

## Documents

Document-based apps gained a typed model: `WritableDocument` (with an associated
`Writer: DocumentWriter`) and `ReadableDocument` (associated
`Reader: DocumentReader`), each with its own `WriteConfiguration` /
`ReadConfiguration`. Pair with Foundation's `Subprogress` for asynchronous,
incremental disk I/O with progress reporting. `NewDocumentButton` and
`DocumentCreationSource` cover the creation affordances.

## Rich text editing

```swift
struct Editor: View {
  @State private var text = AttributedString()
  @State private var selection = AttributedTextSelection()

  var body: some View {
    TextEditor(text: $text, selection: $selection)
      .attributedTextFormattingDefinition(NoteFormatting())
  }
}
```

- `AttributedString` is the model — persist it (`Codable`) rather than
  round-tripping through HTML or Markdown.
- Constrain what users can produce with an `AttributedTextFormattingDefinition`;
  transform selection-aware edits through the selection value, not string
  indices.
- System formatting UI (bold, italic, lists) comes for free in `TextEditor`.
- Text with `.textSelection(.enabled)` now supports interactive selection with the
  system selection UI. Where you attached custom gestures, prefer
  `.highPriorityGesture()` so the new selection gestures take precedence.

## WebView / WebPage

```swift
@State private var page = WebPage()

var body: some View {
  WebView(page)
    .task { page.load(URLRequest(url: docsURL)) }
}
```

`WebPage` is `@Observable`: observe `url`, `title`, `estimatedProgress`,
`isLoading`; drive navigation (`load`, `reload`, `goBack`); run JavaScript with
`callJavaScript`. Use it for in-app content; use `SFSafariViewController` or
`Link` for general browsing. `WKWebView` remains for deep customization.

## Charts (incl. Chart3D)

- 2D Swift Charts are unchanged and remain the right choice for dashboards.
- `Chart3D` renders `PointMark` / `RuleMark`-style content plus
  `SurfacePlot { x, y in z }` for functions of two variables; control axes with
  the scale modifiers and camera via pose modifiers. Keep 3D for genuinely
  three-dimensional data — it is slower to read and to render.

## Animation

- The `@Animatable` macro synthesizes `animatableData` from stored properties on a
  `Shape` or `ViewModifier`, deleting the manual plumbing:

```swift
@Animatable
struct Gauge: Shape {
  var progress: Double            // animates automatically
  @AnimatableIgnored var tickCount: Int
  func path(in rect: CGRect) -> Path { … }
}
```

- Otherwise the standard toolkit: `withAnimation`, `PhaseAnimator`,
  `KeyframeAnimator`, `matchedGeometryEffect`, zoom transitions
  (`navigationTransition(.zoom)`), and `contentTransition`. Glass morphing lives
  in `liquid-glass-design.md`.
- Respect `accessibilityReduceMotion` and gate decorative motion.

## Lists, scrolling, performance

- `List` (collection-view backed, with cell reuse) beats `LazyVStack` for long
  content. Give rows **stable identity** — `id:` on real keys, never a `UUID()`
  created inside `body`.
- `LazyVStack` plus `ScrollView` for heterogeneous feeds.
- Keep `body` cheap: no formatters, decoding, or sorting inline — precompute in
  the model. Pass narrow data into rows so observation invalidates few views.
- `scrollTargetBehavior(.viewAligned)`, `scrollPosition(id:)`, and
  `onScrollGeometryChange` cover scroll mechanics.
- Profile with the Instruments **SwiftUI instrument**: "Update Groups" and the
  Cause & Effect graph show which state change invalidated which bodies. Chase
  long view-body updates and unnecessary updates before micro-optimizing.

## Common mistakes

| Mistake | Fix |
|---|---|
| `@State private var model = Model()` recreated by parent identity changes | Stable parent identity, or inject via `Environment` |
| Mutating `@Observable` state from `@concurrent` or actor code | Hop back: model methods are MainActor; pass values and mutate on main |
| `task {}` work re-triggered on every appearance | `task(id:)` keyed to inputs |
| Boolean-per-sheet presentation spaghetti | One enum-driven `sheet(item:)` |
| `GeometryReader` wrapping everything | `containerRelativeFrame`, layout protocol, alignment guides |
| Hand-rolled `Equatable` view wrappers everywhere | Fix the invalidation source via Observation granularity first |
| Custom bar backgrounds to "match the design" | Remove them; design for the system chrome |
| `@State` with both a default value and an `init` assignment | Keep one — the macro rejects the combination |
