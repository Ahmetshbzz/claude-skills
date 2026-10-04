# Sources and confidence

Last primary-source review: 2026-09-19. RASP control surfaces and bypass techniques change quickly; re-derive the control set on every target and do not treat this file as a template.

## Primary sources

- [OWASP MASVS-RESILIENCE](https://mas.owasp.org/MASVS/11-MASVS-RESILIENCE/) — the resilience control family; the frame for the detection catalog.
- [MASTG-KNOW-0118: RASP](https://mas.owasp.org/MASTG/knowledge/android/MASVS-RESILIENCE/MASTG-KNOW-0118/) — the RASP definition and its limits.
- [MASTG-KNOW-0119: Key Attestation](https://mas.owasp.org/MASTG/knowledge/android/MASVS-RESILIENCE/MASTG-KNOW-0119/) — Android key attestation.
- [MASTG-KNOW-0032: Runtime Integrity Verification](https://mas.owasp.org/MASTG-KNOW-0032/) — runtime integrity verification.
- [MASTG-TEST-0341: Hook Detection Techniques](https://mas.owasp.org/MASTG/tests/android/MASVS-RESILIENCE/MASTG-TEST-0341/) — the hook detection test surface.
- [MASTG-TEST-0351: Emulator Detection Techniques](https://mas.owasp.org/MASTG/tests/android/MASVS-RESILIENCE/MASTG-TEST-0351/) — emulator detection.
- [MASTG-TEST-0353: Debugging Detection APIs](https://mas.owasp.org/MASTG-TEST-0353/) — debugger detection.
- [Play Integrity API](https://developer.android.com/google/play/integrity) — Android server-side attestation verdicts.
- [Apple DeviceCheck / App Attest](https://developer.apple.com/documentation/devicecheck) — the iOS attestation flow.
- [Frida 17.17.0 release announcement](https://frida.re/news/2026/08/05/frida-17-17-0-released) — the current instrumentation release line.
- [Frida releases](https://github.com/frida/frida/releases) — device `frida-server` binaries; must match the host version exactly.
- [Magisk](https://github.com/topjohnwu/Magisk) — DenyList and Zygisk, the root-hiding side.
- [roothide Bootstrap](https://github.com/roothide/Bootstrap) — bootstrap for iOS 15.0–17.0; its file paths differ from classic jailbreaks.
- [Dopamine](https://ellekit.space/dopamine/) — iOS jailbreak; verify the supported version range on the project page.

Commercial SDKs: [Talsec RASP+](https://www.talsec.app/rasp), [Appdome Mobile RASP](https://www.appdome.com/mobile-app-security/mobile-rasp-and-app-shielding). Vendor pages contain marketing copy; verify technical claims independently.

## Confidence

- **High** — the control was observed firing on the target and its result changed a server-side decision; bypass and revert steps are documented.
- **Medium** — the control surface was found by reverse engineering but the server effect was not measured; or the inference rests on a single application version.
- **Low** — a class, path, or name written from recollection; or a finding carried over from a different SDK version.
- **Counts as unverified** — a "not detected" claim inferred from "Frida ran and the app opened". If the silent-failure path was not tested, detection has not been ruled out.

## Reverification triggers

Application version, RASP SDK version, OS version, root or jailbreak tool version, attestation API version — and whenever a new device model or ROM family enters the population.
