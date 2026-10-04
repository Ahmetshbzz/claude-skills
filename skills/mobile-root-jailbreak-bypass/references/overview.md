# Mobile Root / Jailbreak Bypass — Overview

## Decision flow

```
Does the app open?
  |- No, "Device not secure" -> root or jailbreak detection is running
  |   |- Android: hook RootBeer / freeRASP / the custom check
  |   |- iOS: hook the Objective-C selector (isJailbroken, etc.)
  |
  |- Opens then closes quickly -> stealth detection
  |   -> spawn mode and early hooks are required
  |
  |- Play Integrity or App Attest failing -> server-side attestation
      -> a hook is not enough; Magisk DenyList plus Zygisk, and on iOS the
         device-side hook does not change the server's verdict
```

The second and third branches are different problems. Deciding which one you are in before writing hooks saves the day.

## Ready-made tooling

- **objection** — `android root disable`, `ios jailbreak disable`. Solves roughly 60%.
- **FridaBypassKit** (okankurtuluss) — universal bypass collection.
- **Frida-Multiple-Bypass** (fdciabdul) — SSL, root, emulator, and Frida detection in one script.
- **Magisk DenyList + Shamiko** (Zygisk) — Android root hiding.
- **roothide Dopamine** — iOS jailbreak hiding.

Treat third-party bypass collections as starting points: they are written against the versions current when they were published, and both the detection SDKs and the root-hiding tools move.

## Verification

The app reaching its main screen after the splash means the early check is bypassed. In a banking app, you must also reach a transaction screen — server-side re-checks often live there.

**The app opening is not proof.** Some apps open and silently serve decoy data, or fail an integrity check later and reject only the sensitive operation. Compare server-side responses between a clean device and the tampered one.

## Play Integrity (Android)

A client-side hook is not enough. Options:
1. Magisk + DenyList + Zygisk
2. A Play Integrity fix module (Zygisk)
3. Keybox-based approaches for `MEETS_STRONG_INTEGRITY` on Android 14+

## Apple App Attest (iOS)

A client bypass is insufficient — the assertion is verified on the server:
1. roothide Dopamine — hides the jailbreak from the application
2. Ready-made bypass tweaks
3. Per-app tweak loading control

If App Attest fails, ask whether the server accepts a fallback path at all. If it does not, there is no device-side answer.

## Common traps

1. **Early init detection** — spawn mode is mandatory (`-f package.name`).
2. **Multi-check strategy** — apps run 5 to 10 different checks; passing one and failing another still closes the app. Enumerate all of them.
3. **Native checks** — inside a `.so` or the Mach-O binary. Java and Objective-C hooks do not reach them; see `android-native-re` and `ios-re-workflow`.
4. **Obfuscation** — find the checks with `frida-trace -U -j '*!*check*'`.
5. **Timing checks** — if the app detects Frida's slowdown, try `--runtime=v8`.
6. **Jailbreak family mismatch** — a bypass written for Dopamine does not work on roothide, whose paths differ.
