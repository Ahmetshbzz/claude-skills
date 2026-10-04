# Sources and confidence

Last primary-source review: 2026-09-19. Attestation APIs and detection SDKs are versioned products; confirm the current behaviour in the vendor documentation rather than from recall.

## Primary sources

- [OWASP MASTG](https://mas.owasp.org/MASTG/) — root and jailbreak detection technique index.
- [Play Integrity API](https://developer.android.com/google/play/integrity) — Android attestation, including server-side verdicts.
- [Apple DeviceCheck](https://developer.apple.com/documentation/devicecheck) — App Attest and DeviceCheck, iOS attestation.
- [Magisk](https://github.com/topjohnwu/Magisk) — DenyList and Zygisk, the root-hiding side of the picture.
- [Frida JavaScript API](https://frida.re/docs/javascript-api/) — the hooking primitives used by every bypass here.

## Confidence

- High: app reached the next screen and the detection path was confirmed to be the blocker by reversing the change.
- Medium: app started but later integrity checks were not exercised, or the bypass was inferred from log output.
- Low: recalled class names for a detection SDK, or a hook that only matched an older SDK version.
- Reverify on app release, detection-SDK upgrade, and OS version change. Server-side attestation is not defeated by on-device hooks.
