# Sources and confidence

Last primary-source review: 2026-09-19. Mobile toolchains and platform protections move quickly; confirm tool versions and OS behaviour on the target build before relying on specifics.

## Primary sources

- [OWASP MASTG](https://mas.owasp.org/MASTG/) — mobile application security testing guide, the canonical technique index.
- [OWASP MASTG repository](https://github.com/OWASP/owasp-mastg) — versioned source of the guide.
- [apktool](https://apktool.org/) — APK decode and rebuild.
- [jadx](https://github.com/skylot/jadx) — DEX to Java decompiler.
- [Frida](https://frida.re/docs/javascript-api/) — instrumentation runtime and JavaScript API.
- [objection](https://github.com/sensepost/objection) — Frida-based runtime exploration.
- [Android network security configuration](https://developer.android.com/training/articles/security-config) — platform-level pinning and trust configuration.

## Confidence

- High: reproduced on the target build with captured evidence — decoded manifest, decompiled source, observed runtime behaviour.
- Medium: tool output read but not confirmed by a second method, or behaviour inferred from a single build.
- Low: recalled class or method names, guessed obfuscated symbols, or findings carried over from another app version.
- Reverify on tool upgrade, app release, OS version change, and whenever the obfuscation map changes.
