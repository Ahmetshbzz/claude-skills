# Native Analysis — ABI, JNI, Symbol Recovery

## 1. The single most important fact: stripped is not symbol-free

`strip` removes `.symtab`; it does **not** remove `.dynsym`. Dynamic symbols survive, because the loader needs them.

And JNI entry points **must** be exported by design:

- `JNI_OnLoad` — the VM looks this name up and calls it; if it is not exported, it cannot be found.
- `Java_<class>_<method>` — with static registration the VM looks up this name.

So:
```
readelf --dyn-syms libfoo.so | grep -i JNI
nm -D libfoo.so                              # dynamic symbols (the -D matters)
```
usually gives you `JNI_OnLoad`. From there you reach the `RegisterNatives` table and extract **every native method address, even in a stripped library.**

"I cannot, it is stripped" means `nm -D` was not tried.

## 2. The JNI boundary

The first two arguments of every JNI function are fixed:

| Argument | Contents |
|---|---|
| `args[0]` (x0) | `JNIEnv*` — a pointer to the function table |
| `args[1]` (x1) | `jclass` (static) or `jobject` (instance) |
| `args[2..]` | the real parameters, according to their Java types |

**Static registration:** the symbol name is rule-based — `Java_com_example_App_check`. Underscore escaping: a `_` in the class name becomes `_1`, `;` becomes `_2`, `[` becomes `_3`.

**Dynamic registration (RegisterNatives):** called inside `JNI_OnLoad`, passed a `JNINativeMethod[]` array:
```
{ const char* name; const char* signature; void* fnPtr; }
```
Finding that array in Ghidra gives you the name-to-address map directly. Obfuscation can only hide the names; the table structure remains.

## 3. ARM64 ABI (AAPCS64)

| Register | Role |
|---|---|
| `x0`–`x7` | first 8 integer or pointer arguments |
| `x0`, `x1` | return value (up to 16 bytes) |
| `x8` | indirect return location (large structs) |
| `x9`–`x15` | caller-saved scratch |
| `x19`–`x28` | callee-saved |
| `x29` | frame pointer |
| `x30` | link register (return address) |
| `sp` | stack pointer |

**A pointer is not an object.** `args[2]` for a `jstring` is a `jobject*`; it is interpreted through `Java.cast` or the JNI functions, never read directly. Treating `x0` as "the argument" is the most common mistake — in JNI, `x0` is `JNIEnv*`, not your parameter.

Structs larger than 16 bytes are written to the address in `x8`, and `x0` carries that address.

## 4. Ghidra / IDA workflow

1. Import the ELF, run auto-analysis (arm64_v8a).
2. Find `JNI_OnLoad` — search the symbol tree; if absent, look in the exported symbols list.
3. Follow the `RegisterNatives` call inside `JNI_OnLoad` → find the method table.
4. Rename each `fnPtr` with its real name and signature.
5. Only then go into business logic.

**Hint:** if `JNI_OnLoad` is missing, the library may not use `RegisterNatives`; with static registration, look for `Java_*` symbols via `nm -D`.

## 5. Offset derivation and hooking

When stripped and symbol-free (Frida 17 API):

```javascript
// Frida 17: getBaseAddress/findBaseAddress are gone; use the module's base property
var base = Process.getModuleByName('libfoo.so').base;
Interceptor.attach(base.add(0x1234), { onEnter: function (args) { /* ... */ } });
```

Rules:
- An offset changes on **every** build. Storing one or carrying it across versions is forbidden — re-derive it.
- Prefer a symbol or the `RegisterNatives` table; an offset is the last resort.
- A byte-pattern scan is more durable than an offset but is sensitive to the compiler version; keep a separate pattern per `Process.arch` and module version.

## 6. Dynamic loading

`System.loadLibrary` may be only one path. Check for:
- An encrypted `.so` under `assets/`, decrypted at runtime, written to disk, then loaded.
- In-memory loading: `android_dlopen_ext`, `memfd_create`, a custom ELF loader.
- Split APK native splits (`split_config.arm64_v8a.apk`) — seeing no native library in `base.apk` alone is normal.

If the library is not on disk, **extract the loaded form from memory**: `rwx` regions in `/proc/<pid>/maps`, a `dlopen` hook, or `Process.enumerateModules()`.

## 7. Evidence standard

For any native claim: the function's address, how you found it (symbol / table / offset / pattern), and the basis for the claim (reading the assembly, or a runtime observation). "Probably here" is not a finding.
