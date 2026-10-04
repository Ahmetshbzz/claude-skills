# Frida SSL Pinning Bypass — Patterns

All examples target the **Frida 17** API.

## Android Java — OkHttp

```javascript
Java.perform(function() {
    // OkHttp 3.x / 4.x / 5.x — enumerate overloads rather than hardcoding signatures
    var CertificatePinner = Java.use('okhttp3.CertificatePinner');
    CertificatePinner.check.overloads.forEach(function(ov) {
        if (ov.returnType.className !== 'void') return;   // guard: a non-void overload returning undefined breaks the caller
        ov.implementation = function() {};
    });

    // OkHttp 5.x internal Kotlin member
    try {
        var internalCheck = CertificatePinner['check$okhttp'];
        internalCheck.overloads.forEach(function(ov) {
            if (ov.returnType.className !== 'void') return;
            ov.implementation = function() {};
        });
    } catch (e) {}

    // SSLContext.init — inject a trust-all TrustManager
    var SSLContext = Java.use('javax.net.ssl.SSLContext');
    var X509TrustManager = Java.use('javax.net.ssl.X509TrustManager');
    var TrustManager = Java.registerClass({
        name: 'com.pentest.TrustAll',
        implements: [X509TrustManager],
        methods: {
            checkClientTrusted: function(chain, authType) {},
            checkServerTrusted: function(chain, authType) {},
            getAcceptedIssuers: function() { return []; }
        }
    });
    SSLContext.init.overload(
        '[Ljavax.net.ssl.KeyManager;',
        '[Ljavax.net.ssl.TrustManager;',
        'java.security.SecureRandom'
    ).implementation = function(km, tm, sr) {
        return this.init(km, [TrustManager.$new()], sr);
    };
});
```

Enumerating `overloads` instead of naming `('java.lang.String', 'java.util.List')` is what survives the 3.x → 4.x → 5.x signature churn.

## Android Java — TrustKit

```javascript
Java.perform(function() {
    try {
        var V = Java.use('com.datatheorem.android.trustkit.pinning.OkHostnameVerifier');
        V.verify.overloads.forEach(function(ov) {
            ov.implementation = function() { return true; };
        });

        var TM = Java.use('com.datatheorem.android.trustkit.pinning.PinningTrustManager');
        ['checkServerTrusted', 'checkClientTrusted'].forEach(function(name) {
            if (!TM[name]) return;
            TM[name].overloads.forEach(function(ov) {
                if (ov.returnType.className !== 'void') return;
                ov.implementation = function() {};
            });
        });
        console.log('[+] TrustKit bypassed');
    } catch (e) {}
});
```

Making `checkServerTrusted` a no-op also skips TrustKit's underlying platform chain check. That is only safe because the Burp CA is already in the trust store — if it is not, the connection will appear to succeed against a store that still does not trust the CA and you will chase a phantom failure.

## Android native — Conscrypt / BoringSSL

```javascript
// Frida 17: module-scoped lookup
var scv = Process.getModuleByName('libssl.so').findExportByName('SSL_CTX_set_custom_verify');
if (scv) {
    var okCallback = new NativeCallback(function(ssl, out_alert) {
        return 0;                       // ssl_verify_ok
    }, 'int', ['pointer', 'pointer']);
    Interceptor.attach(scv, {
        onEnter: function(args) {
            args[1] = ptr(0);           // SSL_VERIFY_NONE
            args[2] = okCallback;
        }
    });
}

// On Android, Conscrypt makes the trust decision in Java, not in libssl —
// so for platform TLS the Java-layer hook is the one that takes effect:
Java.perform(function() {
    var TMI = Java.use('com.android.org.conscrypt.TrustManagerImpl');
    TMI.checkTrustedRecursive.overloads.forEach(function(ov) {
        ov.implementation = function() {
            return Java.use('java.util.ArrayList').$new();
        };
    });
});
```

Keep `NativeCallback` objects referenced in a long-lived array; otherwise they are garbage collected and the hook crashes later.

## Flutter — libflutter.so pattern matching

```javascript
var mod = Process.findModuleByName('libflutter.so');
if (mod) {
    // Patterns are version-specific. Verify against the target build before trusting them.
    var patterns = [
        { p: 'FF ?3 01 D1 F? ?? 01 A9 ?? ?? ?? 94 ?? ?? ?? 52 48 00 00 39 1A 50 40 F9 DA 02 00 B4 48 03 40 F9', ret: 1 },
        { p: 'FF 03 03 D1 FD 7B 01 A9 F8 5F 02 A9 F6 57 03 A9 F4 4F 04 A9 FD 43 00 91', ret: 0 }
    ];
    patterns.forEach(function(entry) {
        Memory.scan(mod.base, mod.size, entry.p, {
            onMatch: function(address, size) {
                console.log('[+] Flutter pinning pattern found: ' + address);
                Interceptor.attach(address, {
                    onLeave: function(retval) { retval.replace(entry.ret); }
                });
                return 'stop';
            },
            onComplete: function() {}
        });
    });
}
```

**Return-value semantics matter.** `ssl_verify_peer_cert` returns `ssl_verify_result_t` where **0 means OK**; `ssl_crypto_x509_session_verify_cert_chain` returns a **bool** where **1 means verified**. Mixing the two produces a silent failure — the hook attaches, prints success, and traffic still fails.

No pattern matching means one of: the build differs from the patterns you have, or the app pins in Dart rather than native. Dart-level pinning (`badCertificateCallback` returning false, or the `http_certificate_pinning` / `ssl_pinning_plugin` packages) cannot be reached by a native hook — recover the snapshot with `blutter` or patch it with `reFlutter`.

## iOS — SecTrust and TrustKit

```javascript
// Frida 17: module-scoped lookup
var Security = Process.getModuleByName('Security');

var withError = Security.findExportByName('SecTrustEvaluateWithError');
if (withError) {
    Interceptor.replace(withError, new NativeCallback(function(trust, error) {
        return 1;   // true = trusted
    }, 'int', ['pointer', 'pointer']));
}

var evaluate = Security.findExportByName('SecTrustEvaluate');
if (evaluate) {
    Interceptor.replace(evaluate, new NativeCallback(function(trust, result) {
        if (!result.isNull()) result.writeS32(1);   // kSecTrustResultProceed
        return 0;                                    // errSecSuccess
    }, 'int', ['pointer', 'pointer']));
}

if (ObjC.classes.TSKPinningValidator) {
    Interceptor.attach(ObjC.classes.TSKPinningValidator['- evaluateTrust:forHostname:'].implementation, {
        onLeave: function(retval) { retval.replace(0); }   // TSKTrustEvaluationSuccess
    });
}
```

Because Flutter links BoringSSL statically and unexported inside `libflutter.so`, none of the native symbol hooks above help against Flutter — that is what the pattern match is for.
