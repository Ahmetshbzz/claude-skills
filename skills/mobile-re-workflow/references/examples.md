# Mobile RE Workflow — Frida Script Examples

Targets the **Frida 17** API.

## Generic class enumeration

```javascript
Java.perform(function() {
    Java.enumerateLoadedClasses({
        onMatch: function(className) {
            var lower = className.toLowerCase();
            if (lower.indexOf('auth') !== -1 || lower.indexOf('crypto') !== -1) {
                console.log(className);
            }
        },
        onComplete: function() {}
    });
});
```

## Crypto key extraction

```javascript
function bytesToHex(bytes) {
    var hex = '';
    for (var i = 0; i < bytes.length; i++) {
        hex += ('0' + (bytes[i] & 0xFF).toString(16)).slice(-2);
    }
    return hex;
}

Java.perform(function() {
    var SecretKeySpec = Java.use('javax.crypto.spec.SecretKeySpec');
    SecretKeySpec.$init.overload('[B', 'java.lang.String').implementation = function(key, algo) {
        console.log('[+] ' + algo + ' key: ' + bytesToHex(key));
        return this.$init(key, algo);
    };

    var Cipher = Java.use('javax.crypto.Cipher');
    Cipher.doFinal.overload('[B').implementation = function(data) {
        console.log('[+] Cipher input: ' + bytesToHex(data));
        var out = this.doFinal(data);
        console.log('[+] Cipher output: ' + bytesToHex(out));
        return out;
    };
});
```

Hooking the key constructor gives you the key material once and tells you which algorithm is in use — usually more valuable than dumping every cipher call.

## Dynamic class loader hook

```javascript
Java.perform(function() {
    Java.enumerateClassLoaders({
        onMatch: function(loader) {
            try {
                var factory = Java.ClassFactory.get(loader);
                var cls = factory.use('com.hidden.AuthHandler');
                cls.validate.implementation = function() {
                    console.log('[+] AuthHandler.validate bypassed');
                    return true;
                };
            } catch (e) {}
        },
        onComplete: function() {}
    });
});
```

`Java.use` throwing `ClassNotFoundException` for a class you can see in the decompiled source almost always means it lives in a different class loader.

## Method tracing across a whole class

```javascript
Java.perform(function() {
    var cls = Java.use('com.example.AuthManager');
    cls.class.getDeclaredMethods().forEach(function(m) {
        var name = m.getName();
        try {
            cls[name].implementation = function() {
                console.log('[TRACE] AuthManager.' + name + ' called');
                return this[name].apply(this, arguments);
            };
        } catch (e) {
            // overloaded, or cannot be hooked — skip rather than abort
        }
    });
});
```

## Secret hunting script

```bash
#!/bin/bash
# Run after jadx decompilation
JADX_OUT="$1"

echo "=== API keys ==="
rg -o 'api[_-]?key\s*[:=]\s*["'"'"']([A-Za-z0-9_\-]{20,})["'"'"']' "$JADX_OUT/sources"

echo "=== AWS credentials ==="
rg '(AKIA[A-Z0-9]{16}|aws_secret_access_key\s*[:=])' "$JADX_OUT/sources"

echo "=== Firebase ==="
rg '"apiKey"\s*:\s*"[A-Za-z0-9_\-]+"' "$JADX_OUT/resources"

echo "=== Hardcoded URLs ==="
rg -o 'https?://[a-zA-Z0-9.\-_/]+' "$JADX_OUT/sources" \
  | grep -v 'schema\|example\|localhost' | sort -u | head -50
```

A match is a lead, not a finding. Confirm the value is live and in use before it goes in a report — test keys, revoked credentials, and example values in sample code all look identical to `rg`.
