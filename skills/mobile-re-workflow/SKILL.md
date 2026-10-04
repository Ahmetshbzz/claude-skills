---
name: mobile-re-workflow
description: Use when starting an APK or IPA assessment - apktool/jadx/Ghidra static review, secret and endpoint hunting, Frida/objection setup, target prioritization.
---

# Mobile Reverse Engineering Workflow

A systematic approach to a new APK or IPA.

## When to use
- A new mobile application enters assessment scope
- You are hunting hardcoded credentials, API keys, or secrets
- You are investigating business logic vulnerabilities
- You are setting up an environment to intercept network traffic
- You are configuring Frida or objection for dynamic analysis

## Return-on-effort order (look here first)
1. Hardcoded credentials (API key, JWT secret, AWS token)
2. Hidden API endpoints (admin panel, debug route)
3. Crypto flaws (hardcoded IV or key, weak algorithm)
4. Business logic (price manipulation, role bypass, IDOR)
5. Insecure storage (plaintext database, world-readable files)
6. Deep link and intent injection

## Do not stop at one artifact
- **Split APKs** — `base.apk` alone often shows no native code. Decode every split before concluding libraries are absent.
- **React Native** — the Java layer is a shell. The real logic is in the JS bundle or Hermes bytecode.
- **Static absence is not absence.** Finding no hardcoded secret statically says nothing about runtime; verify dynamically.

## References
- `references/overview.md` — phase order, toolchain, report checklist
- `references/patterns.md` — static analysis (APK/IPA/RN/Flutter), dynamic setup, objection commands, network interception, patch and repack
- `references/examples.md` — shell commands and Frida script examples
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
