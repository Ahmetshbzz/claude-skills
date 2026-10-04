# Mobile RE Workflow — Overview

## Phase order

```
Phase 1: Static analysis    -> decompile APK/IPA, hunt secrets
Phase 2: Dynamic setup      -> frida-server, objection environment
Phase 3: Runtime exploration -> objection first, class and method enumeration
Phase 4: Frida scripting    -> manual hooks when objection is not enough
Phase 5: Network intercept  -> SSL pinning bypass plus Burp or mitmproxy
Phase 6: Patch and repack   -> smali patch, apksigner (no Frida needed)
```

## Toolchain

| Purpose | Android | iOS |
|---|---|---|
| Decompile | jadx, apktool, apkanalyzer | Ghidra, IDA, Hopper, class-dump, dsdump |
| Dynamic | Frida, objection | Frida, objection |
| Traffic | Burp Suite, mitmproxy | Burp Suite, Proxyman |
| Emulator | Android Studio AVD, Genymotion | Simulator, Corellium |
| Flutter | reFlutter, blutter | native-side bypass is harder; recover the snapshot |
| React Native | hermesparser, react-native-decompiler | same |

For deep iOS binary work see `ios-re-workflow`; for native Android see `android-native-re`.

## Report checklist

- [ ] Hardcoded secrets
- [ ] Insecure storage (SharedPreferences, Keychain, plaintext databases)
- [ ] Weak cryptography (hardcoded IV, ECB, custom algorithm)
- [ ] Network security (missing pinning, cleartext HTTP, weak TLS)
- [ ] Exported components (Android) / URL schemes (iOS)
- [ ] WebView issues (JS bridge, `file://` access) — see `webview-and-hybrid-security`
- [ ] Deep link validation
- [ ] Biometric bypass (local authentication spoofing)
- [ ] Obfuscation and RASP quality — see `rasp-and-tamper-detection`

## Common traps

1. **No hardcoded secrets found statically** does not mean there are none. Static absence is not runtime absence.
2. **Code obfuscation** — R8/ProGuard shortens class names; trace constructors with `frida-trace -j '*!<init>'`.
3. **Dynamic loading** — use `Java.enumerateClassLoaders`; the class may exist only in a loader.
4. **Anti-Frida** — `TracerPid` checks, `ptrace` anti-debug, memory scans. Bypass these before anything else, or nothing else works.
5. **Packed APK** — Tencent Legu, Bangcle and similar; dump the DEX after it is unpacked in memory.
6. **Split APKs** — `base.apk` alone often shows no native code. Decode every split.
