# Mobile Root / Jailbreak Bypass — Complete Script Examples

Targets the **Frida 17** API. Run with spawn (`-f`) — attach mode misses early checks.

## Android — one comprehensive script

```javascript
Java.perform(function() {
    function attempt(label, fn) {
        try { fn(); console.log('[ok]   ' + label); }
        catch (e) { console.log('[skip] ' + label + ' :: ' + e.message); }
    }

    // RootBeer
    attempt('RootBeer', function() {
        var methods = [
            'detectRootManagementApps', 'detectPotentiallyDangerousApps',
            'detectTestKeys', 'checkForBusyBoxBinary', 'checkForSuBinary',
            'checkSuExists', 'isRooted', 'isRootedWithoutBusyBoxCheck'
        ];
        var RootBeer = Java.use('com.scottyab.rootbeer.RootBeer');
        methods.forEach(function(m) {
            try { RootBeer[m].implementation = function() { return false; }; } catch (e) {}
        });
    });

    // File.exists — su paths
    attempt('File.exists', function() {
        var suPaths = [
            '/system/bin/su', '/system/xbin/su', '/sbin/su', '/su/bin/su',
            '/system/app/Superuser.apk', '/data/local/xbin/su',
            '/system/bin/.ext/su', '/system/usr/we-need-root/'
        ];
        var File = Java.use('java.io.File');
        File.exists.implementation = function() {
            var path = this.getAbsolutePath();
            if (suPaths.some(function(p) { return path.indexOf(p) !== -1; }) ||
                path.indexOf('magisk') !== -1) {
                return false;
            }
            return this.exists();
        };
    });

    // Runtime.exec
    attempt('Runtime.exec', function() {
        var Runtime = Java.use('java.lang.Runtime');
        Runtime.exec.overload('java.lang.String').implementation = function(cmd) {
            if (/su|busybox|which/.test(cmd)) {
                console.log('[+] Runtime.exec blocked: ' + cmd);
                return this.exec('echo');
            }
            return this.exec(cmd);
        };
    });

    // System properties
    attempt('System.getProperty', function() {
        var System = Java.use('java.lang.System');
        System.getProperty.overload('java.lang.String').implementation = function(key) {
            if (key === 'ro.debuggable') return '0';
            if (key === 'ro.secure') return '1';
            return this.getProperty(key);
        };
    });
});
```

Every hook is isolated in `attempt`. Without that, one missing class silently cancels the rest and the result looks exactly like "the bypass does not work".

## Magisk DenyList commands

```bash
su
magisk --denylist add com.example.bank
magisk --denylist enforce
# Install a Play Integrity fix module through Magisk Manager, then reboot
```

DenyList hides root from the app. It does not change the Play Integrity verdict on its own — the attestation decision is made on the server from a token, and the verdict depends on the device's verified boot state.

## iOS — comprehensive jailbreak bypass

```javascript
function attempt(label, fn) {
    try { fn(); console.log('[ok]   ' + label); }
    catch (e) { console.log('[skip] ' + label + ' :: ' + e.message); }
}

// NSFileManager — include rootless jb paths, not just classic ones
attempt('NSFileManager', function() {
    var jbPaths = [
        '/Applications/Cydia.app', '/Applications/Sileo.app', '/Applications/Zebra.app',
        '/private/var/lib/apt', '/private/var/mobile/Library/Cydia/',
        '/usr/sbin/sshd', '/etc/apt', '/bin/bash',
        '/var/jb', '/var/jb/.procursus', '/var/binpack', '/cores/binpack'
    ];
    var NSFileManager = ObjC.classes.NSFileManager;
    Interceptor.attach(NSFileManager['- fileExistsAtPath:'].implementation, {
        onEnter: function(args) { this.path = new ObjC.Object(args[2]).toString(); },
        onLeave: function(retval) {
            var p = this.path;
            if (jbPaths.some(function(x) { return p.indexOf(x) !== -1; })) {
                console.log('[+] fileExistsAtPath blocked: ' + p);
                retval.replace(0);
            }
        }
    });
});

// URL schemes
attempt('canOpenURL', function() {
    var UIApp = ObjC.classes.UIApplication;
    Interceptor.attach(UIApp['- canOpenURL:'].implementation, {
        onEnter: function(args) { this.url = new ObjC.Object(args[2]).toString(); },
        onLeave: function(retval) {
            if (/cydia:|sileo:|zbra:|undecimus:/.test(this.url)) {
                retval.replace(0);
            }
        }
    });
});

// fork — Frida 17 global lookup
attempt('fork', function() {
    var forkFn = Module.findGlobalExportByName('fork');
    Interceptor.replace(forkFn, new NativeCallback(function() { return -1; }, 'int', []));
});

// dyld image names
attempt('_dyld_get_image_name', function() {
    var fn = Module.findGlobalExportByName('_dyld_get_image_name');
    Interceptor.attach(fn, {
        onLeave: function(retval) {
            if (retval.isNull()) return;
            var name = retval.readCString();
            if (/MobileSubstrate|substitute|TweakInject|RocketBootstrap|libellekit/.test(name)) {
                retval.replace(Memory.allocUtf8String('/usr/lib/system/libsystem_c.dylib'));
            }
        }
    });
});
```

**Before running any of this, know which jailbreak you are on.** A rootless (Dopamine/roothide) layout differs from a classic one, and a bypass built for one family produces false confidence on the other. Record the jailbreak, the iOS version, and the device alongside the result — otherwise the finding is not reproducible.
