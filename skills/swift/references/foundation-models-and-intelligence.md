# Foundation Models and on-device intelligence

## Contents
- What it is, what it is not
- Availability gating
- Sessions and prompting
- Guided generation: @Generable / @Guide
- Streaming
- Tool calling
- Options, limits, errors
- Performance and UX patterns
- Adjacent intelligence APIs

## What it is, what it is not

`import FoundationModels` gives access to the Apple Intelligence foundation
models; `SystemLanguageModel` is the on-device text model. It is right-sized for
summarization, classification and tagging, extraction into typed structures, short
creative generation, query parsing, and tool-driven assistants over app data.

It is wrong for world knowledge, long documents in one shot, and heavy reasoning
or code generation. Route those to a server model, and say so in the design.

Requires Apple silicon with Apple Intelligence enabled. **Always design the
no-model fallback path** — a large fraction of devices will not have it.

## Availability gating

```swift
switch SystemLanguageModel.default.availability {
case .available: showAIFeatures()
case .unavailable(.appleIntelligenceNotEnabled): promptToEnable()
case .unavailable(.deviceNotEligible), .unavailable(.modelNotReady): hideAIFeatures()
@unknown default: hideAIFeatures()
}
```

Check at feature entry, not at app launch — availability changes with model
downloads and settings.

## Sessions and prompting

```swift
let session = LanguageModelSession(instructions: """
  You summarize workout notes. Be terse. Never invent data.
  """)
let answer = try await session.respond(to: userText)
```

- `LanguageModelSession` is stateful: it keeps a transcript (`session.transcript`)
  and multi-turn context. A new conversation means a new session.
- **Instructions** (developer voice) are separated from **prompts** (user content).
  Keep policy and format rules in instructions — that separation is the
  prompt-injection boundary. Never interpolate untrusted text into instructions.
- `session.isResponding` drives UI state; one request per session at a time.

## Guided generation: @Generable / @Guide

Constrained decoding into your own types — no JSON parsing, no malformed output:

```swift
@Generable
struct Itinerary {
  @Guide(description: "Trip title, max 6 words") var title: String
  @Guide(.count(3)) var stops: [Stop]
  var totalDays: Int
}

let itinerary = try await session.respond(
  to: "Plan a weekend in Kapadokya",
  generating: Itinerary.self
).content
```

- Every stored property is generated, so keep types minimal. Order properties so
  dependent fields come after their inputs — generation follows declaration order.
- Supported: `String`, `Int`, `Double`, `Bool`, arrays, nested `@Generable` types,
  and enums (`@Generable` enums make good classifiers).
- `@Guide` constraints (`description`, ranges, counts, `anyOf`) are enforced, not
  suggested.

## Streaming

```swift
for try await snapshot in session.streamResponse(to: prompt, generating: Itinerary.self) {
  render(snapshot)        // Itinerary.PartiallyGenerated — all fields Optional
}
```

Streaming yields progressively filled snapshots of the structure, not raw tokens.
Drive SwiftUI from the snapshot and animate field appearance rather than blocking
on the full result.

## Tool calling

```swift
struct FindStopsTool: Tool {
  let name = "findStops"
  let description = "Finds saved stops near a city from the user's database"

  @Generable struct Arguments { var city: String; var limit: Int }

  func call(arguments: Arguments) async throws -> ToolOutput {
    let stops = try await store.stops(near: arguments.city, limit: arguments.limit)
    return ToolOutput(stops.map(\.summary).joined(separator: "\n"))
  }
}

let session = LanguageModelSession(tools: [FindStopsTool()],
                                   instructions: "Use findStops for any location question.")
```

The model decides when to call; arguments are constrained-decoded into
`Arguments`. Tools are how the model reaches app data, the network, HealthKit, or
MapKit. Keep each tool single-purpose, validate its arguments like any external
input, and state in the instructions when tools should be used.

## Options, limits, errors

- `GenerationOptions(temperature:)`: low (around 0.1–0.3) for extraction and
  classification, higher (0.8+) for creative work. `maximumResponseTokens` caps
  runaway output.
- **Context window: 4096 tokens** per language model session, input and output
  combined. A token is roughly three to four characters of English. Chunk long
  inputs (summarize, then merge) and start a fresh session per document.
- Handle `LanguageModelSession.GenerationError`: `.exceededContextWindowSize`
  (shrink or chunk), `.guardrailViolation` (the safety system declined — show a
  neutral fallback, never retry in a loop), `.unsupportedLanguageOrLocale`. Wrap
  these in your own domain error; never surface raw errors.

## Performance and UX patterns

- Call `session.prewarm()` when the user plausibly approaches the feature (screen
  appear), not at launch.
- Stream anything user-visible. A spinner alone past about a second feels broken.
- Cache only when product semantics allow it, keyed by model, OS, locale, policy,
  and validated input. Define retention, invalidation, and deletion for sensitive
  data, and do not assume deterministic output.
- Persist outputs through SwiftData models kept separate from the `@Generable`
  structs, which stay transient DTOs.
- Label AI output in the UI and give users an edit or regenerate affordance. Test
  guardrail behavior with adversarial inputs before shipping.

## Adjacent intelligence APIs

| API | Use |
|---|---|
| `SpeechAnalyzer` / `SpeechTranscriber` | On-device long-form transcription; choose alongside `SFSpeechRecognizer` based on deployment floor and recognition requirements |
| Translation framework, Call Translation API | Inline and live translation, including calls |
| Visual Intelligence with App Intents | Your content surfacing in system visual search — see `platform-capabilities.md` |
| Writing Tools | Free in standard text views; `UITextView` / `NSTextView` need review for custom setups |
| Image Playground, Genmoji | System image-generation sheet; adaptive image glyphs in rich text |
| App Intents and Siri | Version-gated system action layer; verify the deployed OS and the public API contract before relying on it |
| MLX / Core ML | Bring-your-own-model on Apple silicon when Foundation Models is too small |
