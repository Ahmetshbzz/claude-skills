---
name: frida-hooking-patterns
description: Use when instrumenting a running Android or iOS app with Frida - method replacement, class enumeration, argument modification, memory scan, anti-debug bypass.
---

# Frida Hooking Patterns

Instrumentation reference card for Android, iOS, and native code. Written against the Frida 17 API — see the migration section first, because most scripts found online are written for 16 and will throw `TypeError: not a function`.

## When to use
- A method's return value must be changed at runtime
- Encrypted input or output must be captured
- An anti-debug or anti-Frida mechanism must be bypassed
- A class or method must be discovered when its name is unknown
- A native library must be hooked by symbol or by offset

## Frida 17 broke the static Module API

Frida 17.0.0 (17 May 2025) removed these static methods: `Module.findExportByName`, `Module.getExportByName`, `Module.findSymbolByName`, `Module.getSymbolByName`, `Module.findBaseAddress`, `Module.getBaseAddress`, `Module.ensureInitialized`. Scripts written for 16 fail immediately.

| Frida ≤ 16 | Frida 17+ |
|---|---|
| `Module.findExportByName('libssl.so', 'SSL_get_verify_result')` | `Process.getModuleByName('libssl.so').findExportByName('SSL_get_verify_result')` |
| `Module.getExportByName('libc.so', 'open')` | `Process.getModuleByName('libc.so').getExportByName('open')` |
| `Module.findExportByName(null, 'open')` | `Module.findGlobalExportByName('open')` |
| `Module.getExportByName(null, 'open')` | `Module.getGlobalExportByName('open')` |
| `Module.findBaseAddress('libfoo.so')` | `Process.getModuleByName('libfoo.so').base` |

The `find*` family returns `null` on failure; the `get*` family throws. Also since 17.0.0 the runtime bridges (`frida-java-bridge`, `frida-objc-bridge`, `frida-swift-bridge`) are no longer bundled with GumJS: the CLI and `frida-trace` include them, but a `frida-compile` agent must import them explicitly.

Host `frida --version` and the device `frida-server` version must match exactly, or you get `unable to communicate with remote frida-server`.

## Platform starting points
- Android Java/Kotlin: inside a `Java.perform()` block
- iOS Objective-C: `ObjC.classes` plus `Interceptor.attach()`
- Native C/C++: module-scoped export lookup plus `Interceptor.attach`/`replace()`

## References
- `references/overview.md` — core commands, platform differences, spawn versus attach
- `references/patterns.md` — Android Java hooks, iOS Objective-C hooks, native hooks, anti-debug bypass
- `references/examples.md` — method replace, constructor hook, class enumeration, stack trace, memory scan
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
