# Mobile RE Workflow — Patterns

## Phase 1: static analysis — Android APK

```bash
# Pull the APK off the device
adb shell pm path com.example.app
adb pull /data/app/~~xxx/com.example.app-xxx/base.apk

# Manifest and file listing
apkanalyzer manifest print base.apk
apkanalyzer files list base.apk | head -50
unzip -l base.apk | grep -E "(\.dex$|\.so$|assets/)"

# Decompile
jadx -d jadx-out base.apk
apktool d base.apk -o apktool-out
```

Secret hunting:

```bash
cd jadx-out/sources
rg -i 'api[_-]?key|secret|token|password|aws_' | head -40
rg 'https?://[a-zA-Z0-9./_-]+' | sort -u | head -60
rg -i 'firebase|gcp|amazonaws\.com|backdoor|todo|fixme'

# Native library strings
strings -n 10 resources/lib/arm64-v8a/*.so | rg -i 'api|secret|url'

# Assets — frequently overlooked
find resources/assets -type f | xargs file | grep -v "binary"
```

Read `res/xml/network_security_config.xml` early: it tells you whether pinning is declared, and whether user certificates are accepted. That single file often decides the rest of the engagement.

## Phase 1: static analysis — iOS IPA

```bash
# Decrypt (requires a jailbroken device) — see ios-re-workflow for current tooling
# Confirm the binary is actually decrypted first:
otool -l Payload/App.app/App | grep -A4 LC_ENCRYPTION_INFO_64   # cryptid must be 0

otool -L App.app/App        # dynamic libraries
otool -hv App.app/App       # header, PIE/ASLR flags
jtool2 -d App.app/App       # header output

strings -a App.app/App | rg -i 'api|secret|token|url' | head
plutil -p App.app/Info.plist
```

## Phase 1: React Native / Flutter / Cordova

```bash
# React Native — the Java layer is a shell; the bundle holds the logic
find . -name 'index.android.bundle' -o -name 'main.jsbundle'
# Hermes bytecode needs a Hermes-aware disassembler, not prettier
npx prettier --write index.android.bundle
rg -i 'api|secret|token' index.android.bundle | head

# Flutter — recover the Dart snapshot
# blutter for analysis, reFlutter to patch pinning in the snapshot

# Cordova / Capacitor
find . -path '*/assets/www/*.js' | xargs rg -i 'api|secret'
rg 'server' capacitor.config.json      # a live-reload server.url in a release build is a finding
```

## Phase 2: dynamic setup

```bash
# Android
adb push frida-server /data/local/tmp/
adb shell "su -c 'chmod 755 /data/local/tmp/frida-server'"
adb shell "su -c '/data/local/tmp/frida-server &'"
frida-ps -U | head

# Host and device versions must match exactly, or you get
# "unable to communicate with remote frida-server"
frida --version
```

Renaming the `frida-server` binary costs nothing and removes one filename-based detection surface.

## Phase 3: objection exploration

```bash
objection -g com.example.app explore

# Inside:
android hooking list classes
android hooking search classes Auth
android hooking watch class com.example.AuthManager
android hooking watch class_method com.example.AuthManager.validateToken --dump-args --dump-return

env
file download /data/data/com.example.app/databases/main.db
android keystore list
```

## Phase 4: frida-trace

```bash
frida-trace -U -f com.example.app -j '*!*encrypt*' -j '*!*decrypt*' -j '*!*sign*'
frida-trace -U -f com.example.app -i '*SSL*' -i 'CC_SHA*'
```

## Phase 5: network interception

```bash
# Android system CA injection — the legacy path; on Android 14+ see frida-ssl-pinning-bypass
openssl x509 -inform PEM -subject_hash_old -in cacert.pem | head -1
# hash -> /system/etc/security/cacerts/<hash>.0

frida -U -f com.example.app -l ssl-bypass.js
```

## Phase 6: patch and repack (smali)

```bash
cd apktool-out/smali
rg 'const/4 v\d+, 0x1' com/example/RootCheck.smali

apktool b apktool-out -o patched.apk

apksigner sign --ks ~/.android/debug.keystore --ks-pass pass:android \
    --ks-key-alias androiddebugkey --key-pass pass:android \
    --out signed.apk patched.apk

adb install -r signed.apk
```

Repacking changes the signature. Any signature or integrity check the app performs will now fail — which tells you those controls exist, and is a finding in itself.
