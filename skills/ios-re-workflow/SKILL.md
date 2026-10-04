---
name: ios-re-workflow
description: Use when analysing an iOS app - Mach-O and dyld shared cache, Swift and Objective-C symbols, decryption, Frida hooking, jailbreak setup.
---

# iOS Reverse Engineering Workflow

End-to-end analysis of an iOS binary: from an encrypted App Store package to recovered symbols, and from there to runtime hooks.

## When to use
- Statically analysing an IPA
- Recovering Swift or Objective-C symbols
- Observing runtime behaviour with Frida
- Setting up a jailbreak environment, or working out which one you are on
- Understanding the iOS side of jailbreak or root detection

## Fix the version axis first
Apple moved to year-based versioning in 2025: iOS 26 (15 September 2025), iOS 27 (14 September 2026). Today **iOS 27 is the current line and 26.x is the previous one.** Which versions a toolchain supports shifts along this axis, so every report states the target's real version — it is never assumed.

## The core distinctions
- **Symbol recovery is not reverse engineering.** Finding a symbol is the start; understanding behaviour is separate work. A report that is an `nm` dump is not analysis.
- **Swift is not Objective-C.** Swift methods are not visible to the Objective-C runtime by default. Without `@objc`/`@objcMembers` they cannot be found through `ObjC.classes`; you go through symbols or offsets.
- **An encrypted binary cannot be read.** App Store binaries are FairPlay encrypted; `__TEXT` arrives encrypted and `otool` produces meaningless output. Decrypt first.

## References
- `references/binary-and-static.md` — Mach-O structure, decryption, symbol recovery, Swift and Objective-C toolchain
- `references/runtime-and-hooking.md` — hooking Objective-C and Swift with Frida, entry points, debugging
- `references/jailbreak-environment.md` — jailbreak options, path differences, detection and its counterpart
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
