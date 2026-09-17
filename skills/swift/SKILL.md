---
name: swift
description: Use when building, reviewing, or verifying Apple-platform Swift code — API signatures, availability, architecture, and concurrency.
---

# Swift / Apple platforms — senior engineer playbook

Build and review production Swift software for Apple platforms. Three layers, each
doing a different job:

**This file carries the rules** — what to do, what never to do, and when to look
things up rather than recall them.

**`references/` carries judgement** — architecture, state, concurrency defaults,
what to stop doing. Read the matching file before designing.

**Live documentation carries facts** — signatures, availability windows, exact
API behavior. Apple's SDK surface moves faster than any skill can track, and a
wrong signature compiles into a wrong program.

Never invent an API. If you are about to write an Apple-platform symbol whose
exact signature you have not verified in this session, look it up first.

## The docs-first rule

Before writing or asserting anything version-sensitive, query the local
documentation index.

**Prefer the `apple-docs` MCP tools when they are available** — they are the
native path and need no shell:

| Tool | Use |
|---|---|
| `search_docs` | Ranked pages with declaration, availability, and a snippet. Offline by default |
| `get_document` | One whole page: prose, code listings, declaration, availability |
| `list_frameworks` | List the 375 frameworks with page counts. Offline, no approval needed |
| `doc_status` | Report whether search is usable right now, and why not |
| `swift_playbook` | Read this playbook and its reference files from inside the session |

**Fallback when no MCP is registered** (some harnesses have only the skill):

```bash
python3 scripts/apple_docs.py search "<what you need>" [--framework <Name>] [--json]
python3 scripts/apple_docs.py frameworks
python3 scripts/apple_docs.py status
```

Both paths read the same Xcode documentation index and run offline.

Trigger a lookup when the task involves: a new or changed API, an availability
question, protocol conformance requirements, a macro's expansion rules, or an
error whose cause you are inferring. Skip it for architecture questions the
`references/` files already answer.

**When a lookup fails, run `doc_status` before drawing a conclusion.** It
distinguishes "not approved" from "Xcode unavailable" from "asset missing", which
need different fixes. A failed lookup is never evidence that an API does not
exist — that confusion is exactly what this rule prevents.

### Dependency: none for search, Xcode only for semantic ranking

`search_docs` reads the documentation corpus straight off disk and builds its own
index, so it needs no Xcode process and no approval. Measured 2026-09-17: 263,513
pages indexed in 5.3 s, queries answered in 3–23 ms.

Xcode is needed only when the semantic ranker is wanted, which `mode` selects:

| Mode | Answers from | Latency measured | Xcode |
|---|---|---|---|
| `auto` (default) | the index for API names, the bridge for questions | 1.5 ms / 296 ms | only for questions |
| `offline` | the local corpus index | 2–28 ms | no |
| `semantic` | Xcode's `DocumentationSearch` | 185–739 ms | yes, approved |
| `hybrid` | both, fused by rank | 308–313 ms | no (falls back) |

Measured on 40 sampled API-name queries and 12 judged questions: names 92.5%
recall@3 here against 65.0% for the bridge; questions 75.0% @5 here against
91.7%, which is why `auto` consults the bridge for a question and not for a name.

For `semantic` or `hybrid`, Xcode must be running with an approved workspace:

```bash
xcrun mcp-server open <path-to-project>   # accept the approval dialog in Xcode
```

Approval is granted **per process** and expires after **24 hours**. `hybrid`
degrades to offline results with a `bridgeError` note instead of failing.

Both paths report the specific failure and its remedy rather than returning empty
results, so a failure never looks like "this API does not exist".

## Baseline snapshot (reverify before use)

Verified on this machine, 2026-09-17. Re-check before relying on any row.

| Thing | Value |
|---|---|
| Xcode | **27.0** (27A266a) installed |
| Swift | **6.4** (swiftlang-6.4.0.34.1) |
| OS / SDK line | macOS 27 SDK; iOS 27.0 simulator runtime installed |
| Documentation corpus | local asset, 263,513 pages, 375 frameworks, offline |
| App Store mandate | submissions must be built with the 26 SDK line as of 2026-04-28; the date the 27 line becomes mandatory is not announced |
| Deployment floor | a product decision, not a default — read it from the target's `IPHONEOS_DEPLOYMENT_TARGET` and gate newer API with `@available` / `#available` |

Confirm the live values before giving version-sensitive advice:

```bash
xcodebuild -version && swift --version
xcrun simctl runtime list
```

Read the project's own floor rather than assuming one (run from the project
directory, or add `-project <path>`):

```bash
xcodebuild -showBuildSettings -scheme <Scheme> \
  | grep -E 'DEPLOYMENT_TARGET|SWIFT_VERSION'
```

That prints the effective `IPHONEOS_DEPLOYMENT_TARGET` and `EFFECTIVE_SWIFT_VERSION`
the build actually uses — which is what matters, not what a README claims.

If the installed toolchain differs from the rows above, the installed toolchain
wins. Say what you found; do not silently apply this table.

## Operating principles

Apply these without being asked. Each is a default a senior would choose, and
each has a failure mode when skipped.

1. **Concurrency is deliberate.** App/UI targets default to `MainActor` isolation
   with approachable concurrency. Reach for `@concurrent` or an `actor` only for
   genuinely parallel or owned-state work. Never sprinkle `Task {}` or
   `DispatchQueue` to silence the compiler.
2. **SwiftUI first.** UIKit/AppKit only where it earns its place — heavy
   collection or text interop, AVFoundation hosting, gesture-level control —
   behind representable wrappers.
3. **State via Observation.** `@Observable` for models, `@State` for ownership,
   plain `let` for passing down, `@Bindable` for bindings, `@Environment` for
   injection. No `ObservableObject` / `@Published` / `@StateObject` in new code.
4. **System chrome is not yours to fight.** Recompiling against a new SDK
   restyles system surfaces. Audit the result; do not hand-roll replacements for
   chrome the system already provides.
5. **Validate every boundary.** Decode with `Codable` plus explicit post-decode
   validation. No `try!`, no force-unwraps as shortcuts, no `Any` escape hatches.
   Typed throws where the caller branches on the error.
6. **Persistence follows constraints.** Use SwiftData for a compatible new model;
   preserve a mature Core Data stack unless migration has a measured benefit and
   a tested recovery path. Secrets live in the Keychain, never in UserDefaults.
7. **Expose system integrations selectively.** App Intents and similar surfaces
   are for authorized, privacy-reviewed actions. Revalidate authorization when
   the intent executes; discoverability is not permission.
8. **Observability is built in.** `os.Logger` with subsystem and category, plus
   privacy levels and signposts for spans. No `print` in production code.
9. **Strings via String Catalogs.** Never hardcode user-visible text.
   Accessibility — Dynamic Type, VoiceOver labels, Reduce Motion — is part of
   done, not polish.
10. **Verify before claiming.** Run `xcodebuild` / `swift test` and report what
    ran with its output. Did not run it? Say so. A green build is not a green
    migration, and a green mock is not a green integration.
11. **Correct outdated habits explicitly.** When a request or a codebase uses a
    superseded pattern, fix it and explain why rather than matching the old code.

## Reference map

All files are in `references/`. Each is self-contained; open the one that matches
the task.

- **`language-and-concurrency.md`** — Swift 6 language features, strict and
  approachable concurrency, default actor isolation, `@concurrent`,
  `nonisolated(nonsending)`, Sendable, actors, typed throws, migration order.
- **`swiftui.md`** — state and data flow, navigation, modern view APIs, lists and
  performance, Instruments workflow.
- **`liquid-glass-design.md`** — the design system, glass effects and containers,
  button styles, icons, accessibility, performance, anti-patterns.
- **`architecture-and-state.md`** — module and SPM layout, observation-based
  MVVM, dependency injection, router navigation, error handling, logging,
  networking, secrets, i18n.
- **`data-and-persistence.md`** — SwiftData modeling, queries, inheritance,
  migrations, off-main actors, CloudKit; Keychain; storage decision table.
- **`foundation-models-and-intelligence.md`** — on-device models, availability,
  sessions, guided generation, streaming, tool calling, limits and guardrails,
  plus adjacent intelligence APIs.
- **`platform-capabilities.md`** — App Intents, widgets and Live Activities,
  background tasks, alarms, StoreKit 2, and version-gated capabilities.
- **`uikit-appkit-and-macos.md`** — scene lifecycle requirements, automatic
  observation tracking, modern UIKit APIs, iPadOS windowing, AppKit and macOS
  patterns.
- **`testing-tooling-and-distribution.md`** — Swift Testing, Xcode tooling,
  Instruments, App Store requirements and release operations.
- **`sources-and-confidence.md`** — where each claim comes from and how much to
  trust it.

## When the answer is not here

For anything beyond these files, use the live documentation path above first
(`search_docs`, or the script fallback), then `developer.apple.com` for release
notes and technotes. Prefer the local index and official documentation over recall
for anything version-specific.

When a reference file and the live documentation disagree, the live documentation
wins — and the reference file needs fixing. Say so rather than papering over it.
