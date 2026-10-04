# Sources and confidence

Last primary-source review: 2026-09-19. Pinning implementations and the libraries that carry them change per app release; confirm the target's actual implementation before picking a hook.

## Primary sources

- [OWASP MASTG](https://mas.owasp.org/MASTG/) — interception and pinning technique index.
- [Android network security configuration](https://developer.android.com/training/articles/security-config) — declared pinning, the first thing to check statically.
- [Frida JavaScript API](https://frida.re/docs/javascript-api/) — Interceptor, Java, ObjC, and Memory primitives used by every hook here.
- [Burp Suite proxy documentation](https://portswigger.net/burp/documentation/desktop/tools/proxy) — proxy listener, CA certificate, and TLS pass-through setup.
- [Frida releases](https://github.com/frida/frida/releases) — frida-server binaries matching the device architecture.

## Confidence

- High: traffic decrypted in the proxy and the hook was confirmed to be the reason (removed, retested, pinning returned).
- Medium: traffic decrypted but another hook in the same script could be responsible.
- Low: pattern-matched native scan without symbol verification, or a hook carried over from a different app or library version.
- Reverify on app release, library upgrade, and device OS change.
