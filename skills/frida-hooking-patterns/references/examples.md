# Frida Hooking — Complete Script Examples

All examples target the **Frida 17** API.

## Argument and return-value modification

```javascript
Java.perform(function() {
    // Change an argument — privilege escalation test
    Java.use('com.example.Api').call.implementation = function(url, body) {
        if (url.indexOf('/admin') === -1) {
            url = url.replace('/user', '/admin');
        }
        return this.call(url, body);
    };

    // Conditional return change
    Java.use('com.example.Validator').check.implementation = function(input) {
        var original = this.check(input);
        if (input.indexOf('TEST') !== -1) return true;
        return original;
    };
});
```

## Memory read and write

```javascript
var buf = Module.findGlobalExportByName('g_secret_buffer');
if (buf) {
    console.log('[+] buffer: ' + hexdump(buf, { length: 64, ansi: true }));
    buf.writeByteArray([0x41, 0x42, 0x43]);
    buf.writeUtf8String('overwritten');
}
```

## Intent and Activity hooking

```javascript
Java.perform(function() {
    var Activity = Java.use('android.app.Activity');
    Activity.startActivity.overload('android.content.Intent').implementation = function(intent) {
        console.log('[+] startActivity: ' + intent.toString());
        console.log('    extras: ' + intent.getExtras());
        return this.startActivity(intent);
    };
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
        console.log('[+] input: ' + bytesToHex(data));
        var out = this.doFinal(data);
        console.log('[+] output: ' + bytesToHex(out));
        return out;
    };
});
```

Hooking the key constructor is more valuable than hooking the cipher: it gives you the key material once, and it tells you which algorithm is in use.

## Full replacement — native

```javascript
var openFn = Module.findGlobalExportByName('open');
if (openFn) {
    var openOrig = new NativeFunction(openFn, 'int', ['pointer', 'int']);
    Interceptor.replace(openFn, new NativeCallback(function(path, flags) {
        console.log('[+] open (replaced): ' + path.readCString());
        return openOrig(path, flags);
    }, 'int', ['pointer', 'int']));
}
```

Capture the original with `new NativeFunction` **before** replacing it — otherwise calling "the original" recurses into your replacement.

## Error handling and late hooks

```javascript
function attempt(label, fn) {
    try { fn(); console.log('[ok]   ' + label); }
    catch (e) { console.log('[skip] ' + label + ' :: ' + e.message); }
}

attempt('java hooks', function() {
    Java.perform(function() {
        // hook code
    });
});

// Hook after framework initialisation
setTimeout(function() {
    attempt('late hooks', function() {
        Java.perform(function() {
            // late hook
        });
    });
}, 2000);
```

Isolate every hook. One missing class should not silently cancel the rest — that failure mode looks identical to "the hook did not work".

## iOS — class and method enumeration

```javascript
// Class search
for (var name in ObjC.classes) {
    if (name.match(/Auth|Login|Crypto/i)) {
        console.log(name);
    }
}

// Method list
var methods = ObjC.classes.AuthManager.$ownMethods;
methods.forEach(function(m) { console.log(m); });
```
