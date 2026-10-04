---
name: rasp-and-tamper-detection
description: Use when working on RASP, app shielding, or runtime tamper detection - hook, debugger, emulator, root, jailbreak, integrity or repackaging checks.
---

# RASP and Runtime Tamper Detection

Both sides of app-internal protection: measuring and bypassing an existing control, and building and hardening one. Not a checklist — for each control, how it works, how it is detected, how it is bypassed, and how it is strengthened.

## When to use
- An app ships RASP or shielding and it crashes, hangs, or misbehaves
- You need to measure whether a control actually works
- You are designing a new RASP control or hardening an existing one
- Hook, debugger, or tamper detection is producing false positives
- You are working out what a commercial SDK (Talsec, DexGuard, Promon, Zimperium, Appdome) is doing

## The core distinction
When the device owner is the adversary, **every client-side control is bypassable.** The value of RASP is not making bypass impossible: it is raising cost, measuring which devices are tampered with, and producing a signal for a server-side decision. A client-side control with no server-side verification is not a security control, only a delay.

Every control therefore has three measures: **bypass cost**, **false positive rate**, and **whether the signal reaches the server**. A control with none of the three measured does not go in the report.

## References
- `references/detection-catalog.md` — control categories, Android and iOS API and path mappings, MASTG test IDs
- `references/bypass-and-testing.md` — how to test and bypass each control, measurement criteria, evidence standard
- `references/build-side.md` — building controls, obfuscation, false positive management, server-side attestation
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
