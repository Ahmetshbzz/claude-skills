---
name: mobile-root-jailbreak-bypass
description: Use when an app refuses to run on a rooted or jailbroken device - root or jailbreak detection, freeRASP, RootBeer, Play Integrity and App Attest failures.
---

# Mobile Root / Jailbreak Detection Bypass

Defeating RASP on banking, fintech, and enterprise applications: Frida hook patterns and the root-hiding chain.

## When to use
- You are seeing "Device not secure" or "Rooted device detected"
- The app closes during the splash screen (an early detection)
- Play Integrity or Apple App Attest attestation is failing
- The application must run on a rooted or jailbroken device

## Decision flow
- `objection android root disable` or `ios jailbreak disable` solves roughly 60%.
- Otherwise: Frida hooks for RootBeer / freeRASP.
- **Server-side attestation** (Play Integrity, App Attest) — Magisk DenyList plus Zygisk is required on Android, and on iOS the device-side hook does not change the server's verdict. Know which of the two you are facing before you spend the day on it.
- iOS: the jailbreak family determines the paths. roothide and Dopamine write to different locations, and a bypass written for one does not work on the other.

## Before you claim success
The app opening is not proof. Some apps open normally and silently serve decoy data or fail later. Compare server-side responses between a clean device and the tampered one, and re-test the paths you did not exercise.

## References
- `references/overview.md` — decision flow, identifying the detection type, ready-made tooling
- `references/patterns.md` — Android RootBeer, freeRASP, file and package checks, Play Integrity; iOS jailbreak detection, App Attest
- `references/examples.md` — Frida script examples, Magisk commands
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
