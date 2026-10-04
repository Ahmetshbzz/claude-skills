---
name: android-native-re
description: Use when reversing native Android code - ARM64 ABI, JNI boundary, .so analysis in Ghidra or IDA, stripping, and OLLVM or string obfuscation.
---

# Android Native Reverse Engineering

The work that begins where the Kotlin/Java layer ends: finding the real decision inside a `.so`. Most security controls, critical cryptography, and bypass-resistant logic live there.

## When to use
- The Java layer shows nothing but a `native` declaration
- A critical control (integrity, key derivation, signature verification) is native
- Symbols are stripped and offsets must be derived
- Obfuscation (OLLVM, string encryption, dynamic loading) must be unravelled
- A native function must be hooked with Frida

## The core distinction
**A missing symbol is not missing information.** A stripped `.so` does not become unreadable; `JNI_OnLoad` and `RegisterNatives` are still there, and the registration table yields the function addresses. "It is stripped, I cannot do it" is not a result, it is the name of the next step.

## Order of work
1. `JNI_OnLoad` → `RegisterNatives` table → native method addresses (even when stripped).
2. Is there dynamic loading (a `System.loadLibrary` call, an encrypted `.so`, an in-memory `dlopen`)?
3. Is there string encryption — and if so, the decryption routine is the first target.
4. OLLVM traces — control flow flattening, bogus branches, instruction substitution.
5. Only then the business logic.

## References
- `references/native-analysis.md` — ARM64 ABI, the JNI boundary, symbol recovery, Ghidra/IDA workflow, offset derivation
- `references/obfuscation.md` — OLLVM passes, string encryption, dynamic loading, packers, and countermeasures
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
