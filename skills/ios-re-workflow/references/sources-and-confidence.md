# Sources and confidence

Last primary-source review: 2026-09-19. The iOS release line and the jailbreak support matrix move quickly; read the version off the device on every target, never from this file.

## The version axis (verified)

- [Apple Newsroom — Major updates for Apple's software platforms](https://www.apple.com/newsroom/2026/09/major-updates-for-apples-software-platforms-are-now-available/) (2026-09-14) — the iOS 27 release.
- [Apple Support — About iOS 26 Updates](https://support.apple.com/en-us/123075) — the iOS 26.x update history.
- The move to year-based versioning: iOS 26 (15 September 2025). Before that, iOS 18.

These two sources are the only basis for the version axis. Read the **real version** from the device via `Settings → General → About` or `ideviceinfo`; do not write an assumption into a report.

## Primary sources

- [OWASP MASTG](https://mas.owasp.org/MASTG/) — the mobile testing guide; walk the tree from the index for iOS techniques and test IDs (deep paths are not stable).
- [OWASP MASVS-RESILIENCE](https://mas.owasp.org/MASVS/11-MASVS-RESILIENCE/) — resilience controls; the frame for iOS jailbreak detection.
- [Apple DeviceCheck / App Attest](https://developer.apple.com/documentation/devicecheck) — iOS attestation; the decision is server-side.
- [Frida JavaScript API](https://frida.re/docs/javascript-api/) — ObjC, Interceptor, Module, Memory.
- [Frida releases](https://github.com/frida/frida/releases) — device `frida-server` binaries; must match the host version exactly.
- [Frida 17.17.0 release announcement](https://frida.re/news/2026/08/05/frida-17-17-0-released) — the current instrumentation release line.
- [LIEF](https://lief.re/) — Mach-O parsing and editing; for programmatic binary analysis.
- [ipsw (blacktop)](https://github.com/blacktop/ipsw) — ipsw download, dyld shared cache extraction, Mach-O parsing.
- [class-dump (nygard)](https://github.com/nygard/class-dump) — classic Objective-C header extractor; often fails on modern Swift-heavy binaries, try the alternative.
- [palera1n](https://palera1n.com/) — checkm8-based jailbreak; supported hardware and version range on the project page.
- [Dopamine](https://ellekit.space/dopamine/) — rootless jailbreak; version range on the project page.
- [roothide Bootstrap](https://github.com/roothide/Bootstrap) — iOS 15.0–17.0; its path layout differs from classic jailbreaks.

## Confidence

- **High** — run on the device, output captured, version and device recorded. Decryption, hooks, and detection claims were all verified by reverting them.
- **Medium** — static inference only, not verified dynamically; or the result rests on a single binary version.
- **Low** — an offset, symbol, or path written from recollection; or a finding carried over from a different iOS version or a different jailbreak environment.
- **Counts as unverified** — a "the hook works" claim made only because it loaded without error; or a "no detection" claim made only because the app opened.

## Reverification triggers

iOS version, binary version, Frida version, jailbreak tool and version, device architecture (arm64 / arm64e), and any change in the dyld shared cache layout. Offsets are never carried across versions under any circumstances.
