---
name: swift
description: Use when building or reviewing production Swift apps and packages for Apple platforms.
---

# Swift / Apple platforms — senior engineer playbook

Build and review production Swift software for Apple platforms. This skill has two
layers, and they do different jobs:

**The `references/` files carry judgement** — architecture, state, concurrency
defaults, what to stop doing. Read the matching file before designing.

**The `scripts/apple_docs.py` tool carries facts** — signatures, availability
windows, exact API behavior. Query it instead of recalling. Apple's SDK surface
moves faster than any skill can track, and a wrong signature compiles into a
wrong program.

Never invent an API. If you are about to write an Apple-platform symbol whose
exact signature you have not verified in this session, run the search first.

## The docs-first rule

Before writing or asserting anything version-sensitive, query the local
documentation index:

```bash
python3 scripts/apple_docs.py search "<what you need>" [--framework <Name>] [--json]
```

- `search` returns full document text, including code examples, with a `uri` and
  match score per result. It reads Xcode's on-disk documentation index and runs
  offline.
- `python3 scripts/apple_docs.py frameworks` lists the ~395 frameworks present.
- `python3 scripts/apple_docs.py status` reports whether search is usable right
  now. **Run this first when a search fails** — it distinguishes "not approved",
  "Xcode unavailable", and "asset missing", which need different fixes.

Trigger the search when the task involves: a new or changed API, an availability
question, protocol conformance requirements, a macro's expansion rules, or an
error whose cause you are inferring. Do not trigger it for architecture
questions the `references/` files already answer.

### Dependency: Xcode must be open and approved

The tool drives Xcode's local MCP bridge. It requires Xcode running with an
approved workspace:

```bash
xcrun mcp-server open <path-to-project>   # approve the dialog in Xcode
```

Approval is granted **per process** and expires after **24 hours**. The tool
reports the specific failure and remedy rather than returning empty results, so a
failure never looks like "this API does not exist".

## Baseline snapshot (reverify before use)

Verified on this machine, 2026-09-17. Re-check before relying on any row.

| Thing | Value |
|---|---|
| Xcode | **27.0** (27A266a) installed |
| Swift | **6.4** (swiftlang-6.4.0.34.1) |
| OS / SDK line | macOS 27 SDK; iOS 27.0 simulator runtime installed |
| Documentation index | local asset, ~395 frameworks, offline |
| Deployment floor | typical minimum iOS 16/17; gate newer API with `@available` / `#available` |

Confirm the live values before giving version-sensitive advice:

```bash
xcodebuild -version && swift --version
xcrun simctl runtime list
```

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

For anything beyond these files, query `scripts/apple_docs.py` first, then
`developer.apple.com` for release notes and technotes. Prefer the local index and
official documentation over recall for anything version-specific. When a
reference file and the live documentation disagree, the live documentation wins —
and the reference file needs fixing.
