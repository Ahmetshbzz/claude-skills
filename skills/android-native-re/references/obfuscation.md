# Obfuscation and Countermeasures

## 1. OLLVM passes

OLLVM-derived tooling applies three main transformations, each with a distinctive trace:

| Pass | Trace | Countermeasure |
|---|---|---|
| **Control flow flattening** | A `while(1)` loop with a `switch` dispatcher; a state variable; blocks not in linear order | Track the state variable, map block transitions, unflatten (by script or by hand) |
| **Bogus control flow** | Conditions that can never be true; opaque predicates (things like `(x*x) % 2 == 0`) | Evaluate the predicate as a constant and delete the dead branch |
| **Instruction substitution** | Long equivalents of simple operations (`a+b` as a chain of bit operations) | A simplification pass (Ghidra/IDA) resolves most of it |
| **String encryption** | No meaningful constants in `strings` output | Find the decryption routine and dump at runtime |

Control flow flattening is not just the most expensive, it is the most **effective**: it destroys readability at the root. It also carries a heavy performance cost — you would not ship it in a CPU-bound app, which makes its presence itself a signal.

## 2. String encryption

Symptom: no meaningful constants in `strings` or `__const`, while the code clearly performs constant comparisons.

The fastest route is **not decrypting statically but reading at runtime:**

1. Find the decryption routine — usually small, loop-based, taking an index and a key.
2. Hook calls to it and log the **input and output**:
```javascript
// Frida 17: module-scoped lookup
var fn = Process.getModuleByName('libfoo.so').base.add(0x1a2b);
Interceptor.attach(fn, {
  onEnter: function (args) { this.out = args[0]; },        // output buffer
  onLeave: function () { console.log(this.out.readUtf8String()); }
});
```
3. The hook must be installed before the routine is first called (`spawn`), or you miss the first strings decrypted.

The algorithm is usually XOR, RC4, or AES-CBC; the same hook catches all three. Extracting the key only matters if you want to bulk-decrypt offline.

## 3. Dynamic loading and packers

**Two-stage loading:** an encrypted `.so` under `assets/` is decrypted at runtime and written to disk or `dlopen`ed from memory. Hook `open`/`write`/`android_dlopen_ext` and capture the file that gets written. For in-memory loading, take a memory dump.

**DEX packers** (Jiagu, Bangcle, Legu, and similar): `classes.dex` arrives encrypted and is added to a `ClassLoader` at runtime.

- Static trace: a large blob under `assets/` that does not carry the DEX magic (`dex\n035`); an early native call inside `Application.attachBaseContext`.
- Dynamic route: once the app is up, walk `Java.enumerateClassLoaders()` and dump the DEX from memory. Timing is critical — dump before the packer has unpacked and you get nothing.

## 4. JNI name obfuscation

The `name` field in the `RegisterNatives` table can be obfuscated (single letters, meaningless strings). The table **structure** remains: the `{name, signature, fnPtr}` triple. The signature field (`"(Ljava/lang/String;)V"`) is usually harder to hide and tells you what the function takes — even with the name gone, behaviour can be read from the signature.

## 5. Anti-analysis

| Technique | Trace | Countermeasure |
|---|---|---|
| `ptrace(PTRACE_TRACEME)` on itself | An early `ptrace` call inside `JNI_OnLoad` | No-op the call, or fix the return value |
| Code integrity checksum | A function that reads its own `.text` section | Hook the checksum routine and return the expected value |
| Timing measurement | A check on the delta between two time reads | Hook the time function and produce a constant delta |
| Syscall wrapper | A direct `svc #0` with no libc call | Hook the wrapper, not libc — a libc hook does nothing here |
| `/proc` read | A direct `openat` plus `read` | Filter at the `openat` level, not `fopen` |

**Syscall wrapper note:** hooking libc functions does nothing against code that issues `svc` directly. Either work at the syscall-number level (attach to the syscall wrapper), or change the **source** the code reads — filtering the contents of `/proc/self/maps`, for example.

## 6. Order of work

1. Symbol recovery (`nm -D`, `JNI_OnLoad`, `RegisterNatives`) — always first.
2. If string encryption is present, find the decryption routine and dump at runtime.
3. If dynamic loading is present, obtain the real library.
4. Only now deal with OLLVM — unflattening is expensive and, with the earlier steps skipped, gets spent on the wrong function.

Skipping the order means doing the most expensive step with the least information.
