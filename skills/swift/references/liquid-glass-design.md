# Liquid Glass design system (iOS 27 / macOS 27)

## Contents
- Mental model and rules
- SwiftUI API
- Morphing
- Buttons, toolbars, tabs, search
- UIKit and AppKit equivalents
- App icons and SF Symbols 8
- Accessibility
- Performance
- Compatibility and opt-out
- Anti-patterns

## Mental model and rules

Liquid Glass is a dynamic material for the **floating functional layer** (bars,
toolbars, floating controls) that refracts the content beneath it. The system
applies it to standard chrome automatically once you build against the current
SDK.

Rules a senior enforces:

1. **Content never gets glass.** Glass is for controls and navigation floating
   above content; lists, cards, and text sit at the base layer.
2. **Glass cannot sample glass.** Never stack glass on glass; nearby glass
   elements must share one `GlassEffectContainer`.
3. **Recompile first, customize second.** Audit what the system restyled for
   free — nav bars, tab bars, sheets, alerts, menus — and delete custom
   backgrounds that fight it.
4. **Tint is semantics**, not decoration: one prominent tinted action per
   cluster.
5. **Use it sparingly.** A screen of glass has no hierarchy left to express.

## SwiftUI API

Signature verified against the local index, 2026-09-17:

```swift
nonisolated func glassEffect(
  _ glass: Glass = .regular,
  in shape: some Shape = DefaultGlassEffectShape()
) -> some View
```

```swift
Image(systemName: "plus")
  .padding()
  .glassEffect()                                     // .regular, default shape

Text("Play")
  .glassEffect(.regular.tint(.green).interactive())   // tinted + touch-reactive
  .glassEffect(.clear, in: .rect(cornerRadius: 16))   // over media-rich content
```

- `Glass` variants: `.regular` (adaptive default), `.clear` (more transparent,
  for media backdrops), `.identity` (disable without layout shift, for
  conditional paths).
- `.interactive()` adds press scale and shimmer.
- The shape parameter takes any `Shape`; the default is a capsule-like shape.

## Morphing

Elements morph — merge and split like liquid — when they share a container and
animate between states:

```swift
@Namespace private var ns

GlassEffectContainer(spacing: 40) {
  HStack(spacing: 40) {
    if expanded {
      ForEach(tools) { tool in
        ToolButton(tool)
          .glassEffect()
          .glassEffectID(tool.id, in: ns)
      }
    }
    Button { withAnimation { expanded.toggle() } } label: { Image(systemName: "plus") }
      .buttonStyle(.glass)
      .glassEffectID("trigger", in: ns)
  }
}
```

Container `spacing` controls the distance at which shapes begin blending. IDs
must be stable across the transition.

## Buttons, toolbars, tabs, search

- `buttonStyle(.glass)` for secondary actions, `.glassProminent` for the primary
  one. Known artifact: `.glassProminent` on circular shapes may need an explicit
  `.clipShape(Circle())`.
- Toolbars group items onto shared glass automatically. Split groups with
  `ToolbarSpacer(.fixed)`; pull an item out of the shared background with
  `.sharedBackgroundVisibility(.hidden)`; tint one call to action.
- 27-era toolbar changes: `toolbarOverflowMenu(content:)` for the overflow menu,
  `ToolbarItemVisibilityPriority` for ordering, and
  `toolbarMinimizationBehavior(_:for:)` / `toolbarMinimizationRestoration(_:for:)`
  to control how a toolbar minimizes. Verify each signature before use.
- Tab bars: `.tabBarMinimizeBehavior(.onScrollDown)`;
  `tabViewBottomAccessory { MiniPlayer() }` floats above the tab bar and inherits
  glass.
- Scroll edges: where content scrolls under chrome, choose
  `.scrollEdgeEffectStyle(.soft)` (default blur) or `.hard` (sharp divider, for
  dense or tabular UIs).
- Sheets: partial detents are glassy; remove custom sheet backgrounds. Search:
  standard `searchable` placements get glass treatment.

## UIKit and AppKit equivalents

UIKit:

```swift
let glass = UIGlassEffect(style: .regular)      // also .clear
glass.isInteractive = true
let view = UIVisualEffectView(effect: glass)
```

- `UIButton.Configuration`: `.glass()`, `.prominentGlass()`, `.clearGlass()`,
  `.prominentClearGlass()`.
- `UIBarButtonItem`: `sharesBackground`, `hidesSharedBackground`,
  `style = .prominent` (`.done` is deprecated), `badge`, `identifier`.
- `UIScrollView`: per-edge `UIScrollEdgeEffect` with `.soft` / `.hard`.
- `UITabBarController.tabBarMinimizeBehavior`, `bottomAccessory = UITabAccessory(contentView:)`.
- `UICornerConfiguration` / `UICornerRadius.containerConcentric` keep corners
  concentric with device and container curves.
- `UIBackgroundExtensionView` mirrors `backgroundExtensionEffect`.

AppKit (macOS 27): `NSGlassEffectView` — set `contentView`, `cornerRadius`,
`tintColor`; group with `NSGlassEffectContainerView`, whose own documentation
notes it reduces render passes for many similar glass views. Standard toolbars,
sidebars, and sheets restyle on rebuild.

## App icons and SF Symbols

- **Icon Composer** builds layered `.icon` files: one source renders default,
  dark, clear, and tinted variants across platforms, with the system applying
  glass depth and specular response. Keep flat fallback assets only for older OS
  targets.
- **SF Symbols** ships new symbols each cycle that are available only on the
  matching OS. Prefer symbols over custom vector buttons — you inherit
  animation, gradients, and variable rendering for free. Gate newer symbols with
  availability checks when your deployment floor is lower.

## Accessibility

The system handles Reduce Transparency (glass becomes frosted), Increase
Contrast (borders), and Reduce Motion (no morph) automatically — **if** you used
real glass APIs rather than faking it with materials and blur. Test all three
settings plus the user tint modes. Never override the user's setting; if your UI
breaks with Reduce Transparency on, it was decoration, not chrome.

## Performance

Glass costs GPU time. Expect measurable battery impact on flagship hardware and
visible lag on older devices. Budget the number of glass elements per screen,
profile with Instruments (GPU plus Hangs), and always judge on hardware — the
Simulator does not render specular or motion response faithfully.

## Compatibility and opt-out

- `UIDesignRequiresCompatibility` is **effectively dead**. The documentation
  states the system ignores the key when you build for iOS 27, iPadOS 27, Mac
  Catalyst 27, macOS 27, or tvOS 27 and later. It remains documented as a
  temporary review aid for earlier SDK levels only. Ship the current design; do
  not plan around the opt-out.
- On older OS targets the glass APIs are availability-gated; design so the
  fallback path is the plain pre-glass look rather than a hand-built imitation.

## Anti-patterns

| Anti-pattern | Why it fails |
|---|---|
| Glass on content cards or rows | Destroys hierarchy; content must stay at the base layer |
| Two glass views overlapping without a container | Sampling artifacts; merge into `GlassEffectContainer` |
| Re-adding opaque custom bar backgrounds | Kills system adaptivity, scroll-edge behavior, and accessibility modes |
| Tinting every button | Tint loses meaning; one prominent action per cluster |
| `.ultraThinMaterial` as hand-rolled "glass" | No refraction, no accessibility adaptation — use the real APIs |
| Designing only on Simulator | Specular and motion response are wrong; judge on device |
