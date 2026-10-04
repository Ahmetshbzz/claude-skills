# Frida Hooking — Overview

## Core commands

```bash
# Attach (the app is already running)
frida -U com.example.app -l script.js

# Spawn (required for early-init hooks, which is the normal case on banking apps)
frida -U -f com.example.app -l script.js

# Quiet mode
frida -U -f com.example.app -l script.js -q --runtime=v8

# frida-trace — method-level tracing
frida-trace -U -j 'com.example.*!*login*' -f com.example.app
frida-trace -U -i '*SSL*' -f com.example.app  # native
```

The CLI loads every `-l` script and then resumes the process — no pause flag is needed.

```bash
# Process listing
frida-ps -U          # processes
frida-ps -Uai        # installed apps (name + pid)

# CodeShare
frida --codeshare pcipolloni/universal-android-ssl-pinning-bypass-with-frida -U -f com.example.app
```

## Spawn versus attach

- **Attach:** connect while the app runs. Early-init checks (`onCreate`, `applicationDidFinishLaunching`, `+load`) are missed.
- **Spawn (`-f`):** the app is started, paused at the first instruction, hooks are loaded, then it resumes. Mandatory when the target checks anything at startup.

## Platform differences

| Platform | Hook method |
|---|---|
| Android Java/Kotlin | `Java.perform()` + `Java.use()` |
| iOS Objective-C | `ObjC.classes` + `Interceptor.attach()` |
| iOS Swift | Via mangled symbol or an Objective-C bridge |
| Native C/C++ | module-scoped export lookup + `Interceptor.attach/replace()` |

## Frida 17 module lookup

`Module.findExportByName` and `Module.getExportByName` **no longer exist** in Frida 17. Use:

| Frida ≤ 16 | Frida 17+ |
|---|---|
| `Module.findExportByName('libssl.so', 'X')` | `Process.getModuleByName('libssl.so').findExportByName('X')` |
| `Module.findExportByName(null, 'X')` | `Module.findGlobalExportByName('X')` |
| `Module.getExportByName(null, 'X')` | `Module.getGlobalExportByName('X')` |
| `Module.findBaseAddress('lib.so')` | `Process.getModuleByName('lib.so').base` |

`find*` returns `null` when the symbol is missing; `get*` throws. Prefer `find*` in a probe and `get*` where a miss should be loud.

## Quick reference

| Need | Pattern |
|---|---|
| Java method bypass | `cls.method.implementation = function() { return false; }` |
| Overloaded method | `cls.method.overload('int').implementation = ...` |
| Constructor | `cls.$init.overload(...).implementation = ...` |
| ObjC method | `Interceptor.attach(ObjC.classes.X['- method:'].implementation, {...})` |
| Native global export | `Interceptor.attach(Module.findGlobalExportByName('fn'), {...})` |
| Native module export | `Interceptor.attach(Process.findModuleByName('lib.so').findExportByName('fn'), {...})` |
| Native offset | `Interceptor.attach(Process.findModuleByName('lib.so').base.add(0x1234), {...})` |
| Stack trace | `Log.getStackTraceString(Exception.$new())` |
| Memory scan | `Memory.scan(base, size, '48 89 ??', {...})` |

## Common traps

1. **Spawn versus attach** — attach mode misses early checks.
2. **Frida 16 scripts** — `Module.findExportByName` throws `TypeError: not a function` on 17. Migrate with the table above.
3. **Class not found** — the class may not be loaded yet; enumerate class loaders.
4. **Overload mismatch** — list `cls.method.overloads` to see the real signatures.
5. **Stripped native symbol** — you need a pattern scan or an offset from Ghidra.
6. **Play Integrity or App Attest** — a client-side hook is not enough; this is a separate problem class.
7. **Version mismatch** — host `frida --version` and the device `frida-server` version must match exactly.
