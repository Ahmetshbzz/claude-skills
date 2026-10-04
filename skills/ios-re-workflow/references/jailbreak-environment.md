# Jailbreak Environment

## Options and where they diverge

| Tool | Scope | Notes |
|---|---|---|
| **palera1n** | checkm8-based, A11 and older hardware; semi-tethered | A hardware bug; it does not work on newer devices. Verify the supported version range on the project page. |
| **Dopamine** | ellekit-based, rootless | Verify the supported version range on the project page; it changes. |
| **roothide Bootstrap** | iOS 15.0–17.0, A8–A17 Pro and M1/M2 | Path-concealment oriented; its filesystem layout **differs** from classic jailbreaks. |

Sources: [palera1n](https://palera1n.com/), [Dopamine](https://ellekit.space/dopamine/), [roothide Bootstrap](https://github.com/roothide/Bootstrap). Supported ranges change frequently on all three — **do not treat the ranges in this file as fixed, verify on the project page.**

## The path difference — the most common mistake

Classic (rootful) jailbreaks write into the root filesystem: `/Applications/Cydia.app`, `/usr/bin/ssh`, `/etc/apt`.

Rootless jailbreaks write under a `jb` root: `/var/jb/...`. roothide derivatives conceal this further.

Consequence: **detection or a bypass written for one jailbreak does not work on another.** When analysing an app's jailbreak detection, first ask which jailbreak it is looking for. If your device runs roothide and the detection looks for Dopamine paths, the detection cannot see you — that is not "no detection", it is "this detection is blind in this environment".

## Package managers and tools

- **Sileo / Zebra** — modern package managers (not Cydia).
- **TrollStore** — installation without signing; roothide Bootstrap is installed through it.
- **ellekit** — modern hook injection; it superseded classic `Substrate`/`Substitute`.
- **Substitute / libhooker** — previous generation, still present in some environments.

## Detection side

The surfaces an iOS jailbreak detection typically looks at:

| Surface | What it looks for |
|---|---|
| File paths | `/Applications/Cydia.app`, `/var/jb/...`, `/etc/apt`, `/bin/bash` |
| dyld images | `ElleKit`, `Substitute`, `libhooker`, `CydiaSubstrate`, Frida images |
| Writability | An attempt to write a file under `/private/` |
| `fork()` | Must fail inside the sandbox; success means jailbroken |
| URL schemes | Can `cydia://`, `sileo://`, `zbra://` be opened |
| Environment | Leftover `DYLD_INSERT_LIBRARIES` |

When testing detection: rather than hooking the control, **change the environment first** (remove the jailbreak, or use a different one) and confirm the detection actually fires in that environment. Hooking your way past it does not prove the control works.

## Bypass order

1. File path checks → filter at the `NSFileManager` / `access` / `stat` level.
2. `fork()` and `canOpenURL` → correct the return value.
3. dyld image list → remove your own image from the list.
4. Writability test → filter by target path.

Record the target version and the jailbreak type at every step. "The bypass works" is meaningless on its own — without the jailbreak, the iOS version, and the device, it is not reproducible.

## Against App Attest

In a jailbroken environment, App Attest (`DCAppAttestService`) key generation or attestation may fail; because the decision is server-side, a device-side hook does not fix that. Source: [Apple DeviceCheck](https://developer.apple.com/documentation/devicecheck).
