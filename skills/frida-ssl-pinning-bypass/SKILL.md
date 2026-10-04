---
name: frida-ssl-pinning-bypass
description: Use when pinned HTTPS traffic will not pass through Burp or mitmproxy - cert verification failures, OkHttp, TrustKit, NSURLSession, Flutter BoringSSL pinning.
---

# Frida SSL Pinning Bypass

Platform-by-platform pinning bypass for intercepting HTTPS traffic during mobile testing.

## When to use
- HTTPS traffic must be captured with Burp Suite or mitmproxy
- You are seeing "Certificate verification failed" or an SSL error
- OkHttp, TrustKit, NSURLSession, or Flutter BoringSSL pinning must be defeated

## Decision flow
1. Read the network security config statically first — declared pinning is the cheapest path and sometimes the whole story.
2. Quick test with `objection android sslpinning disable`.
3. Otherwise, hook manually according to platform and implementation:
   - Android Java → OkHttp / TrustKit hooks
   - Android native → Conscrypt / libssl hooks
   - Flutter → `libflutter.so` pattern match
   - iOS → `SecTrustEvaluateWithError` + TrustKit hooks

## Before you conclude "it pins"
A failed connection is not evidence of pinning. Check the proxy CA is trusted, and whether the platform reads user or system certificates — on Android 14+ the system store lives inside an immutable APEX. Rule that out before writing a single hook.

## Frida 17 note
Scripts found online that use `Module.findExportByName(...)` fail on Frida 17 with `TypeError: not a function`. Use `Process.getModuleByName(name).findExportByName(sym)` for a specific module and `Module.findGlobalExportByName(sym)` for a global lookup. See `frida-hooking-patterns` for the full migration table.

## References
- `references/overview.md` — decision flow, platform differences, ready-made tooling
- `references/patterns.md` — Android OkHttp, TrustKit, native Conscrypt, Flutter, and iOS NSURLSession patterns
- `references/examples.md` — complete Frida scripts per platform
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
