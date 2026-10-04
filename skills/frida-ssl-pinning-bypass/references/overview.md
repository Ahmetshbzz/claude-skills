# Frida SSL Pinning Bypass — Overview

## Decision flow

```
Is there pinning? -> quick test with objection
  |- Yes: which platform?
  |   |- Android Java: hook OkHttp / TrustKit / HttpsURLConnection
  |   |- Android native: hook Conscrypt / BoringSSL verify entry points
  |   |- iOS: hook NSURLSession + AFNetworking + TrustKit
  |   |- Flutter: pattern-match inside libflutter.so
  |- No: a mitmproxy or Burp CA is enough
```

Before entering this flow, rule out the two cheapest explanations: the proxy CA is not trusted, or the platform is reading a certificate store you did not install into. On Android 14+ the system store lives inside an immutable APEX.

## Quick start

```bash
# One-liner with objection (solves most cases)
objection -g com.example.app explore
android sslpinning disable

# Frida CLI with a universal script
frida -U -f com.example.app -l ssl-bypass.js
```

## Ready-made tooling

- **objection** — `android sslpinning disable`, `ios sslpinning disable`. First attempt. Does not cover Flutter, and does not reach every custom `TrustManager`; treat a clean run as a hint, not proof.
- **frida-multiple-unpinning** (akabe1 gist) — 30+ implementations in one script.
- **CodeShare** — `frida --codeshare pcipolloni/universal-android-ssl-pinning-bypass-with-frida`
- **apk-mitm** — repacks the APK to relax `network_security_config`, no Frida required.
- **httptoolkit/frida-interception-and-unpinning** — system CA injection plus unpinning plus root-detection disabling in one set of scripts.

## Frida 17

Scripts using `Module.findExportByName` throw `TypeError: not a function` on Frida 17. Use `Process.getModuleByName(name).findExportByName(sym)` for a named module, `Module.findGlobalExportByName(sym)` for a global lookup. Full table in `frida-hooking-patterns`.

## Network security config (Android 7+)

When the app rejects user-installed CAs:

```bash
openssl x509 -inform PEM -subject_hash_old -in cacert.pem | head -1
# take the hash -> /system/etc/security/cacerts/<hash>.0
```

`-subject_hash_old` (the MD5-based legacy hash) is required — Android does not use the SHA-1 subject hash for certificate filenames. On Android 14+ the system store is inside the APEX and cannot be remounted read-write; a tmpfs plus a bind mount inside the Zygote namespace (and inside already-running apps) is the working method. Magisk modules such as MagiskTrustUserCerts automate this.

## Verification

A bypass is confirmed when traffic appears decrypted in Burp or mitmproxy **and** removing the hook restores the failure. A clean console message is not confirmation. If the app logs "SSL error" or "Certificate verification failed", the bypass is incomplete.

## Common traps

1. **Multi-layer pinning** — Java and native pinning together. Hook both; defeating one changes nothing.
2. **Frida detection** — you need the detection bypass first; see `mobile-root-jailbreak-bypass` and `rasp-and-tamper-detection`.
3. **Flutter release builds** — a stripped binary needs a pattern match, and the patterns are version-specific.
4. **Objection is not enough** — a universal bypass covers roughly 80% of cases; custom implementations need manual hooks.
5. **Trust store, not pinning** — a failed connection with no pinning in the app is a CA problem, not a bypass problem.
6. **HTTP/3 over QUIC (UDP 443)** is invisible to an HTTP proxy. Block UDP 443 so the app falls back to HTTP/2 or HTTP/1.1.
