# Detection Catalog

Each row: what the control looks at, and its Android and iOS counterpart. Rows marked `[M]` are backed by a MASTG test or knowledge ID; unmarked ones are field practice and do not go into a report until verified on the target version.

## 1. Root / Jailbreak

| Android | iOS |
|---|---|
| `su` paths: `/system/bin/su`, `/system/xbin/su`, `/sbin/su`, `/su/bin/su` | `/Applications/Cydia.app`, `/var/lib/cydia`, `/etc/apt`, `/private/var/lib/apt` |
| Magisk traces: `/data/adb/magisk`, `/sbin/.magisk`, a `magisk` process | Sileo/Zebra paths, the `cydia://` and `sileo://` URL schemes |
| `Build.TAGS` containing `test-keys`; `ro.debuggable=1`, `ro.secure=0` | Writability test: write a file under `/private/` and delete it |
| A privilege probe through `Runtime.exec("su")` or `ProcessBuilder` | A successful `fork()` (impossible inside the sandbox) |
| Root manager packages: `com.topjohnwu.magisk`, `eu.chainfire.supersu`, `com.koushikdutta.superuser` | Loaded dyld images: `MobileSubstrate`, `CydiaSubstrate`, `Substitute`, `libhooker`, `ElleKit` |
| `/proc/mounts` showing `/system` or `/vendor` mounted `rw` | Presence of `/bin/bash`, `/usr/sbin/sshd`, `/usr/bin/ssh` |

Additional signal: the Play Integrity or App Attest verdict. These do not replace the on-device check; they **feed** it.

## 2. Hook / Instrumentation Detection `[M MASTG-TEST-0341]`

| Android | iOS |
|---|---|
| Frida's default ports `27042` (and `27043`); a TCP connect attempt. Natively, reading `0x69A2` / `0x69A3` in `/proc/net/tcp` | `FridaGadget`, `frida-agent` in the dyld image list |
| `frida-agent`, `frida-gadget`, `gum-js-loop` in `/proc/self/maps` | Comparing a function prologue against its on-disk bytes (inline hook trace) |
| Thread names: `gum-js-loop`, `gmain`, `pool-frida`. **`pool-frida` is not a literal in the binary** — it is produced at runtime from GLib's `pool-%s` template, so string scanning alone is not enough | Comparing the runtime hash of the `__TEXT` segment against the on-disk hash |
| Comparing a Java method body (`ArtMethod` entry point) against the expected one | Hooking symbols: looking for `MSHookFunction` / `hook` |
| Comparing the DEX file on disk against its in-memory form | Swift vtable and witness table integrity |
| Attempting `ptrace(PTRACE_TRACEME)` on itself | |

The most durable method is not hunting signatures but **measuring the integrity of your own code**: the first bytes of a called function, a DEX or Mach-O segment hash, vtable ordering. Name lookups are defeated by a one-line change.

## 3. Debugger Detection `[M MASTG-TEST-0353]`

| Android | iOS |
|---|---|
| `Debug.isDebuggerConnected()`, `Debug.waitingForDebugger()` | `sysctl` with `KERN_PROC_PID` and the `P_TRACED` flag |
| `TracerPid != 0` in `/proc/self/status` | `ptrace(PT_DENY_ATTACH)` — useless unless called early |
| The `ro.debuggable` property | `getppid()` not being the expected `launchd` |
| The app's own `android:debuggable="true"` | Re-reading the `sysctl` result on a timer (a one-shot check is skipped) |

## 4. Emulator / Simulator Detection `[M MASTG-TEST-0351]`

| Android | iOS |
|---|---|
| `generic`, `unknown` in `Build.FINGERPRINT`; `goldfish`, `ranchu`, `sdk` in `Build.MODEL`/`HARDWARE` | The `TARGET_OS_SIMULATOR` compile flag |
| `/dev/qemu_pipe`, `/system/lib/libc_malloc_debug_qemu.so` | Behaviour of hardware APIs that do not exist in the simulator |
| An empty or incomplete sensor list; an empty `TelephonyManager` IMEI | |
| `ro.kernel.qemu=1`, `ro.hardware=goldfish` | |
| Inconsistent SIM and network state | |

## 5. Integrity / Tamper

| Android | iOS |
|---|---|
| Signature verification: `PackageManager.GET_SIGNATURES` / `SigningInfo`, expected certificate hash | `SecCodeCheckValidity`, signature and entitlements checks |
| Recomputing the APK or DEX checksum from disk | Hashing `embedded.mobileprovision` and the bundle contents |
| Resource and manifest consistency (a repack trace) | The Mach-O `__TEXT` segment hash |
| Consistency across split APKs | Symbol and import tables matching the expected state |

Signature comparison is done with **certificate pinning**: embed the hash in code and die on mismatch. Reading the hash from a file is not enough — the file can be changed too.

## 6. Attestation

- **Play Integrity API** `[M MASTG-KNOW-0118]` — a server-side verdict. The `MEETS_BASIC_INTEGRITY` / `MEETS_DEVICE_INTEGRITY` / `MEETS_STRONG_INTEGRITY` levels. A device-side hook does not change this decision; the server verifies the token.
- **Apple App Attest** — `DCAppAttestService`: `generateKey` → `attestKey` (once, to the server) → `generateAssertion` (per request). The key is generated in the Secure Enclave; the assertion is verified server-side.
- **Android Key Attestation** `[M MASTG-KNOW-0119]` — the certificate chain produced with `KeyGenParameterSpec.setAttestationChallenge` carries the device's boot state; the certificate extensions are parsed on the server.
- **Google's attestation revocation list** — `https://android.googleapis.com/attestation/status`.

In all three the rule is the same: **the decision is made on the server.** The client only produces a token.

## 7. Screen and Interface

| Control | Android | iOS |
|---|---|---|
| Screenshot prevention | `FLAG_SECURE` | Intercepting capture events, masking the sensitive view |
| Overlay attack | Detecting `SYSTEM_ALERT_WINDOW` and `TYPE_APPLICATION_OVERLAY` windows | No native overlay surface; touch-point verification |
| Accessibility abuse | `AccessibilityManager.getEnabledAccessibilityServiceList` plus service metadata | — |
| Virtual keyboard / keylogger | A custom keyboard drawn by the app itself | Custom keyboard, secure text entry |

## 8. Environment and Network

- **Proxy detection** — Android `ProxySelector.getDefault()`, system proxy properties, `network_security_config`; iOS `URLSessionConfiguration` and the system proxy.
- **VPN detection** — `NetworkCapabilities.TRANSPORT_VPN`, `ConnectivityManager`; iOS `NEVPNStatus` and the interface list.
- **Clock manipulation** — the gap between local time and the server's `Date` header; the gap between a monotonic clock (`SystemClock.elapsedRealtime`, `mach_absolute_time`) and the wall clock.
- **App cloning** — the package name and signature combination; on iOS the bundle ID and Mach-O contents.
- **Virtual environment / app container** — multiple user profiles, isolated-space apps (Android); limited on iOS.

## 9. Commercial SDKs and Versions

**Verified from registries (2026-09-19):**

| Product | Version | Source |
|---|---|---|
| Talsec freeRASP (Android) | `19.3.0` | Talsec Maven metadata |
| Google Play Integrity library | `1.6.0` (2025-11-20) | Google Maven metadata |
| RootBeer `com.scottyab:rootbeer-lib` | `0.1.2` (2026-03-17) | Maven Central |
| Google attestation revocation list | — | `android.googleapis.com/attestation/status` |

**Not verified — do not write version numbers from memory:** Guardsquare DexGuard/iXGuard, Promon SHIELD, Zimperium zDefend/zShield, Appdome, OneSpan. Their versions sit behind a customer portal or are simply not published. A number on a vendor marketing page ("400+ defenses") is not technical evidence; do not put it in a report unconfirmed.

**The distinction that determines analysis strategy:**

- **SDK-based** (Talsec, Zimperium zDefend) — a library linked into the app. It has a class and method surface; it can be disabled from one place.
- **Build-time injection** (DexGuard, iXGuard, Promon SHIELD, Appdome) — protection is spread through the whole binary. A "rip out the SDK" strategy does not work; the controls are wired into the code and cannot be switched off from one point.

Getting this distinction wrong means burning days in the wrong place. The first question is: is the protection in the target a library, or a layer injected after compilation?

## 10. Control Selection

Three are mandatory: **attestation (server-side)**, **integrity (signature pinning)**, and **hook detection**. Without them, the rest is passed by a one-line patch. Root detection and emulator detection carry signal value on their own but cannot be the decision point — their false positive rates are high and they cost you users.
