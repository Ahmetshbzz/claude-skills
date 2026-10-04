# Frida Hooking — Patterns

All JavaScript examples target the **Frida 17** API. Scripts from Frida 16 that use `Module.findExportByName` fail with `TypeError: not a function`; the migration table is in `overview.md`.

## Android Java — method replace

```javascript
Java.perform(function() {
    var Utils = Java.use('com.example.Utils');

    // Simple return-value override
    Utils.isDebug.implementation = function() {
        return false;
    };

    // Call the original and log
    Utils.validateInput.implementation = function(input) {
        console.log('[+] validateInput: ' + input);
        var result = this.validateInput(input);
        console.log('[+] returned: ' + result);
        return result;
    };

    // Overloaded method — name the signature
    Utils.process.overload('java.lang.String', 'int').implementation = function(s, i) {
        return this.process('bypass', 0);
    };
});
```

## Android Java — constructor hook

```javascript
Java.perform(function() {
    var AuthManager = Java.use('com.example.AuthManager');
    AuthManager.$init.overload('java.lang.String').implementation = function(token) {
        console.log('[+] AuthManager constructed with token: ' + token);
        return this.$init(token);
    };
});
```

## Android Java — class enumeration

```javascript
Java.perform(function() {
    Java.enumerateLoadedClasses({
        onMatch: function(cls) {
            if (cls.toLowerCase().match(/auth|login|token|crypto/)) {
                console.log(cls);
            }
        },
        onComplete: function() {}
    });
});

// Across dynamic class loaders
Java.perform(function() {
    Java.enumerateClassLoaders({
        onMatch: function(loader) {
            try {
                var factory = Java.ClassFactory.get(loader);
                var cls = factory.use('com.hidden.Dynamic');
            } catch (e) {}
        },
        onComplete: function() {}
    });
});
```

`Java.use` only works inside a `Java.perform()` block — calling it at the top level of a script is a common and confusing failure.

## Android Java — stack trace

```javascript
Java.perform(function() {
    var Log = Java.use('android.util.Log');
    var Exception = Java.use('java.lang.Exception');
    var Utils = Java.use('com.example.Utils');
    Utils.sensitive.implementation = function() {
        console.log('[+] Stack: ' + Log.getStackTraceString(Exception.$new()));
        return this.sensitive();
    };
});
```

## iOS Objective-C — method replace

```javascript
var AuthManager = ObjC.classes.AuthManager;

Interceptor.attach(AuthManager['- validateToken:'].implementation, {
    onEnter: function(args) {
        this.token = new ObjC.Object(args[2]).toString();
        console.log('[+] validateToken: ' + this.token);
    },
    onLeave: function(retval) {
        retval.replace(1);  // force true
    }
});
```

## iOS — full method replacement

```javascript
AuthManager['- isJailbroken'].implementation = ObjC.implement(
    AuthManager['- isJailbroken'],
    function(handle, selector) {
        return 0;  // always false
    }
);
```

## Native — function interception

```javascript
// Frida 17: global export lookup
var open = Module.findGlobalExportByName('open');

// Or scoped to a module
// var open = Process.getModuleByName('libc.so').findExportByName('open');

if (open) {
    Interceptor.attach(open, {
        onEnter: function(args) {
            this.path = args[0].readCString();
            console.log('[+] open: ' + this.path);
        },
        onLeave: function(retval) {
            console.log('[+] open returned: ' + retval);
        }
    });
}
```

## Native — module plus offset

```javascript
var lib = Process.findModuleByName('libtarget.so');
if (lib) {
    var fnAddr = lib.base.add(0x1234);  // RVA from Ghidra
    Interceptor.attach(fnAddr, {
        onEnter: function(args) {
            console.log('[+] fn(' + args[0] + ', ' + args[1] + ')');
        }
    });
}
```

Offsets do not survive rebuilds. Re-derive per build; never carry one across versions.

## Native — memory scan

```javascript
var lib = Process.findModuleByName('libtarget.so');
Memory.scan(lib.base, lib.size, '48 89 5C 24 ?? 48 89 74 24 ??', {
    onMatch: function(address, size) {
        console.log('[+] Found at: ' + address);
    },
    onComplete: function() {}
});
```

## Anti-debug bypass — Android

```javascript
// Defeat a /proc/self/status TracerPid check
Java.perform(function() {
    var FileInputStream = Java.use('java.io.FileInputStream');
    var orig = FileInputStream.$init.overload('java.lang.String');
    orig.implementation = function(path) {
        if (path.indexOf('status') !== -1 || path.indexOf('maps') !== -1) {
            path = '/dev/null';
        }
        return orig.call(this, path);
    };
});
```

Note this only helps when the app reads through `FileInputStream`. A check that uses a raw `openat` syscall is not affected — hook at the syscall wrapper level or filter the content it reads.

## Anti-debug bypass — iOS ptrace

```javascript
// Frida 17 global lookup
var ptraceFn = Module.findGlobalExportByName('ptrace');
if (ptraceFn) {
    Interceptor.replace(ptraceFn, new NativeCallback(function(req, pid, addr, data) {
        console.log('[+] ptrace blocked');
        return 0;
    }, 'int', ['int', 'int', 'pointer', 'pointer']));
}
```

`ptrace(PT_DENY_ATTACH)` must be blocked **before** `main` runs — spawn, do not attach.

## Anti-Frida — strstr detection bypass

```javascript
var strstrFn = Module.findGlobalExportByName('strstr');
if (strstrFn) {
    Interceptor.attach(strstrFn, {
        onEnter: function(args) {
            var needle = args[1].readCString();
            this.block = (needle === 'frida' || needle === 'gum-js-loop' || needle === 'gmain');
        },
        onLeave: function(retval) {
            if (this.block) retval.replace(ptr(0));
        }
    });
}
```

This covers detection that goes through `strstr`. Detection reading `/proc/self/maps` directly, or checking its own thread names, needs its own hook — see `rasp-and-tamper-detection`.
