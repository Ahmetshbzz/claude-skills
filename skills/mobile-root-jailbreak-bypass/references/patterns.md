# Mobile Root / Jailbreak Bypass — Patterns

All examples target the **Frida 17** API.

## Android — RootBeer

```javascript
Java.perform(function() {
    var RootBeer = Java.use('com.scottyab.rootbeer.RootBeer');
    var methods = [
        'detectRootManagementApps', 'detectPotentiallyDangerousApps',
        'detectTestKeys', 'checkForBusyBoxBinary', 'checkForSuBinary',
        'checkSuExists', 'checkForRWPaths', 'checkForDangerousProps',
        'checkForRootNative', 'detectRootCloakingApps', 'isRooted',
        'isRootedWithoutBusyBoxCheck'
    ];
    methods.forEach(function(m) {
        try {
            RootBeer[m].implementation = function() {
                console.log('[+] RootBeer.' + m + ' bypassed');
                return false;
            };
        } catch (e) {
            // method absent in this version — skip, do not abort
        }
    });
});
```

Method names shift between RootBeer versions. List them first (`RootBeer.class.getDeclaredMethods()`) instead of assuming this list is current.

## Android — freeRASP (Talsec)

```javascript
Java.perform(function() {
    // The package namespace changed in the 19.2.x line. Confirm the class name
    // on the target build rather than assuming a version.
    var CLASS = 'app.talsec.rasp.ThreatListener';   // verify per version
    try {
        var cls = Java.use(CLASS);
        cls.onRootDetected.implementation = function() {
            console.log('[+] freeRASP root callback suppressed');
        };
    } catch (e) {
        console.log('[-] freeRASP class not found: ' + e);
    }
});
```

freeRASP is SDK-based: its callbacks are the hook surface. Find them by enumerating the loaded classes for the vendor package rather than from memory.

## Android — generic file and package checks

```javascript
Java.perform(function() {
    var suPaths = ['/system/bin/su', '/system/xbin/su', '/sbin/su',
                   '/system/app/Superuser.apk', '/data/local/xbin/su',
                   '/su/bin/su'];

    var File = Java.use('java.io.File');
    File.exists.implementation = function() {
        var path = this.getAbsolutePath();
        if (suPaths.indexOf(path) !== -1 || path.indexOf('magisk') !== -1) {
            return false;
        }
        return this.exists();
    };

    var Runtime = Java.use('java.lang.Runtime');
    Runtime.exec.overload('java.lang.String').implementation = function(cmd) {
        if (cmd.indexOf('su') !== -1 || cmd.indexOf('which') !== -1 ||
            cmd.indexOf('busybox') !== -1) {
            console.log('[+] Runtime.exec blocked: ' + cmd);
            cmd = 'echo';
        }
        return this.exec(cmd);
    };

    var System = Java.use('java.lang.System');
    System.getProperty.overload('java.lang.String').implementation = function(key) {
        if (key === 'ro.debuggable') return '0';
        if (key === 'ro.secure') return '1';
        return this.getProperty(key);
    };
});
```

This only covers Java-side checks. A native check calling `access()` or `fopen()` directly is unaffected — see `android-native-re`.

## iOS — NSFileManager jailbreak artifacts

```javascript
var paths = ['/Applications/Cydia.app', '/Applications/Sileo.app',
             '/private/var/lib/apt', '/usr/sbin/sshd', '/etc/apt',
             '/bin/bash', '/var/jb', '/var/jb/.procursus'];

var NSFileManager = ObjC.classes.NSFileManager;
if (NSFileManager) {
    Interceptor.attach(NSFileManager['- fileExistsAtPath:'].implementation, {
        onEnter: function(args) {
            this.path = new ObjC.Object(args[2]).toString();
        },
        onLeave: function(retval) {
            for (var i = 0; i < paths.length; i++) {
                if (this.path.indexOf(paths[i]) !== -1) {
                    console.log('[+] fileExistsAtPath bypass: ' + this.path);
                    retval.replace(0);
                    return;
                }
            }
        }
    });
}
```

Checking `fileExistsAtPath:` is enough when the app uses `NSFileManager`. An app using `stat`/`access` directly needs the native hook instead. **The `/var/jb` entries matter**: they are specific to rootless jailbreaks, and a classic-jailbreak path list will not catch them.

## iOS — URL scheme check

```javascript
var UIApplication = ObjC.classes.UIApplication;
if (UIApplication) {
    Interceptor.attach(UIApplication['- canOpenURL:'].implementation, {
        onEnter: function(args) {
            this.url = new ObjC.Object(args[2]).toString();
        },
        onLeave: function(retval) {
            var blocked = ['cydia://', 'sileo://', 'zbra://', 'undecimus://'];
            for (var i = 0; i < blocked.length; i++) {
                if (this.url.indexOf(blocked[i]) !== -1) {
                    retval.replace(0);
                }
            }
        }
    });
}
```

## iOS — fork and dyld detection

```javascript
// Frida 17: global export lookup
var forkFn = Module.findGlobalExportByName('fork');
if (forkFn) {
    Interceptor.replace(forkFn, new NativeCallback(function() {
        console.log('[+] fork() -> -1');
        return -1;
    }, 'int', []));
}

var dyldGetImageName = Module.findGlobalExportByName('_dyld_get_image_name');
if (dyldGetImageName) {
    Interceptor.attach(dyldGetImageName, {
        onLeave: function(retval) {
            if (retval.isNull()) return;
            var name = retval.readCString();
            var blocked = ['MobileSubstrate', 'substitute', 'SubstrateLoader',
                           'TweakInject', 'RocketBootstrap', 'libellekit'];
            for (var i = 0; i < blocked.length; i++) {
                if (name.indexOf(blocked[i]) !== -1) {
                    retval.replace(Memory.allocUtf8String('/usr/lib/system/libsystem_c.dylib'));
                }
            }
        }
    });
}
```

Replacing `_dyld_get_image_name`'s return value hides the hooking library from that one API. An app that enumerates images through `_dyld_image_count` and reads the Mach-O headers directly is not affected — that requires a different approach.
