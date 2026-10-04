# Testing and Bypass

The evidence required to say "I bypassed it": you watched the control **fire**, you disabled it, you observed the behaviour change, then you reverted and confirmed the control returned. Without all of those, the bypass is not established.

## Before measuring: which control is present?

1. **Static hints** — SDK signatures, class names, and error strings via `strings`/`nm` (`"Rooted device detected"`, `"tamper"`, `"integrity"`, `"frida"`). If these are obfuscated, string encryption is present and finding the decryption routine is the first job.
2. **Dynamic hints** — tamper with the device (install Magisk, run Frida) and record **how** the app reacts: does it exit, show an error, silently misbehave, or report to a server?
3. **Timing** — when does the control run? `Application.onCreate`, a constructor, before the first network request? This determines whether you need spawn or attach.

Silent failure is the hardest case: the app opens, but a feature does not work or a server request is rejected. That is usually a **server-side** decision, and there is nothing to do on the device.

## Testing hook detection

```
# 1. Run Frida in its default configuration — is it detected?
frida -U -f <pkg> -l probe.js          # probe.js only does console.log
# 2. If detected, peel one surface at a time:
#    - listening on 27042       -> move frida-server to a random port
#    - process/thread name      -> rename the frida-server binary
#    - /proc/self/maps strings  -> hook the maps read and filter your own lines
#    - gum-js-loop thread name  -> hook the thread name
#    - inline prologue compare  -> restore the function entry to its original bytes
```

Hooking the `/proc/self/maps` read is the most commonly needed step. Do it at the app's own read function, not at `open`/`read` — apps typically use `FileInputStream` or `std::ifstream`, not raw syscalls.

**The critical point:** not being detected is not enough. Some apps, once they detect you, silently produce misleading data (a fake balance, a fake error). The correct test is to run the same operation on a clean device and a tampered one and compare the **server-side responses**.

## Testing debugger detection

```
# Android
adb shell am set-debug-app -w <pkg>     # wait for a debugger
# If the TracerPid check runs early, hook ptrace rather than ActivityManager
# iOS
# Hook the sysctl read for P_TRACED; no-op the ptrace(PT_DENY_ATTACH) call
```

`ptrace(PT_DENY_ATTACH)` must be called **before** `main`; called late it does nothing. Bypassing it requires a pre-`main` hook (a constructor or `+load`).

## Testing root / jailbreak detection

On Android, the order is: (1) hook the `su` and path checks → (2) lie about `Build` fields and system properties → (3) Magisk DenyList plus Zygisk → (4) if Play Integrity fails, stop, because there is no device-side fix.

On iOS, the order is: (1) hook file-path checks at the `NSFileManager`/`access` level → (2) fix the results of `fork` and `canOpenURL` → (3) filter the dyld image list → (4) if you are on a roothide Bootstrap, the paths are different and the detection signatures are stale — verify **which jailbreak you have** and **which one the detection is looking for** as two separate things.

A common mistake: writing a bypass for one jailbreak and calling it working without testing it on another. roothide paths differ from classic Dopamine and palera1n paths.

## Testing emulator detection

Making the emulator **realistic** pays off faster than hooking the detection: match `Build` fields to a real device, populate the sensor and telephony layers, clean up `qemu` traces. Hooking only the detection function gets caught if a second check surface exists.

## Testing integrity / tamper

The hardest category, because done properly it requires changing a hash embedded in the code:

1. Modify the on-disk DEX or `__TEXT` segment and measure the app's reaction.
2. No reaction means either there is no control, or you modified something outside the hashed region. Assume the second and find exactly which byte range is hashed (reverse the checksum routine).
3. Hooking the in-code hash comparison is possible, but if the **server** also wants the hash, that is not a solution.

## Measurement criteria (what goes in the report)

| Control | Bypass cost | False positives | Server impact |
|---|---|---|---|
| Root detection | Minutes | High (custom ROMs, corporate MDM) | Unknown / none |
| Emulator detection | Hours | Low | Unknown / none |
| Debugger detection | Minutes | None | None |
| Hook detection | Hours to days | None | None |
| Integrity (signature pinning) | Days (finding the hash, plus a code change) | None | High, if present |
| Attestation (server) | Not bypassable device-side | Medium (LineageOS, old devices, rooted corporate) | The decision is server-side |

Fill this table in **for the target you measured**. Do not write generic numbers; every app's control set is different.
