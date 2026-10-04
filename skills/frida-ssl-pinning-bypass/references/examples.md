# Frida SSL Pinning Bypass — Complete Script Examples

Targets the **Frida 17** API. Run with spawn (`frida -U -f <pkg> -l script.js`).

## Android — one script covering OkHttp, SSLContext, and TrustKit

```javascript
function attempt(label, fn) {
    try { fn(); console.log('[ok]   ' + label); }
    catch (e) { console.log('[skip] ' + label + ' :: ' + e.message); }
}

Java.perform(function() {

    // Record what the app actually pinned, before blinding it.
    attempt('okhttp pin inventory', function() {
        var Builder = Java.use('okhttp3.CertificatePinner$Builder');
        Builder.add.overloads.forEach(function(ov) {
            if (ov.argumentTypes.length !== 2) return;
            ov.implementation = function(pattern, pins) {
                var out = [];
                for (var i = 0; i < pins.length; i++) out.push(String(pins[i]));
                console.log('[pin] ' + pattern + ' -> [' + out.join(', ') + ']');
                return ov.call(this, pattern, pins);
            };
        });
    });

    // OkHttp 3.x / 4.x / 5.x public check(String, List<Certificate>)
    attempt('OkHttp CertificatePinner.check', function() {
        var CP = Java.use('okhttp3.CertificatePinner');
        CP.check.overloads.forEach(function(ov) {
            if (ov.returnType.className !== 'void') return;
            ov.implementation = function() {};
        });
    });

    // OkHttp 5.x internal Kotlin member
    attempt('OkHttp check$okhttp', function() {
        var CP = Java.use('okhttp3.CertificatePinner');
        var m = CP['check$okhttp'];
        if (!m) return;
        m.overloads.forEach(function(ov) {
            if (ov.returnType.className !== 'void') return;
            ov.implementation = function() {};
        });
    });

    // Hostname verification
    attempt('OkHttp OkHostnameVerifier.verify', function() {
        var V = Java.use('okhttp3.internal.tls.OkHostnameVerifier');
        V.verify.overloads.forEach(function(ov) {
            ov.implementation = function() { return true; };
        });
    });

    // Trust-all TrustManager injected through SSLContext.init
    attempt('SSLContext.init trust-all', function() {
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

    // TrustKit
    attempt('TrustKit', function() {
        var V = Java.use('com.datatheorem.android.trustkit.pinning.OkHostnameVerifier');
        V.verify.overloads.forEach(function(ov) {
            ov.implementation = function() { return true; };
        });
    });
});
```

The pin inventory hook runs **before** the bypass hooks and is not itself a bypass — it tells you which hostnames were pinned, which is a finding in its own right and tells you what to expect in the proxy.

## Android — native Conscrypt

```javascript
// Frida 17: module-scoped lookup
var libssl = Process.findModuleByName('libssl.so');
var attached = {};

function hookVerifyResult(addr, label) {
    if (attached[addr.toString()]) return;
    attached[addr.toString()] = true;
    Interceptor.attach(addr, { onLeave: function(rv) { rv.replace(0); } });  // X509_V_OK
    console.log('[ok]   ' + label);
}

if (libssl) {
    ['SSL_get_verify_result', 'X509_verify_cert'].forEach(function(name) {
        var addr = libssl.findExportByName(name);
        if (addr) hookVerifyResult(addr, 'libssl.so!' + name);
    });
}

// BoringSSL custom verify — force ssl_verify_ok
var scv = libssl ? libssl.findExportByName('SSL_CTX_set_custom_verify') : null;
if (scv) {
    var okCallback = new NativeCallback(function(ssl, out_alert) {
        return 0;                          // ssl_verify_ok
    }, 'int', ['pointer', 'pointer']);
    Interceptor.attach(scv, {
        onEnter: function(args) {
            args[1] = ptr(0);              // SSL_VERIFY_NONE
            args[2] = okCallback;
        }
    });
}
```

Two details that decide whether this works: keep `NativeCallback` objects in a long-lived variable or they are garbage collected; and on Android the platform trust decision is made in Java (`TrustManagerImpl`), so the native hooks only matter for libraries that do their own TLS — the Java-layer hook is the one that takes effect for platform connections.

## Flutter — pattern scan

```javascript
var mod = Process.findModuleByName('libflutter.so');
if (mod) {
    // Patterns are version-specific; verify against this build.
    var patterns = [
        // ssl_verify_peer_cert -> ssl_verify_result_t, 0 == ok
        { p: 'F? 0F 1C F8 F? 5? 01 A9 F? 5? 02 A9 F? ?? 03 A9 ?? ?? ?? ?? 68 1A 40 F9', ret: 0 },
        // ssl_crypto_x509_session_verify_cert_chain -> bool, 1 == verified
        { p: 'FF ?3 01 D1 F? ?? 01 A9 ?? ?? ?? 94 ?? ?? ?? 52 48 00 00 39 1A 50 40 F9 DA 02 00 B4 48 03 40 F9', ret: 1 }
    ];
    var hits = 0;
    patterns.forEach(function(entry) {
        Memory.scan(mod.base, mod.size, entry.p, {
            onMatch: function(address, size) {
                hits++;
                Interceptor.attach(address, {
                    onLeave: function(retval) { retval.replace(entry.ret); }
                });
                console.log('[+] patched ' + address + ' (ret ' + entry.ret + ')');
                return 'stop';
            },
            onComplete: function() {}
        });
    });
    if (hits === 0) {
        console.log('[-] no pattern matched — re-derive with Ghidra, or the app pins in Dart');
    }
}
```

**Read the return semantics off each pattern.** The two functions above have opposite conventions: `0` means OK for `ssl_verify_result_t`, `1` means verified for the `bool` chain function. Swapping them produces a hook that attaches, logs success, and changes nothing — the single most common silent failure in Flutter unpinning.

## iOS — complete bypass

```javascript
function attempt(label, fn) {
    try { fn(); console.log('[ok]   ' + label); }
    catch (e) { console.log('[skip] ' + label + ' :: ' + e.message); }
}

var Security = Process.findModuleByName('Security');

attempt('SecTrustEvaluateWithError', function() {
    var fn = Security.findExportByName('SecTrustEvaluateWithError');
    if (!fn) return;
    Interceptor.replace(fn, new NativeCallback(function(trust, error) {
        return 1;                                  // true == trusted
    }, 'int', ['pointer', 'pointer']));
});

attempt('SecTrustEvaluate', function() {
    var fn = Security.findExportByName('SecTrustEvaluate');
    if (!fn) return;
    Interceptor.replace(fn, new NativeCallback(function(trust, result) {
        if (!result.isNull()) result.writeS32(1);  // kSecTrustResultProceed
        return 0;                                  // errSecSuccess
    }, 'int', ['pointer', 'pointer']));
});

attempt('TrustKit', function() {
    if (!ObjC.available || !ObjC.classes.TSKPinningValidator) return;
    Interceptor.attach(ObjC.classes.TSKPinningValidator['- evaluateTrust:forHostname:'].implementation, {
        onLeave: function(retval) { retval.replace(0); }   // TSKTrustEvaluationSuccess
    });
});
```

## Evidence standard

For every one of these: the hook loaded without error, traffic appeared decrypted in the proxy, and removing the hook restored the failure. The console line alone proves nothing — a hook can attach successfully and change nothing, which is exactly what happens when the return-value convention or the layer is wrong.
