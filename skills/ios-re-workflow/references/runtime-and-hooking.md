# Runtime and Hooking

## Environment

Frida on a jailbroken device: the `frida` package from the Sileo/Zebra repo, or running the matching `frida-server` binary manually. The host's `frida --version` and the device's `frida-server` version must **match exactly** — otherwise you get `unable to communicate with remote frida-server`.

Without a jailbreak: repackaging with Gadget. That means the binary you analyse is not the original; signature and entitlement behaviour changes. State this in the report.

```
frida -U -f <bundle-id> -l hook.js         # spawn
frida -U <process-name> -l hook.js         # attach
frida-ps -U                                 # running processes
```

## Hooking Objective-C

```javascript
if (ObjC.available) {
  var cls = ObjC.classes.NSURLSession;                 // check the class exists first
  if (cls) {
    var m = cls['- dataTaskWithURL:completionHandler:'];
    if (m) {
      Interceptor.attach(m.implementation, {
        onEnter: function (args) {
          // args[0] = self, args[1] = _cmd, args[2..] = Objective-C objects
          var url = new ObjC.Object(args[2]);
          console.log('[+] ' + url.absoluteString());
        }
      });
    }
  }
}
```

Rules: check the class and the selector **separately** (`ObjC.classes.X` is `undefined` when missing, and reading a selector off it throws). `args[0]` is self, `args[1]` is `_cmd` — the first real argument is `args[2]`.

## Hooking Swift — three routes

Because Swift methods are not in the Objective-C runtime, the order is:

**1. When a symbol exists (common):**
```javascript
// Frida 17: global export lookup
var addr = Module.findGlobalExportByName('$s6MyApp9RiskCheckC3runyyF');
if (addr) {
  Interceptor.attach(addr, {
    onEnter: function (args) { /* x0..x7 = first 8 arguments */ },
    onLeave: function (retval) { /* retval.replace(0) - know the return type */ }
  });
}
```
Take the full mangled name from `nm` output — copy it, do not type it by hand.

**2. When no symbol exists:** try `DebugSymbol.fromName`; failing that, derive the offset from `nm`/Ghidra and attach via `module.base.add(offset)`. Offsets change on **every** build; never store one, always re-derive.

**3. When it is bridged to Objective-C:** methods marked `@objc` work through the Objective-C route above. If a Swift method is visible to Objective-C, that is the easiest path.

**Swift arguments are not marshalled for you.** Structs and value types cross the boundary in registers or on the stack per the ABI; `args[n]` is a pointer, not a meaningful object. If you do not know the layout, read the signature in Ghidra.

**`async` functions:** they run through a continuation machine, so hooking the entry point does not always work. Target the underlying synchronous function or the continuation resume point.

## Early controls (before `main`)

Anti-debug, jailbreak detection, and integrity checks often run inside `+load` / `__mod_init_func` — before `main`. A late attach misses them.

- The spawn equivalent: `frida -U -f <bundle-id>` suspends the process, loads the script, then resumes it.
- `ptrace(PT_DENY_ATTACH)` must be called before `main`. To bypass, no-op the call via `Module.findGlobalExportByName('ptrace')` (Frida 17), or fix the `P_TRACED` read out of `sysctl`.

## Failure isolation

One broken hook must not take down the whole script:

```javascript
function attempt(label, fn) {
  try { fn(); console.log('[ok]   ' + label); }
  catch (e) { console.log('[skip] ' + label + ' :: ' + e.message); }
}
```

Every hook goes inside `attempt`. Otherwise a single missing class silently cancels every remaining hook and you conclude "the hook did not work".

## Evidence standard

Claiming a hook works requires all three: (1) the hook loaded without error, (2) the observed behaviour changed, (3) the behaviour reverted when the hook was removed. Without the third, you may have attributed the change to something else.
