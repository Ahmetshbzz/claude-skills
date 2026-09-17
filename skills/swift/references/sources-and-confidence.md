# Sources and confidence

Last primary-source review: 2026-09-17, on the machine this skill was built for.

## Two layers, two kinds of confidence

This skill answers from two places, and they carry different weight:

1. **`scripts/apple_docs.py`** — serves Xcode's on-disk documentation index. This
   is Apple's own documentation, so a claim backed by a `search` result is as
   current as the installed documentation asset. Trust it over anything written
   in the reference files.
2. **`references/*.md`** — judgement written by a human, with the SDK and OS
   versions noted at review time. Trust it for architecture and defaults; verify
   it for signatures and availability.

When the two disagree, the live documentation wins and the reference file is
wrong.

## Verified on this machine

Measured 2026-09-17, not recalled:

| Thing | Value | How it was read |
|---|---|---|
| Xcode | 27.0 (27A266a) | `xcodebuild -version` |
| Swift | 6.4 (swiftlang-6.4.0.34.1) | `swift --version` |
| Simulator runtime | iOS 27.0 (24A434), installed | `xcrun simctl runtime list` |
| Documentation index | ~395 frameworks, offline | `apple-docs frameworks` |
| Documentation asset | Build 10M13950, 1.6 GB on disk | asset manifest |

## Primary sources

- [Apple platform releases](https://developer.apple.com/news/releases/) — current
  OS and SDK releases.
- [Upcoming App Store requirements](https://developer.apple.com/news/upcoming-requirements/)
  — submission toolchain requirements.
- [Swift language guide](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/)
  — language semantics.
- [Swift concurrency](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/concurrency/)
  — tasks, actors, isolation, cancellation.
- [Adding tests in Xcode](https://developer.apple.com/documentation/xcode/adding-tests-to-your-xcode-project)
  — Swift Testing and XCTest roles.
- [UIKit scene lifecycle migration](https://developer.apple.com/documentation/technotes/tn3187-migrating-to-the-uikit-scene-based-life-cycle)
  — lifecycle requirements.
- [Giving external agents access to Xcode](https://developer.apple.com/documentation/xcode/giving-external-agents-access-to-xcode)
  — the MCP bridge this skill's tool uses.
- [Foundation Models context window](https://developer.apple.com/documentation/technotes/tn3193-managing-the-on-device-foundation-model-s-context-window)
  — versioned model limits.

## Confidence levels

- **High** — read from `apple_docs.py` output, or an API compiled and run on the
  exact Xcode/SDK/device/OS target.
- **Medium** — official documentation not yet exercised on required devices.
- **Low** — performance, availability, model determinism, or UI behavior inferred
  from a simulator or a single device.

Reverify on any Xcode/OS patch, deployment-target change, entitlement change,
privacy-policy change, hardware change, or App Store requirement change. The
baseline table in `SKILL.md` is a snapshot, not a contract.
