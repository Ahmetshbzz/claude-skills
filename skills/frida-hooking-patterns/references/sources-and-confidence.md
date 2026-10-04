# Sources and confidence

Last primary-source review: 2026-09-19. Frida's API changes between major versions; verify against the release you actually deployed.

## Primary sources

- [Frida JavaScript API](https://frida.re/docs/javascript-api/) — authoritative reference for Interceptor, Module, Memory, Java, and ObjC.
- [Frida releases](https://github.com/frida/frida/releases) — version history and prebuilt frida-server binaries.
- [Frida documentation](https://frida.re/docs/home/) — spawn vs attach, gadget, and runtime modes.
- [OWASP MASTG](https://mas.owasp.org/MASTG/) — instrumented-analysis technique index.

## Confidence

- High: hook loaded on the target build and the observed behaviour matched the intended change.
- Medium: hook ran without error but the effect was inferred rather than observed, or it was only exercised on one code path.
- Low: recalled API signatures, guessed offsets, or patterns lifted from a different Frida major version.
- Reverify on every Frida upgrade, app release, and architecture change — offsets and inline patterns do not survive rebuilds.
