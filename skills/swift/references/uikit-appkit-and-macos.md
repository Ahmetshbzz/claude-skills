# UIKit, AppKit and the Mac (27 era)

## Contents
- UIScene mandate and migration
- Automatic observation tracking in UIKit
- Modern UIKit APIs
- UIKit deprecations
- iPadOS windowing
- AppKit / macOS 27
- macOS app patterns (SwiftUI scenes)
- Choosing UIKit/AppKit vs SwiftUI

## UIScene mandate and migration

This is no longer a warning. Per Apple's documentation: apps built with the
current SDK **must** adopt the scene-based life cycle or they **fail to launch**
on iOS 27, iPadOS 27, Mac Catalyst 27, tvOS 27, and visionOS 27.

The escalation path is worth knowing: a log message began in 18.4, became an
explicit "will soon be required" warning, and is now a hard launch failure. If
your app delegates connection without adopting scenes, it will not start.

Migration (TN3187):

1. Info.plist: add `UIApplicationSceneManifest` with `UISceneConfigurations` and
   your `UIWindowSceneDelegate` class. A manifest without configurations, or
   lacking `application(_:configurationForConnecting:options:)` on the app
   delegate, is not enough.
2. Move lifecycle code: `applicationDidBecomeActive` → `sceneDidBecomeActive`,
   `willResignActive` → `sceneWillResignActive`, URL and user-activity handling
   → `scene(_:openURLContexts:)` / `scene(_:continue:)`.
3. Window creation: `UIWindow(windowScene:)` inside
   `scene(_:willConnectTo:options:)`. `UIWindow(frame:)` is deprecated.
4. AppDelegate keeps launch-once setup, push registration callbacks, and
   background `URLSession` events.

Once scenes are adopted, `UIApplicationDelegate` lifecycle methods stop being
called even if they remain in the file. For aggregate state use notifications
such as `UIApplication.willEnterForegroundNotification`.

SwiftUI-lifecycle apps (`@main App`) are unaffected.

**Launch screen is a submission gate.** Apps built with the 27 SDK must declare a
launch screen — one of `UILaunchStoryboardName`, `UILaunchStoryboards`,
`UILaunchScreen`, or `UILaunchScreens`. Missing it means App Store rejection.
This is a distinct requirement from the scene mandate; satisfy both.

## Automatic observation tracking in UIKit

UIKit observes `@Observable` models in key update methods, so Combine bridges and
manual KVO wiring largely disappear:

```swift
@Observable final class StatusModel { var text = ""; var isLoading = false }

final class StatusView: UIView {
  let model: StatusModel
  override func updateProperties() {        // re-runs when read properties change
    super.updateProperties()
    label.text = model.text
    spinner.isHidden = !model.isLoading
  }
}
```

`updateProperties()` sits before `layoutSubviews` in the update cycle; invalidate
manually with `setNeedsUpdateProperties()`. Tracking also works in
`viewWillLayoutSubviews` / `layoutSubviews`.

## Modern UIKit APIs

Glass APIs (`UIGlassEffect`, glass button configurations, `UIBarButtonItem`
grouping, scroll edge effects, `UITabAccessory`, `tabBarMinimizeBehavior`,
`UICornerConfiguration`, `UIBackgroundExtensionView`) live in
`liquid-glass-design.md`.

| API | Use |
|---|---|
| `UIScene.extendStateRestoration` / `completeStateRestoration` | Extend state restoration across background-to-foreground transitions |
| `UISceneAccessory`, `UISceneAccessoryRegistration`, `registerSceneAccessory(_:)` | Register external non-interactive displays explicitly. **Behavior change:** in 27 the `windowExternalDisplayNonInteractive` scene no longer connects automatically |
| `UIWindowScene.closureConfirmation` (`UISceneClosureConfirmation`) | Confirm before a scene closes |
| `UINavigationItem.subtitle` / `largeSubtitle` / `attributedTitle` | Native subtitles in navigation bars |
| `UISplitViewController` inspector column | Inspector panes like Mac apps |
| `UITextView` / `UITextField`.`selectedRanges: [NSRange]` | Multi-range selection; single `selectedRange` is superseded |
| `UISlider.sliderStyle = .thumbless`, `TrackConfiguration(numberOfTicks:neutralValue:)` | Modern slider variants |
| HDR `UIColor(…, exposure:)`, `hdrHeadroomUsageLimit` trait | HDR-aware color |
| `UIImage.SymbolConfiguration(colorRenderingMode: .gradient)` | Symbol gradient rendering |
| `UIMainMenuSystem.shared.setBuildConfiguration` | iPad menu bar construction |

### Adaptivity

iPhone apps are now fully resizable, and an iPhone app on iPad behaves like a
fully resizable iPad app. Stop treating `UIScreen.bounds` as the window size —
build with size classes and container-relative layout everywhere.

## UIKit deprecations

| Deprecated | Replacement |
|---|---|
| AppDelegate lifecycle methods | Scene delegate equivalents |
| `UIWindow(frame:)` | `UIWindow(windowScene:)` |
| `UIRequiresFullScreen` | Resizable scenes |
| `UIBarButtonItem.style = .done` | `.prominent` |
| `UISearchBarPlacement.inline` | `.integrated` |
| `selectedRange` single-range APIs | `selectedRanges` |
| `UIAccessibility.buttonShapesEnabled` | `AccessibilitySettings.showBordersEnabled` |

## iPadOS windowing

- Apps are freely resizable windows with Mac-style window controls and a **menu
  bar**; `UIRequiresFullScreen` is dead.
- Consequences: size-class-driven layout everywhere; support multiple scenes
  where multitasking makes sense; build a real menu (`UIMenuBuilder` or SwiftUI
  `.commands`) that keyboard-first users actually see.
- Window management is faster and multitasking more flexible than the previous
  cycle; verify behavior on device rather than assuming the Simulator matches.

## AppKit / macOS 27

Verified against the macOS 27 release notes:

- **`NSRefreshController`** — pull-to-refresh for `NSScrollView`. Attach via
  `NSScrollView.refreshController`; drive with target/action and
  `beginRefreshing()` / `endRefreshing()`.
- **`NSTextSelectionManager`** — gives any `NSView` the standard text-selection
  interactions (click, drag, shift-click, word/line/paragraph selection). The new
  `NSTextView` uses it; subclasses overriding `mouseDown:` keep working through a
  binary-compatible fallback.
- **Control events** — `NSControl` gains `addTarget(_:action:for:)` /
  `removeTarget(_:action:for:)` with `NSControl.Events`, bringing UIKit-like
  target-action control events to AppKit.
- **Menu imagery rollback** — macOS 27 shows fewer menu item images by default;
  opt in per item with `NSMenuItem.preferredImageVisibility`.
- `NSToolbarItemGroup.role` / `NSToolbarItemGroupRole`, `NSSegmentedControl.role`
  with `NSSegmentedControlRole` (the `tabs` role is announced as tabs by
  VoiceOver).
- `NSWindow.autorecalculatesKeyViewLoop` recomputes the key view loop as views
  come and go.
- `NSTitlebarAccessoryViewController` can draw outside its bounds by default for
  shadow and interactive glass effects.
- `NSApplication.presentationOptions` gains `.disableScreenCornerInteractions`.
- `NSGestureRecognizer.cancellableByScrollGesture`,
  `NSView.exclusiveGestureBehavior`, plus the `NSCrashOnStuckGestureTimeout` and
  `NSGestureRecognizerCrashOnMissingOverrides` debug defaults.
- `NSGestureRecognizer.locationInView:` now returns `NSZeroPoint` for touch-driven
  gestures — override it if you relied on the old behavior.

Liquid Glass in AppKit: `NSGlassEffectView` plus `NSGlassEffectContainerView`. The
window's menu bar is transparent, so full-height sidebars with
`NSSplitViewController` look native. Spotlight runs App Intents on macOS —
parameterized actions from the keyboard — so expose intents on the Mac target
too.

## macOS app patterns (SwiftUI scenes)

```swift
@main struct StudioApp: App {
  var body: some Scene {
    WindowGroup { ContentView() }
      .commands { StudioCommands() }                 // menu bar
    Settings { SettingsView() }                      // ⌘, window
    MenuBarExtra("Studio", systemImage: "waveform") { StatusMenu() }
    Window("Inspector", id: "inspector") { InspectorView() }
  }
}
```

- Respect Mac conventions: menu items with shortcuts for every action, multiple
  windows, drag and drop, toolbar customization, and `Settings` rather than an
  in-window preferences pane.
- Distribution outside the App Store needs Developer ID signing and
  **notarization**; sandbox and hardened runtime stay on unless there is a
  documented reason.
- Mac Catalyst is maintenance-mode thinking. For new work prefer multiplatform
  SwiftUI or native AppKit.

## Choosing UIKit/AppKit vs SwiftUI

SwiftUI is the default. Drop to UIKit or AppKit deliberately for massive
collection views with custom layout and prefetch tuning, TextKit-level editing,
camera and AV pipelines, or platform chrome SwiftUI does not expose. Wrap with
`UIViewRepresentable` / `NSViewRepresentable`, keep the boundary thin, and keep
state flowing one way — an observable model in, delegate callbacks out through a
`Coordinator`.
