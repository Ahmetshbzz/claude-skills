# Swift / iOS 26 / macOS 26 Research — Sources & Confidence

Evidence base for the `../../skills/swift/` skill. Compiled June 2026 (one week before WWDC26) from direct web research: swift.org release posts, Apple Developer documentation/news, WWDC25 session summaries, and cross-checked community deep-dives (SwiftLee, Donny Wals, Use Your Loaf, sebvidal.com, Hacking with Swift-ecosystem articles, dev.to WWDC25 series, GitHub reference repos: conorluddy/LiquidGlassReference, artemnovichkov/iOS-26-by-Examples).

## Method

- **Toolchain/version facts:** swift.org (6.2 and 6.3 release posts), xcodereleases.com-adjacent reporting, Apple release notes. Current state is past the assistant's training cutoff, so all version claims were verified online.
- **Platform APIs:** Apple Developer docs + WWDC25 session notes; community articles only where they agreed with at least one other source.
- **Best practices:** Apple HIG/adoption guides + convergent senior-community consensus (Observation over ObservableObject, MV(VM) pragmatism, glass-on-content prohibition). Opinion is presented as defaults, not facts.

## Confidence summary

**High confidence (multiple primary/convergent sources):**
- Versions: Swift 6.2 (Sept 2025, Xcode 26), Swift 6.3 (Mar 2026, Xcode 26.4), Swift 6.3.2 + Xcode 26.5 (May 2026); iOS/macOS 26.5 current, 26.6 beta; WWDC26 June 2026.
- App Store: 26 SDK mandate since 2026-04-28; age-rating questionnaire deadline 2026-01-31.
- Swift 6.2 concurrency: default actor isolation (SE-0466), nonisolated(nonsending) default (SE-0461), @concurrent, approachable-concurrency setting bundle, SwiftPM `.defaultIsolation(MainActor.self)`; InlineArray/Span; Observations; Subprocess; exit tests + attachments.
- Swift 6.3: improved concurrency diagnostics, @c attribute, module-name disambiguation, perf attributes, Swift Build preview, prebuilt swift-syntax, Android SDK, Swift Testing warning issues/cancellation/image attachments.
- Liquid Glass: glassEffect/Glass variants/GlassEffectContainer/glassEffectID, .glass/.glassProminent, UIGlassEffect + UIKit surface, NSGlassEffectView, UIDesignRequiresCompatibility temporary opt-out, Icon Composer, SF Symbols 7 (draw/variable draw/gradients).
- SwiftUI 26: rich TextEditor (AttributedString), WebView/WebPage, Chart3D/SurfacePlot, @Animatable, backgroundExtensionEffect, scrollEdgeEffectStyle, tabBarMinimizeBehavior, tabViewBottomAccessory, ToolbarSpacer; major List perf improvements; Instruments SwiftUI template.
- UIKit 26: UIScene lifecycle mandatory in the release after iOS 26; AppDelegate lifecycle deprecations; automatic observation tracking (updateProperties); UIRequiresFullScreen deprecated; iPadOS windowing + menu bar; detailed API list (sebvidal, cross-checked).
- SwiftData: class inheritance new in iOS 26.
- Foundation Models: framework shape (SystemLanguageModel availability, LanguageModelSession, @Generable/@Guide, streaming snapshots, Tool protocol, 4096-token context, prewarm, guardrail errors).
- App Intents 26: interactive snippets, Visual Intelligence, @DeferredProperty, Spotlight-on-Mac intents; Siri revamp shipped on App Intents around iOS 26.4.
- BGContinuedProcessingTask (+ GPU resource gating); widgets on visionOS/CarPlay; Live Activities on macOS; StoreKit SubscriptionOfferView; AlarmKit; SpeechAnalyzer/SpeechTranscriber; Xcode 26 intelligence (ChatGPT/Claude/local models, agentic in 26.3), #Playground, String Catalog symbols, Enhanced Security (PAC/EMTE); EnergyKit/PaperKit/WiFiAware/PermissionKit/GameSave/GeoToolbox/IdentityDocumentServices/RelevanceKit; macOS Tahoe last Intel release.

**Medium confidence (single source or summary-level; flagged "verify" in the skill where load-bearing):**
- Exact signatures of safeAreaBar, widget push-update API, several niche 26 modifiers (labelIconToTitleSpacing etc.).
- `UIObservationTrackingEnabled` back-deploy key name.
- ~13% battery-drain figure for glass (community measurement, not Apple).
- Some SE numbers beyond the headline 6.2 set.

**Known gaps (deliberate):**
- visionOS/watchOS/tvOS covered only at integration-point level.
- WWDC26 (days away at compile time) will supersede parts of this — the skill instructs checking for iOS 27 announcements.
